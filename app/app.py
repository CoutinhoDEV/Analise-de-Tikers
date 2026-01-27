"""Aplicação principal de análise de investimentos."""

from __future__ import annotations

from datetime import datetime
import hashlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st

from ui_components import render_metric
from core import importers, peers, reports, scoring, storage, valuation
from core.constants import APP_VERSION
from core.validators import safe_divide, to_float

ASSET_CLASSES = ["Ação", "FII", "ETF", "Renda Fixa"]

FORM_FIELDS = [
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
    "indice_basileia",
    "imobilizacao",
    "patrimonio_liquido",
    "d1",
    "tmr",
    "margem_seguranca",
    "notes",
]

HIGH_PRIORITY_FIELDS = ["preco", "lpa", "vpa", "ticker"]

IMPORT_PRIORITY = {
    "excel_mapped": 4,
    "txt_kv": 3,
    "pdf_regex": 2,
    "excel_regex": 2,
    "ocr_regex": 1,
}

ALIAS_MAP = {
    "dividendos": "dividendos_anuais",
    "dividendos_anuais": "dividendos_anuais",
    "d1": "d1",
    "preço": "preco",
    "preco": "preco",
    "lpa": "lpa",
    "vpa": "vpa",
    "roe": "roe",
    "indice_basileia": "indice_basileia",
    "índice de basileia": "indice_basileia",
    "índice de basiléia": "indice_basileia",
    "ebit": "ebit",
    "ebitda": "ebitda",
    "valor_mercado": "valor_mercado",
    "divida_liquida": "divida_liquida",
    "caixa": "caixa",
    "capital_investido": "capital_investido",
    "receita": "receita",
    "tmr": "tmr",
    "margem_seguranca": "margem_seguranca",
    "ticker": "ticker",
    "name": "name",
    "sector": "sector",
    "subsector": "subsector",
    "segment": "segment",
    "notes": "notes",
    "imobilizacao": "imobilizacao",
    "imobilização": "imobilizacao",
    "patrimonio_liquido": "patrimonio_liquido",
    "patrimônio líquido": "patrimonio_liquido",
}


def load_styles() -> None:
    css_path = Path(__file__).with_name("styles.css")
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_brand() -> None:
    logo_path = Path(__file__).parent / "assets" / "logo_score_analitica.svg"
    with st.sidebar:
        st.markdown("<div class='brand-box'>", unsafe_allow_html=True)
        if logo_path.exists():
            svg = logo_path.read_text(encoding="utf-8")
            st.markdown(svg, unsafe_allow_html=True)
        else:
            st.markdown(
                "<div class='brand-title'>Score <span>Analítica</span></div>",
                unsafe_allow_html=True,
            )
            st.markdown("<div class='brand-tagline'>VALUATION • SCORE • FERRAMENTAS</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='version-chip'>v{APP_VERSION}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def init_state() -> None:
    for field in FORM_FIELDS:
        st.session_state.setdefault(field, "")
    st.session_state.setdefault("processed_fingerprints", set())
    st.session_state.setdefault("import_log", [])
    st.session_state.setdefault("import_provenance", {})
    st.session_state.setdefault("persist_fingerprints", False)
    st.session_state.setdefault("overwrite_imports", True)


def file_fingerprint(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


def normalize_key(key: str) -> str:
    return ALIAS_MAP.get(key.strip().lower(), key.strip().lower())


def format_autofill_value(key: str, value: Any) -> str:
    if value is None:
        return ""
    if key == "margem_seguranca":
        numeric = to_float(value)
        if numeric is None:
            return str(value)
        if 0 < numeric <= 1:
            return str(round(numeric * 100, 4))
        return str(numeric)
    return str(value)


def apply_autofill(data: Dict[str, Any], overwrite: bool) -> None:
    for key, value in data.items():
        if key not in FORM_FIELDS:
            continue
        if not overwrite and st.session_state.get(key):
            continue
        st.session_state[key] = format_autofill_value(key, value)


def merge_extractions(extractions: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], Dict[str, Dict[str, str]]]:
    merged: Dict[str, Any] = {}
    provenance: Dict[str, Dict[str, str]] = {}

    for entry in extractions:
        fields = entry.get("fields", {})
        evidence = entry.get("evidence", {})
        filename = entry.get("filename", "")
        for raw_key, value in fields.items():
            key = normalize_key(raw_key)
            source = evidence.get(raw_key, {}).get("source", entry.get("source", ""))
            priority = IMPORT_PRIORITY.get(source, 0)
            current = merged.get(key)
            current_source = provenance.get(key, {}).get("source", "")
            current_priority = IMPORT_PRIORITY.get(current_source, 0)
            if current is None or current == "" or priority > current_priority:
                merged[key] = value
                provenance[key] = {"source_file": filename, "source": source}
    return merged, provenance


def parse_numeric_inputs() -> Dict[str, Optional[float]]:
    parsed: Dict[str, Optional[float]] = {}
    for field in FORM_FIELDS:
        raw = st.session_state.get(field, "")
        if field in {"ticker", "name", "sector", "subsector", "segment", "notes"}:
            continue
        parsed[field] = to_float(raw)
    roe_val = parsed.get("roe")
    if roe_val is not None and roe_val > 1:
        parsed["roe"] = roe_val / 100
    margem = parsed.get("margem_seguranca")
    if margem is not None and margem > 1:
        parsed["margem_seguranca"] = margem / 100
    return parsed


def handle_imports(uploaded_files: List[Any]) -> None:
    extractions: List[Dict[str, Any]] = []
    for upload in uploaded_files:
        file_bytes = upload.getvalue()
        fingerprint = file_fingerprint(file_bytes)
        filename = upload.name
        filetype = importers.detect_file_type(filename, file_bytes)
        if fingerprint in st.session_state["processed_fingerprints"]:
            st.session_state["import_log"].append(
                {
                    "filename": filename,
                    "fingerprint": fingerprint,
                    "status": "skipped_duplicate",
                    "filetype": filetype,
                    "processed_at": datetime.now().strftime("%H:%M:%S"),
                    "extracted_keys": [],
                    "errors": "Arquivo já processado nesta sessão.",
                    "text_snippet": "",
                }
            )
            continue

        if st.session_state["persist_fingerprints"]:
            persisted = st.session_state.setdefault("persisted_fingerprints", set(storage.list_imported_fingerprints()))
            if fingerprint in persisted:
                st.session_state["import_log"].append(
                    {
                        "filename": filename,
                        "fingerprint": fingerprint,
                        "status": "skipped_duplicate",
                        "filetype": filetype,
                        "processed_at": datetime.now().strftime("%H:%M:%S"),
                        "extracted_keys": [],
                        "errors": "Arquivo já importado anteriormente (persistente).",
                        "text_snippet": "",
                    }
                )
                continue

        text_snippet = ""
        try:
            if filetype == "xlsx":
                text, fields, evidence = importers.import_excel(file_bytes)
            elif filetype == "txt":
                text, fields, evidence = importers.import_txt(file_bytes.decode("utf-8", errors="ignore"))
            elif filetype == "pdf":
                text, fields, evidence = importers.import_pdf(file_bytes)
            elif filetype == "image":
                text, fields, evidence, error_msg = importers.import_image(file_bytes)
                if error_msg:
                    st.session_state["import_log"].append(
                        {
                            "filename": filename,
                            "fingerprint": fingerprint,
                            "status": "error",
                            "filetype": filetype,
                            "processed_at": datetime.now().strftime("%H:%M:%S"),
                            "extracted_keys": [],
                            "errors": error_msg,
                            "text_snippet": "",
                        }
                    )
                    continue
            else:
                st.session_state["import_log"].append(
                    {
                        "filename": filename,
                        "fingerprint": fingerprint,
                        "status": "error",
                        "filetype": filetype,
                        "processed_at": datetime.now().strftime("%H:%M:%S"),
                        "extracted_keys": [],
                        "errors": "Tipo de arquivo não suportado.",
                        "text_snippet": "",
                    }
                )
                continue

            text_snippet = text[:200].replace("\n", " ")
            st.session_state["processed_fingerprints"].add(fingerprint)
            if st.session_state["persist_fingerprints"]:
                storage.save_imported_file(fingerprint, filename)
                st.session_state.setdefault("persisted_fingerprints", set()).add(fingerprint)
            st.session_state["import_log"].append(
                {
                    "filename": filename,
                    "fingerprint": fingerprint,
                    "status": "processed",
                    "filetype": filetype,
                    "processed_at": datetime.now().strftime("%H:%M:%S"),
                    "extracted_keys": list(fields.keys()),
                    "errors": "",
                    "text_snippet": text_snippet,
                    "fields": fields,
                    "evidence": evidence,
                }
            )
            extractions.append(
                {"fields": fields, "evidence": evidence, "filename": filename, "source": filetype}
            )
        except Exception as exc:
            st.session_state["import_log"].append(
                {
                    "filename": filename,
                    "fingerprint": fingerprint,
                    "status": "error",
                    "filetype": filetype,
                    "processed_at": datetime.now().strftime("%H:%M:%S"),
                    "extracted_keys": [],
                    "errors": str(exc),
                    "text_snippet": text_snippet,
                }
            )

    if extractions:
        merged, provenance = merge_extractions(extractions)
        st.session_state["import_provenance"] = provenance
        apply_autofill(merged, st.session_state["overwrite_imports"])


def render_import_log() -> None:
    st.markdown("### Histórico de importação")
    if not st.session_state["import_log"]:
        st.info("Nenhum arquivo processado ainda.")
        return

    processed = sum(1 for entry in st.session_state["import_log"] if entry["status"] == "processed")
    skipped = sum(1 for entry in st.session_state["import_log"] if entry["status"] == "skipped_duplicate")
    st.caption(f"Processados: {processed} | Duplicados ignorados: {skipped}")

    for entry in st.session_state["import_log"]:
        status_label = {
            "processed": "Processado",
            "skipped_duplicate": "Ignorado (duplicado)",
            "error": "Erro",
        }.get(entry["status"], entry["status"])
        st.markdown(f"**{entry['filename']}** — {status_label}")
        with st.expander("Detalhes do arquivo"):
            st.text(f"Tipo: {entry['filetype']} | Horário: {entry['processed_at']}")
            if entry.get("errors"):
                st.error(entry["errors"])
            if entry.get("text_snippet"):
                st.text(f"Trecho: {entry['text_snippet']}")
            if entry.get("fields"):
                st.json(entry["fields"])


def render_evidence_panel() -> None:
    st.markdown("### O que foi detectado no arquivo")
    evidence_entries = [entry for entry in st.session_state["import_log"] if entry.get("fields")]
    if not evidence_entries:
        st.info("Nenhum dado detectado ainda.")
        return

    for entry in evidence_entries:
        st.markdown(f"**{entry['filename']}**")
        fields = entry.get("fields", {})
        evidence = entry.get("evidence", {})
        for key, value in fields.items():
            info = evidence.get(key, {})
            confidence = info.get("confidence", "-")
            snippet = info.get("snippet", "")
            st.markdown(f"- **{key}**: {value} (confiança: {confidence})")
            if snippet:
                st.caption(f"Trecho: {snippet}")

    missing = [field for field in HIGH_PRIORITY_FIELDS if not st.session_state.get(field)]
    if missing:
        st.warning("Campos não encontrados no arquivo: " + ", ".join(missing))


def main() -> None:
    st.set_page_config(page_title="Score Analítica", layout="wide")
    load_styles()
    render_brand()
    init_state()
    storage.init_db()

    st.title("Score Analítica")
    st.caption("Valuation • Score • Ferramentas")

    with st.sidebar:
        asset_class = st.selectbox("Classe do ativo", ASSET_CLASSES)
        is_small_caps = False
        if asset_class == "Ação":
            is_small_caps = st.checkbox("Small Caps BR (market cap R$ 1,5B–10B)")
        st.session_state["overwrite_imports"] = st.checkbox(
            "Sobrescrever campos já preenchidos ao importar", value=st.session_state["overwrite_imports"]
        )
        st.session_state["persist_fingerprints"] = st.checkbox(
            "Evitar reprocessar arquivos já importados anteriormente (persistente)",
            value=st.session_state["persist_fingerprints"],
        )

    tab_input, tab_results = st.tabs(["Entrada de dados", "Resultados"])

    with tab_input:
        st.subheader("Importação de arquivos")
        uploaded_files = st.file_uploader(
            "Importe arquivos (.xlsx, .txt, .pdf, .png, .jpg, .jpeg, .webp)",
            type=["xlsx", "txt", "pdf", "png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
        )
        if uploaded_files:
            handle_imports(uploaded_files)
        render_import_log()
        render_evidence_panel()

        reset_confirm = st.checkbox("Confirmo que desejo limpar o histórico de importação")
        if st.button("Limpar histórico de importação"):
            if reset_confirm:
                st.session_state["processed_fingerprints"] = set()
                st.session_state["import_log"] = []
                st.session_state["import_provenance"] = {}
                st.success("Histórico de importação limpo.")
            else:
                st.warning("Confirme a limpeza marcando a caixa de seleção.")

        st.subheader("Preenchimento manual")
        st.session_state["ticker"] = st.text_input("Ticker", value=st.session_state["ticker"])
        st.session_state["name"] = st.text_input("Nome", value=st.session_state["name"])
        st.session_state["sector"] = st.text_input("Setor", value=st.session_state["sector"])
        st.session_state["subsector"] = st.text_input("Subsetor", value=st.session_state["subsector"])
        st.session_state["segment"] = st.text_input("Segmento", value=st.session_state["segment"])

        col1, col2, col3 = st.columns(3)
        with col1:
            st.session_state["preco"] = st.text_input("Preço", value=st.session_state["preco"])
            st.session_state["lpa"] = st.text_input("LPA", value=st.session_state["lpa"])
            st.session_state["vpa"] = st.text_input("VPA", value=st.session_state["vpa"])
            st.session_state["dividendos_anuais"] = st.text_input(
                "Dividendos anuais", value=st.session_state["dividendos_anuais"]
            )
        with col2:
            st.session_state["ebit"] = st.text_input("EBIT", value=st.session_state["ebit"])
            st.session_state["ebitda"] = st.text_input("EBITDA", value=st.session_state["ebitda"])
            st.session_state["valor_mercado"] = st.text_input("Valor de mercado", value=st.session_state["valor_mercado"])
            st.session_state["divida_liquida"] = st.text_input(
                "Dívida líquida", value=st.session_state["divida_liquida"]
            )
        with col3:
            st.session_state["caixa"] = st.text_input("Caixa", value=st.session_state["caixa"])
            st.session_state["capital_investido"] = st.text_input(
                "Capital investido", value=st.session_state["capital_investido"]
            )
            st.session_state["receita"] = st.text_input("Receita", value=st.session_state["receita"])
            st.session_state["roe"] = st.text_input("ROE (%)", value=st.session_state["roe"])

        if "banco" in st.session_state["sector"].lower():
            col_banco1, col_banco2 = st.columns(2)
            with col_banco1:
                st.session_state["indice_basileia"] = st.text_input(
                    "Índice de Basiléia (%)", value=st.session_state["indice_basileia"]
                )
            with col_banco2:
                st.session_state["imobilizacao"] = st.text_input(
                    "Imobilização", value=st.session_state["imobilizacao"]
                )
                st.session_state["patrimonio_liquido"] = st.text_input(
                    "Patrimônio Líquido", value=st.session_state["patrimonio_liquido"]
                )

        col4, col5 = st.columns(2)
        with col4:
            st.session_state["d1"] = st.text_input("D1 (dividendo projetado)", value=st.session_state["d1"])
        with col5:
            st.session_state["tmr"] = st.text_input("TMR (taxa mínima de retorno)", value=st.session_state["tmr"])

        st.session_state["margem_seguranca"] = st.text_input(
            "Margem de segurança (%)", value=st.session_state["margem_seguranca"]
        )
        st.session_state["notes"] = st.text_area("Notas", value=st.session_state["notes"])

    with tab_results:
        parsed = parse_numeric_inputs()
        graham_price = valuation.graham_price(parsed.get("lpa"), parsed.get("vpa"))
        bazin_price = valuation.bazin_price(parsed.get("dividendos_anuais"))
        projected_price = valuation.projected_ceiling_price(
            parsed.get("d1"), parsed.get("tmr"), parsed.get("margem_seguranca")
        )

        ev = scoring.calculate_ev(parsed.get("valor_mercado"), parsed.get("divida_liquida"), parsed.get("caixa"))
        earnings_yield = scoring.calculate_earnings_yield(parsed.get("ebit"), ev)
        roic = scoring.calculate_roic(parsed.get("ebit"), parsed.get("capital_investido"))

        indice_imobilizacao = safe_divide(parsed.get("imobilizacao"), parsed.get("patrimonio_liquido"))

        metrics = {
            "preco": parsed.get("preco"),
            "lpa": parsed.get("lpa"),
            "vpa": parsed.get("vpa"),
            "graham": graham_price,
            "bazin": bazin_price,
            "preco_teto": projected_price,
            "earnings_yield": earnings_yield,
            "roic": roic,
        }
        if "banco" in st.session_state["sector"].lower():
            metrics["indice_basileia"] = parsed.get("indice_basileia")
            metrics["indice_imobilizacao"] = indice_imobilizacao

        peers_data = storage.get_latest_metrics_by_sector(
            st.session_state["sector"], st.session_state["subsector"]
        )
        if not peers_data:
            peers_data = [
                {
                    "ticker": st.session_state["ticker"],
                    "sector": st.session_state["sector"],
                    "subsector": st.session_state["subsector"],
                    "earnings_yield": earnings_yield,
                    "roic": roic,
                }
            ]

        for item in peers_data:
            if "earnings_yield" not in item:
                item["earnings_yield"] = scoring.calculate_earnings_yield(item.get("ebit"), item.get("ev"))
            if "roic" not in item:
                item["roic"] = scoring.calculate_roic(item.get("ebit"), item.get("capital_investido"))

        magic_scores = scoring.magic_formula_scores(peers_data)
        current_magic = magic_scores.get(st.session_state["ticker"], {})

        subscores = {
            "Valuation": 5 if graham_price and bazin_price else 3,
            "Qualidade": 5 if roic and roic > 0.1 else 3,
            "Magic Formula": current_magic.get("magic_score"),
        }
        total = scoring.total_score(subscores)

        st.subheader("Scores")
        render_metric("Score total", str(total) if total is not None else "Não informado", "magic_formula")
        for label, value in subscores.items():
            render_metric(label, str(value) if value is not None else "Não informado", "magic_formula")

        st.subheader("Valuation")
        render_metric("Preço Graham", str(graham_price) if graham_price else "Não informado", "graham")
        render_metric("Preço Bazin", str(bazin_price) if bazin_price else "Não informado", "bazin")
        render_metric("Preço Teto Projetivo", str(projected_price) if projected_price else "Não informado", "preco_teto")

        st.subheader("Qualidade")
        render_metric("Earnings Yield", str(earnings_yield) if earnings_yield else "Não informado", "earnings_yield")
        render_metric("ROIC", str(roic) if roic else "Não informado", "roic")

        if "banco" in st.session_state["sector"].lower():
            render_metric(
                "Índice de Basiléia",
                str(parsed.get("indice_basileia") or "Não informado"),
                "indice_basileia",
            )
            render_metric(
                "Índice de Imobilização",
                str(indice_imobilizacao) if indice_imobilizacao else "Não informado",
                "indice_imobilizacao",
            )

        st.subheader("Comparação com pares")
        show_mean = st.checkbox("Exibir média (além da mediana)")
        peer_stats = peers.compute_stats([item.get("earnings_yield") for item in peers_data])
        render_metric("Mediana", str(peer_stats.median) if peer_stats.median else "Não informado", "mediana")
        render_metric("Quartis (P25–P75)", f"{peer_stats.p25} | {peer_stats.p75}", "quartis")
        if show_mean:
            render_metric("Média", str(peer_stats.mean) if peer_stats.mean else "Não informado", "media")

        st.subheader("Relatório")
        if st.button("Gerar relatório"):
            asset_id = storage.upsert_asset(
                {
                    "ticker": st.session_state["ticker"],
                    "name": st.session_state["name"],
                    "sector": st.session_state["sector"],
                    "subsector": st.session_state["subsector"],
                    "segment": st.session_state["segment"],
                    "asset_class": asset_class,
                }
            )
            analysis_id = storage.insert_analysis(asset_id, metrics, st.session_state["notes"], APP_VERSION)
            storage.insert_metrics(analysis_id, metrics)
            storage.add_audit_log("analysis_created", {"analysis_id": analysis_id, "ticker": st.session_state["ticker"]})

            html = reports.render_report(
                st.session_state["name"],
                st.session_state["ticker"],
                metrics,
                {**subscores, "Total": total},
                st.session_state["notes"],
            )
            filename = f"relatorio_{st.session_state['ticker']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            path = reports.save_report(html, filename)
            st.success(f"Relatório gerado em {path}.")

        if metrics:
            chart_data = pd.DataFrame({"Métrica": list(metrics.keys()), "Valor": list(metrics.values())})
            fig = px.bar(chart_data, x="Métrica", y="Valor", title="Distribuição de métricas")
            st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
