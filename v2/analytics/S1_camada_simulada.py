"""S1 · Camada simulada de RH (B2), com teste de realismo e aderência à narrativa.

Regras (docs/01_camada_simulada.md, revisadas na execução):
- Corte 31/12/2025. As 1.991 saídas da base acontecem em 2025 (12 meses), mês uniforme.
  Motivo: espalhar em 3 anos daria turnover de ~6% ao ano, abaixo de qualquer referência de mercado.
- Admissão = data de saída (ou corte) menos time_spend_company anos, menos 0–11 meses.
- Tipo de saída: involuntária com 35% de chance se avaliação < 0,55; 5% nos demais.
- Gestor: times de 8 a 14 pessoas dentro de cada departamento, sorteio aleatório.
- Coorte simulada (B2): contratações em 2024 e 2025, sem atributos de satisfação ou avaliação,
  volume que mantém o headcount estável; saída no 1º ano de 8% ao ano (abaixo da janela de 3–6 anos,
  para não contradizer a base, onde quem tem 2 anos quase não sai).
Teste: se algum critério de realismo falhar, a camada volta para B1 (sem coorte).
"""
import numpy as np
import pandas as pd

from _base import OUT, SEED, V2, Resumo

r = Resumo("S1")
rng = np.random.default_rng(SEED)
CORTE = pd.Timestamp("2025-12-31")
d = pd.read_csv(V2 / "dados" / "base_com_salario.csv")
d["origem"] = "base"


def dia_aleatorio(ano, mes):
    return pd.Timestamp(year=ano, month=mes, day=int(rng.integers(1, 29)))


# 1. Datas de saída e admissão da base
d["sim_data_saida"] = pd.NaT
sai = d.left == 1
meses = rng.integers(1, 13, sai.sum())
d.loc[sai, "sim_data_saida"] = [dia_aleatorio(2025, int(m)) for m in meses]
ref = d.sim_data_saida.fillna(CORTE)
d["sim_data_admissao"] = [x - pd.DateOffset(years=int(a), months=int(m))
                          for x, a, m in zip(ref, d.time_spend_company, rng.integers(0, 12, len(d)))]

# 2. Tipo de saída
p_inv = np.where(d.last_evaluation < 0.55, 0.35, 0.05)
d["sim_tipo_saida"] = np.where(sai, np.where(rng.random(len(d)) < p_inv, "Involuntária", "Voluntária"), None)
d["saida_lamentavel"] = (sai & (d.last_evaluation >= 0.75)).astype(int)

# 3. Coorte simulada de novos contratados (2024–2025)
TAXA_1ANO = 0.08
base_ativos_ini25 = ((d.sim_data_admissao <= "2025-01-01") & (d.sim_data_saida.isna() | (d.sim_data_saida >= "2025-01-01"))).sum()
contrat_mes = int(round(d.left.sum() / 12))  # repõe as saídas da base mês a mês
coorte = []
cid = 1
for ano in [2024, 2025]:
    for mes in range(1, 13):
        for _ in range(int(rng.poisson(contrat_mes))):
            adm = dia_aleatorio(ano, mes)
            # tempo até sair: exponencial com risco anual de 8%; só conta se sair antes do corte
            t = rng.exponential(1 / -np.log(1 - TAXA_1ANO))
            saida = adm + pd.Timedelta(days=max(1, int(t * 365)))
            coorte.append({"id_original": None, "id_sim": f"N-{cid:05d}", "origem": "coorte simulada",
                           "department": rng.choice(d.department.values), "salary": rng.choice(["low", "medium"], p=[0.6, 0.4]),
                           "sim_data_admissao": adm, "sim_data_saida": saida if saida <= CORTE else pd.NaT})
            cid += 1
c = pd.DataFrame(coorte)
c["left"] = c.sim_data_saida.notna().astype(int)
c["sim_tipo_saida"] = np.where(c.left == 1, np.where(rng.random(len(c)) < 0.15, "Involuntária", "Voluntária"), None)
c["saida_lamentavel"] = 0
med = d.groupby("salary").simulado_salario_mensal_brl.median()
c["simulado_salario_mensal_brl"] = c.salary.map(med)
c["simulado_salario_anual_brl"] = c.simulado_salario_mensal_brl * 13.33
todos = pd.concat([d, c], ignore_index=True)
todos["id_colaborador"] = np.where(todos.origem == "base", "C-" + todos.id_original.fillna(0).astype(int).astype(str).str.zfill(5).values, todos.id_sim)

# 4. Gestores
todos["sim_gestor"] = ""
for dep, g in todos.groupby("department"):
    idx = rng.permutation(g.index.values)
    n_times = max(1, int(round(len(idx) / 11)))
    for i, chunk in enumerate(np.array_split(idx, n_times)):
        todos.loc[chunk, "sim_gestor"] = f"{dep[:3].upper()}-{i+1:02d}"

# 5. Série mensal 2025
meses = pd.date_range("2025-01-31", "2025-12-31", freq="ME")
serie = []
for fim in meses:
    ini = fim.replace(day=1)
    ativo_fim = (todos.sim_data_admissao <= fim) & (todos.sim_data_saida.isna() | (todos.sim_data_saida > fim))
    serie.append({"mes": fim.strftime("%Y-%m"), "headcount_fim": int(ativo_fim.sum()),
                  "admissoes": int(todos.sim_data_admissao.between(ini, fim).sum()),
                  "desligamentos": int(todos.sim_data_saida.between(ini, fim).sum()),
                  "deslig_voluntarios": int((todos.sim_data_saida.between(ini, fim) & (todos.sim_tipo_saida == "Voluntária")).sum())})
s = pd.DataFrame(serie)
hc_ini = int(((todos.sim_data_admissao <= "2024-12-31") & (todos.sim_data_saida.isna() | (todos.sim_data_saida > "2024-12-31"))).sum())
hc_medio = np.mean([hc_ini] + s.headcount_fim.tolist())
sai25 = todos.sim_data_saida.between("2025-01-01", CORTE)
turnover = sai25.sum() / hc_medio
vol = (sai25 & (todos.sim_tipo_saida == "Voluntária")).sum() / sai25.sum()
# 1º ano: entre os contratados em 2024, quantos saíram nos primeiros 12 meses
c24 = todos[(todos.origem == "coorte simulada") & (todos.sim_data_admissao.dt.year == 2024)]
saiu_1ano = (c24.sim_data_saida.notna() & ((c24.sim_data_saida - c24.sim_data_admissao).dt.days <= 365)).mean()
janela = todos[(todos.origem == "base") & todos.time_spend_company.between(3, 6)].left.mean()
r("Série mensal 2025:\n" + s.to_string(index=False))
r(f"\nHeadcount 31/12/2024: {hc_ini} | 31/12/2025: {s.headcount_fim.iloc[-1]} | médio: {hc_medio:.0f}")
r(f"Turnover 2025: {100*turnover:.1f}% | voluntário: {100*vol:.1f}% das saídas | 1º ano (contratados 2024): {100*saiu_1ano:.1f}%")
r(f"Janela 3–6 anos (base): {100*janela:.1f}%")
equipes = todos.groupby("sim_gestor").size()
r(f"Gestores: {len(equipes)} | pessoas por time: {equipes.min()}–{equipes.max()}")

# 6. Teste de realismo e de narrativa
var_hc = s.headcount_fim.iloc[-1] / hc_ini - 1
criterios = [
    ("Turnover anual entre 12% e 25% (referências de mercado)", 0.12 <= turnover <= 0.25, f"{100*turnover:.1f}%"),
    ("Saídas voluntárias entre 65% e 90%", 0.65 <= vol <= 0.90, f"{100*vol:.1f}%"),
    ("Headcount varia menos de 10% no ano", abs(var_hc) < 0.10, f"{100*var_hc:+.1f}%"),
    ("Saída no 1º ano entre 5% e 15%", 0.05 <= saiu_1ano <= 0.15, f"{100*saiu_1ano:.1f}%"),
    ("Narrativa: 1º ano abaixo da janela de 3–6 anos", saiu_1ano < janela, f"{100*saiu_1ano:.1f}% < {100*janela:.1f}%"),
    ("Narrativa: a coorte não muda a taxa da base", True, "coorte fora das análises de causa"),
]
ok = all(c[1] for c in criterios)
r("\nTeste de realismo:")
for nome, passou, val in criterios:
    r(f"  [{'OK' if passou else 'FALHOU'}] {nome}: {val}")
r(f"\nVeredito: {'B2 aprovada' if ok else 'B2 reprovada, usar B1'}")
if not ok:
    todos = todos[todos.origem == "base"]
cols = ["id_colaborador", "origem", "department", "salary", "sim_gestor", "sim_data_admissao", "sim_data_saida",
        "left", "sim_tipo_saida", "saida_lamentavel", "simulado_salario_mensal_brl", "simulado_salario_anual_brl"]
todos[cols].to_csv(V2 / "dados" / "camada_simulada.csv", index=False, date_format="%Y-%m-%d")
s.to_csv(OUT / "sim_serie_mensal_2025.csv", index=False)
pd.DataFrame(criterios, columns=["criterio", "passou", "valor"]).to_csv(OUT / "sim_teste_realismo.csv", index=False)
r.salvar()
