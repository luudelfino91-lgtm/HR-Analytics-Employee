"""A3 · Quem sai? Saída lamentável e estrela insatisfeita, com sensibilidade do corte."""
import pandas as pd

from _base import OUT, Resumo, carregar, diff_ic, taxa

r = Resumo("A3")
d = carregar()
base = d.left.mean() * 100
sai = d[d.left == 1]
linhas = []
for corte in [0.70, 0.75, 0.80]:
    alto = d.last_evaluation >= corte
    lam = sai.last_evaluation >= corte
    linhas.append({"corte_avaliacao": corte, "pct_base_alto_desempenho": 100 * alto.mean(),
                   "saidas_lamentaveis": int(lam.sum()), "pct_das_saidas": 100 * lam.mean(),
                   "taxa_saida_alto_desempenho_%": 100 * d[alto].left.mean()})
lam = pd.DataFrame(linhas)
r(f"Taxa de saída da base: {base:.1f}%")
r("Saída lamentável por corte de avaliação:\n" + lam.round(2).to_string(index=False))

est = d[(d.last_evaluation >= 0.75) & (d.satisfaction_level <= 0.25)]
t = taxa(est)
r(f"\nEstrela insatisfeita (aval >= 0,75 e sat <= 0,25): n={t.n:.0f}, saída {t['taxa_%']:.1f}% (IC {t['ic_inf_%']:.1f}–{t['ic_sup_%']:.1f}), {t['taxa_%']/base:.2f}x a base")
dif = diff_ic(est, d.drop(est.index))
r(f"Diferença contra o resto: {dif[0]:.1f} p.p. (IC {dif[1]:.1f} a {dif[2]:.1f})")

# Quem sai: satisfação e avaliação médias
r("\nMédias por situação:\n" + d.groupby("left")[["satisfaction_level", "last_evaluation", "number_project",
   "average_montly_hours", "time_spend_company"]].mean().round(3).to_string())
lam.to_csv(OUT / "py_saida_lamentavel.csv", index=False)
r.salvar()
