"""Étape 1 : garder seulement les prix réellement relevés sur les marchés, et les contrôler.

La Banque mondiale remplit les trous par un modèle (colonnes c_*). On ne s'en sert pas ici :
tester une prévision sur des prix eux-mêmes estimés donnerait un résultat trompeur.
    python 01_controle_prix.py
"""
import numpy as np
import pandas as pd

CEREALES = {"mil": "millet", "sorgho": "sorghum", "mais": "maize"}


def charger():
    d = pd.read_csv("data/raw/rtfp_tchad.csv", parse_dates=["price_date"])
    d = d[d.mkt_name.ne("Market Average")]              # une moyenne, pas un marché
    # Même marché écrit de deux façons, avant et après septembre 2024
    d["mkt_name"] = d.mkt_name.replace("Oumhadjer", "Oum Hadjer")
    # Oum Hadjer est placé par défaut à 12° N, 17° E, à plus de 300 km. On corrige la position et la province.
    d.loc[d.mkt_name.eq("Oum Hadjer"), ["adm1_name", "lat", "lon"]] = ["Batha", 13.30, 19.70]
    # Kalait : latitude et longitude sont inversées dans la source
    k = d.mkt_name.eq("Kalait") & (d.lat > d.lon)
    d.loc[k, ["lat", "lon"]] = d.loc[k, ["lon", "lat"]].values
    morceaux = []
    for cereale, col in CEREALES.items():
        # Relevé du PAM d'abord, sinon celui de la FAO. Quand les deux existent, ils sont presque toujours égaux.
        prix = d[col].fillna(d[f"{col}_fao"])
        morceaux.append(d.assign(cereale=cereale, prix=prix)[["mkt_name", "adm1_name", "lat", "lon", "price_date", "cereale", "prix"]])
    p = pd.concat(morceaux).dropna(subset="prix")
    p.columns = ["marche", "province", "lat", "lon", "mois", "cereale", "prix"]
    # Erreur de saisie probable : plus de 3 fois au-dessus ou au-dessous du prix médian du marché sur un an
    p = p.sort_values(["marche", "cereale", "mois"])
    g = p.groupby(["marche", "cereale"]).prix
    mediane = g.transform(lambda s: s.rolling(13, center=True, min_periods=3).median())
    p["suspect"] = (np.abs(np.log(p.prix / mediane)) > np.log(3)).fillna(False)
    return p


if __name__ == "__main__":
    p = charger()
    print(f"{len(p):,} prix relevés | {p.marche.nunique()} marchés | {p.mois.min():%m/%Y} à {p.mois.max():%m/%Y}")
    print("Suspects, écartés :", p.suspect.sum())
    print(p[p.suspect][["marche", "cereale", "mois", "prix"]].to_string(index=False))
    p = p[~p.suspect].drop(columns="suspect")
    print("\nDernier relevé :", p.groupby("cereale").mois.max().dt.strftime("%m/%Y").to_dict())
    print("\nPrix médian (FCFA/kg) par année\n", p.pivot_table(index=p.mois.dt.year, columns="cereale", values="prix", aggfunc="median").round(0).to_string())
    print("\nRelevés par année\n", p.pivot_table(index=p.mois.dt.year, columns="cereale", values="prix", aggfunc="size").to_string())
    stable = p.groupby(["marche", "cereale"]).prix.apply(lambda s: (s.diff() == 0).mean())
    print("\nPart des mois où le prix ne bouge pas du tout :", round(stable.mean(), 2))
    p.to_csv("data/prix.csv", index=False)
