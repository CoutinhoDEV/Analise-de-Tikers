# Score Analítica

Aplicativo local em Streamlit para análise de investimentos com foco em ações, FIIs, ETFs e renda fixa.

## Como executar (Windows)

1. Abra o Prompt de Comando na pasta do projeto.
2. Execute:

```bat
scripts\run.bat
```

O script cria o ambiente virtual, instala dependências e inicia o Streamlit.

## Como importar dados

- Use o uploader para arquivos `.xlsx`, `.txt`, `.pdf` ou imagens (`.png`, `.jpg`, `.jpeg`, `.webp`).
- O app tenta detectar campos automaticamente e preenche o formulário.
- Use o painel “O que foi detectado no arquivo” para ver evidências e confiança.

## Como funciona o score

- **Valuation**: Graham, Bazin e Preço Teto Projetivo.
- **Qualidade**: ROIC e indicadores operacionais.
- **Magic Formula**: ranking por Earnings Yield e ROIC.
- **Total**: média dos sub-scores disponíveis.

## Onde os dados são armazenados

- Banco SQLite local: `local.db`.
- Relatórios HTML em `output/reports`.

## Como adicionar termos ao glossário

Edite `app/glossary.py` e inclua a nova chave com:

- `responde`
- `como_interpretar`
- `formula`
- `armadilhas`
