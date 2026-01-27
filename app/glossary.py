"""Glossário centralizado para indicadores e termos técnicos (pt-BR)."""

from __future__ import annotations

from typing import Dict

GLOSSARY: Dict[str, Dict[str, str]] = {
    "pl": {
        "responde": "Quanto o mercado paga por cada R$ 1 de lucro.",
        "como_interpretar": "Quanto menor, em geral mais barato, mas compare com pares.",
        "formula": "Preço da ação / LPA.",
        "armadilhas": "Lucros não recorrentes distorcem o indicador.",
    },
    "pvp": {
        "responde": "Quanto o mercado paga por cada R$ 1 do patrimônio líquido.",
        "como_interpretar": "Valores próximos de 1 podem indicar preço alinhado ao patrimônio.",
        "formula": "Preço da ação / VPA.",
        "armadilhas": "Patrimônio pode conter ativos com baixa liquidez.",
    },
    "ev": {
        "responde": "Valor econômico total considerando dívida líquida.",
        "como_interpretar": "Útil para comparar empresas com estruturas de capital distintas.",
        "formula": "EV = Valor de mercado + Dívida líquida - Caixa.",
        "armadilhas": "Caixa restrito ou dívidas fora do balanço distorcem.",
    },
    "ev_ebitda": {
        "responde": "Quanto se paga pelo EBITDA considerando a dívida.",
        "como_interpretar": "Quanto menor, em geral mais barato, comparando pares.",
        "formula": "EV / EBITDA.",
        "armadilhas": "EBITDA não representa caixa livre.",
    },
    "ebit": {
        "responde": "Lucro operacional antes de juros e impostos.",
        "como_interpretar": "Mede eficiência operacional antes da estrutura financeira.",
        "formula": "Receita operacional - custos e despesas operacionais.",
        "armadilhas": "Setores diferentes tornam comparações difíceis.",
    },
    "ebitda": {
        "responde": "Geração operacional antes de depreciação e amortização.",
        "como_interpretar": "Indica capacidade de geração operacional.",
        "formula": "EBIT + Depreciação + Amortização.",
        "armadilhas": "Ignora CAPEX e impostos.",
    },
    "roe": {
        "responde": "Retorno sobre o patrimônio líquido.",
        "como_interpretar": "Quanto maior, melhor, desde que sustentável.",
        "formula": "Lucro líquido / Patrimônio líquido.",
        "armadilhas": "Pode inflar com alavancagem excessiva.",
    },
    "roic": {
        "responde": "Retorno sobre o capital investido.",
        "como_interpretar": "Acima do custo de capital indica criação de valor.",
        "formula": "EBIT / Capital investido.",
        "armadilhas": "Definições variam entre empresas.",
    },
    "margem_ebit": {
        "responde": "Eficiência operacional antes de juros e impostos.",
        "como_interpretar": "Margens maiores indicam maior rentabilidade.",
        "formula": "EBIT / Receita líquida.",
        "armadilhas": "Comparações setoriais podem ser enganosas.",
    },
    "margem_ebitda": {
        "responde": "Eficiência operacional com depreciação e amortização.",
        "como_interpretar": "Margens maiores sugerem maior geração.",
        "formula": "EBITDA / Receita líquida.",
        "armadilhas": "Pode ser inflada em negócios de baixo CAPEX.",
    },
    "divida_bruta": {
        "responde": "Total de dívidas financeiras.",
        "como_interpretar": "Avaliar com caixa e capacidade de pagamento.",
        "formula": "Somatório das dívidas de curto e longo prazo.",
        "armadilhas": "Dívidas contingentes podem não aparecer.",
    },
    "divida_liquida": {
        "responde": "Dívida efetiva após descontar caixa.",
        "como_interpretar": "Quanto menor, menor a alavancagem líquida.",
        "formula": "Dívida bruta - Caixa.",
        "armadilhas": "Caixa restrito não deve ser totalmente descontado.",
    },
    "divida_liquida_ebitda": {
        "responde": "Anos de EBITDA para pagar a dívida líquida.",
        "como_interpretar": "Valores menores indicam menor risco.",
        "formula": "Dívida líquida / EBITDA.",
        "armadilhas": "EBITDA volátil distorce o indicador.",
    },
    "liquidez_corrente": {
        "responde": "Capacidade de pagar obrigações de curto prazo.",
        "como_interpretar": "Valores acima de 1 indicam folga.",
        "formula": "Ativo circulante / Passivo circulante.",
        "armadilhas": "Estoques podem inflar o ativo.",
    },
    "free_float": {
        "responde": "Percentual de ações em circulação.",
        "como_interpretar": "Quanto maior, maior liquidez.",
        "formula": "Ações em circulação / Total de ações.",
        "armadilhas": "Mudanças de controle alteram rapidamente.",
    },
    "tag_along": {
        "responde": "Proteção aos minoritários em mudança de controle.",
        "como_interpretar": "Percentuais maiores indicam melhor proteção.",
        "formula": "Percentual do preço pago ao controlador.",
        "armadilhas": "Regras específicas podem limitar o benefício.",
    },
    "valor_mercado": {
        "responde": "Valor total atribuído pelo mercado.",
        "como_interpretar": "Serve para comparar tamanho e liquidez.",
        "formula": "Preço da ação x número de ações.",
        "armadilhas": "Oscila com o humor do mercado.",
    },
    "earnings_yield": {
        "responde": "Retorno do lucro operacional sobre o valor da firma.",
        "como_interpretar": "Quanto maior, melhor na Magic Formula.",
        "formula": "EBIT / EV.",
        "armadilhas": "EV distorcido por caixa extraordinário.",
    },
    "capital_investido": {
        "responde": "Capital necessário para operar o negócio.",
        "como_interpretar": "Base do cálculo de ROIC.",
        "formula": "Ativos operacionais - passivos operacionais.",
        "armadilhas": "Definições podem variar.",
    },
    "payout": {
        "responde": "Quanto do lucro é distribuído.",
        "como_interpretar": "Payout alto indica distribuição, mas pode limitar crescimento.",
        "formula": "Dividendos / Lucro líquido.",
        "armadilhas": "Lucros voláteis distorcem o indicador.",
    },
    "dividend_yield": {
        "responde": "Retorno de dividendos sobre o preço.",
        "como_interpretar": "Comparar com risco e sustentabilidade.",
        "formula": "Dividendos anuais / Preço.",
        "armadilhas": "Pagamentos extraordinários distorcem.",
    },
    "vacancia": {
        "responde": "Percentual de área vaga em FIIs.",
        "como_interpretar": "Menor vacância sugere melhor ocupação.",
        "formula": "Área vaga / Área total.",
        "armadilhas": "Mudanças de contrato podem alterar rapidamente.",
    },
    "p_vpa": {
        "responde": "Preço sobre valor patrimonial do FII.",
        "como_interpretar": "Próximo de 1 indica preço alinhado.",
        "formula": "Preço da cota / VPA.",
        "armadilhas": "Reavaliações podem inflar VPA.",
    },
    "tracking_error": {
        "responde": "Desvio do ETF em relação ao índice.",
        "como_interpretar": "Menor tracking error indica melhor aderência.",
        "formula": "Desvio padrão da diferença de retornos.",
        "armadilhas": "Período curto distorce.",
    },
    "duration": {
        "responde": "Sensibilidade do preço do título à taxa de juros.",
        "como_interpretar": "Duration maior implica maior risco de taxa.",
        "formula": "Média ponderada dos fluxos de caixa.",
        "armadilhas": "Mudanças de taxa alteram rapidamente.",
    },
    "indice_basileia": {
        "responde": "Solvência do banco em relação ao risco.",
        "como_interpretar": "Valores maiores indicam colchão de capital.",
        "formula": "Patrimônio de referência / Ativos ponderados pelo risco.",
        "armadilhas": "Mudanças regulatórias alteram comparações.",
    },
    "indice_imobilizacao": {
        "responde": "Quanto do patrimônio está imobilizado.",
        "como_interpretar": "Menor é melhor para flexibilidade financeira.",
        "formula": "Imobilização / Patrimônio líquido.",
        "armadilhas": "Ativos reavaliados podem distorcer.",
    },
    "graham": {
        "responde": "Preço justo calculado pelo modelo de Graham.",
        "como_interpretar": "Comparar com o preço atual para margem de segurança.",
        "formula": "sqrt(22,5 * LPA * VPA).",
        "armadilhas": "Não considera crescimento futuro.",
    },
    "bazin": {
        "responde": "Preço teto baseado em dividendos.",
        "como_interpretar": "Útil para investidores de renda.",
        "formula": "Dividendos anuais / Yield desejado.",
        "armadilhas": "Dividendos variam com o ciclo.",
    },
    "preco_teto": {
        "responde": "Preço teto projetivo com taxa mínima de retorno.",
        "como_interpretar": "Serve para validar preço vs retorno esperado.",
        "formula": "D1 / TMR (com margem de segurança opcional).",
        "armadilhas": "Premissas erradas distorcem o resultado.",
    },
    "margem_seguranca": {
        "responde": "Desconto aplicado ao preço teto.",
        "como_interpretar": "Quanto maior, maior proteção.",
        "formula": "Preço teto * (1 - margem).",
        "armadilhas": "Margem alta pode excluir boas oportunidades.",
    },
    "magic_formula": {
        "responde": "Pontuação baseada em Earnings Yield e ROIC.",
        "como_interpretar": "Scores maiores indicam melhor ranking relativo.",
        "formula": "Rank EY + Rank ROIC.",
        "armadilhas": "Depende da qualidade dos dados comparáveis.",
    },
    "mediana": {
        "responde": "Valor central dos pares.",
        "como_interpretar": "Menos sensível a outliers.",
        "formula": "Valor central da distribuição.",
        "armadilhas": "Poucos pares podem distorcer.",
    },
    "quartis": {
        "responde": "Faixa P25–P75 dos pares.",
        "como_interpretar": "Mostra dispersão típica.",
        "formula": "Percentis 25 e 75.",
        "armadilhas": "Distribuições assimétricas podem confundir.",
    },
    "media": {
        "responde": "Média aritmética dos pares.",
        "como_interpretar": "Útil com distribuições estáveis.",
        "formula": "Soma / quantidade.",
        "armadilhas": "Outliers afetam bastante.",
    },
}


def get_glossary_entry(key: str) -> Dict[str, str]:
    if key not in GLOSSARY:
        raise KeyError(f"Glossário ausente para '{key}'.")
    return GLOSSARY[key]
