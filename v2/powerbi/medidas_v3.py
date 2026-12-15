# -*- coding: utf-8 -*-
# Medidas novas do Meitheal v3. Lido por gerar_v3.py, que insere este texto antes da lista `med` de gerar_pbip.py
# (usa F, HC, BASE, COR e os formatos definidos lá). Cada linha: pasta, nome, DAX, formato, descrição.
EXT = f'{F}[Perfil de carga] IN {{ "Sobrecarga", "Subutilização" }}'
SEM = 'IF ( ISBLANK ( [Saídas] ), "Sem saídas neste recorte", '
P0 = lambda m: f'FORMAT ( {m}, "0%", "pt-BR" )'
P1 = lambda m: f'FORMAT ( {m}, "0.0%", "pt-BR" )'
N0 = lambda m: f'FORMAT ( {m}, "#,0", "pt-BR" )'
MELHOR = "VAR _m = TOPN ( 1, VALUES ( pyCenarios[Alavanca] ), [Retorno por R$ 1 investido], DESC )\n"
MED_V3 = [
 ("3 Por que sai", "% das saídas nos extremos", f"DIVIDE ( CALCULATE ( [Saídas], {EXT} ), [Saídas] )", PCT0, "Sobrecarga + subutilização nas saídas. Esperado: 50%."),
 ("3 Por que sai", "Salário baixo × alto", f'DIVIDE ( CALCULATE ( [Taxa de saída], {F}[Faixa salarial] = "Baixa" ), CALCULATE ( [Taxa de saída], {F}[Faixa salarial] = "Alta" ) )', '0.0"×"', "Razão entre as taxas. Esperado: 4,2×."),
 ("3 Por que sai", "Taxa de saída por projetos", "[Taxa de saída (n ≥ 15)]", PCT0, "Taxa por número de projetos (oculta grupos pequenos)."),
 ("3 Por que sai", "Cor · Satisfação", COR(f"[Taxa de saída] > CALCULATE ( [Taxa de saída], REMOVEFILTERS ( {F}[Satisfação (faixa)] ) )"), None, "Roxo acima da taxa média do recorte."),
 ("3 Por que sai", "Cor · Projetos", COR(f"SELECTEDVALUE ( {F}[Projetos] ) IN {{ 2, 6, 7 }}"), None, "Roxo nos extremos de projetos."),
 ("0 Tamanho (sim)", "Variação do quadro", f'VAR _i = {HC("DATE ( 2024, 12, 31 )")}\nVAR _f = {HC("DATE ( 2025, 12, 31 )")}\nRETURN DIVIDE ( _f - _i, _i )', PCT1, "Variação do headcount em 2025 (sim). Esperado: -0,8%."),
 ("4 Custo", "Custo no mês", f"""VAR _fim = MAX ( dMes[Fim do mês] )
VAR _ini = DATE ( YEAR ( MIN ( dMes[Fim do mês] ) ), MONTH ( MIN ( dMes[Fim do mês] ) ), 1 )
RETURN CALCULATE ( SUM ( {F}[Custo de reposição (sim)] ), {BASE}, {F}[Saiu] = 1, {F}[Saída (sim)] >= _ini, {F}[Saída (sim)] <= _fim ) / 1000000""", "0.0", "Custo das saídas do mês, R$ mi (sim). Soma do ano: 121,9."),
 ("4 Custo", "Custo em R$ mi", "[Custo de reposição]", "0.0", "Custo de reposição sem o prefixo, para rótulos curtos."),
 ("4 Custo", "Premissa · 50%", "[Custo · conservador (50%)]", "0.0", "Custo com 50% do salário anual, R$ mi. Esperado: 71,9."),
 ("4 Custo", "Premissa · 100%", "[Custo · alto (100%)]", "0.0", "Custo com 100% do salário anual, R$ mi. Esperado: 143,8."),
 ("5 Quem agir", "Ativos em nível crítico", f'CALCULATE ( [Ativos], {F}[Nível de risco] = "Crítico" )', INT0, "Esperado: 56."),
 ("6 Plano", "Melhor retorno", "MAXX ( VALUES ( pyCenarios[Alavanca] ), [Retorno por R$ 1 investido] )", '"R$ "0.00', "No cenário Base, esperado: R$ 2,17."),
 ("6 Plano", "Melhor resultado líquido", "MAXX ( VALUES ( pyCenarios[Alavanca] ), [Resultado líquido] )", MI, "No cenário Base, esperado: R$ 5,6 mi."),
 ("6 Plano", "Alavancas que se pagam", "COUNTROWS ( FILTER ( VALUES ( pyCenarios[Alavanca] ), [Retorno por R$ 1 investido] >= 1 ) ) + 0", "0", "No cenário Base, esperado: 2."),
 ("6 Plano", "Pessoas na melhor alavanca", MELHOR + "RETURN CALCULATE ( MAX ( pyCenarios[Pessoas] ), _m )", INT0, "No cenário Base, esperado: 524."),
 ("6 Plano", "Investimento (sim)", "SUM ( pyCenarios[Investimento] )", "0.0", "R$ mi."),
 ("6 Plano", "Economia (sim)", "SUM ( pyCenarios[Economia] )", "0.0", "R$ mi."),
 *[("6 Plano", f"Retorno · {c}", f'CALCULATE ( [Retorno por R$ 1 investido], REMOVEFILTERS ( pyCenarios[Cenário] ), pyCenarios[Cenário] = "{c}" )', "0.00", f"Retorno por R$ 1 no cenário {c}.") for c in ("Conservador", "Base", "Otimista")],
 ("Método", "Linhas duplicadas", f"14999 - CALCULATE ( COUNTROWS ( {F} ), REMOVEFILTERS ( {F} ), {BASE} )", INT0, "Linhas do arquivo original menos a base. Esperado: 3.008."),
 ("Método", "AUC", "MAX ( pyModelos[AUC] )", "0.000", "AUC no holdout de 25%."),
 ("Método", "AUC do modelo", 'CALCULATE ( [AUC], pyModelos[Modelo] = "XGBoost" )', "0.00", "Esperado: 0,98."),
 ("Método", "Critérios de realismo", 'COUNTROWS ( FILTER ( pyRealismo, pyRealismo[Resultado] = "Passou" ) ) + 0', "0", "Esperado: 6."),
 ("Método", "Diferença de taxa (p.p.)", "MAX ( pyDescartadas[Diferença (p.p.)] )", "0.0", "Diferença de taxa de saída, em p.p."),
 ("Método", "Cor · Teste", COR("MAX ( pyDescartadas[IC inferior] ) > 0 || MAX ( pyDescartadas[IC superior] ) < 0"), None, "Roxo quando o IC 95% não cruza o zero."),
 ("Textos", "Cor · Porte da área", f"VAR _r = RANKX ( ALLSELECTED ( {F}[Departamento] ), [Colaboradores] )\nRETURN SWITCH ( TRUE (), _r <= 2, \"#5B21B6\", _r <= 4, \"#7C3AED\", \"#8B5CF6\" )", None, "Tom do mapa de árvore por tamanho da área."),
 # ---- títulos e recortes: respondem aos filtros
 ("Textos", "Título · O caso", P1("[Turnover 2025]") + ' & " das pessoas saíram em 2025; " & ' + P0("[% lamentáveis nas saídas]") + ' & " das saídas eram de alto desempenho"', None, "Título dinâmico."),
 ("Textos", "Título · Tamanho", "VAR _v = [Variação do quadro]\nRETURN \"Entraram \" & " + N0("[Admissões] + 0") + ' & " e saíram " & ' + N0("[Desligamentos] + 0") + ' & " pessoas em 2025: o quadro " & IF ( _v < 0, "encolheu ", "cresceu " ) & ' + P1("ABS ( _v )"), None, "Título dinâmico."),
 ("Textos", "Título · Quem sai", SEM + P0("[% lamentáveis nas saídas]") + ' & " de quem saiu tinha avaliação alta: " & ' + N0("[Saídas lamentáveis] + 0") + ' & " saídas lamentáveis" )', None, "Título dinâmico."),
 ("Textos", "Título · Por que sai", SEM + P0("[% das saídas nos extremos]") + ' & " das saídas vêm dos extremos de carga; " & ' + P0("[% das saídas entre 3 e 6 anos]") + ' & " ocorrem entre o 3º e o 6º ano" )', None, "Título dinâmico."),
 ("Textos", "Título · Custo", SEM + '"Repor quem saiu custa R$ " & FORMAT ( [Custo de reposição], "#,0.0", "pt-BR" ) & " mi; " & ' + P0("[% do custo em lamentáveis]") + ' & " vem de pessoas de alto desempenho" )', None, "Título dinâmico."),
 ("Textos", "Título · Quem agir", 'IF ( [Ativos em risco alto ou crítico] = 0, "Nenhum ativo em risco alto ou crítico neste recorte", ' + N0("[Ativos em risco alto ou crítico]") + ' & " ativos se parecem com quem já saiu; " & ' + N0("[Ativos em nível crítico] + 0") + ' & " em nível crítico" )', None, "Título dinâmico."),
 ("Textos", "Título · Plano", MELHOR + 'RETURN "R$ " & FORMAT ( [Melhor retorno], "0.00", "pt-BR" ) & " de volta por R$ 1: " & LOWER ( CALCULATE ( MAX ( pyCenarios[Ação] ), _m ) )', None, "Título dinâmico."),
 ("Textos", "Título · Método", '"O que foi testado, o que pesou e o que é simulado"', None, "Título da página Método."),
 ("Textos", "Recorte", f"""VAR _d = IF ( ISFILTERED ( {F}[Departamento] ), CONCATENATEX ( VALUES ( {F}[Departamento] ), {F}[Departamento], ", " ), "todos os departamentos" )
VAR _s = IF ( ISFILTERED ( {F}[Faixa salarial] ), "salário " & LOWER ( CONCATENATEX ( VALUES ( {F}[Faixa salarial] ), {F}[Faixa salarial], ", " ) ), "todas as faixas salariais" )
RETURN {N0("[Colaboradores] + 0")} & " pessoas na base · " & _d & " · " & _s""", None, "Descreve o recorte filtrado."),
 ("Textos", "Recorte · Quem agir", '[Recorte] & " · o score orienta conversa, não decisão"', None, "Recorte e limite de uso do score."),
 ("Textos", "Recorte · Plano", '"Cenário " & SELECTEDVALUE ( pyCenarios[Cenário], "não escolhido" ) & " · estimativa sobre as saídas de 2025, empresa toda"', None, "Cenário escolhido."),
 ("Textos", "Recorte · Método", '"Fonte: HR_comma_sep, base pública e sintética · custos, datas e contratações são simulados"', None, "Fonte."),
]
