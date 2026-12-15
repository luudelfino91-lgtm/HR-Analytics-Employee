"""A8 · Quanto custa? Custo de reposição sobre o salário simulado da v1 (BRL), 3 cenários."""
import pandas as pd

from _base import OUT, V2, Resumo, carregar

r = Resumo("A8")
d = carregar()
sal = pd.read_csv(V2.parent / "data" / "HR_comma_sep_com_salario.csv")
sal["id_original"] = sal.id_colaborador.str[2:].astype(int)
d = d.merge(sal[["id_original", "simulado_salario_mensal_brl", "simulado_salario_anual_brl", "simulado_pct_custo_reposicao"]],
            on="id_original", how="left")
assert d.simulado_salario_anual_brl.notna().all()
r("Salário mensal simulado por faixa (mediana, R$):\n" + d.groupby("salary").simulado_salario_mensal_brl.median().round(0).to_string())
r("% de reposição da v1 por faixa (média):\n" + d.groupby("salary").simulado_pct_custo_reposicao.mean().round(2).to_string())
sai = d[d.left == 1]
cen = {"Conservador (50% do salário anual)": 0.5 * sai.simulado_salario_anual_brl,
       "Base (benchmark da v1, 50%–170% por faixa)": sai.simulado_salario_anual_brl * sai.simulado_pct_custo_reposicao,
       "Alto (100% do salário anual)": 1.0 * sai.simulado_salario_anual_brl}
lin = [{"cenario": k, "custo_total_R$_mi": v.sum() / 1e6, "custo_medio_por_saida_R$": v.mean()} for k, v in cen.items()]
t = pd.DataFrame(lin)
r("\nCusto das 1.991 saídas da base:\n" + t.round(2).to_string(index=False))
folha = d.simulado_salario_anual_brl.sum()
r(f"Folha anual simulada (11.991 pessoas): R$ {folha/1e6:.1f} mi | ativos: R$ {d[d.left==0].simulado_salario_anual_brl.sum()/1e6:.1f} mi")
sai = sai.assign(custo_base=cen["Base (benchmark da v1, 50%–170% por faixa)"])
pf = pd.read_csv(OUT / "py_perfil_saida.csv")
sai = sai.merge(pf, on="id_original")
g = sai.groupby("perfil_saida").custo_base.agg(["count", "sum"])
g["pct_custo"] = 100 * g["sum"] / g["sum"].sum()
g["sum"] = g["sum"] / 1e6
r("\nCusto (base) por perfil de saída (R$ mi):\n" + g.round(2).to_string())
lam = sai.last_evaluation >= 0.75
r(f"Saídas lamentáveis: {lam.sum()} ({100*lam.mean():.1f}%), {100*sai[lam].custo_base.sum()/sai.custo_base.sum():.1f}% do custo")
t.to_csv(OUT / "py_custo_cenarios.csv", index=False)
d.to_csv(V2 / "dados" / "base_com_salario.csv", index=False)
r.salvar()
