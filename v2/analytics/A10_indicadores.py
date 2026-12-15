"""A10 · Quantos somos e quanto saímos? Indicadores de mercado em 2025 (camada simulada).
Valores esperados para conferir as medidas DAX."""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

from _base import OUT, V2, Resumo

r = Resumo("A10")
t = pd.read_csv(V2 / "dados" / "camada_simulada.csv", parse_dates=["sim_data_admissao", "sim_data_saida"])
s = pd.read_csv(OUT / "sim_serie_mensal_2025.csv")
fim24 = pd.Timestamp("2024-12-31")
ativo = lambda dt: (t.sim_data_admissao <= dt) & (t.sim_data_saida.isna() | (t.sim_data_saida > dt))
hc_ini = ativo(fim24).sum()
hc_med = np.mean([hc_ini] + s.headcount_fim.tolist())
sai = t.sim_data_saida.between("2025-01-01", "2025-12-31")
k = {
    "Headcount 31/12/2025": s.headcount_fim.iloc[-1],
    "Headcount médio 2025": hc_med,
    "Admissões 2025": s.admissoes.sum(),
    "Desligamentos 2025": sai.sum(),
    "Turnover 2025 %": 100 * sai.sum() / hc_med,
    "Turnover voluntário %": 100 * (sai & (t.sim_tipo_saida == "Voluntária")).sum() / hc_med,
    "Turnover involuntário %": 100 * (sai & (t.sim_tipo_saida == "Involuntária")).sum() / hc_med,
    "Turnover lamentável %": 100 * (sai & (t.saida_lamentavel == 1)).sum() / hc_med,
    "Saídas lamentáveis": int((sai & (t.saida_lamentavel == 1)).sum()),
}
c24 = t[(t.origem == "coorte simulada") & (t.sim_data_admissao.dt.year == 2024)]
k["Saída no 1º ano % (contratados 2024)"] = 100 * (c24.sim_data_saida.notna() & ((c24.sim_data_saida - c24.sim_data_admissao).dt.days <= 365)).mean()
k = pd.Series(k)
r("Indicadores 2025:\n" + k.round(1).to_string())

# Por departamento (turnover sobre headcount médio aproximado pela média de início e fim)
dep = t.assign(sai=sai, ini=ativo(fim24), fim=ativo(pd.Timestamp("2025-12-31"))).groupby("department").agg(
    saidas=("sai", "sum"), hc_ini=("ini", "sum"), hc_fim=("fim", "sum"))
dep["turnover_%"] = 100 * dep.saidas / ((dep.hc_ini + dep.hc_fim) / 2)
r("\nPor departamento:\n" + dep.round(1).sort_values("turnover_%").to_string())

# Por gestor: diferença real ou ruído?
g = t.assign(sai=sai).groupby("sim_gestor").agg(n=("sai", "size"), saidas=("sai", "sum"))
chi2, p, *_ = chi2_contingency(np.c_[g.saidas, g.n - g.saidas])
r(f"\nGestores: {len(g)} | turnover por gestor de {100*(g.saidas/g.n).min():.0f}% a {100*(g.saidas/g.n).max():.0f}% | qui-quadrado p = {p:.2f} (ruído se p > 0,05)")
k.to_csv(OUT / "py_kpis_2025.csv", header=["valor"])
dep.to_csv(OUT / "py_turnover_departamento.csv")
r.salvar()
