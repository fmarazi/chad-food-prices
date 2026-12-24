"""Étape 3 : quand les céréales sont-elles chères, et quels marchés sont les plus instables ?

Toutes les figures sont en français et en anglais.
    python 03_calendrier_et_marches.py        (lancer 02_prevision.py avant)
"""
from importlib import import_module

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

etape2 = import_module("02_prevision")
MIN_RELEVES = 36                    # en dessous, un marché n'est pas classé
COULEUR = {"mil": "#1b6ca8", "sorgho": "#b5442e", "mais": "#d99a00"}
TEXTES = {
    "fr": dict(noms={"mil": "Mil", "sorgho": "Sorgho", "mais": "Maïs"}, mois="J F M A M J J A S O N D".split(),
               saison="Les céréales sont les plus chères en juillet et août,\nles moins chères de novembre à février",
               axe="Écart au prix moyen de l'année (%)",
               test="Prévoir une hausse de 20 % en trois mois :\nle machine learning ne bat pas une règle simple",
               barres=["Au hasard", "Calendrier des saisons", "Règle simple :\nprix bas sur un an", "Machine learning"],
               note_test="Part des signalements justes, chaque mois sur les 20 % de cas les plus à risque.\nPrix relevés, cibles de 2019 à août 2024.",
               carte="Où les prix des céréales grimpent-ils le plus souvent ?", legende="Hausses de 20 % ou plus\nen trois mois (% des relevés)",
               nord="Faya, Zouar et Bardaï, au nord du cadre, ont peu de hausses mais des prix bien plus élevés. Prix de 2007 à août 2024.",
               source="Sources : Banque mondiale, Real Time Food Prices (CC BY 4.0), prix relevés par le PAM et la FAO"),
    "en": dict(noms={"mil": "Millet", "sorgho": "Sorghum", "mais": "Maize"}, mois="J F M A M J J A S O N D".split(),
               saison="Cereals cost the most in July and August,\nand the least from November to February",
               axe="Gap to the year's average price (%)",
               test="Predicting a 20% price rise within three months:\nmachine learning does not beat a simple rule",
               barres=["By chance", "Seasonal calendar", "Simple rule:\nlow price over a year", "Machine learning"],
               note_test="Share of correct flags, each month on the 20% of cases most at risk.\nSurveyed prices, targets from 2019 to August 2024.",
               carte="Where do cereal prices jump most often?", legende="Rises of 20% or more\nin three months (% of surveys)",
               nord="Faya, Zouar and Bardaï, north of the frame, have few rises but much higher prices. Prices from 2007 to August 2024.",
               source="Sources: World Bank, Real Time Food Prices (CC BY 4.0), prices surveyed by WFP and FAO"),
}


def calendrier(p):
    """Écart de chaque prix à la moyenne des 13 mois qui l'entourent, puis médiane par mois."""
    t = np.log(p.pivot_table(index="mois", columns=["cereale", "marche"], values="prix")).asfreq("MS")
    e = (t - t.rolling(13, center=True, min_periods=9).mean()).stack(["cereale", "marche"], future_stack=True).dropna().rename("e").reset_index()
    return 100 * (np.exp(e.groupby([e.mois.dt.month, "cereale"]).e.median().unstack()) - 1)


def marches(p):
    d = etape2.preparer(p)
    d = d[d.variation.notna()]
    d["hausse"] = d.variation >= np.log(1 + etape2.HAUSSE)
    g = d.groupby("marche").agg(province=("province", "first"), lat=("lat", "first"), lon=("lon", "first"),
                                releves=("hausse", "size"), hausses_pct=("hausse", "mean"))
    g["hausses_pct"] = (100 * g.hausses_pct).round(1)
    # Niveau de prix : comparé au prix médian national du même mois, pour la même céréale
    q = p.assign(r=p.prix / p.groupby(["mois", "cereale"]).prix.transform("median"))
    g["prix_vs_pays_pct"] = (100 * (q.groupby("marche").r.median() - 1)).round(0)
    return g[g.releves >= MIN_RELEVES].sort_values("hausses_pct", ascending=False)


def cadre(ax, titre):
    ax.set_title(titre, loc="left", fontsize=14)
    ax.spines[["top", "right"]].set_visible(False)


if __name__ == "__main__":
    p = pd.read_csv("data/prix.csv", parse_dates=["mois"])
    p = p[p.mois < etape2.RUPTURE]
    c, m = calendrier(p), marches(p)
    c.round(1).to_csv("results/calendrier.csv", index_label="mois")
    m.to_csv("results/markets.csv")
    print(c.round(1).to_string(), "\n\n", len(m), "marchés classés\n", m.head(8).to_string(), "\n", m.tail(5).to_string())
    print("Plus chers :\n", m.sort_values("prix_vs_pays_pct", ascending=False).head(6)[["province", "prix_vs_pays_pct"]].to_string())
    test = pd.read_csv("results/test_prevision.csv")
    test = test[test.periode.eq("2019 à août 2024")]

    for langue, t in TEXTES.items():
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        ax.axhline(0, color="#999999", linewidth=0.8)
        for k in c:
            ax.plot(c.index, c[k], color=COULEUR[k], linewidth=2.5)
            ax.text(12.15, c[k].iloc[-1], t["noms"][k], color=COULEUR[k], fontweight="bold", va="center")
        ax.set_xticks(range(1, 13), t["mois"])
        ax.set_xlim(1, 13)
        ax.set_ylabel(t["axe"])
        cadre(ax, t["saison"])
        fig.text(0.02, -0.03, t["source"], fontsize=8)
        fig.savefig(f"maps/season_{langue}.png", dpi=150, bbox_inches="tight")

        fig, ax = plt.subplots(figsize=(8.5, 3.9))
        v = [test.hasard.iloc[0], *test.raison]
        ax.barh(range(4), v, color=["#bbbbbb", "#8aa6b8", "#1b6ca8", "#b5442e"])
        for i, x in enumerate(v):
            ax.text(x + 0.6, i, f"{x:.0f} %" if langue == "fr" else f"{x:.0f}%", va="center", fontweight="bold")
        ax.set_yticks(range(4), t["barres"])
        ax.invert_yaxis()
        ax.set_xlim(0, 50)
        ax.xaxis.set_visible(False)
        ax.spines["bottom"].set_visible(False)
        cadre(ax, t["test"])
        fig.text(0.02, -0.08, t["note_test"] + "\n" + t["source"], fontsize=8)
        fig.savefig(f"maps/test_{langue}.png", dpi=150, bbox_inches="tight")

        fig, ax = plt.subplots(figsize=(8.5, 8.2))
        gpd.read_file("data/raw/provinces.geojson").plot(ax=ax, color="#f6f4ef", edgecolor="#c9c4b8", linewidth=0.6)
        s = ax.scatter(m.lon, m.lat, c=m.hausses_pct, cmap="YlOrRd", s=110, edgecolors="#333333", linewidths=0.6, vmin=0)
        pris = []
        for nom, x in m.iterrows():
            if all(abs(x.lon - a) > 1.25 or abs(x.lat - b) > 0.4 for a, b in pris):
                pris.append((x.lon, x.lat))
                ax.annotate(nom, (x.lon, x.lat), xytext=(7, -3), textcoords="offset points", fontsize=8)
        ax.set_xlim(13.2, 24.4)
        ax.set_ylim(7.3, 17.6)
        ax.set_aspect(1 / np.cos(np.radians(12)))
        ax.set_axis_off()
        ax.set_title(t["carte"], loc="left", fontsize=14)
        fig.colorbar(s, ax=ax, shrink=0.45, label=t["legende"])
        fig.text(0.1, 0.09, t["nord"] + "\n" + t["source"], fontsize=8)
        fig.savefig(f"maps/markets_{langue}.png", dpi=150, bbox_inches="tight")
        plt.close("all")
