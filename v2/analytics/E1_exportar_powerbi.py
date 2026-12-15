"""E1 · Exporta as tabelas que o Power BI lê (v2/dados/powerbi/). Depende de A5, A7, A8, S1 e A10–A11 já rodados.
Uma linha por colaborador (base sem duplicatas + coorte simulada). Nomes de colunas em português."""
import numpy as np
import pandas as pd

from _base import OUT, V2

PBI = V2 / "dados" / "powerbi"
PBI.mkdir(parents=True, exist_ok=True)

DEP = {"sales": "Vendas", "technical": "Técnico", "support": "Suporte", "IT": "TI", "RandD": "P&D", "product_mng": "Produto",
       "marketing": "Marketing", "accounting": "Contabilidade", "hr": "RH", "management": "Gestão"}
SAL = {"low": ("Baixa", 1), "medium": ("Média", 2), "high": ("Alta", 3)}

cam = pd.read_csv(V2 / "dados" / "camada_simulada.csv")
base = pd.read_csv(V2 / "dados" / "base_com_salario.csv")
base["id_colaborador"] = "C-" + base.id_original.astype(str).str.zfill(5)
score = pd.read_csv(OUT / "py_score.csv")
perfil = pd.read_csv(OUT / "py_perfil_saida.csv")
base = base.merge(score[["id_original", "score"]], on="id_original").merge(perfil, on="id_original", how="left")
base["custo_reposicao"] = base.simulado_salario_anual_brl * base.simulado_pct_custo_reposicao
attrs = base[["id_colaborador", "satisfaction_level", "last_evaluation", "number_project", "average_montly_hours",
              "time_spend_company", "Work_accident", "promotion_last_5years", "score", "perfil_saida", "custo_reposicao"]]
f = cam.merge(attrs, on="id_colaborador", how="left")
assert len(f[f.origem == "base"]) == 11991 and f[f.origem == "base"].satisfaction_level.notna().all()

out = pd.DataFrame({
    "ID": f.id_colaborador,
    "Origem": np.where(f.origem == "base", "Base", "Novo contratado (sim)"),
    "Departamento": f.department.map(DEP),
    "Faixa salarial": f.salary.map(lambda s: SAL[s][0]),
    "Ordem faixa salarial": f.salary.map(lambda s: SAL[s][1]),
    "Gestor (sim)": f.sim_gestor,
    "Admissão (sim)": f.sim_data_admissao,
    "Saída (sim)": f.sim_data_saida,
    "Saiu": f.left.astype(int),
    "Tipo de saída (sim)": f.sim_tipo_saida.fillna(""),
    "Saída lamentável": f.saida_lamentavel.astype(int),
    "Satisfação": f.satisfaction_level,
    "Avaliação": f.last_evaluation,
    "Projetos": f.number_project,
    "Horas mensais": f.average_montly_hours,
    "Anos de casa": f.time_spend_company,
    "Acidente": f.Work_accident,
    "Promovido 5 anos": f.promotion_last_5years,
    "Score de risco": f.score,
    "Perfil de saída": f.perfil_saida.fillna(""),
    "Salário anual (sim)": f.simulado_salario_anual_brl.round(2),
    "Custo de reposição (sim)": f.custo_reposicao.round(2),
})
b = out.Origem == "Base"
# Faixas e grupos (só para a base)
hb = [95, 130, 160, 190, 220, 250, 280, 311]
hl = ["96–130 h", "131–160 h", "161–190 h", "191–220 h", "221–250 h", "251–280 h", "281–310 h"]
out["Faixa de horas"] = pd.cut(out["Horas mensais"], hb, labels=hl).astype(object).where(b, "")
out["Ordem faixa de horas"] = pd.cut(out["Horas mensais"], hb, labels=False).fillna(-1).astype(int) + 1
out["Anos de casa (grupo)"] = np.where(b, out["Anos de casa"].clip(upper=7).fillna(0).astype(int).astype(str).replace("7", "7+"), "")
out["Ordem anos de casa"] = out["Anos de casa"].clip(upper=7).fillna(0).astype(int)
carga = np.select([(out["Horas mensais"] >= 250) & (out.Projetos >= 6), (out["Horas mensais"] < 150) & (out.Projetos <= 2)],
                  ["Sobrecarga", "Subutilização"], "Equilíbrio")
out["Perfil de carga"] = np.where(b, carga, "")
out["Desempenho"] = np.where(~b, "", np.where(out["Avaliação"] >= 0.75, "Alto (≥ 0,75)", "Abaixo de 0,75"))
out["Situação"] = np.where(out.Saiu == 1, "Saiu", "Ativo")
nivel = pd.cut(out["Score de risco"], [-0.01, 0.05, 0.2, 0.5, 1.01], labels=["Baixo", "Moderado", "Alto", "Crítico"]).astype(object)
out["Nível de risco"] = np.where(b & (out.Saiu == 0), nivel, "")
out["Ordem nível de risco"] = out["Nível de risco"].map({"Baixo": 1, "Moderado": 2, "Alto": 3, "Crítico": 4}).fillna(0).astype(int)
for c_ in ["Projetos", "Horas mensais", "Anos de casa", "Acidente", "Promovido 5 anos"]:
    out[c_] = out[c_].astype("Int64")
out["Gestor (sim)"] = out.Departamento.str[:3].str.upper().str.replace("&", "") + "-" + out["Gestor (sim)"].str.split("-").str[1]
out.to_csv(PBI / "fColaboradores.csv", index=False, encoding="utf-8")

# Tabelas auxiliares do Python
pd.read_csv(OUT / "py_cenarios.csv").rename(columns={
    "alavanca": "Alavanca", "cenario": "Cenário", "pessoas": "Pessoas", "saidas_2025": "Saídas", "investimento_R$_mi": "Investimento",
    "economia_R$_mi": "Economia", "liquido_R$_mi": "Líquido", "retorno_por_R$1": "Retorno por R$ 1"}).to_csv(PBI / "pyCenarios.csv", index=False)
d = pd.read_csv(OUT / "py_descartadas.csv")
d["teste"] = d.teste.str.replace("Depto ", "").str.replace(" vs resto", " vs. demais")
for k, v in DEP.items():
    d["teste"] = d.teste.str.replace(rf"^{k} ", v + " ", regex=True)
d.rename(columns={"teste": "Teste", "dif_pp": "Diferença (p.p.)", "ic_inf": "IC inferior", "ic_sup": "IC superior"}).to_csv(PBI / "pyDescartadas.csv", index=False)
c = pd.read_csv(OUT / "py_calibracao.csv")
c.insert(0, "Decil", range(1, len(c) + 1))
c.rename(columns={"previsto_%": "Previsto", "observado_%": "Observado"}).assign(Previsto=lambda x: x.Previsto / 100, Observado=lambda x: x.Observado / 100).to_csv(PBI / "pyCalibracao.csv", index=False)
pd.read_csv(OUT / "py_modelos.csv").rename(columns={"modelo": "Modelo", "captura_top10_%": "Captura top 10%", "captura_top20_%": "Captura top 20%"}).to_csv(PBI / "pyModelos.csv", index=False)
r = pd.read_csv(OUT / "sim_teste_realismo.csv")
r["passou"] = np.where(r.passou, "Passou", "Falhou")
r.rename(columns={"criterio": "Critério", "passou": "Resultado", "valor": "Valor"}).to_csv(PBI / "pyRealismo.csv", index=False)
print(out.Origem.value_counts().to_dict(), "| colunas:", len(out.columns))
print(out[b].groupby("Perfil de carga").Saiu.mean().round(3).to_dict())
