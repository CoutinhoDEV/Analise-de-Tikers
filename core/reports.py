"""Geração de relatórios em HTML."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict

from core.constants import REPORTS_DIR


def build_report_html(context: Dict[str, str]) -> str:
    generated_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"""
    <html lang='pt-BR'>
    <head>
      <meta charset='utf-8'/>
      <title>Relatório de Análise</title>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; }}
        h1, h2 {{ color: #1f3b4d; }}
        .summary {{ background: #f2f6f9; padding: 12px; border-radius: 8px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
      </style>
    </head>
    <body>
      <h1>Resumo Executivo</h1>
      <div class='summary'>
        <p><strong>Ativo:</strong> {context['asset']}</p>
        <p><strong>Classe:</strong> {context['asset_class']}</p>
        <p><strong>Pontuação total:</strong> {context['total_score']}</p>
        <p><strong>Comentário:</strong> {context['notes']}</p>
        <p><strong>Gerado em:</strong> {generated_at}</p>
      </div>

      <h2>Anexo - Fórmulas e valores</h2>
      {context['metrics_table']}
    </body>
    </html>
    """


def save_report(html: str, filename: str) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / filename
    path.write_text(html, encoding="utf-8")
    return path
