# Peut-on prévoir les flambées du prix des céréales au Tchad ?

[English version](README.md)

**En partie seulement, et le machine learning n'aide pas.** Pour signaler les hausses de 20 % ou plus en trois mois, un modèle entraîné sur 15 ans de prix a raison 38 fois sur 100. Une règle d'une ligne, « un prix bas par rapport à ses 12 derniers mois a tendance à remonter », a aussi raison 38 fois sur 100. Le hasard donne 21. Toutes les méthodes ratent plus de 60 % des hausses.

![Part de signalements justes pour quatre méthodes](maps/test_fr.png)

Ce projet ne publie donc **pas** d'alertes en direct : elles paraîtraient plus fiables qu'elles ne le sont. Il publie ce que les données permettent de dire : un calendrier des prix et les marchés où ils grimpent le plus souvent.

## Quand les céréales sont-elles chères ?

![Calendrier des prix du mil, du sorgho et du maïs](maps/season_fr.png)

Les prix sont les plus hauts en juillet et août, pendant la soudure, et les plus bas de novembre à février, après la récolte. Pour le maïs, le prix médian est 9 % au-dessus de la moyenne de l'année en juillet et 6 % au-dessous en novembre. Les mauvaises années peuvent cacher ce rythme.

## Où les prix grimpent-ils le plus souvent ?

![Carte des marchés selon la fréquence des hausses](maps/markets_fr.png)

- **Hausses les plus fréquentes :** Mangalmé, avec une hausse de 20 % ou plus après 37 % des relevés (57 relevés seulement), puis Guelendeng, Guéréda et Bol (29 %).
- **Marchés les plus chers :** Bardaï et Zouar, au Tibesti, où les céréales coûtent environ 2,7 et 2,4 fois le prix médian du pays.

Voir [les 56 marchés](results/markets.csv).

## À lire avant d'utiliser les chiffres

- **La collecte a changé en septembre 2024.** Les relevés sont passés de 42 à 60 marchés et les prix ont changé d'allure partout en même temps. Le calendrier et la carte utilisent donc les prix jusqu'en août 2024. Après cette date, les méthodes ont raison 27 à 29 fois sur 100, contre 14 au hasard.
- **Une hausse suit souvent un prix bas.** Une partie de ces flambées est un retour à la normale, ou une erreur de relevé le mois d'avant.
- **2024 pèse dans les résultats.** Cette année-là, les prix ont monté presque partout, et aucune méthode n'a dépassé le hasard de plus de quelques points.
- **Un prix n'est pas la faim.** Les données ne disent rien des revenus, des stocks, des quantités ni des routes.
- **Ce n'est pas un conseil pour acheter, stocker ou vendre.** Le stockage, les pertes et le transport ne sont pas comptés.

## Méthode

1. **Contrôler les prix** (`01_controle_prix.py`). Garde les 16 368 prix réellement relevés pour le mil, le sorgho et le maïs. La Banque mondiale comble aussi les trous par un modèle : ces estimations ne sont pas utilisées, car tester une prévision sur des prix estimés serait trompeur.
2. **Rejouer le passé** (`02_prevision.py`). Pour chaque année depuis 2019, le modèle (gradient boosting, scikit-learn) n'apprend que sur ce qui était connu avant. Chaque mois, chaque méthode signale les 20 % de cas les plus à risque.
3. **Calendrier et marchés** (`03_calendrier_et_marches.py`). Compare chaque prix à la moyenne des 13 mois qui l'entourent.

| Erreur moyenne sur le prix à trois mois (cibles jusqu'en août 2024) | |
|---|---|
| « Le prix ne changera pas » | 15,0 % |
| Calendrier des saisons | 14,4 % |
| Machine learning | 14,0 % |

### Corrections apportées

| Problème trouvé | Décision |
|---|---|
| 3 prix à plus de 3 fois le niveau habituel du marché, ou moins du tiers | Écartés |
| « Market Average » compté comme un marché | Écarté |
| Oum Hadjer placé à plus de 300 km et écrit de deux façons | Replacé sur la ville et fusionné |
| Latitude et longitude inversées pour Kalait | Remises dans l'ordre |

## Lancer le projet

Il faut Python 3.10 ou plus récent. Les données sont incluses.

```bash
git clone https://github.com/fmarazi/chad-food-prices
cd chad-food-prices
pip install -r requirements.txt
python run_all.py
```

Les colonnes sont expliquées dans [data/README.md](data/README.md) (en anglais).

## Aider à l'améliorer

Vous connaissez un meilleur indicateur, comme la pluie, les stocks ou les fermetures de frontière ? Proposez-le dans les [issues](https://github.com/fmarazi/chad-food-prices/issues). Pour être utile, il doit battre la règle d'une ligne.

## Licence

Code : [MIT](LICENSE). Données et résultats : voir [sources et licences](data/README.md).

Projet personnel de Florian Ndjerie Marazi, en science des données et transformation digitale. Il ne représente ni mon employeur, ni la Banque mondiale, ni le PAM, ni la FAO, ni aucune autre organisation. Les limites et les noms sur la carte n'expriment aucune opinion sur leur statut juridique.
