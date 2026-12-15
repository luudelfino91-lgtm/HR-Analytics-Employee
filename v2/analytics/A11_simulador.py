"""A11 · O que fazer primeiro? Quanto valia agir em cada grupo, em R$ por ano (3 cenários).
Leitura retrospectiva: população do grupo no início de 2025 e saídas que ela teve em 2025."""
import numpy as np
import pandas as pd

from _base import OUT, V2, Resumo

r = Resumo("A11")
d = pd.read_csv(V2 / "dados" / "base_com_salario.csv")
d["custo_reposicao"] = d.simulado_salario_anual_brl * d.simulado_pct_custo_reposicao
grupos = {
    "Aliviar a sobrecarga (≥250 h e ≥6 projetos)": (d.average_montly_hours >= 250) & (d.number_project >= 6),
    "Reengajar subutilizados (<150 h e ≤2 projetos)": (d.average_montly_hours < 150) & (d.number_project <= 2),
    "Carreira para alto desempenho com 3–6 anos": (d.last_evaluation >= 0.75) & d.time_spend_company.between(3, 6)
        & ~((d.average_montly_hours >= 250) & (d.number_project >= 6)),
}
cen = {"Conservador": (0.20, 0.20), "Base": (0.12, 0.35), "Otimista": (0.08, 0.50)}
lin = []
for nome, m in grupos.items():
    g = d[m]
    for c, (custo_acao, sucesso) in cen.items():
        inv = g.simulado_salario_anual_brl.sum() * custo_acao
        eco = g.loc[g.left == 1, "custo_reposicao"].sum() * sucesso
        lin.append({"alavanca": nome, "cenario": c, "pessoas": len(g), "saidas_2025": int(g.left.sum()),
                    "investimento_R$_mi": inv / 1e6, "economia_R$_mi": eco / 1e6,
                    "liquido_R$_mi": (eco - inv) / 1e6, "retorno_por_R$1": eco / inv})
t = pd.DataFrame(lin)
r(t.round(2).to_string(index=False))
r("\nPremissas: custo da ação (% do salário anual) e chance de funcionar: conservador 20%/20%, base 12%/35%, otimista 8%/50% (mesmas da v1).")
t.to_csv(OUT / "py_cenarios.csv", index=False)
r.salvar()
