# Analítica de Investimentos (pt-BR)

Projeto local para análise de investimentos com foco em ações (incluindo Small Caps brasileiras), FIIs, ETFs e renda fixa. A aplicação roda em Streamlit e salva todas as análises em SQLite, incluindo trilha de auditoria.

## Requisitos
- Python 3.11+
- Windows (script de execução incluído)

## Como executar (Windows)
1. Abra o Prompt de Comando na pasta do projeto.
2. Execute:

```bat
scripts\run.bat
```

O Streamlit abrirá no navegador padrão.

## Como importar dados
- **Excel (.xlsx):** importe e mapeie colunas para campos como LPA, VPA, dividendos, etc.
- **TXT (.txt):** formato `chave: valor` por linha.
- **PDF (.pdf):** extração de texto com possibilidade de correção manual.

## Como funciona a pontuação
O score total é normalizado de 0 a 10 e é composto por:
- **Valoração:** Graham + Bazin + Preço-teto projetivo.
- **Qualidade:** margens, ROE/ROIC e alavancagem.
- **Magic Formula:** ranking de Earnings Yield e ROIC.

## Onde os dados são armazenados
O banco SQLite fica em `data/analises.db`. As tabelas são definidas em `schema.sql` e criadas automaticamente no primeiro uso.

## Como adicionar novos termos ao glossário
Edite `app/glossary.py` e inclua uma nova entrada com os campos:
- `responde`
- `como_interpretar`
- `formula`
- `armadilhas`

Qualquer métrica exibida na UI deve ter uma chave correspondente no glossário, caso contrário a aplicação interrompe a renderização da métrica.
