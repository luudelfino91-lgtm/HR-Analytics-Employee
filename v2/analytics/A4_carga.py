"""A4 · Por que sai (carga)? Projetos × horas: sobrecarga e subutilização."""
import numpy as np
import pandas as pd

from _base import OUT, Resumo, carregar, por_grupo

r = Resumo("A4")
d = carregar()
r("Por número de projetos:\n" + por_grupo(d, "number_project").round(1).to_string(index=False))
d["faixa_horas"] = pd.cut(d.average_montly_hours, [95, 130, 160, 190, 220, 250, 280, 311],
                          labels=["96–130", "131–160", "161–190", "191–220", "221–250", "251–280", "281–310"])
fh = por_grupo(d, "faixa_horas")
r("\nPor faixa de horas mensais:\n" + fh.round(1).to_string(index=False))
d["perfil_carga"] = np.select(
    [(d.average_montly_hours >= 250) & (d.number_project >= 6),
     (d.average_montly_hours < 150) & (d.number_project <= 2)],
    ["Sobrecarga", "Subutilização"], "Equilíbrio")
pc = por_grupo(d, "perfil_carga")
pc["pct_das_saidas"] = 100 * pc.saidas / d.left.sum()
r("\nPerfis de carga:\n" + pc.round(1).to_string(index=False))
r(f"\nTeto: ninguém acima de 287 h ficou? ativos com horas > 287: {((d.average_montly_hours>287)&(d.left==0)).sum()}")
fh.to_csv(OUT / "py_faixa_horas.csv", index=False)
pc.to_csv(OUT / "py_perfil_carga.csv", index=False)
r.salvar()
