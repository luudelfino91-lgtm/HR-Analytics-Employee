"""A1 · Dá para confiar na base? Diagnóstico do gerador sintético."""
import numpy as np
import pandas as pd
from scipy import stats

from _base import OUT, Resumo, carregar

r = Resumo("A1")
d = carregar()
r("Linhas:", len(d), "| ativos:", int((d.left == 0).sum()), "| saídas:", int(d.left.sum()))
r("Nulos:", int(d.isna().sum().sum()))
r("Tempo de casa: mín", d.time_spend_company.min(), "máx", d.time_spend_company.max(),
  "| valores:", sorted(d.time_spend_company.unique()))

# Regras quase determinísticas
regras = []
for col, val in [("number_project", 7), ("time_spend_company", 7), ("time_spend_company", 8),
                 ("time_spend_company", 10), ("time_spend_company", 2)]:
    s = d[d[col] == val]
    regras.append({"regra": f"{col} = {val}", "n": len(s), "taxa_saida_%": 100 * s.left.mean()})
s = d[d.average_montly_hours >= 290]
regras.append({"regra": "horas >= 290", "n": len(s), "taxa_saida_%": 100 * s.left.mean()})
s = d[d.satisfaction_level <= 0.11]
regras.append({"regra": "satisfação <= 0,11", "n": len(s), "taxa_saida_%": 100 * s.left.mean()})
regras = pd.DataFrame(regras)
r("\nRegras quase fixas:\n" + regras.round(1).to_string(index=False))

# Distribuições: quem saiu concentra-se em ilhas? (teste de uniformidade das variáveis contínuas entre ativos)
for col in ["satisfaction_level", "last_evaluation", "average_montly_hours"]:
    at = d.loc[d.left == 0, col]
    u = (at - at.min()) / (at.max() - at.min())
    ks = stats.kstest(u, "uniform")
    r(f"KS uniforme · {col} (ativos): D={ks.statistic:.3f}")

# Ilhas de quem saiu: quantas saídas caem em 3 retângulos de satisfação × avaliação
sai = d[d.left == 1]
ilhas = {
    "burnout (sat<=0,11, aval>=0,77)": (sai.satisfaction_level <= 0.11) & (sai.last_evaluation >= 0.77),
    "desengajado (0,36<=sat<=0,46, 0,45<=aval<=0,57)": sai.satisfaction_level.between(0.36, 0.46) & sai.last_evaluation.between(0.45, 0.57),
    "disputado (sat>=0,72, aval>=0,76)": (sai.satisfaction_level >= 0.72) & (sai.last_evaluation >= 0.76),
}
tot = 0
for k, m in ilhas.items():
    tot += m.sum()
    r(f"Ilha {k}: {m.sum()} saídas ({100*m.mean():.1f}%)")
r(f"Saídas dentro das 3 ilhas: {100*tot/len(sai):.1f}%")
regras.to_csv(OUT / "py_regras_base.csv", index=False)
r.salvar()
