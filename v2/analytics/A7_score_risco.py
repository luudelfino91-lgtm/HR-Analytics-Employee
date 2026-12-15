"""A7 · Quem agir primeiro? Score de risco validado fora da amostra (base sem duplicatas)."""
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler
from sklearn.compose import ColumnTransformer
from xgboost import XGBClassifier

from _base import OUT, SEED, Resumo, carregar

r = Resumo("A7")
d = carregar()
num = ["satisfaction_level", "last_evaluation", "number_project", "average_montly_hours", "time_spend_company"]
X = pd.get_dummies(d[num + ["Work_accident", "promotion_last_5years", "department", "salary"]],
                   columns=["department", "salary"], dtype=float)
y = d.left
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=SEED, stratify=y)

logit = make_pipeline(ColumnTransformer([("spl", SplineTransformer(n_knots=5, degree=3), num)], remainder="passthrough"),
                      StandardScaler(), LogisticRegression(max_iter=5000, C=1.0))
lin = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))
xgb = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.9, random_state=SEED, verbosity=0)
res = []
for nome, m in [("Logística simples", lin), ("Logística com curvas (splines)", logit), ("XGBoost", xgb)]:
    m.fit(Xtr, ytr)
    p = m.predict_proba(Xte)[:, 1]
    o = np.argsort(-p)
    cap10 = yte.values[o[: len(o) // 10]].sum() / yte.sum()
    cap20 = yte.values[o[: len(o) // 5]].sum() / yte.sum()
    res.append({"modelo": nome, "AUC": roc_auc_score(yte, p), "PR_AUC": average_precision_score(yte, p),
                "Brier": brier_score_loss(yte, p), "captura_top10_%": 100 * cap10, "captura_top20_%": 100 * cap20})
res = pd.DataFrame(res)
r("Holdout 25% (base sem duplicatas, sem gêmeas):\n" + res.round(3).to_string(index=False))

# Score de todos por validação cruzada (cada pessoa pontuada por modelo que não a viu)
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
d["score"] = cross_val_predict(xgb, X, y, cv=cv, method="predict_proba")[:, 1]
fr, mp = calibration_curve(y, d.score, n_bins=10, strategy="quantile")
cal = pd.DataFrame({"previsto_%": 100 * mp, "observado_%": 100 * fr})
r("\nCalibração por decil (validação cruzada):\n" + cal.round(1).to_string(index=False))
at = d[d.left == 0]
faixas = pd.cut(at.score, [0, 0.05, 0.2, 0.5, 1.0001], labels=["Baixo (<5%)", "Moderado (5–20%)", "Alto (20–50%)", "Crítico (≥50%)"], right=False)
r("\nAtivos por faixa de score:\n" + faixas.value_counts().sort_index().to_string())
r(f"Score médio dos ativos: {100*at.score.mean():.1f}% | dos desligados: {100*d[d.left==1].score.mean():.1f}%")
d[["id_original", "left", "score"]].to_csv(OUT / "py_score.csv", index=False)
res.to_csv(OUT / "py_modelos.csv", index=False)
cal.to_csv(OUT / "py_calibracao.csv", index=False)
r.salvar()
