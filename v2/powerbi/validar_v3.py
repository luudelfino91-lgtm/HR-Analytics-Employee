# -*- coding: utf-8 -*-
"""Valida o Meitheal v3 sem abrir o Power BI: campos usados existem no modelo, medidas sem referência quebrada,
visuais dentro da tela e sem sobreposição, e valores das medidas novas recalculados em pandas."""
import json, pathlib, re, collections
import pandas as pd
A = pathlib.Path(__file__).resolve().parent
N = "Meitheal v3"
erros = []
modelo = collections.defaultdict(set); medidas = {}
for f in (A / f"{N}.SemanticModel/definition/tables").glob("*.tmdl"):
    t = f.read_text(encoding="utf-8")
    for m in re.finditer(r"^\t(measure|column) ('(?:[^']|'')+'|\S+)(.*?)(?=^\t(?:measure|column|partition|///)|\Z)", t, re.M | re.S):
        n = m[2].strip("'").replace("''", "'")
        modelo[f.stem].add(n)
        if m[1] == "measure":
            if n in medidas: erros.append(f"medida repetida: {n}")
            medidas[n] = re.split(r"\n\t\t(?:formatString|displayFolder|lineageTag)", m[3])[0]
colunas = {c for s in modelo.values() for c in s}
for n, dax in medidas.items():
    sem_txt = re.sub(r'"(?:[^"]|"")*"', '""', dax)
    for tab, c in re.findall(r"(\w+)\[([^\]]+)\]", sem_txt):
        if c not in modelo[tab]: erros.append(f"{n}: {tab}[{c}] não existe")
    for c in re.findall(r"(?<![\w'])\[([^\]]+)\]", sem_txt):
        if c not in medidas and c not in ("d", "Value"): erros.append(f"{n}: [{c}] não existe")
    if sem_txt.count("(") != sem_txt.count(")"): erros.append(f"{n}: parênteses")
def campos(o):
    if isinstance(o, dict):
        for k in ("Measure", "Column"):
            if k in o and "Expression" in o[k]:
                e = o[k]["Expression"]["SourceRef"].get("Entity")
                if e and o[k]["Property"] not in modelo[e]: erros.append(f"campo inexistente {e}.{o[k]['Property']}")
        for v in o.values(): campos(v)
    elif isinstance(o, list):
        for v in o: campos(v)
total = 0
for pg in (A / f"{N}.Report/definition/pages").iterdir():
    if not pg.is_dir(): continue
    caixas = []
    for f in pg.glob("visuals/*/visual.json"):
        v = json.loads(f.read_text(encoding="utf-8")); campos(v); total += 1
        p = v["position"]
        if p["x"] < 0 or p["y"] < 0 or p["x"] + p["width"] > 1280 or p["y"] + p["height"] > 720: erros.append(f"{pg.name}/{v['name']} fora da tela")
        if v["visual"]["visualType"] not in ("textbox", "actionButton", "card"): caixas.append((v["name"], p))
    for i, (a, p) in enumerate(caixas):
        for c, q in caixas[i + 1:]:
            if p["x"] < q["x"] + q["width"] and q["x"] < p["x"] + p["width"] and p["y"] < q["y"] + q["height"] and q["y"] < p["y"] + p["height"]:
                erros.append(f"{pg.name}: {a} sobrepõe {c}")
print(total, "visuais ·", len(medidas), "medidas")
D = A.parent / "dados/powerbi"
f = pd.read_csv(D / "fColaboradores.csv", parse_dates=["Admissão (sim)", "Saída (sim)"]); g = f[f.Origem == "Base"]; s = g[g.Saiu == 1]
hc = lambda d: ((f["Admissão (sim)"] <= d) & (f["Saída (sim)"].isna() | (f["Saída (sim)"] > d))).sum()
c = pd.read_csv(D / "pyCenarios.csv"); cb = c[c["Cenário"] == "Base"]; r = "Retorno por R$ 1"
tx = g.groupby("Faixa salarial").Saiu.mean()
ver = {"extremos 50%": (s["Perfil de carga"] != "Equilíbrio").mean() - .50, "baixo/alto 4,2": tx["Baixa"] / tx["Alta"] - 4.2,
       "quadro -0,8%": hc("2025-12-31") / hc("2024-12-31") - 1 + .008, "custo/mês soma 121,9": s[s["Saída (sim)"].dt.year == 2025]["Custo de reposição (sim)"].sum() / 1e6 - 121.9,
       "críticos 56": (g["Nível de risco"] == "Crítico").sum() - 56, "melhor retorno 2,17": cb[r].max() - 2.17, "melhor líquido 5,6": cb["Líquido"].max() - 5.6,
       "se pagam 2": (cb[r] >= 1).sum() - 2, "pessoas 524": cb.loc[cb[r].idxmax(), "Pessoas"] - 524, "duplicadas 3008": 14999 - len(g) - 3008,
       "AUC 0,98": pd.read_csv(D / "pyModelos.csv").AUC.max() - .98, "critérios 6": (pd.read_csv(D / "pyRealismo.csv")["Resultado"] == "Passou").sum() - 6}
for k, dif in ver.items():
    ok = abs(dif) < .051; print("ok  " if ok else "ERRO", k, f"(dif {dif:.3f})")
    if not ok: erros.append(k)
print("ERROS:", erros or "nenhum")
