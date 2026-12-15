"""A9 · O que não explica? Diferenças com IC 95% (bruto)."""
import pandas as pd

from _base import OUT, Resumo, carregar, diff_ic, por_grupo

r = Resumo("A9")
d = carregar()
dep = por_grupo(d, "department").sort_values("taxa_%")
r("Departamento:\n" + dep.round(1).to_string(index=False))
r(f"Amplitude entre departamentos: {dep['taxa_%'].max()-dep['taxa_%'].min():.1f} p.p.")
lin = []
for dpt in d.department.unique():
    a, b = d[d.department == dpt], d[d.department != dpt]
    v = diff_ic(a, b)
    lin.append({"teste": f"Depto {dpt} vs resto", "dif_pp": v[0], "ic_inf": v[1], "ic_sup": v[2]})
a, b = d[d.Work_accident == 1], d[d.Work_accident == 0]
v = diff_ic(a, b); lin.append({"teste": "Acidente vs sem", "dif_pp": v[0], "ic_inf": v[1], "ic_sup": v[2]})
a, b = d[d.promotion_last_5years == 1], d[d.promotion_last_5years == 0]
v = diff_ic(a, b); lin.append({"teste": "Promovido vs não", "dif_pp": v[0], "ic_inf": v[1], "ic_sup": v[2]})
t = pd.DataFrame(lin)
r("\nDiferenças (p.p., IC 95%):\n" + t.round(1).to_string(index=False))
t.to_csv(OUT / "py_descartadas.csv", index=False)
r.salvar()
