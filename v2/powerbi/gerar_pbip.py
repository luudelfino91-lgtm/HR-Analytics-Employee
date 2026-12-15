# -*- coding: utf-8 -*-
"""
Gera do zero o projeto Power BI "Meitheal People Analytics" (PBIP, formato PBIR + TMDL).

Uso:  ..\\.venv\\Scripts\\python.exe gerar_pbip.py   (com o Power BI Desktop FECHADO)
Lê:   v2/dados/powerbi/*.csv (gerados por v2/analytics/E1_exportar_powerbi.py)
      v2/design/tema_meitheal.json e logo_meitheal.svg
Grava: v2/powerbi/Meitheal People Analytics.pbip (+ .Report e .SemanticModel). A pasta anterior vai para _anteriores/.

Valores esperados de cada medida (sem filtro) estão na descrição da medida; conferir no Desktop.
Identidade Lucas Delfino: roxo #7C3AED só no foco, roxo profundo #5B21B6 em números de foco, cinza #CBD2DC no contexto.
"""
import json, shutil, uuid, pathlib, datetime

AQUI = pathlib.Path(__file__).resolve().parent
V2 = AQUI.parent
NOME = "Meitheal People Analytics"
PASTA_DADOS = str(V2 / "dados" / "powerbi") + "\\"
RP = AQUI / f"{NOME}.Report"
SM = AQUI / f"{NOME}.SemanticModel"
DEF = SM / "definition"

def uid(seed): return str(uuid.uuid5(uuid.NAMESPACE_URL, "meitheal-v2/" + seed))

# --- 0. Limpa e cria o esqueleto --------------------------------------------------------------
if RP.exists() or SM.exists():
    dest = AQUI / "_anteriores" / datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dest.mkdir(parents=True)
    for p in [RP, SM, AQUI / f"{NOME}.pbip"]:
        if p.exists(): shutil.move(str(p), str(dest / p.name))
for p in [RP / "definition" / "pages", RP / "StaticResources" / "RegisteredResources", DEF / "tables", DEF / "cultures"]:
    p.mkdir(parents=True, exist_ok=True)

def wjson(p, o): p.write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding="utf-8")

wjson(AQUI / f"{NOME}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
      "version": "1.0", "artifacts": [{"report": {"path": f"{NOME}.Report"}}], "settings": {"enableAutoRecovery": True}})
wjson(RP / ".platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
      "metadata": {"type": "Report", "displayName": NOME}, "config": {"version": "2.0", "logicalId": uid("report")}})
wjson(SM / ".platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
      "metadata": {"type": "SemanticModel", "displayName": NOME}, "config": {"version": "2.0", "logicalId": uid("model")}})
wjson(RP / "definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
      "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}}})
wjson(SM / "definition.pbism", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
      "version": "4.2", "settings": {}})
wjson(RP / "definition" / "version.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
TEMA, LOGO = "tema_meitheal.json", "logo_meitheal.svg"
shutil.copyfile(V2 / "design" / TEMA, RP / "StaticResources" / "RegisteredResources" / TEMA)
shutil.copyfile(V2 / "design" / LOGO, RP / "StaticResources" / "RegisteredResources" / LOGO)
VER = {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}
lit_ = lambda v: {"expr": {"Literal": {"Value": v}}}
wjson(RP / "definition" / "report.json", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json",
    "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": VER, "type": "SharedResources"},
                        "customTheme": {"name": TEMA, "reportVersionAtImport": VER, "type": "RegisteredResources"}},
    "objects": {"section": [{"properties": {"verticalAlignment": lit_("'Top'")}}],
                "outspacePane": [{"properties": {"expanded": lit_("false")}}]},
    "resourcePackages": [
        {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
        {"name": "RegisteredResources", "type": "RegisteredResources", "items": [
            {"name": TEMA, "path": TEMA, "type": "CustomTheme"}, {"name": LOGO, "path": LOGO, "type": "Image"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                 "useEnhancedTooltips": True}})

# --- 1. Modelo semântico ----------------------------------------------------------------------
(DEF / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1606\n\n", encoding="utf-8")
(DEF / "cultures" / "pt-BR.tmdl").write_text('cultureInfo pt-BR\n\n\tlinguisticMetadata =\n\t\t\t{\n\t\t\t  "Version": "1.0.0",\n\t\t\t  "Language": "pt-BR"\n\t\t\t}\n\t\tcontentType: json\n\n', encoding="utf-8")
(DEF / "expressions.tmdl").write_text(
f'''/// Pasta dos CSVs gerados por v2/analytics/E1_exportar_powerbi.py. Troque aqui se o projeto mudar de lugar.
expression PastaDados = "{PASTA_DADOS}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
\tlineageTag: {uid("expr/PastaDados")}

\tannotation PBI_ResultType = Text
''', encoding="utf-8")
TABELAS = []

def _q(n): return n if n.isidentifier() else "'" + n.replace("'", "''") + "'"

def _medidas(L, tab, medidas):
    for pasta, m, expr, fmt, desc in medidas:
        L.append(f"\t/// {desc}")
        ls = expr.strip("\n").split("\n")
        if len(ls) == 1:
            L.append(f"\tmeasure {_q(m)} = {ls[0]}")
        else:
            L.append(f"\tmeasure {_q(m)} =")
            L += ["\t\t\t" + x for x in ls]
        if fmt:
            if fmt.startswith('"'): fmt = '"' + fmt.replace('"', '""') + '"'
            L.append(f"\t\tformatString: {fmt}")
        L += [f"\t\tdisplayFolder: {pasta}", f"\t\tlineageTag: {uid('m/'+tab+'/'+m)}", ""]

def _colunas(L, tab, colunas, sort_by, ocultas, fonte):
    for c, t, fmt in colunas:
        L += [f"\tcolumn {_q(c)}", f"\t\tdataType: {t}"]
        if fmt: L.append(f"\t\tformatString: {chr(34) + fmt.replace(chr(34), chr(34)*2) + chr(34) if fmt.startswith(chr(34)) else fmt}")
        L += [f"\t\tlineageTag: {uid('c/'+tab+'/'+c)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {fonte(c)}"]
        if c in sort_by: L.append(f"\t\tsortByColumn: {_q(sort_by[c])}")
        if c in ocultas: L.append("\t\tisHidden")
        L += ["", "\t\tannotation SummarizationSetBy = User", ""]

M_TIPO = {"string": "type text", "int64": "Int64.Type", "double": "type number", "dateTime": "type date"}
def tabela_csv(nome, desc, colunas, medidas=(), sort_by=None, ocultas=()):
    L = [f"/// {desc}", f"table {_q(nome)}", f"\tlineageTag: {uid('t/'+nome)}", ""]
    _medidas(L, nome, medidas)
    _colunas(L, nome, colunas, sort_by or {}, ocultas, lambda c: c)
    tipos = ", ".join(f'{{"{c}", {M_TIPO[t]}}}' for c, t, _ in colunas)
    L += [f"\tpartition {_q(nome)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
          f'\t\t\t\t    Fonte = Csv.Document(File.Contents(PastaDados & "{nome}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
          "\t\t\t\t    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),",
          f'\t\t\t\t    Tipos = Table.TransformColumnTypes(Cabecalho, {{{tipos}}}, "en-US")',
          "\t\t\t\tin", "\t\t\t\t    Tipos", "", "\tannotation PBI_ResultType = Table", ""]
    (DEF / "tables" / f"{nome}.tmdl").write_text("\n".join(L), encoding="utf-8")
    TABELAS.append(nome)

def tabela_calc(nome, desc, dax, colunas, medidas=(), sort_by=None, ocultas=()):
    L = [f"/// {desc}", f"table {_q(nome)}", f"\tlineageTag: {uid('t/'+nome)}", ""]
    _medidas(L, nome, medidas)
    _colunas(L, nome, colunas, sort_by or {}, ocultas, lambda c: f"[{c}]")
    L += [f"\tpartition {_q(nome)} = calculated", "\t\tmode: import", f"\t\tsource = {dax}", ""]
    (DEF / "tables" / f"{nome}.tmdl").write_text("\n".join(L), encoding="utf-8")
    TABELAS.append(nome)

S, I, N, DT = "string", "int64", "double", "dateTime"
F = "fColaboradores"
ROXO, ROXO_P, LILAS, ESC, FUNDO, CTX, SEC, CIANO, BORDA = "#7C3AED", "#5B21B6", "#A78BFA", "#0F0F1A", "#F8F8FB", "#CBD2DC", "#55556A", "#22D3EE", "#E6E6EF"
PCT1, PCT0, INT0, MI, RS = "0.0%;-0.0%;0.0%", "0%;-0%;0%", "#,0", '"R$ "#,0.0" mi"', '"R$ "#,0'
BASE = f'{F}[Origem] = "Base"'
HC = lambda d: f'COUNTROWS ( FILTER ( {F}, {F}[Admissão (sim)] <= {d} && ( ISBLANK ( {F}[Saída (sim)] ) || {F}[Saída (sim)] > {d} ) ) )'
COR = lambda cond: f'IF ( {cond}, "{ROXO}", "{CTX}" )'

med = [
 # ---- Base (dados reais, sem duplicatas)
 ("1 Base", "Colaboradores", f"CALCULATE ( COUNTROWS ( {F} ), {BASE} )", INT0, "Pessoas da base sem duplicatas. Esperado: 11.991."),
 ("1 Base", "Saídas", f"CALCULATE ( COUNTROWS ( {F} ), {BASE}, {F}[Saiu] = 1 )", INT0, "Desligados da base. Esperado: 1.991."),
 ("1 Base", "Ativos", f"CALCULATE ( COUNTROWS ( {F} ), {BASE}, {F}[Saiu] = 0 )", INT0, "Ativos da base. Esperado: 10.000."),
 ("1 Base", "Taxa de saída", "DIVIDE ( [Saídas], [Colaboradores] )", PCT1, "Saídas / colaboradores da base. Esperado: 16,6%."),
 ("1 Base", "Taxa de saída (n ≥ 15)", "IF ( [Colaboradores] >= 15, [Taxa de saída] )", PCT0, "Taxa só para grupos com 15 pessoas ou mais (mapa de calor)."),
 ("1 Base", "Taxa de saída (com zero)", "IF ( [Colaboradores] > 0, [Taxa de saída] + 0 )", PCT1, "Taxa que mostra 0% onde ninguém saiu (linha de anos de casa)."),
 ("1 Base", "Satisfação média", f"CALCULATE ( AVERAGE ( {F}[Satisfação] ), {BASE} )", "0.00", "Média de satisfação (0 a 1)."),
 ("1 Base", "Avaliação média", f"CALCULATE ( AVERAGE ( {F}[Avaliação] ), {BASE} )", "0.00", "Média da última avaliação (0 a 1)."),
 ("1 Base", "Projetos médios", f"CALCULATE ( AVERAGE ( {F}[Projetos] ), {BASE} )", "0.0", "Projetos simultâneos, média."),
 ("1 Base", "Horas médias", f"CALCULATE ( AVERAGE ( {F}[Horas mensais] ), {BASE} )", "0", "Horas mensais, média."),
 ("1 Base", "Anos de casa médios", f"CALCULATE ( AVERAGE ( {F}[Anos de casa] ), {BASE} )", "0.0", "Anos de casa, média."),
 # ---- Ato 2 · Quem sai
 ("2 Quem sai", "Saídas lamentáveis", f"CALCULATE ( [Saídas], {F}[Saída lamentável] = 1 )", INT0, "Saíram com avaliação ≥ 0,75. Esperado: 1.067."),
 ("2 Quem sai", "% lamentáveis nas saídas", "DIVIDE ( [Saídas lamentáveis], [Saídas] )", PCT1, "Esperado: 53,6%."),
 ("2 Quem sai", "Taxa da estrela insatisfeita", f"CALCULATE ( [Taxa de saída], {F}[Avaliação] >= 0.75, {F}[Satisfação] <= 0.25 )", PCT1, "Avaliação ≥ 0,75 e satisfação ≤ 0,25. Esperado: 60,7%."),
 ("2 Quem sai", "% das saídas", f"DIVIDE ( [Saídas], CALCULATE ( [Saídas], REMOVEFILTERS ( {F}[Perfil de saída] ) ) )", PCT0, "Participação do perfil nas saídas. Esperado: 45,6% / 27,8% / 26,7%."),
 # ---- Ato 3 · Por que sai
 ("3 Por que sai", "% das saídas entre 3 e 6 anos", f"DIVIDE ( CALCULATE ( [Saídas], {F}[Anos de casa] >= 3, {F}[Anos de casa] <= 6 ), [Saídas] )", PCT1, "Esperado: 98,4%."),
 ("3 Por que sai", "Taxa aos 5 anos", f"CALCULATE ( [Taxa de saída], {F}[Anos de casa] = 5 )", PCT1, "Esperado: 45,4%."),
 ("3 Por que sai", "Taxa nos extremos de carga", f'CALCULATE ( [Taxa de saída], {F}[Perfil de carga] IN {{ "Sobrecarga", "Subutilização" }} )', PCT0, "Sobrecarga + subutilização. Esperado: 78%."),
 ("3 Por que sai", "Taxa com 161–190 h", f'CALCULATE ( [Taxa de saída], {F}[Faixa de horas] = "161–190 h" )', PCT1, "Esperado: 1,8%."),
 ("3 Por que sai", "Cor · Anos de casa", COR(f"SELECTEDVALUE ( {F}[Ordem anos de casa] ) >= 3 && SELECTEDVALUE ( {F}[Ordem anos de casa] ) <= 6"), None, "Roxo na janela de 3 a 6 anos."),
 ("3 Por que sai", "Cor · Perfil de carga", COR(f'SELECTEDVALUE ( {F}[Perfil de carga] ) <> "Equilíbrio"'), None, "Roxo nos extremos de carga."),
 ("3 Por que sai", "Cor · Faixa salarial", COR(f'SELECTEDVALUE ( {F}[Faixa salarial] ) = "Baixa"'), None, "Roxo na faixa baixa (maior taxa)."),
 ("3 Por que sai", "Cor · Calor", f'''VAR _t = [Taxa de saída (n ≥ 15)]
RETURN SWITCH ( TRUE (), ISBLANK ( _t ), "#FFFFFF", _t < 0.05, "#F3F1FA", _t < 0.15, "#DDD6FE", _t < 0.35, "#C4B5FD", _t < 0.6, "#A78BFA", _t < 0.85, "#7C3AED", "#4C1D95" )''', None, "Escala sequencial de roxo para o mapa de calor."),
 ("3 Por que sai", "Cor · Calor texto", 'IF ( [Taxa de saída (n ≥ 15)] >= 0.6, "#FFFFFF", "#0F0F1A" )', None, "Texto branco nas células escuras."),
 # ---- Ato 4 · Custo (salário e % de reposição simulados)
 ("4 Custo", "Custo de reposição", f"CALCULATE ( SUM ( {F}[Custo de reposição (sim)] ), {BASE}, {F}[Saiu] = 1 ) / 1000000", MI, "Salário anual simulado × % de reposição (50%–170%). Esperado: R$ 121,9 mi."),
 ("4 Custo", "Custo médio por saída", f"DIVIDE ( CALCULATE ( SUM ( {F}[Custo de reposição (sim)] ), {BASE}, {F}[Saiu] = 1 ), [Saídas] )", RS, "Esperado: R$ 61.209."),
 ("4 Custo", "% do custo em lamentáveis", f"DIVIDE ( CALCULATE ( [Custo de reposição], {F}[Saída lamentável] = 1 ), [Custo de reposição] )", PCT1, "Esperado: 60,4%."),
 ("4 Custo", "Custo · conservador (50%)", f"CALCULATE ( SUM ( {F}[Salário anual (sim)] ), {BASE}, {F}[Saiu] = 1 ) * 0.5 / 1000000", MI, "50% do salário anual. Esperado: R$ 71,9 mi."),
 ("4 Custo", "Custo · alto (100%)", f"CALCULATE ( SUM ( {F}[Salário anual (sim)] ), {BASE}, {F}[Saiu] = 1 ) / 1000000", MI, "100% do salário anual. Esperado: R$ 143,8 mi."),
 ("4 Custo", "Cor · Perfil de saída", COR(f'SELECTEDVALUE ( {F}[Perfil de saída] ) = "Desengajado (subutilizado)"'), None, "Roxo no maior perfil (desengajados)."),
 # ---- Ato 5 · Quem agir
 ("5 Quem agir", "Ativos em risco alto ou crítico", f'CALCULATE ( [Ativos], {F}[Nível de risco] IN {{ "Alto", "Crítico" }} )', INT0, "Score ≥ 20%. Esperado: 160."),
 ("5 Quem agir", "Score médio dos ativos", f"CALCULATE ( AVERAGE ( {F}[Score de risco] ), {BASE}, {F}[Saiu] = 0 )", PCT1, "Esperado: 2,1%."),
 ("5 Quem agir", "Score", f"MAX ( {F}[Score de risco] )", PCT0, "Score da pessoa (validação cruzada)."),
 ("5 Quem agir", "Cor · Nível de risco", COR(f'SELECTEDVALUE ( {F}[Nível de risco] ) IN {{ "Alto", "Crítico" }}'), None, "Roxo nos níveis alto e crítico."),
 # ---- Ato 1 · Tamanho (camada simulada, 2025)
 ("0 Tamanho (sim)", "Headcount no fim do período", f"VAR _d = MAX ( dMes[Fim do mês] )\nRETURN {HC('_d')}", INT0, "Ativos no último dia do período (sim). Esperado em 31/12/2025: 13.795."),
 ("0 Tamanho (sim)", "Headcount médio 2025", f'''VAR _datas = UNION ( ROW ( "d", DATE ( 2024, 12, 31 ) ), SELECTCOLUMNS ( ALL ( dMes ), "d", dMes[Fim do mês] ) )
RETURN AVERAGEX ( _datas, VAR _d = [d] RETURN {HC('_d')} )''', INT0, "Média de 31/12/2024 e dos 12 fins de mês (sim). Esperado: 13.834."),
 ("0 Tamanho (sim)", "Desligamentos", f'''VAR _ini = DATE ( YEAR ( MIN ( dMes[Fim do mês] ) ), MONTH ( MIN ( dMes[Fim do mês] ) ), 1 )
VAR _fim = MAX ( dMes[Fim do mês] )
RETURN COUNTROWS ( FILTER ( {F}, {F}[Saída (sim)] >= _ini && {F}[Saída (sim)] <= _fim ) )''', INT0, "Saídas no período (sim). Esperado 2025: 2.214."),
 ("0 Tamanho (sim)", "Admissões", f'''VAR _ini = DATE ( YEAR ( MIN ( dMes[Fim do mês] ) ), MONTH ( MIN ( dMes[Fim do mês] ) ), 1 )
VAR _fim = MAX ( dMes[Fim do mês] )
RETURN COUNTROWS ( FILTER ( {F}, {F}[Admissão (sim)] >= _ini && {F}[Admissão (sim)] <= _fim ) )''', INT0, "Admissões no período (sim). Esperado 2025: 2.106."),
 ("0 Tamanho (sim)", "Cor · Tipo de saída", COR(f'SELECTEDVALUE ( {F}[Tipo de saída (sim)] ) = "Voluntária"'), None, "Roxo nas voluntárias."),
 ("0 Tamanho (sim)", "Turnover 2025", "DIVIDE ( [Desligamentos], [Headcount médio 2025] )", PCT1, "Desligamentos / headcount médio (sim). Esperado: 16,0%."),
 ("0 Tamanho (sim)", "Turnover voluntário", f'DIVIDE ( CALCULATE ( [Desligamentos], {F}[Tipo de saída (sim)] = "Voluntária" ), [Headcount médio 2025] )', PCT1, "Esperado: 13,5%."),
 ("0 Tamanho (sim)", "Turnover involuntário", f'DIVIDE ( CALCULATE ( [Desligamentos], {F}[Tipo de saída (sim)] = "Involuntária" ), [Headcount médio 2025] )', PCT1, "Esperado: 2,5%."),
 ("0 Tamanho (sim)", "Turnover lamentável", f"DIVIDE ( CALCULATE ( [Desligamentos], {F}[Saída lamentável] = 1 ), [Headcount médio 2025] )", PCT1, "Saída de alto desempenho / headcount médio. Esperado: 7,7%."),
 ("0 Tamanho (sim)", "% voluntárias", f'DIVIDE ( CALCULATE ( [Desligamentos], {F}[Tipo de saída (sim)] = "Voluntária" ), [Desligamentos] )', PCT0, "Esperado: 84%."),
 ("0 Tamanho (sim)", "Saída no 1º ano", f'''VAR _c = FILTER ( {F}, {F}[Origem] = "Novo contratado (sim)" && YEAR ( {F}[Admissão (sim)] ) = 2024 )
RETURN DIVIDE ( COUNTROWS ( FILTER ( _c, NOT ISBLANK ( {F}[Saída (sim)] ) && {F}[Saída (sim)] - {F}[Admissão (sim)] <= 365 ) ), COUNTROWS ( _c ) )''', PCT1, "Contratados em 2024 que saíram em até 12 meses (sim). Esperado: 8,7%."),
 ("0 Tamanho (sim)", "Turnover por departamento", f'''VAR _ini = {HC("DATE ( 2024, 12, 31 )")}
VAR _fim = {HC("DATE ( 2025, 12, 31 )")}
RETURN DIVIDE ( CALCULATE ( [Desligamentos], REMOVEFILTERS ( dMes ) ), ( _ini + _fim ) / 2 )''', PCT1, "Saídas 2025 / média do headcount no início e no fim (sim)."),
 ("0 Tamanho (sim)", "Cor · Departamento", f"IF ( [Turnover por departamento] > CALCULATE ( [Turnover por departamento], REMOVEFILTERS ( fColaboradores[Departamento] ) ), \"{ROXO}\", \"{CTX}\" )", None, "Roxo acima da média da empresa."),
]
tabela_csv(F, "Uma linha por colaborador: 11.991 da base sem duplicatas + 4.112 novos contratados simulados (2024–2025). Colunas (sim) são simuladas.",
    [("ID", S, None), ("Origem", S, None), ("Departamento", S, None), ("Faixa salarial", S, None), ("Ordem faixa salarial", I, None),
     ("Gestor (sim)", S, None), ("Admissão (sim)", DT, "dd/mm/yyyy"), ("Saída (sim)", DT, "dd/mm/yyyy"), ("Saiu", I, None), ("Tipo de saída (sim)", S, None),
     ("Saída lamentável", I, None), ("Satisfação", N, "0.00"), ("Avaliação", N, "0.00"), ("Projetos", I, None), ("Horas mensais", I, None),
     ("Anos de casa", I, None), ("Acidente", I, None), ("Promovido 5 anos", I, None), ("Score de risco", N, "0%"), ("Perfil de saída", S, None),
     ("Salário anual (sim)", N, RS), ("Custo de reposição (sim)", N, RS), ("Faixa de horas", S, None), ("Ordem faixa de horas", I, None),
     ("Anos de casa (grupo)", S, None), ("Ordem anos de casa", I, None), ("Perfil de carga", S, None), ("Desempenho", S, None),
     ("Situação", S, None), ("Nível de risco", S, None), ("Ordem nível de risco", I, None)],
    med, sort_by={"Faixa salarial": "Ordem faixa salarial", "Faixa de horas": "Ordem faixa de horas",
                  "Anos de casa (grupo)": "Ordem anos de casa", "Nível de risco": "Ordem nível de risco"},
    ocultas=("Ordem faixa salarial", "Ordem faixa de horas", "Ordem anos de casa", "Ordem nível de risco"))
tabela_calc("dMes", "Meses de 2025 (desconectada): eixo e período das medidas de headcount e turnover simulados.",
    'SELECTCOLUMNS ( GENERATESERIES ( 1, 12, 1 ), "Mês", [Value], "Fim do mês", EOMONTH ( DATE ( 2025, [Value], 1 ), 0 ), "Rótulo", FORMAT ( DATE ( 2025, [Value], 1 ), "mmm" ) )',
    [("Mês", I, None), ("Fim do mês", DT, "dd/mm/yyyy"), ("Rótulo", S, None)], sort_by={"Rótulo": "Mês"}, ocultas=("Mês",))
tabela_csv("pyCenarios", "A11 (Python): quanto valia agir em cada grupo em 2025, por cenário. R$ mi.",
    [("Alavanca", S, None), ("Cenário", S, None), ("Pessoas", I, "#,0"), ("Saídas", I, "#,0"), ("Investimento", N, MI),
     ("Economia", N, MI), ("Líquido", N, MI), ("Retorno por R$ 1", N, '"R$ "0.00')],
    [("6 Plano", "Retorno por R$ 1 investido", "MAX ( pyCenarios[Retorno por R$ 1] )", '"R$ "0.00', "Economia / investimento no cenário. Base: 2,17 / 1,51 / 0,43."),
     ("6 Plano", "Resultado líquido", "SUM ( pyCenarios[Líquido] )", MI, "Economia − investimento, R$ mi."),
     ("6 Plano", "Cor · Retorno", COR("[Retorno por R$ 1 investido] >= 1"), None, "Roxo quando a ação se paga.")])
tabela_csv("pyDescartadas", "A9 (Python): diferenças de taxa de saída com IC 95% (p.p.).",
    [("Teste", S, None), ("Diferença (p.p.)", N, "0.0"), ("IC inferior", N, "0.0"), ("IC superior", N, "0.0")])
tabela_csv("pyCalibracao", "A7 (Python): previsto × observado por decil do score (validação cruzada).",
    [("Decil", I, None), ("Previsto", N, PCT0), ("Observado", N, PCT0)],
    [("Método", "Previsto (decil)", "MAX ( pyCalibracao[Previsto] )", PCT0, "Probabilidade média prevista no decil."),
     ("Método", "Observado (decil)", "MAX ( pyCalibracao[Observado] )", PCT0, "Taxa real de saída no decil.")])
tabela_csv("pyModelos", "A7 (Python): comparação de modelos no holdout de 25%.",
    [("Modelo", S, None), ("AUC", N, "0.000"), ("PR_AUC", N, "0.000"), ("Brier", N, "0.000"), ("Captura top 10%", N, "0.0"), ("Captura top 20%", N, "0.0")])
tabela_csv("pyRealismo", "S1 (Python): teste de realismo da camada simulada B2.",
    [("Critério", S, None), ("Resultado", S, None), ("Valor", S, None)])

(DEF / "model.tmdl").write_text("\n".join([
    "model Model", "\tculture: pt-BR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures",
    "\tsourceQueryCulture: pt-BR", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
    "annotation PBI_QueryOrder = " + json.dumps([t for t in TABELAS if t != "dMes"] + ["PastaDados"]), "",
    'annotation PBI_ProTooling = ["DevMode"]', ""] + [f"ref table {_q(t)}" for t in TABELAS] + ["", "ref cultureInfo pt-BR", ""]), encoding="utf-8")

# --- 2. Relatório: helpers PBIR ----------------------------------------------------------------
FONTE = "Poppins"
SCHEMA_V = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"
SCHEMA_P = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(v): return lit("'" + v.replace("'", "''") + "'")
def d(v): return lit(f"{v}D")
def b(v): return lit("true" if v else "false")
def cor(h): return {"solid": {"color": lit(f"'{h}'")}}
def medida(t, m): return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": m}}
def coluna(t, c): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
def agg(t, c, f=1): return {"Aggregation": {"Expression": coluna(t, c), "Function": f}}
def proj(t, nome, tipo="m", rotulo=None):
    campo = medida(t, nome) if tipo == "m" else coluna(t, nome) if tipo == "c" else agg(t, nome)
    p = {"field": campo, "queryRef": f"{t}.{nome}" if tipo != "a" else f"Sum({t}.{nome})", "nativeQueryRef": rotulo or nome}
    if rotulo: p["displayName"] = rotulo
    if tipo == "c": p["active"] = True
    return p
def cor_med(t, m): return {"solid": {"color": {"expr": medida(t, m)}}}

def caixa(titulo=None, sub=None, fundo="#FFFFFF", borda=True, raio=10, pad=None):
    o = {"background": [{"properties": {"show": b(fundo is not None), "color": cor(fundo or "#FFFFFF"), "transparency": d(0)}}],
         "border": [{"properties": {"show": b(borda), "color": cor(BORDA), "radius": d(raio)}}],
         "dropShadow": [{"properties": {"show": b(False)}}],
         "visualHeader": [{"properties": {"show": b(False)}}],
         "title": [{"properties": {"show": b(bool(titulo))}}]}
    if titulo:
        o["title"] = [{"properties": {"show": b(True), "text": s(titulo), "fontColor": cor(ESC), "fontSize": d(12), "fontFamily": s(FONTE),
                                      "bold": b(True), "alignment": s("left")}}]
    if sub:
        o["subTitle"] = [{"properties": {"show": b(True), "text": s(sub), "fontColor": cor(SEC), "fontSize": d(9), "fontFamily": s(FONTE), "alignment": s("left")}}]
    o["padding"] = [{"properties": {k: d(v) for k, v in (pad or {"top": 8, "bottom": 8, "left": 12, "right": 12}).items()}}]
    if titulo or sub:
        o["general"] = [{"properties": {"altText": s(" · ".join(x for x in [titulo, sub] if x))}}]
    return o

class Pagina:
    def __init__(self, nome, titulo):
        self.nome, self.titulo, self.visuais, self.z, self.sem_interacao = nome, titulo, [], 0, []
    def add(self, nome, x, y, w, h, visual):
        self.z += 100
        self.visuais.append({"$schema": SCHEMA_V, "name": nome[:50],
                             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": int(y * 10 + x // 10)}, "visual": visual})
    def texto(self, nome, x, y, w, h, pars, fundo=None, raio=0, borda=False, pad=None):
        ps = []
        for p in pars:
            al = None
            if isinstance(p, dict): al, p = p["al"], p["runs"]
            runs = [{"value": t, "textStyle": {"fontFamily": FONTE, "fontSize": f"{tam}pt", "color": c, **({"fontWeight": "bold"} if neg else {})}}
                    for t, tam, c, neg in p]
            par = {"textRuns": runs}
            if al: par["horizontalTextAlignment"] = al
            ps.append(par)
        self.add(nome, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": ps}}]},
                 "visualContainerObjects": caixa(fundo=fundo, borda=borda, raio=raio, pad=pad or {"top": 0, "bottom": 0, "left": 0, "right": 0}),
                 "drillFilterOtherVisuals": True})
    def gravar(self):
        alvo = RP / "definition" / "pages" / self.nome
        (alvo / "visuals").mkdir(parents=True)
        wjson(alvo / "page.json", {"$schema": SCHEMA_P, "name": self.nome, "displayName": self.titulo, "displayOption": "FitToPage",
              "height": 720, "width": 1280, "objects": {"background": [{"properties": {"color": cor(FUNDO), "transparency": d(0)}}],
                                                         "outspace": [{"properties": {"color": cor(FUNDO), "transparency": d(0)}}]},
              **({"visualInteractions": [{"source": o, "target": v["name"], "type": "NoFilter"} for o in self.sem_interacao for v in self.visuais if v["name"] != o]} if self.sem_interacao else {})})
        for v in self.visuais:
            (alvo / "visuals" / v["name"]).mkdir()
            wjson(alvo / "visuals" / v["name"] / "visual.json", v)

def eixo(): return {"labelColor": cor(SEC), "fontSize": d(9), "fontFamily": s(FONTE), "showAxisTitle": b(False)}
def rotulos(show=True, unidades=1): return [{"properties": {"show": b(show), "color": cor(ESC), "fontSize": d(9), "fontFamily": s(FONTE), "labelDisplayUnits": d(unidades)}}]

def card(pg, nome, x, y, w, h, t, m, rot, foco=True, tam=20):
    pg.texto(nome + "_fundo", x, y, w, h, [[(rot, 8.5, SEC, False)]], fundo="#FFFFFF", raio=10, borda=True, pad={"top": 8, "bottom": 4, "left": 12, "right": 8})
    pg.add(nome, x + 4, y + 26, w - 8, h - 30, {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj(t, m)]}}},
        "objects": {"labels": [{"properties": {"color": cor(ROXO_P if foco else ESC), "fontSize": d(tam), "fontFamily": s(FONTE), "labelDisplayUnits": d(1)}}],
                    "categoryLabels": [{"properties": {"show": b(False)}}]},
        "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 8, "right": 0}), "drillFilterOtherVisuals": True})

def barras(pg, nome, x, y, w, h, tipo, cat, val, titulo, sub, cor_m=None, ordem=None, eixo_valor=False):
    q = {"Category": {"projections": [proj(cat[0], cat[1], "c", cat[2] if len(cat) > 2 else None)]}, "Y": {"projections": [proj(val[0], val[1])]}}
    dp = [{"properties": {"fill": cor(CTX)}}]
    if cor_m:
        dp.append({"properties": {"fill": cor_med(*cor_m)}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}})
    obj = {"dataPoint": dp,
           "valueAxis": [{"properties": {"show": b(eixo_valor), "gridlineShow": b(False), **eixo()}}],
           "categoryAxis": [{"properties": {"axisType": s("Categorical"), "maxMarginFactor": d(50), **eixo()}}],
           "legend": [{"properties": {"show": b(False)}}], "labels": rotulos()}
    vis = {"visualType": tipo, "query": {"queryState": q}, "objects": obj, "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True}
    if ordem:
        campo = medida(ordem[0], ordem[1]) if ordem[3] else coluna(ordem[0], ordem[1])
        vis["query"]["sortDefinition"] = {"sort": [{"field": campo, "direction": ordem[2]}]}
    pg.add(nome, x, y, w, h, vis)

def linha(pg, nome, x, y, w, h, cat, vals, titulo, sub, cores, legenda=False, eixo_valor=False, rotulos_on=True):
    q = {"Category": {"projections": [proj(cat[0], cat[1], "c", cat[2] if len(cat) > 2 else None)]},
         "Y": {"projections": [proj(t, m) for t, m in vals]}}
    obj = {"dataPoint": [{"properties": {"fill": cor(c)}, "selector": {"metadata": f"{t}.{m}"}} for (t, m), c in zip(vals, cores)],
           "lineStyles": [{"properties": {"strokeWidth": d(3), "showMarker": b(True), "markerSize": d(5)}}],
           "valueAxis": [{"properties": {"show": b(eixo_valor), "gridlineShow": b(eixo_valor), "gridlineColor": cor("#EFEFF5"), **eixo()}}],
           "categoryAxis": [{"properties": {"axisType": s("Categorical"), **eixo()}}],
           "legend": [{"properties": {"show": b(legenda), "position": s("TopRight"), "labelColor": cor(SEC), "fontSize": d(9), "fontFamily": s(FONTE)}}],
           "labels": rotulos(rotulos_on)}
    pg.add(nome, x, y, w, h, {"visualType": "lineChart", "query": {"queryState": q}, "objects": obj,
           "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def tabela(pg, nome, x, y, w, h, campos, titulo, sub, ordem=None):
    ps = []
    for t, n, tp, r in campos:
        p = proj(t, n, tp, r); p.pop("active", None); ps.append(p)
    q = {"queryState": {"Values": {"projections": ps}}}
    if ordem:
        q["sortDefinition"] = {"sort": [{"field": medida(ordem[0], ordem[1]) if ordem[3] else coluna(ordem[0], ordem[1]), "direction": ordem[2]}]}
    pg.add(nome, x, y, w, h, {"visualType": "tableEx", "query": q,
        "objects": {"columnHeaders": [{"properties": {"fontColor": cor(SEC), "fontFamily": s(FONTE), "fontSize": d(9), "backColor": cor("#FFFFFF"), "bold": b(True), "wordWrap": b(True)}}],
                    "values": [{"properties": {"fontColor": cor(ESC), "fontFamily": s(FONTE), "fontSize": d(9), "backColor": cor("#FFFFFF"), "backColorSecondary": cor("#FFFFFF"), "wordWrap": b(True)}}],
                    "grid": [{"properties": {"gridVertical": b(False), "gridHorizontal": b(True), "gridHorizontalColor": cor("#EFEFF5"), "outlineColor": cor("#FFFFFF"), "rowPadding": d(4)}}],
                    "total": [{"properties": {"totals": b(False)}}]},
        "visualContainerObjects": caixa(titulo, sub), "drillFilterOtherVisuals": True})

def seletor(pg, nome, x, y, w, h, t, c, rot, sync=True, unico=False, padrao=None):
    obj = {"data": [{"properties": {"mode": s("Dropdown")}}],
           "selection": [{"properties": {"selectAllCheckboxEnabled": b(not unico), "singleSelect": b(unico), **({"strictSingleSelect": b(True)} if unico else {})}}],
           "header": [{"properties": {"show": b(True), "fontColor": cor(SEC), "fontFamily": s(FONTE), "textSize": d(8)}}],
           "items": [{"properties": {"fontColor": cor(ESC), "fontFamily": s(FONTE), "textSize": d(9), "background": cor("#FFFFFF")}}]}
    if padrao:
        obj["general"] = [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "t", "Entity": t, "Type": 0}],
            "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": c}}],
                                            "Values": [[{"Literal": {"Value": f"'{padrao}'"}}]]}}}]}}}}]
    vis = {"visualType": "slicer", "query": {"queryState": {"Values": {"projections": [proj(t, c, "c", rot)]}}}, "objects": obj,
           "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 0, "right": 0}), "drillFilterOtherVisuals": True}
    if sync: vis["syncGroup"] = {"groupName": c, "fieldChanges": True, "filterChanges": True}
    pg.add(nome, x, y, w, h, vis)

def imagem(pg, nome, x, y, w, h, item):
    pg.add(nome, x, y, w, h, {"visualType": "image",
        "objects": {"general": [{"properties": {"imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": item}}}}}],
                    "imageScaling": [{"properties": {"imageScalingType": s("Fit")}}]},
        "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 0, "right": 0}), "drillFilterOtherVisuals": True})

def botao(pg, nome, x, y, w, h, destino):
    vco = caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 0, "right": 0})
    vco["visualLink"] = [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(destino)}}]
    pg.add(nome, x, y, w, h, {"visualType": "actionButton",
        "objects": {"icon": [{"properties": {"show": b(False)}}], "text": [{"properties": {"show": b(False)}}],
                    "fill": [{"properties": {"show": b(True)}}, {"properties": {"fillColor": cor("#FFFFFF"), "transparency": d(100)}, "selector": {"id": "default"}},
                             {"properties": {"fillColor": cor("#EDE9FE"), "transparency": d(50)}, "selector": {"id": "hover"}}],
                    "outline": [{"properties": {"show": b(False)}}]},
        "visualContainerObjects": vco, "drillFilterOtherVisuals": True})

PAGS = [("o_caso", "O caso"), ("ato1_tamanho", "Tamanho"), ("ato2_quem_sai", "Quem sai"), ("ato3_por_que", "Por que sai"),
        ("ato4_custo", "Custo"), ("ato5_quem_agir", "Quem agir"), ("ato6_plano", "Plano"), ("metodo", "Método")]

def moldura(pg, atual, filtros=True, manchete=None, sub=None):
    pg.texto("cab_fundo", 0, 0, 1280, 52, [[(" ", 1, "#FFFFFF", False)]], fundo="#FFFFFF")
    pg.texto("cab_linha", 0, 52, 1280, 1, [[(" ", 1, BORDA, False)]], fundo=BORDA)
    imagem(pg, "cab_logo", 20, 6, 200, 40, LOGO)
    x = 240
    for nome, rot in PAGS:
        w = int(len(rot) * 7.6) + 18
        eh = nome == pg.nome
        pg.texto(f"nav_{nome}", x, 16, w, 22, [{"al": "center", "runs": [(rot, 9.5, ESC if eh else SEC, eh)]}])
        if eh: pg.texto("nav_sub", x + 6, 40, w - 12, 3, [[(" ", 1, ROXO, False)]], fundo=ROXO)
        else: botao(pg, f"btn_{nome}", x, 10, w, 34, nome)
        x += w + 4
    if filtros:
        seletor(pg, "f_depto", 1000, 6, 130, 42, F, "Departamento", "Departamento")
        seletor(pg, "f_salario", 1138, 6, 122, 42, F, "Faixa salarial", "Faixa salarial")
    if manchete:
        pg.texto("manchete", 24, 58, 690, 64, [[(manchete[0], 15, ESC, True)], [(manchete[1], 15, ROXO_P, True)]])
    if sub:
        pg.texto("sub", 24, 122, 690, 26, [[(sub, 8, SEC, False)]])
    pg.texto("rod_ass", 24, 698, 400, 18, [[("Lucas Delfino | Data Analytics & BI", 8, SEC, False)]])
    pg.texto("rod_nota", 620, 698, 640, 18, [{"al": "right", "runs": [("Meitheal é uma empresa fictícia · dados sintéticos · (sim) = simulado · ver Método", 8, SEC, False)]}])

def kpis(pg, itens, x0=728, y=62, w=170, h=80):
    for i, (t, m, rot) in enumerate(itens):
        card(pg, f"kpi{i}", x0 + i * (w + 8), y, w, h, t, m, rot)

# --- 3. Páginas -------------------------------------------------------------------------------
paginas = []

# O caso ---------------------------------------------------------------------------------------
pg = Pagina("o_caso", "O caso"); moldura(pg, "o_caso", filtros=False)
pg.texto("titulo", 24, 64, 1230, 40, [[("A Meitheal perdeu 16% das pessoas em 2025 (sim). ", 18, ESC, True), ("Seis perguntas, seis respostas.", 18, ROXO_P, True)]])
pg.texto("intro", 24, 108, 1100, 22, [[("Empresa irlandesa fictícia de 13,8 mil pessoas. Cada cartão leva à página que prova a resposta.", 10, SEC, False)]])
CASO = [("Quanto saímos?", F, "Turnover 2025", "Turnover de 2025, 84% voluntário (sim).", "ato1_tamanho"),
        ("Estamos perdendo quem importa?", F, "% lamentáveis nas saídas", "das saídas são de alto desempenho.", "ato2_quem_sai"),
        ("Quando o colaborador sai?", F, "% das saídas entre 3 e 6 anos", "das saídas acontecem entre 3 e 6 anos de casa.", "ato3_por_que"),
        ("Por que sai?", F, "Taxa nos extremos de carga", "saem quando a carga está nos extremos.", "ato3_por_que"),
        ("Quanto custa?", F, "Custo de reposição", "em reposição (salários simulados).", "ato4_custo"),
        ("O que fazer primeiro?", "pyCenarios", "Retorno por R$ 1 investido", "por real investido em aliviar a sobrecarga (cenário base).", "ato6_plano")]
for i, (perg, t, m, resp, dest) in enumerate(CASO):
    cx, cy = 24 + (i % 3) * 416, 146 + (i // 3) * 270
    pg.texto(f"caso{i}_fundo", cx, cy, 400, 254, [[(f"0{i+1}", 10, ROXO, True)], [(perg, 15, ESC, True)]], fundo="#FFFFFF", raio=12, borda=True, pad={"top": 18, "bottom": 8, "left": 20, "right": 16})
    if t == "pyCenarios":
        pg.add(f"caso{i}_valor", cx + 14, cy + 86, 372, 70, {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj(t, m)]}},
               }, "objects": {"labels": [{"properties": {"color": cor(ROXO_P), "fontSize": d(36), "fontFamily": s(FONTE), "labelDisplayUnits": d(1)}}],
               "categoryLabels": [{"properties": {"show": b(False)}}]},
               "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 6, "right": 0}), "drillFilterOtherVisuals": True})
        pg.visuais[-1]["filterConfig"] = {"filters": [
            {"name": "f_cen", "field": coluna(t, "Cenário"), "type": "Categorical", "filter": {"Version": 2, "From": [{"Name": "p", "Entity": t, "Type": 0}],
             "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Cenário"}}], "Values": [[{"Literal": {"Value": "'Base'"}}]]}}}]}},
            {"name": "f_alav", "field": coluna(t, "Alavanca"), "type": "Categorical", "filter": {"Version": 2, "From": [{"Name": "p", "Entity": t, "Type": 0}],
             "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Alavanca"}}], "Values": [[{"Literal": {"Value": "'Aliviar a sobrecarga (≥250 h e ≥6 projetos)'"}}]]}}}]}}]}
    else:
        pg.add(f"caso{i}_valor", cx + 14, cy + 86, 372, 70, {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj(t, m)]}}},
               "objects": {"labels": [{"properties": {"color": cor(ROXO_P), "fontSize": d(36), "fontFamily": s(FONTE), "labelDisplayUnits": d(1)}}],
                           "categoryLabels": [{"properties": {"show": b(False)}}]},
               "visualContainerObjects": caixa(fundo=None, borda=False, pad={"top": 0, "bottom": 0, "left": 6, "right": 0}), "drillFilterOtherVisuals": True})
    pg.texto(f"caso{i}_resp", cx + 20, cy + 160, 360, 50, [[(resp, 10.5, ESC, False)]])
    pg.texto(f"caso{i}_ver", cx + 20, cy + 216, 200, 20, [[("Ver a prova →", 9.5, ROXO_P, True)]])
    botao(pg, f"caso{i}_btn", cx, cy, 400, 254, dest)
paginas.append(pg)

# Ato 1 · Tamanho (sim) ------------------------------------------------------------------------
pg = Pagina("ato1_tamanho", "Tamanho")
moldura(pg, "ato1_tamanho", manchete=("16% da empresa saiu em 2025,", "e 84% das saídas foram por decisão do colaborador"),
        sub="Camada simulada (sim): datas, tipo de saída e contratados 2024–2025. Sem comparação com 2024 (ver Método). Números do título: empresa toda.")
kpis(pg, [(F, "Headcount médio 2025", "Headcount médio (sim)"), (F, "Turnover 2025", "Turnover 2025 (sim)"), (F, "Saída no 1º ano", "Saída no 1º ano (sim)")])
card(pg, "kpi_vol", 24, 150, 190, 78, F, "Turnover voluntário", "Turnover voluntário (sim)")
card(pg, "kpi_inv", 222, 150, 190, 78, F, "Turnover involuntário", "Turnover involuntário (sim)", foco=False)
card(pg, "kpi_lam", 420, 150, 190, 78, F, "Turnover lamentável", "Turnover lamentável (sim)")
card(pg, "kpi_adm", 618, 150, 190, 78, F, "Admissões", "Admissões 2025 (sim)", foco=False)
card(pg, "kpi_des", 816, 150, 190, 78, F, "Desligamentos", "Desligamentos 2025 (sim)", foco=False)
card(pg, "kpi_hc", 1014, 150, 242, 78, F, "Headcount no fim do período", "Headcount em 31/12/2025 (sim)", foco=False)
barras(pg, "dep", 24, 240, 610, 450, "barChart", (F, "Departamento"), (F, "Turnover por departamento"),
       "Turnover por departamento em 2025 (sim)", "Roxo: acima da empresa no mesmo cálculo. A diferença entre áreas é pequena: ver Método.",
       cor_m=(F, "Cor · Departamento"), ordem=(F, "Turnover por departamento", "Descending", True))
linha(pg, "hc", 646, 240, 610, 220, ("dMes", "Rótulo", "Mês"), [(F, "Headcount no fim do período")],
      "O tamanho da empresa ficou estável (−0,8% no ano)", "Headcount no fim de cada mês de 2025 (sim)", [ROXO])
pg.sem_interacao.append("hc")
barras(pg, "tipo", 646, 470, 610, 220, "barChart", (F, "Tipo de saída (sim)", "Tipo de saída"), (F, "Desligamentos"),
       "A maior parte das saídas é voluntária", "Desligamentos em 2025 por tipo (sim)", cor_m=(F, "Cor · Tipo de saída"), ordem=(F, "Desligamentos", "Descending", True))
paginas.append(pg)

# Ato 2 · Quem sai -----------------------------------------------------------------------------
pg = Pagina("ato2_quem_sai", "Quem sai")
moldura(pg, "ato2_quem_sai", manchete=("Metade de quem sai é alto desempenho:", "1.067 saídas lamentáveis"),
        sub="Base sem duplicatas (11.991). Lamentável = saiu com avaliação ≥ 0,75. Perfis: k-means de quem saiu. Números do título: empresa toda.")
kpis(pg, [(F, "Saídas lamentáveis", "Saídas lamentáveis"), (F, "% lamentáveis nas saídas", "lamentáveis (% saídas)"), (F, "Taxa da estrela insatisfeita", "saem: estrela insatisfeita")])
pg.add("disp", 24, 150, 640, 540, {"visualType": "scatterChart", "query": {"queryState": {
        "Category": {"projections": [proj(F, "ID", "c")]},
        "Series": {"projections": [proj(F, "Situação", "c")]},
        "X": {"projections": [proj(F, "Satisfação média", rotulo="Satisfação")]},
        "Y": {"projections": [proj(F, "Avaliação média", rotulo="Avaliação")]}}},
    "objects": {"dataPoint": [
        {"properties": {"fill": cor(ROXO)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": coluna(F, "Situação"), "Right": {"Literal": {"Value": "'Saiu'"}}}}}]}},
        {"properties": {"fill": cor(CTX)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": coluna(F, "Situação"), "Right": {"Literal": {"Value": "'Ativo'"}}}}}]}}],
        "markers": [{"properties": {"markerSize": d(2)}}] if False else [],
        "valueAxis": [{"properties": {"show": b(True), "gridlineShow": b(True), "gridlineColor": cor("#EFEFF5"), "start": d(0.35), "end": d(1), **eixo(), "showAxisTitle": b(True)}}],
        "categoryAxis": [{"properties": {"show": b(True), "gridlineShow": b(False), "start": d(0), "end": d(1), **eixo(), "showAxisTitle": b(True)}}],
        "legend": [{"properties": {"show": b(True), "position": s("TopRight"), "labelColor": cor(SEC), "fontSize": d(9), "fontFamily": s(FONTE)}}]},
    "visualContainerObjects": caixa("Quem saiu forma três grupos nítidos", "Satisfação × última avaliação · roxo: saiu"),
    "drillFilterOtherVisuals": True})
pg.visuais[-1]["visual"]["objects"].pop("markers")
pg.visuais[-1]["filterConfig"] = {"filters": [{"name": "f_base", "field": coluna(F, "Origem"), "type": "Categorical", "filter": {"Version": 2,
    "From": [{"Name": "c", "Entity": F, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "Origem"}}],
    "Values": [[{"Literal": {"Value": "'Base'"}}]]}}}]}}]}
barras(pg, "perfis", 676, 150, 580, 230, "barChart", (F, "Perfil de saída"), (F, "% das saídas"),
       "Os desengajados são o maior grupo de saída", "Participação de cada perfil nas saídas",
       cor_m=(F, "Cor · Perfil de saída"), ordem=(F, "% das saídas", "Descending", True))
tabela(pg, "perfis_tab", 676, 390, 580, 300, [(F, "Perfil de saída", "c", "Perfil"), (F, "Saídas", "m", "Saídas"), (F, "Satisfação média", "m", "Satisfação"),
       (F, "Avaliação média", "m", "Avaliação"), (F, "Projetos médios", "m", "Projetos"), (F, "Horas médias", "m", "Horas"), (F, "Anos de casa médios", "m", "Anos")],
       "Retrato de cada perfil", "Médias de quem saiu", ordem=(F, "Saídas", "Descending", True))
pg.visuais[-1]["filterConfig"] = {"filters": [{"name": "f_perf", "field": coluna(F, "Saiu"), "type": "Categorical", "filter": {"Version": 2,
    "From": [{"Name": "c", "Entity": F, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "Saiu"}}],
    "Values": [[{"Literal": {"Value": "1L"}}]]}}}]}}]}
paginas.append(pg)

# Ato 3 · Por que sai --------------------------------------------------------------------------
pg = Pagina("ato3_por_que", "Por que sai")
moldura(pg, "ato3_por_que", manchete=("Metade de quem sai trabalha demais ou de menos,", "e quase todos saem entre o 3º e o 6º ano"),
        sub="Base sem duplicatas (11.991). Clique numa célula do mapa para filtrar a página. Números do título: empresa toda.")
kpis(pg, [(F, "% das saídas entre 3 e 6 anos", "saídas entre 3 e 6 anos"), (F, "Taxa nos extremos de carga", "extremos de carga"), (F, "Taxa com 161–190 h", "saem com 161–190 h/mês")])
pg.add("calor", 24, 150, 560, 540, {"visualType": "pivotTable", "query": {"queryState": {
        "Rows": {"projections": [dict(proj(F, "Faixa de horas", "c"), active=True)]},
        "Columns": {"projections": [dict(proj(F, "Projetos", "c"), active=True)]},
        "Values": {"projections": [proj(F, "Taxa de saída (n ≥ 15)", rotulo="Saíram")]}},
        "sortDefinition": {"sort": [{"field": coluna(F, "Faixa de horas"), "direction": "Descending"}]}},
    "objects": {
        "values": [{"properties": {"backColor": cor_med(F, "Cor · Calor"), "fontColor": cor_med(F, "Cor · Calor texto"), "fontSize": d(11), "fontFamily": s(FONTE)},
                    "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{F}.Taxa de saída (n ≥ 15)"}}],
        "subTotals": [{"properties": {"rowSubtotals": b(False), "columnSubtotals": b(False)}}],
        "grid": [{"properties": {"gridVertical": b(True), "gridVerticalColor": cor("#FFFFFF"), "gridVerticalWeight": d(3), "gridHorizontal": b(True),
                                 "gridHorizontalColor": cor("#FFFFFF"), "gridHorizontalWeight": d(3), "rowPadding": d(14), "outlineColor": cor("#FFFFFF")}}],
        "columnHeaders": [{"properties": {"fontColor": cor(SEC), "fontFamily": s(FONTE), "fontSize": d(10), "alignment": s("Center")}}],
        "rowHeaders": [{"properties": {"fontColor": cor(SEC), "fontFamily": s(FONTE), "fontSize": d(10)}}]},
    "visualContainerObjects": caixa("Dois focos de saída: horas e projetos nos extremos", "% que saiu · linhas: horas/mês · colunas: projetos · branco: n < 15"),
    "drillFilterOtherVisuals": True})
linha(pg, "anos", 596, 150, 660, 270, (F, "Anos de casa (grupo)", "Anos de casa"), [(F, "Taxa de saída (com zero)")],
      "O risco sobe até o 5º ano e zera a partir do 7º", "% que saiu por anos de casa · ninguém com 7 anos ou mais saiu", [ROXO])
barras(pg, "carga", 596, 430, 325, 260, "barChart", (F, "Perfil de carga"), (F, "Taxa de saída"),
       "Extremos de carga perdem 3 em 4", "% que saiu por perfil de carga", cor_m=(F, "Cor · Perfil de carga"), ordem=(F, "Taxa de saída", "Descending", True))
barras(pg, "salario", 931, 430, 325, 260, "columnChart", (F, "Faixa salarial"), (F, "Taxa de saída"),
       "Salário baixo sai 4× mais que alto", "% que saiu · vale mesmo controlando a carga",
       cor_m=(F, "Cor · Faixa salarial"), ordem=(F, "Faixa salarial", "Ascending", False))
paginas.append(pg)

# Ato 4 · Custo --------------------------------------------------------------------------------
pg = Pagina("ato4_custo", "Custo")
moldura(pg, "ato4_custo", manchete=("R$ 122 mi em reposição,", "60% disso em gente de alto desempenho"),
        sub="Salário anual simulado × % de reposição por faixa (50% a 170%). Valores simulados (sim). Números do título: empresa toda.")
kpis(pg, [(F, "Custo de reposição", "Custo de reposição (sim)"), (F, "Custo médio por saída", "Custo por saída (sim)"), (F, "% do custo em lamentáveis", "lamentáveis (% custo)")])
barras(pg, "perfil", 24, 150, 610, 270, "barChart", (F, "Perfil de saída"), (F, "Custo de reposição"),
       "Os desengajados somam o maior custo", "Custo de reposição por perfil de saída, R$ mi (sim) · por pessoa, disputados e esgotados empatam (R$ 68,7 mil)", cor_m=(F, "Cor · Perfil de saída"),
       ordem=(F, "Custo de reposição", "Descending", True))
barras(pg, "dep", 646, 150, 610, 540, "barChart", (F, "Departamento"), (F, "Custo de reposição"),
       "O custo acompanha o tamanho das áreas", "Custo de reposição por departamento, R$ mi (sim)", ordem=(F, "Custo de reposição", "Descending", True))
pg.texto("cen_fundo", 24, 430, 610, 260, [[("Quanto custa, conforme a premissa", 12, ESC, True)], [("Faixa de custo das 1.991 saídas, R$ mi (sim). A página usa o cenário base.", 9, SEC, False)]],
         fundo="#FFFFFF", raio=10, borda=True, pad={"top": 12, "bottom": 8, "left": 14, "right": 12})
for i, (m, rot, foco) in enumerate([("Custo · conservador (50%)", "Conservador · 50%", False), ("Custo de reposição", "Base · 50% a 170%", True), ("Custo · alto (100%)", "Alto · 100%", False)]):
    card(pg, f"cen{i}", 40 + i * 196, 500, 184, 110, F, m, rot, foco=foco, tam=20)
paginas.append(pg)

# Ato 5 · Quem agir ----------------------------------------------------------------------------
pg = Pagina("ato5_quem_agir", "Quem agir")
moldura(pg, "ato5_quem_agir", manchete=("160 ativos têm perfil parecido", "com o de quem já saiu"),
        sub="Score XGBoost em validação cruzada. Mostra semelhança com quem saiu, não prevê o próximo ano. Números do título: empresa toda.")
kpis(pg, [(F, "Ativos", "Ativos na base"), (F, "Ativos em risco alto ou crítico", "risco alto ou crítico"), (F, "Score médio dos ativos", "score médio dos ativos")])
barras(pg, "niveis", 24, 150, 400, 540, "columnChart", (F, "Nível de risco"), (F, "Ativos"),
       "A maioria está tranquila; 160 pedem conversa", "Ativos por nível de score", cor_m=(F, "Cor · Nível de risco"), ordem=(F, "Nível de risco", "Ascending", False))
tabela(pg, "lista", 436, 150, 820, 540, [(F, "ID", "c", "ID"), (F, "Departamento", "c", "Departamento"), (F, "Faixa salarial", "c", "Salário"),
       (F, "Anos de casa", "c", "Anos"), (F, "Satisfação", "c", "Satisfação"), (F, "Avaliação", "c", "Avaliação"), (F, "Projetos", "c", "Projetos"),
       (F, "Horas mensais", "c", "Horas/mês"), (F, "Nível de risco", "c", "Nível"), (F, "Score", "m", "Score")],
       "Quem acompanhar primeiro", "Ativos em risco alto ou crítico, do maior score para o menor", ordem=(F, "Score", "Descending", True))
pg.visuais[-1]["filterConfig"] = {"filters": [{"name": "f_nivel", "field": coluna(F, "Nível de risco"), "type": "Categorical", "filter": {"Version": 2,
    "From": [{"Name": "c", "Entity": F, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "Nível de risco"}}],
    "Values": [[{"Literal": {"Value": "'Alto'"}}], [{"Literal": {"Value": "'Crítico'"}}]]}}}]}}]}
paginas.append(pg)

# Ato 6 · Plano --------------------------------------------------------------------------------
pg = Pagina("ato6_plano", "Plano")
moldura(pg, "ato6_plano", filtros=False, manchete=("No cenário base, ações focadas se pagam;", "um programa amplo de carreira não se paga em nenhum cenário"),
        sub="Quanto valia agir em cada grupo em 2025. Custo da ação 20%/12%/8% do salário; chance de dar certo 20%/35%/50%.")
seletor(pg, "f_cenario", 1060, 64, 196, 46, "pyCenarios", "Cenário", "Cenário", sync=False, unico=True, padrao="Base")
barras(pg, "retorno", 24, 150, 610, 540, "barChart", ("pyCenarios", "Alavanca"), ("pyCenarios", "Retorno por R$ 1 investido"),
       "No cenário base, aliviar a sobrecarga devolve R$ 2,17 por real", "Retorno por R$ 1 investido · roxo: a ação se paga (≥ R$ 1)",
       cor_m=("pyCenarios", "Cor · Retorno"), ordem=("pyCenarios", "Retorno por R$ 1 investido", "Descending", True))
tabela(pg, "tab", 646, 150, 610, 300, [("pyCenarios", "Alavanca", "c", "Alavanca"), ("pyCenarios", "Saídas", "c", "Saídas"),
       ("pyCenarios", "Investimento", "a", "Investimento"), ("pyCenarios", "Economia", "a", "Economia"), ("pyCenarios", "Líquido", "a", "Líquido")],
       "As contas de cada alavanca", "R$ mi no cenário escolhido (sim)")
pg.texto("leitura", 646, 462, 610, 228, [[("Como ler", 12, ESC, True)],
         [("Investimento = salário anual das pessoas do grupo × custo da ação. Economia = custo de reposição das saídas do grupo × chance de a ação funcionar.", 9.5, SEC, False)],
         [("Focar em quem está nos extremos de carga custa pouco porque o grupo é pequeno (524 e 747 pessoas) e quase todos saem. Um programa para 3.621 pessoas de alto desempenho custa mais do que devolve.", 9.5, ESC, False)]],
         fundo="#FFFFFF", raio=10, borda=True, pad={"top": 12, "bottom": 8, "left": 14, "right": 12})
paginas.append(pg)

# Método ---------------------------------------------------------------------------------------
pg = Pagina("metodo", "Método")
moldura(pg, "metodo", filtros=False, manchete=("O que testamos, o que caiu", "e o que é simulado"))
pg.texto("base", 24, 128, 400, 562, [[("A base", 12, ESC, True)],
    [("HR_comma_sep (14.999 linhas) tinha 3.008 linhas duplicadas (20%). Removidas: ficam 11.991 pessoas e taxa de saída de 16,6% (era 23,8%).", 9.5, ESC, False)],
    [("É uma base sintética: 92% das saídas caem em três 'ilhas' de satisfação × avaliação, e 7 projetos, mais de 290 h ou satisfação ≤ 0,11 dão 100% de saída. Por isso o modelo acerta quase tudo (AUC ≈ 0,98).", 9.5, ESC, False)],
    [(" ", 6, ESC, False)], [("O que é simulado (sim)", 12, ESC, True)],
    [("Salários e custo de reposição; datas de admissão e saída (todas as saídas da base em 2025); tipo de saída; gestores (sorteados); 4.112 novos contratados de 2024–2025. A camada passou nos 6 critérios de realismo ao lado.", 9.5, ESC, False)],
    [(" ", 6, ESC, False)], [("Limites", 12, ESC, True)],
    [("Associação não é causa. O score mostra semelhança com quem saiu, não prevê o próximo ano. Turnover por gestor varia de 0% a 55%, mas é ruído (times sorteados, p = 0,25).", 9.5, ESC, False)]],
    fundo="#FFFFFF", raio=10, borda=True, pad={"top": 12, "bottom": 8, "left": 14, "right": 12})
tabela(pg, "desc", 436, 128, 410, 300, [("pyDescartadas", "Teste", "c", "Teste"), ("pyDescartadas", "Diferença (p.p.)", "c", "Dif. (p.p.)"),
       ("pyDescartadas", "IC inferior", "c", "IC inf."), ("pyDescartadas", "IC superior", "c", "IC sup.")],
       "Departamento quase não explica", "Diferença contra o resto, p.p., IC 95% · entre áreas, só Gestão e P&D fogem do zero", ordem=("pyDescartadas", "Diferença (p.p.)", "Ascending", False))
import csv as _csv
_real = list(_csv.DictReader(open(V2 / "dados" / "powerbi" / "pyRealismo.csv", encoding="utf-8")))
pg.texto("real", 858, 128, 398, 300, [[("A camada simulada passou nos 6 critérios", 12, ESC, True)], [("Teste de realismo e de aderência à narrativa (S1)", 9, SEC, False)], [(" ", 4, ESC, False)]]
         + [[("✓ ", 9.5, ROXO, True), (r["Critério"], 9, ESC, False), ("  " + r["Valor"].replace(".", ","), 9, ROXO_P, True)] for r in _real],
         fundo="#FFFFFF", raio=10, borda=True, pad={"top": 12, "bottom": 8, "left": 14, "right": 12})
tabela(pg, "mod", 436, 438, 410, 252, [("pyModelos", "Modelo", "c", "Modelo"), ("pyModelos", "AUC", "a", "AUC"),
       ("pyModelos", "Captura top 20%", "a", "Captura top 20%")], "Modelos no holdout de 25%", "Base sem duplicatas · captura = % das saídas nos 20% de maior score")
linha(pg, "cal", 858, 438, 398, 252, ("pyCalibracao", "Decil", "Decil"), [("pyCalibracao", "Previsto (decil)"), ("pyCalibracao", "Observado (decil)")],
      "O score está calibrado", "Previsto × observado por decil de score", [ROXO, CTX], legenda=True, rotulos_on=False, eixo_valor=True)
paginas.append(pg)

for p in paginas: p.gravar()
wjson(RP / "definition" / "pages" / "pages.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
      "pageOrder": [p.nome for p in paginas], "activePageName": "o_caso"})
print("ok:", len(paginas), "páginas,", sum(len(p.visuais) for p in paginas), "visuais,", len(TABELAS), "tabelas,", len(med), "medidas em fColaboradores")
