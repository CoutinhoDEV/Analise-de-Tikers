"""Geração de relatórios em HTML."""

from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from core.constants import REPORTS_DIR


def render_report(
    asset_name: str,
    ticker: str,
    metrics: Dict[str, Optional[float]],
    scores: Dict[str, Optional[float]],
    notes: str,
) -> str:
    created_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    rows = "".join(
        f"<tr><td>{key}</td><td>{value if value is not None else 'Não informado'}</td></tr>"
        for key, value in metrics.items()
    )
    score_rows = "".join(
        f"<tr><td>{key}</td><td>{value if value is not None else 'Não informado'}</td></tr>"
        for key, value in scores.items()
    )
    return f"""
    <html>
      <head>
        <meta charset='utf-8'/>
        <title>Relatório - {ticker}</title>
        <style>
          body {{ font-family: Arial, sans-serif; background: #0B1220; color: #F3F5F7; }}
          h1, h2 {{ color: #D9A441; }}
          table {{ width: 100%; border-collapse: collapse; }}
          td, th {{ padding: 8px; border-bottom: 1px solid #23304D; }}
        </style>
      </head>
      <body>
        <h1>Resumo Executivo</h1>
        <p><strong>Ativo:</strong> {asset_name} ({ticker})</p>
        <p><strong>Data:</strong> {created_at}</p>
        <p><strong>Notas:</strong> {notes or 'Sem observações.'}</p>
        <h2>Scores</h2>
        <table>
          <tr><th>Componente</th><th>Valor</th></tr>
          {score_rows}
        </table>
        <h2>Apêndice de Métricas</h2>
        <table>
          <tr><th>Métrica</th><th>Valor</th></tr>
          {rows}
        </table>
      </body>
    </html>
    """


def save_report(html: str, filename: str) -> str:
    path = REPORTS_DIR / filename
    path.write_text(html, encoding="utf-8")
    return str(path)
