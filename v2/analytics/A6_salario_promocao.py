"""A6 · Salário e promoção seguram gente? Efeito controlado por carga, satisfação e tempo de casa."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from _base import OUT, Resumo, carregar, por_grupo

r = Resumo("A6")
d = carregar()
r("Por faixa salarial:\n" + por_grupo(d, "salary").round(1).to_string(index=False))
r("\nPor promoção nos últimos 5 anos:\n" + por_grupo(d, "promotion_last_5years").round(1).to_string(index=False))
d["carga"] = np.select([(d.average_montly_hours >= 250) & (d.number_project >= 6),
                        (d.average_montly_hours < 150) & (d.number_project <= 2)], ["sobre", "sub"], "equil")
d["anos"] = d.time_spend_company.clip(upper=7).astype(str)
m = smf.logit("left ~ C(salary, Treatment('low')) + promotion_last_5years + satisfaction_level + C(carga, Treatment('equil')) + C(anos) + Work_accident",
              data=d).fit(disp=0)
orr = pd.DataFrame({"OR": np.exp(m.params), "ic_inf": np.exp(m.conf_int()[0]), "ic_sup": np.exp(m.conf_int()[1]), "p": m.pvalues})
r("\nRegressão logística (razão de chances, IC 95%):\n" + orr.round(3).to_string())
r(f"Pseudo R²: {m.prsquared:.3f}")
orr.to_csv(OUT / "py_logit_controlado.csv")

# Barreira de saída (H5 v1 refeita): alto risco de perfil e salário
alto = (d.satisfaction_level <= 0.45) & ((d.carga != "equil") | d.time_spend_company.between(3, 6))
r("\nPerfil de alto risco (sat <= 0,45 e carga fora do equilíbrio ou 3–6 anos), por salário:\n" +
  por_grupo(d[alto], "salary").round(1).to_string(index=False))
r.salvar()
