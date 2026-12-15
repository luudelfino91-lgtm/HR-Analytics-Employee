"""A5 · Três perfis de quem saiu (descritivo; não entra no modelo)."""
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from _base import OUT, SEED, Resumo, carregar

r = Resumo("A5")
d = carregar()
sai = d[d.left == 1].copy()
X = StandardScaler().fit_transform(sai[["satisfaction_level", "last_evaluation"]])
for k in [2, 3, 4, 5]:
    km = KMeans(k, n_init=10, random_state=SEED).fit(X)
    r(f"k={k}: silhouette {silhouette_score(X, km.labels_):.3f}")
km = KMeans(3, n_init=10, random_state=SEED).fit(X)
sai["cluster"] = km.labels_
prof = sai.groupby("cluster").agg(n=("left", "size"), satisfacao=("satisfaction_level", "mean"),
    avaliacao=("last_evaluation", "mean"), projetos=("number_project", "mean"),
    horas=("average_montly_hours", "mean"), anos=("time_spend_company", "mean"),
    salario_baixo=("salary", lambda s: (s == "low").mean()))
prof["pct_saidas"] = 100 * prof.n / len(sai)


def nome(row):
    if row.satisfacao < 0.2:
        return "Esgotado (sobrecarga)"
    if row.avaliacao < 0.6:
        return "Desengajado (subutilizado)"
    return "Disputado pelo mercado"


prof["perfil"] = prof.apply(nome, axis=1)
r("\nPerfis (k=3):\n" + prof.round(2).to_string())
mapa = prof.perfil.to_dict()
sai["perfil_saida"] = sai.cluster.map(mapa)
sai[["id_original", "perfil_saida"]].to_csv(OUT / "py_perfil_saida.csv", index=False)
prof.to_csv(OUT / "py_perfis_resumo.csv")
r.salvar()
