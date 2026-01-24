"""Componentes reutilizáveis de UI para métricas e glossário."""

from __future__ import annotations

from typing import Optional

import streamlit as st

from app.glossary import get_glossary_entry


def render_metric(
    label: str,
    value: Optional[float | int | str],
    glossary_key: str,
    fmt: Optional[str] = None,
    unit: Optional[str] = None,
) -> None:
    """Renderiza uma métrica com popover obrigatório do glossário.

    Se a chave do glossário não existir, uma exceção é levantada e a métrica não é renderizada.
    """
    glossary_entry = get_glossary_entry(glossary_key)

    if value is None or value == "":
        display_value = "Não informado"
    else:
        if fmt:
            try:
                display_value = fmt.format(value)
            except (ValueError, TypeError):
                display_value = str(value)
        else:
            display_value = str(value)
        if unit:
            display_value = f"{display_value} {unit}"

    cols = st.columns([8, 1])
    with cols[0]:
        st.markdown(f"**{label}**")
        st.markdown(f"<div class='metric-value'>{display_value}</div>", unsafe_allow_html=True)

    with cols[1]:
        pop = st.popover("❓")
        with pop:
            st.markdown("#### O que esse indicador responde?")
            st.write(glossary_entry["responde"])
            st.markdown("#### Como interpretar?")
            st.write(glossary_entry["como_interpretar"])
            st.markdown("#### Fórmula (se aplicável)")
            st.write(glossary_entry["formula"] or "Não aplicável")
            st.markdown("#### Armadilhas comuns")
            st.write(glossary_entry["armadilhas"])
