"""A2 · Quando o colaborador sai? Risco por ano de casa e curva de permanência."""
import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter
from scipy.stats import chi2_contingency

from _base import OUT, Resumo, carregar, por_grupo

r = Resumo("A2")
d = carregar()
t = por_grupo(d, "time_spend_company")
r("Taxa de saída por ano de casa (IC 95%):\n" + t.round(1).to_string(index=False))

# Hazard discreto: entre quem chegou ao ano k, quantos saíram com k anos
h = []
for k in sorted(d.time_spend_company.unique()):
    em_risco = (d.time_spend_company >= k).sum()
    saidas = ((d.time_spend_company == k) & (d.left == 1)).sum()
    h.append({"ano": k, "em_risco": em_risco, "saidas": saidas, "hazard_%": 100 * saidas / em_risco})
h = pd.DataFrame(h)
kmf = KaplanMeierFitter().fit(d.time_spend_company, d.left)
h["sobrevivencia_%"] = [100 * kmf.predict(k) for k in h.ano]
r("\nHazard e permanência (KM, ativos censurados no tempo atual):\n" + h.round(1).to_string(index=False))

# V de Cramér com anos agrupados como na v1 (7+)
g = d.time_spend_company.clip(upper=7)
tab = pd.crosstab(g, d.left)
chi2 = chi2_contingency(tab, correction=False)[0]
r(f"\nV de Cramér, anos 2..6 e 7+: {np.sqrt(chi2/len(d)):.3f}")
jan = d.time_spend_company.between(3, 6)
r(f"Janela 3–6 anos: {100*jan.mean():.1f}% da base, {100*d[jan].left.sum()/d.left.sum():.1f}% das saídas, taxa {100*d[jan].left.mean():.1f}% contra {100*d[~jan].left.mean():.1f}% fora")
pd.merge(t, h, left_on="time_spend_company", right_on="ano").to_csv(OUT / "py_tempo_de_casa.csv", index=False)
r.salvar()
