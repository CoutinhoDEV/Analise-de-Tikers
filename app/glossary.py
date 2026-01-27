"""Glossário centralizado para indicadores e termos técnicos (pt-BR)."""

from __future__ import annotations

from typing import Dict


GLOSSARY: Dict[str, Dict[str, str]] = {
    "pl": {
        "responde": "Quanto o mercado está pagando por cada R$ 1 de lucro.",
        "como_interpretar": "Quanto menor, em geral mais barato, mas compare com pares e histórico.",
        "formula": "Preço da ação / Lucro por ação (LPA).",
        "armadilhas": "Lucros voláteis ou não recorrentes distorcem o indicador.",
    },
    "pvp": {
        "responde": "Quanto o mercado paga por cada R$ 1 do patrimônio líquido.",
        "como_interpretar": "Valores próximos de 1 podem indicar preço alinhado ao patrimônio.",
        "formula": "Preço da ação / Valor patrimonial por ação (VPA).",
        "armadilhas": "Patrimônio pode ter ativos reavaliados ou baixa qualidade.",
    },
    "ev": {
        "responde": "Valor econômico total da empresa considerando dívida líquida.",
        "como_interpretar": "Útil para comparar empresas com estruturas de capital distintas.",
        "formula": "EV = Valor de mercado + Dívida líquida - Caixa.",
        "armadilhas": "Caixa restrito e dívidas fora do balanço podem distorcer.",
    },
    "ev_ebitda": {
        "responde": "Quanto se paga pelo EBITDA da empresa considerando dívida.",
        "como_interpretar": "Quanto menor, em geral mais barato, comparando pares.",
        "formula": "EV / EBITDA.",
        "armadilhas": "EBITDA ignora CAPEX e necessidade de capital de giro.",
    },
    "ebit": {
        "responde": "Lucro operacional antes de juros e impostos.",
        "como_interpretar": "Mede eficiência operacional antes da estrutura financeira.",
        "formula": "Receita operacional - custos e despesas operacionais.",
        "armadilhas": "Comparações entre setores com estruturas diferentes podem confundir.",
    },
    "ebitda": {
        "responde": "Geração operacional antes de depreciação e amortização.",
        "como_interpretar": "Indica capacidade operacional de geração de caixa.",
        "formula": "EBIT + Depreciação + Amortização.",
        "armadilhas": "Não é caixa livre; ignora CAPEX e impostos.",
    },
    "roe": {
        "responde": "Retorno sobre o patrimônio dos acionistas.",
        "como_interpretar": "Quanto maior, melhor, desde que sustentável.",
        "formula": "Lucro líquido / Patrimônio líquido.",
        "armadilhas": "Pode aumentar com alavancagem excessiva.",
    },
    "roic": {
        "responde": "Retorno sobre o capital investido na operação.",
        "como_interpretar": "Acima do custo de capital indica criação de valor.",
        "formula": "EBIT / Capital investido.",
        "armadilhas": "Definição de capital investido pode variar.",
    },
    "margem_ebit": {
        "responde": "Eficiência operacional antes de juros e impostos.",
        "como_interpretar": "Margens maiores indicam melhor rentabilidade operacional.",
        "formula": "EBIT / Receita líquida.",
        "armadilhas": "Comparar margens entre setores distintos pode ser enganoso.",
    },
    "margem_ebitda": {
        "responde": "Eficiência operacional incluindo depreciação e amortização.",
        "como_interpretar": "Margem mais alta sugere maior geração operacional.",
        "formula": "EBITDA / Receita líquida.",
        "armadilhas": "Pode ser inflada em empresas com baixo CAPEX.",
    },
    "divida_bruta": {
        "responde": "Total de dívidas financeiras da empresa.",
        "como_interpretar": "Avaliar junto com caixa e capacidade de pagamento.",
        "formula": "Somatório das dívidas de curto e longo prazo.",
        "armadilhas": "Dívidas fora do balanço podem não aparecer.",
    },
    "divida_liquida": {
        "responde": "Dívida efetiva descontado o caixa.",
        "como_interpretar": "Quanto menor, menor a alavancagem líquida.",
        "formula": "Dívida bruta - Caixa e equivalentes.",
        "armadilhas": "Caixa restrito não deve ser totalmente descontado.",
    },
    "divida_liquida_ebitda": {
        "responde": "Quantos anos de EBITDA seriam necessários para pagar a dívida líquida.",
        "como_interpretar": "Valores menores indicam menor risco financeiro.",
        "formula": "Dívida líquida / EBITDA.",
        "armadilhas": "EBITDA volátil pode distorcer o indicador.",
    },
    "liquidez_corrente": {
        "responde": "Capacidade de honrar obrigações de curto prazo.",
        "como_interpretar": "Valores acima de 1 indicam folga de curto prazo.",
        "formula": "Ativo circulante / Passivo circulante.",
        "armadilhas": "Estoques de baixa liquidez podem inflar o ativo.",
    },
    "free_float": {
        "responde": "Percentual de ações em circulação no mercado.",
        "como_interpretar": "Quanto maior, mais liquidez e governança.",
        "formula": "Ações em circulação / Total de ações.",
        "armadilhas": "Mudanças de controle podem alterar rapidamente.",
    },
    "tag_along": {
        "responde": "Proteção aos minoritários em caso de mudança de controle.",
        "como_interpretar": "Percentuais maiores indicam melhor proteção.",
        "formula": "Percentual do preço pago ao controlador.",
        "armadilhas": "Regras específicas podem limitar o benefício.",
    },
    "valor_mercado": {
        "responde": "Valor total atribuído pelo mercado à empresa.",
        "como_interpretar": "Usado para comparar tamanho e liquidez.",
        "formula": "Preço da ação x Número de ações.",
        "armadilhas": "Varia com o humor do mercado.",
    },
    "earnings_yield": {
        "responde": "Retorno do lucro operacional sobre o valor da firma.",
        "como_interpretar": "Quanto maior, melhor sob a ótica da Magic Formula.",
        "formula": "EBIT / EV.",
        "armadilhas": "EV pode ser distorcido por caixa extraordinário.",
    },
    "capital_investido": {
        "responde": "Capital necessário para operar o negócio.",
        "como_interpretar": "Base para calcular ROIC.",
        "formula": "Ativos operacionais - Passivos operacionais.",
        "armadilhas": "Classificação de itens operacionais pode variar.",
    },
    "payout": {
        "responde": "Percentual do lucro distribuído aos acionistas.",
        "como_interpretar": "Alto payout pode indicar maturidade ou falta de reinvestimento.",
        "formula": "Dividendos / Lucro líquido.",
        "armadilhas": "Payout alto não garante sustentabilidade.",
    },
    "dividend_yield": {
        "responde": "Retorno anual de dividendos sobre o preço atual.",
        "como_interpretar": "Comparar com pares e consistência histórica.",
        "formula": "Dividendos anuais / Preço da ação.",
        "armadilhas": "Dividendos extraordinários podem inflar o indicador.",
    },
    "vacancia": {
        "responde": "Percentual de imóveis vagos em um FII.",
        "como_interpretar": "Quanto menor, melhor para a geração de renda.",
        "formula": "Área vaga / Área total locável.",
        "armadilhas": "Vacância física e financeira podem divergir.",
    },
    "pvpa": {
        "responde": "Preço do FII em relação ao valor patrimonial.",
        "como_interpretar": "Acima de 1 indica prêmio; abaixo, desconto.",
        "formula": "Preço da cota / Valor patrimonial por cota.",
        "armadilhas": "Patrimônio pode estar defasado.",
    },
    "tracking_error": {
        "responde": "Desvio do ETF em relação ao índice de referência.",
        "como_interpretar": "Menor tracking error indica melhor aderência.",
        "formula": "Desvio padrão da diferença de retornos.",
        "armadilhas": "Custos e liquidez podem aumentar o desvio.",
    },
    "duration": {
        "responde": "Sensibilidade do preço de renda fixa a mudanças de juros.",
        "como_interpretar": "Maior duration significa maior volatilidade.",
        "formula": "Média ponderada dos fluxos de caixa.",
        "armadilhas": "Não captura risco de crédito.",
    },
    "graham": {
        "responde": "Preço justo estimado pela fórmula de Graham.",
        "como_interpretar": "Comparar com o preço atual para avaliar margem de segurança.",
        "formula": "Raiz de (22,5 × LPA × VPA).",
        "armadilhas": "Depende da qualidade do LPA e VPA informados.",
    },
    "bazin": {
        "responde": "Preço-teto baseado em dividendos e yield desejado.",
        "como_interpretar": "Preço abaixo do teto sugere potencial de compra.",
        "formula": "Dividendos anuais / Yield desejado.",
        "armadilhas": "Dividendos não recorrentes inflacionam o teto.",
    },
    "preco_teto_projetivo": {
        "responde": "Preço-teto calculado com dividendos projetados e TMR.",
        "como_interpretar": "Útil para avaliar preço máximo com retorno mínimo requerido.",
        "formula": "D1 / TMR (com margem de segurança opcional).",
        "armadilhas": "Projeções otimistas podem distorcer o resultado.",
    },
    "score_total": {
        "responde": "Pontuação consolidada do ativo em 0–10.",
        "como_interpretar": "Valores mais altos indicam melhor combinação de critérios.",
        "formula": "Média ponderada dos subscores.",
        "armadilhas": "Não substitui análise qualitativa.",
    },
    "score_valoracao": {
        "responde": "Pontuação focada em preço e valuation.",
        "como_interpretar": "Maior pontuação sugere preço mais atrativo.",
        "formula": "Combinação de Graham, Bazin e Projetivo.",
        "armadilhas": "Resultados sensíveis a inputs de dividendos e lucro.",
    },
    "score_qualidade": {
        "responde": "Pontuação de qualidade operacional e financeira.",
        "como_interpretar": "Maior pontuação indica melhores margens e retorno.",
        "formula": "Margem EBIT, ROIC, ROE e alavancagem.",
        "armadilhas": "Pode favorecer setores naturalmente mais rentáveis.",
    },
    "score_magic_formula": {
        "responde": "Pontuação derivada da Magic Formula (Greenblatt).",
        "como_interpretar": "Maior pontuação sugere melhor rank em EY e ROIC.",
        "formula": "Conversão de ranking em pontos por tiers.",
        "armadilhas": "Depende do universo de comparação.",
    },
    "mediana": {
        "responde": "Valor central da distribuição de pares.",
        "como_interpretar": "Metade dos pares está acima e metade abaixo.",
        "formula": "Valor que divide a amostra ao meio.",
        "armadilhas": "Amostras pequenas podem distorcer a leitura.",
    },
    "p25": {
        "responde": "Limite inferior do intervalo interquartil (25%).",
        "como_interpretar": "Valores abaixo podem indicar desempenho fraco relativo.",
        "formula": "Percentil 25 da amostra.",
        "armadilhas": "Sensível a amostras com poucos pares.",
    },
    "p75": {
        "responde": "Limite superior do intervalo interquartil (75%).",
        "como_interpretar": "Valores acima podem indicar desempenho forte relativo.",
        "formula": "Percentil 75 da amostra.",
        "armadilhas": "Distribuições assimétricas exigem cautela.",
    },
    "media": {
        "responde": "Valor médio do indicador no grupo de pares.",
        "como_interpretar": "Útil para comparação geral quando não há outliers relevantes.",
        "formula": "Soma dos valores / número de observações.",
        "armadilhas": "Outliers podem distorcer a média.",
    },
    "indice_basileia": {
        "responde": "Nível de capitalização regulatória do banco.",
        "como_interpretar": "Valores mais altos indicam maior solvência e folga de capital.",
        "formula": "Índice divulgado pelo banco conforme regulação do Bacen.",
        "armadilhas": "Comparar bancos com perfis de risco semelhantes.",
    },
    "indice_imobilizacao": {
        "responde": "Quanto do patrimônio líquido está imobilizado em ativos permanentes.",
        "como_interpretar": "Quanto menor, maior a folga de capital para operações financeiras.",
        "formula": "Imobilização / Patrimônio líquido.",
        "armadilhas": "Comparar apenas com bancos do mesmo porte e regulação.",
    },
}


def get_glossary_entry(key: str) -> Dict[str, str]:
    """Retorna uma entrada do glossário, se existir."""
    if key not in GLOSSARY:
        raise KeyError(f"Glossário ausente para a chave: {key}")
    return GLOSSARY[key]
