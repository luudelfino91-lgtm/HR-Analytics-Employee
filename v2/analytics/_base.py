"""Funções comuns das análises v2. Base: v2/dados/base_sem_duplicatas.csv (11.991)."""
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

V2 = Path(__file__).resolve().parents[1]
OUT = V2 / "analytics" / "out"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42


def carregar():
    return pd.read_csv(V2 / "dados" / "base_sem_duplicatas.csv")


def taxa(df, col="left"):
    """Taxa com IC 95% de Wilson, em %."""
    n, k = len(df), int(df[col].sum())
    lo, hi = proportion_confint(k, n, method="wilson") if n else (np.nan, np.nan)
    return pd.Series({"n": n, "saidas": k, "taxa_%": 100 * k / n if n else np.nan,
                      "ic_inf_%": 100 * lo, "ic_sup_%": 100 * hi})


def por_grupo(df, col):
    return df.groupby(col, observed=True).apply(taxa, include_groups=False).reset_index()


def diff_ic(a, b, col="left"):
    """Diferença de proporções (a - b) em p.p. com IC 95% (Newcombe)."""
    from statsmodels.stats.proportion import confint_proportions_2indep
    lo, hi = confint_proportions_2indep(a[col].sum(), len(a), b[col].sum(), len(b), method="newcomb")
    return 100 * (a[col].mean() - b[col].mean()), 100 * lo, 100 * hi


class Resumo:
    def __init__(self, nome):
        self.nome, self.linhas = nome, []

    def __call__(self, *txt):
        s = " ".join(str(t) for t in txt)
        print(s)
        self.linhas.append(s)

    def salvar(self):
        (OUT / f"{self.nome}_resumo.txt").write_text("\n".join(self.linhas), encoding="utf-8")
