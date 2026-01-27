"""Componentes de UI reutilizáveis."""

from __future__ import annotations

import streamlit as st

from glossary import get_glossary_entry


def render_metric(label: str, value: str, glossary_key: str, fmt: str | None = None, unit: str | None = None) -> None:
    entry = get_glossary_entry(glossary_key)
    display_value = value
    if fmt and value not in ("", None, "Não informado"):
        display_value = fmt.format(value)
    if unit and display_value not in ("", None, "Não informado"):
        display_value = f"{display_value} {unit}"

    with st.container():
        col_label, col_help = st.columns([0.9, 0.1])
        with col_label:
            st.markdown(f"<div class='metric-label'>{label}</div>", unsafe_allow_html=True)
        with col_help:
            with st.popover("❓"):
                st.markdown(f"**O que esse indicador responde?**\n\n{entry['responde']}")
                st.markdown(f"**Como interpretar?**\n\n{entry['como_interpretar']}")
                st.markdown(f"**Fórmula (se aplicável)**\n\n{entry['formula']}")
                st.markdown(f"**Armadilhas comuns**\n\n{entry['armadilhas']}")
        st.markdown(f"<div class='metric-value'>{display_value}</div>", unsafe_allow_html=True)
