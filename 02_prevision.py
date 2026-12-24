"""Étape 2 : peut-on prévoir les hausses de prix trois mois à l'avance ?

On rejoue le passé : pour chaque année testée, le modèle n'apprend que sur ce qui était connu avant.
    python 02_prevision.py            (lancer 01_controle_prix.py avant)
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

HORIZON = 3                         # mois
HAUSSE = 0.20                       # une « flambée » : au moins 20 % de plus en trois mois
ANNEES = range(2019, 2027)
RUPTURE = pd.Timestamp("2024-09-01")  # nouvelle collecte : 60 marchés au lieu de 42, prix d'une autre allure
METHODES = {"saison": "Calendrier des saisons", "regle": "Règle simple", "modele": "Machine learning"}
VARIABLES = ["mois_cible", "ecart_an", "ecart_3m", "ecart_12m", "ecart_1m", "ecart_national", "national_3m",
             "national_12m", "saison", "cereale_code", "lat", "lon"]


def preparer(p):
    p = p.copy()
    p["l"] = np.log(p.prix)
    t = p.pivot_table(index="mois", columns=["cereale", "marche"], values="l").asfreq("MS")
    national = t.T.groupby(level="cereale").median().T
    longs = lambda x: x.stack(["cereale", "marche"], future_stack=True)
    d = pd.DataFrame({"l": longs(t), "cible": longs(t.shift(-HORIZON)),
                      "ecart_an": longs(t - t.rolling(12, min_periods=4).mean()),
                      **{f"ecart_{k}m": longs(t - t.shift(k)) for k in (1, 3, 12)}}).reset_index().dropna(subset="l")
    for nom, x in {"n": national, "national_3m": national - national.shift(3), "national_12m": national - national.shift(12)}.items():
        d = d.merge(x.stack(future_stack=True).rename(nom).reset_index(), on=["mois", "cereale"], how="left")
    d["ecart_national"] = d.l - d.n
    d["mois_cible"] = (d.mois.dt.month + HORIZON - 1) % 12 + 1
    d["cereale_code"] = d.cereale.map({"mil": 0, "sorgho": 1, "mais": 2})
    d["variation"] = d.cible - d.l
    lieux = p.groupby("marche")[["province", "lat", "lon"]].first()
    return d.merge(lieux, left_on="marche", right_index=True)


def saison(apprentissage, d):
    """Variation médiane des années passées, pour la même céréale et le même mois."""
    m = apprentissage.groupby(["cereale", "mois_cible"]).variation.median()
    return pd.Series(m.reindex(pd.MultiIndex.from_frame(d[["cereale", "mois_cible"]])).fillna(0).values, index=d.index)


def modele():
    return HistGradientBoostingRegressor(loss="absolute_error", max_iter=250, learning_rate=0.04, max_leaf_nodes=12,
                                         min_samples_leaf=40, l2_regularization=1.0, random_state=0)


def rejouer(d):
    """Une prévision par mois passé, sans jamais regarder l'avenir."""
    sortie = []
    for an in ANNEES:
        debut = pd.Timestamp(an, 1, 1)
        # La cible doit être connue avant le début de l'année testée
        app = d[(d.mois + pd.DateOffset(months=HORIZON) < debut) & d.variation.notna()].copy()
        test = d[(d.mois.dt.year == an) & d.variation.notna()].assign(an=an)
        app["saison"], test["saison"] = saison(app, app), saison(app, test)
        test["modele"] = modele().fit(app[VARIABLES], app.variation).predict(test[VARIABLES])
        sortie.append(test)
    r = pd.concat(sortie)
    # Règle simple : plus le prix est bas par rapport à ses 12 derniers mois, plus il risque de remonter
    r["regle"] = -r.ecart_an.fillna(0)
    r["stable"] = 0.0
    r["hausse"] = r.variation >= np.log(1 + HAUSSE)
    r["mois_vise"] = r.mois + pd.DateOffset(months=HORIZON)
    return r


def mesurer(r):
    """Chaque mois, on signale les 20 % de cas les plus à risque : combien de fois a-t-on raison ?"""
    lignes = []
    for m, nom in METHODES.items():
        signale = r.groupby("mois")[m].rank(pct=True) > 0.8
        lignes.append(dict(methode=nom, previsions=len(r), hasard=100 * r.hausse.mean(), raison=100 * r.hausse[signale].mean(),
                           hausses_vues=100 * r.hausse[signale].sum() / r.hausse.sum()))
    return pd.DataFrame(lignes)


def erreur(r, m):
    """Écart moyen entre le prix prévu et le prix relevé, en %."""
    return 100 * (np.exp(r[m] - r.variation) - 1).abs().mean()


if __name__ == "__main__":
    d = preparer(pd.read_csv("data/prix.csv", parse_dates=["mois"]))
    r = rejouer(d)
    periodes = {"2019 à août 2024": r[r.mois_vise < RUPTURE], "depuis septembre 2024": r[r.mois >= RUPTURE]}
    tables = []
    for nom, x in periodes.items():
        t = mesurer(x)
        print(f"\n{nom}\n", t.round(0).to_string(index=False))
        print("Erreur sur le prix (%) :", {m: round(erreur(x, m), 1) for m in ("stable", "saison", "modele")})
        tables.append(t.assign(periode=nom))
    print("\nPar année, part de signalements justes (%)")
    for an, x in periodes["2019 à août 2024"].groupby("an"):
        t = mesurer(x).set_index("methode")
        print(an, f"hasard {t.hasard.iloc[0]:.0f}", t.raison.round(0).astype(int).to_dict())
    pd.concat(tables).round(1).to_csv("results/test_prevision.csv", index=False)
