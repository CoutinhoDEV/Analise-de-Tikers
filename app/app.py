"""Aplicação principal de análise de investimentos."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import plotly.express as px
import streamlit as st

from app.ui_components import render_metric
from core import importers, peers, reports, scoring, storage, valuation
from core.constants import APP_VERSION
from core.validators import safe_divide, to_float

ASSET_CLASSES = ["Ação", "FII", "ETF", "Renda Fixa"]


def load_styles() -> None:
    css_path = Path(__file__).with_name("styles.css")
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def build_metrics_table(metrics: Dict[str, Any]) -> str:
    rows = "".join(
        f"<tr><td>{key}</td><td>{value}</td></tr>" for key, value in metrics.items()
    )
    return f"<table><tr><th>Métrica</th><th>Valor</th></tr>{rows}</table>"


def compute_metrics(inputs: Dict[str, Any]) -> Dict[str, Optional[float]]:
    lpa = inputs.get("lpa")
    vpa = inputs.get("vpa")
    price = inputs.get("preco")
    dividendos = inputs.get("dividendos_anuais")
    ebit = inputs.get("ebit")
    ebitda = inputs.get("ebitda")
    market_cap = inputs.get("valor_mercado")
    net_debt = inputs.get("divida_liquida")
    cash = inputs.get("caixa")
    capital_investido = inputs.get("capital_investido")
    receita = inputs.get("receita")

    ev = None
    if market_cap is not None:
        ev = market_cap + (net_debt or 0) - (cash or 0)

    graham = valuation.graham_price(lpa, vpa)
    bazin = valuation.bazin_price(dividendos)
    projetivo = valuation.projected_ceiling_price(
        d1=inputs.get("d1"),
        tmr=inputs.get("tmr") or 0,
        margem_seguranca=inputs.get("margem_seguranca") or 0,
    )

    magic = valuation.magic_formula_metrics(ebit, ev, capital_investido)

    metrics = {
        "P/L": safe_divide(price, lpa) if price is not None else None,
        "P/VP": safe_divide(price, vpa) if price is not None else None,
        "EV": ev,
        "EV/EBITDA": safe_divide(ev, ebitda) if ev is not None else None,
        "ROE": inputs.get("roe"),
        "ROIC": magic.roic,
        "Margem EBIT": safe_divide(ebit, receita) if receita is not None else None,
        "Margem EBITDA": safe_divide(ebitda, receita) if receita is not None else None,
        "Dívida líquida/EBITDA": safe_divide(net_debt, ebitda) if net_debt is not None else None,
        "Graham": graham,
        "Bazin": bazin,
        "Preço-teto projetivo": projetivo,
        "Earnings Yield": magic.earnings_yield,
    }

    valuation_score = scoring.valuation_subscore(graham, bazin, projetivo)
    quality_score = scoring.quality_subscore(
        metrics["Margem EBIT"], magic.roic, inputs.get("roe"), metrics["Dívida líquida/EBITDA"]
    )
    score_result = scoring.build_score_result(valuation_score, quality_score, 0.0)

    metrics.update(
        {
            "Score Valoração": score_result.valuation,
            "Score Qualidade": score_result.quality,
            "Score Magic Formula": score_result.magic_formula,
            "Score Total": score_result.total,
        }
    )
    return metrics


def main() -> None:
    st.set_page_config(page_title="Analítica de Investimentos", layout="wide")
    load_styles()
    storage.initialize_database()

    st.title("Analítica de Investimentos")
    st.write("Selecione a classe de ativo para iniciar a análise.")

    asset_class = st.selectbox("Classe de ativo", ASSET_CLASSES, key="asset_class_main")

    st.sidebar.header("Configurações")
    st.sidebar.selectbox("Classe de ativo", ASSET_CLASSES, key="asset_class_sidebar")
    if asset_class != st.session_state.asset_class_sidebar:
        st.session_state.asset_class_sidebar = asset_class

    small_caps = False
    if asset_class == "Ação":
        small_caps = st.sidebar.toggle("Small Caps BR (market cap R$ 1,5B–10B)")

    st.subheader("Entrada de dados")
    upload = st.file_uploader("Importar arquivo (.xlsx, .txt, .pdf)", type=["xlsx", "txt", "pdf"])

    imported_data: Dict[str, Any] = {}
    if upload is not None:
        if upload.name.endswith(".xlsx"):
            df = importers.import_excel(upload)
            st.dataframe(df.head())
            mapping_fields = [
                "ticker",
                "name",
                "sector",
                "subsector",
                "segment",
                "preco",
                "lpa",
                "vpa",
                "dividendos_anuais",
                "ebit",
                "ebitda",
                "valor_mercado",
                "divida_liquida",
                "caixa",
                "capital_investido",
                "receita",
                "roe",
            ]
            mapping: Dict[str, str] = {}
            st.write("Mapeie as colunas para os campos desejados:")
            for field in mapping_fields:
                mapping[field] = st.selectbox(f"Coluna para {field}", ["--"] + list(df.columns))
            if st.button("Aplicar mapeamento"):
                cleaned_mapping = {k: v for k, v in mapping.items() if v != "--"}
                imported_data = importers.map_excel_row(df, cleaned_mapping)
        elif upload.name.endswith(".txt"):
            content = upload.read().decode("utf-8")
            imported_data = importers.import_txt(content)
            st.text_area("Pré-visualização", value=content, height=200)
        elif upload.name.endswith(".pdf"):
            text, extracted = importers.import_pdf(upload.read())
            st.text_area("Texto extraído", value=text[:2000], height=200)
            imported_data = {**extracted}

    st.subheader("Entrada manual")
    with st.form("manual_input"):
        col1, col2, col3 = st.columns(3)
        with col1:
            ticker = st.text_input("Ticker")
            name = st.text_input("Nome")
            sector = st.text_input("Setor")
            subsector = st.text_input("Subsetor")
        with col2:
            segment = st.text_input("Segmento")
            preco = st.text_input("Preço atual (R$)")
            lpa = st.text_input("LPA")
            vpa = st.text_input("VPA")
        with col3:
            dividendos_anuais = st.text_input("Dividendos anuais (R$)")
            ebit = st.text_input("EBIT")
            ebitda = st.text_input("EBITDA")
            valor_mercado = st.text_input("Valor de mercado (R$)")
        col4, col5, col6 = st.columns(3)
        with col4:
            divida_liquida = st.text_input("Dívida líquida (R$)")
            caixa = st.text_input("Caixa (R$)")
            capital_investido = st.text_input("Capital investido (R$)")
        with col5:
            receita = st.text_input("Receita líquida (R$)")
            roe = st.text_input("ROE")
            d1 = st.text_input("Dividendos projetados D1 (R$)")
        with col6:
            tmr = st.text_input("TMR (taxa mínima de retorno)")
            margem_seguranca = st.text_input("Margem de segurança (%)")
            notes = st.text_area("Notas do analista")

        submitted = st.form_submit_button("Processar dados")

    if submitted:
        inputs: Dict[str, Any] = {
            "ticker": ticker or imported_data.get("ticker", ""),
            "name": name or imported_data.get("name", ""),
            "sector": sector or imported_data.get("sector", ""),
            "subsector": subsector or imported_data.get("subsector", ""),
            "segment": segment or imported_data.get("segment", ""),
            "preco": to_float(preco) or to_float(imported_data.get("preco", "")),
            "lpa": to_float(lpa) or to_float(imported_data.get("lpa", "")),
            "vpa": to_float(vpa) or to_float(imported_data.get("vpa", "")),
            "dividendos_anuais": to_float(dividendos_anuais)
            or to_float(imported_data.get("dividendos_anuais", "")),
            "ebit": to_float(ebit) or to_float(imported_data.get("ebit", "")),
            "ebitda": to_float(ebitda) or to_float(imported_data.get("ebitda", "")),
            "valor_mercado": to_float(valor_mercado)
            or to_float(imported_data.get("valor_mercado", "")),
            "divida_liquida": to_float(divida_liquida)
            or to_float(imported_data.get("divida_liquida", "")),
            "caixa": to_float(caixa) or to_float(imported_data.get("caixa", "")),
            "capital_investido": to_float(capital_investido)
            or to_float(imported_data.get("capital_investido", "")),
            "receita": to_float(receita) or to_float(imported_data.get("receita", "")),
            "roe": to_float(roe) or to_float(imported_data.get("roe", "")),
            "d1": to_float(d1) or to_float(imported_data.get("d1", "")),
            "tmr": to_float(tmr) or 0.0,
            "margem_seguranca": (to_float(margem_seguranca) or 0.0) / 100,
            "notes": notes,
        }

        metrics = compute_metrics(inputs)

        with storage.get_connection() as conn:
            analyses = storage.list_analyses(conn)
            peer_data: List[Dict[str, Any]] = []
            for analysis in analyses:
                metrics_rows = storage.load_metrics(conn, analysis["analysis_id"])
                metrics_map = {row["metric_key"]: row["metric_value"] for row in metrics_rows}
                peer_data.append(
                    {
                        "ticker": analysis["ticker"],
                        "sector": analysis["sector"],
                        "subsector": analysis["subsector"],
                        **metrics_map,
                    }
                )

        rank_items = [
            {
                "id": f"peer_{index}",
                "Earnings Yield": peer.get("Earnings Yield"),
                "ROIC": peer.get("ROIC"),
            }
            for index, peer in enumerate(peer_data)
        ]
        rank_items.append(
            {
                "id": "current",
                "Earnings Yield": metrics.get("Earnings Yield"),
                "ROIC": metrics.get("ROIC"),
            }
        )
        rank_sum, total_peers = scoring.magic_formula_rank_sum(rank_items, "current")
        magic_score = scoring.magic_formula_score(rank_sum, total_peers)
        metrics["Score Magic Formula"] = magic_score
        metrics["Score Total"] = scoring.total_score(
            metrics.get("Score Valoração", 0.0), metrics.get("Score Qualidade", 0.0), magic_score
        )

        st.subheader("Resultados")
        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            render_metric("Score total", metrics.get("Score Total"), "score_total", fmt="{:.2f}")
        with col_b:
            render_metric(
                "Score Valoração", metrics.get("Score Valoração"), "score_valoracao", fmt="{:.2f}"
            )
        with col_c:
            render_metric(
                "Score Qualidade", metrics.get("Score Qualidade"), "score_qualidade", fmt="{:.2f}"
            )
        with col_d:
            render_metric(
                "Score Magic Formula",
                metrics.get("Score Magic Formula"),
                "score_magic_formula",
                fmt="{:.2f}",
            )

        st.markdown("### Indicadores-chave")
        col1, col2 = st.columns(2)
        with col1:
            render_metric("P/L", metrics.get("P/L"), "pl", fmt="{:.2f}")
            render_metric("P/VP", metrics.get("P/VP"), "pvp", fmt="{:.2f}")
            render_metric("EV", metrics.get("EV"), "ev", fmt="{:.2f}")
            render_metric("EV/EBITDA", metrics.get("EV/EBITDA"), "ev_ebitda", fmt="{:.2f}")
            render_metric("ROE", inputs.get("roe"), "roe", fmt="{:.2%}")
            render_metric("ROIC", metrics.get("ROIC"), "roic", fmt="{:.2%}")
        with col2:
            render_metric("Margem EBIT", metrics.get("Margem EBIT"), "margem_ebit", fmt="{:.2%}")
            render_metric(
                "Margem EBITDA", metrics.get("Margem EBITDA"), "margem_ebitda", fmt="{:.2%}"
            )
            render_metric(
                "Dívida líquida/EBITDA",
                metrics.get("Dívida líquida/EBITDA"),
                "divida_liquida_ebitda",
                fmt="{:.2f}",
            )
            render_metric("Graham", metrics.get("Graham"), "graham", fmt="{:.2f}")
            render_metric("Bazin", metrics.get("Bazin"), "bazin", fmt="{:.2f}")
            render_metric(
                "Preço-teto projetivo", metrics.get("Preço-teto projetivo"), "preco_teto_projetivo", fmt="{:.2f}"
            )
            render_metric(
                "Earnings Yield", metrics.get("Earnings Yield"), "earnings_yield", fmt="{:.2%}"
            )

        st.markdown("### Comparação por pares")
        if peer_data:
            df = pd.DataFrame(peer_data)
            subset = peers.peer_group_filter(df, inputs["sector"], inputs["subsector"])
            metric_name = st.selectbox("Indicador", ["P/L", "ROE", "ROIC", "EV/EBITDA"])
            values = subset[metric_name].dropna().tolist()
            stats = peers.peer_statistics(values)
            show_mean = st.toggle("Exibir média")
            if show_mean:
                render_metric("Média", stats.get("mean"), "media", fmt="{:.2f}")
            render_metric("Mediana", stats.get("median"), "mediana", fmt="{:.2f}")
            render_metric("P25", stats.get("p25"), "p25", fmt="{:.2f}")
            render_metric("P75", stats.get("p75"), "p75", fmt="{:.2f}")
        else:
            st.info("Sem pares cadastrados para comparação.")

        st.markdown("### Ranking")
        ranking = sorted(
            [
                {"ticker": row["ticker"], "score": row.get("Score Total")}
                for row in peer_data
                if row.get("Score Total") is not None
            ],
            key=lambda item: item["score"],
            reverse=True,
        )
        ranking_df = pd.DataFrame(ranking)
        if not ranking_df.empty:
            st.dataframe(ranking_df.head(5), use_container_width=True)
            st.dataframe(ranking_df, use_container_width=True)

        if metrics.get("Score Total") is not None:
            fig = px.line(
                pd.DataFrame(
                    {
                        "Data": [datetime.now().strftime("%d/%m/%Y")],
                        "Score Total": [metrics["Score Total"]],
                    }
                ),
                x="Data",
                y="Score Total",
                title="Evolução do Score Total",
            )
            st.plotly_chart(fig, use_container_width=True)

        if st.button("Salvar análise"):
            with storage.get_connection() as conn:
                asset_id = storage.find_asset(conn, inputs["ticker"])
                if asset_id is None:
                    asset_id = storage.insert_asset(
                        conn,
                        {
                            "ticker": inputs["ticker"],
                            "name": inputs["name"],
                            "sector": inputs["sector"],
                            "subsector": inputs["subsector"],
                            "segment": inputs["segment"],
                            "asset_class": asset_class,
                        },
                    )
                analysis_id = storage.insert_analysis(
                    conn, asset_id, inputs, notes, APP_VERSION
                )
                storage.insert_metrics(
                    conn,
                    analysis_id,
                    [
                        {"metric_key": key, "metric_value": value, "unit": "", "source": "manual"}
                        for key, value in metrics.items()
                    ],
                )
                storage.log_event(conn, "analysis_created", {"analysis_id": analysis_id})
            st.success("Análise salva com sucesso.")

        if st.button("Gerar relatório"):
            metrics_table = build_metrics_table({k: v for k, v in metrics.items()})
            html = reports.build_report_html(
                {
                    "asset": f"{inputs['ticker']} - {inputs['name']}",
                    "asset_class": asset_class,
                    "total_score": metrics.get("Score Total", "N/A"),
                    "notes": inputs.get("notes", ""),
                    "metrics_table": metrics_table,
                }
            )
            report_path = reports.save_report(
                html,
                f"relatorio_{inputs['ticker']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
            )
            st.success(f"Relatório gerado em {report_path}")


if __name__ == "__main__":
    main()
