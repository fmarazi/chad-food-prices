# Can cereal price spikes be predicted in Chad?

[Version française](README.fr.md)

**Only partly, and machine learning does not help.** To flag price rises of 20% or more within three months, a model trained on 15 years of market prices is right 38% of the time. A one-line rule, "a price that is low compared with its last 12 months tends to rise", is also right 38% of the time. Chance gives 21%. All methods miss more than 60% of the rises.

![Share of correct flags for four methods](maps/test_en.png)

So this project does **not** publish live alerts: they would look more reliable than they are. It publishes what the data does support: a price calendar and the markets where prices jump most often.

## When are cereals expensive?

![Seasonal calendar of millet, sorghum and maize prices](maps/season_en.png)

Prices peak in July and August, during the lean season, and are lowest from November to February, after the harvest. For maize, the median price is 9% above the year's average in July and 6% below in November. Bad years can hide this pattern.

## Where do prices jump most often?

![Map of markets by frequency of price rises](maps/markets_en.png)

- **Most frequent rises:** Mangalmé, with a rise of 20% or more after 37% of the surveys (57 surveys only), then Guelendeng, Guéréda and Bol (29%).
- **Most expensive markets:** Bardaï and Zouar, in Tibesti, where cereals cost about 2.7 and 2.4 times the national median.

See [all 56 markets](results/markets.csv).

## Read this before using the numbers

- **Collection changed in September 2024.** The surveys went from 42 to 60 markets and prices changed shape everywhere at once. The calendar and the map therefore use prices up to August 2024. After that date, the methods find 27 to 29% correct flags, against 14% by chance.
- **Rises often follow a low price.** Part of what looks like a spike is a return to normal, or a survey error the month before.
- **2024 weighs in the results.** That year, prices rose almost everywhere, and no method did better than chance by more than a few points.
- **A price is not hunger.** The data says nothing about incomes, stocks, quantities or roads.
- **This is not advice to buy, stock or sell.** Storage, losses and transport costs are not counted.

## Method

1. **Check the prices** (`01_controle_prix.py`). Keeps the 16,368 prices actually surveyed for millet, sorghum and maize. The World Bank also fills gaps with a model: those estimates are not used, because testing a forecast on estimated prices would be misleading.
2. **Replay the past** (`02_prevision.py`). For each year from 2019, the model (gradient boosting, scikit-learn) learns only from what was known before that year. Each month, each method flags the 20% of cases most at risk.
3. **Calendar and markets** (`03_calendrier_et_marches.py`). Compares each price with the average of the 13 months around it.

| Average error on the price three months ahead (targets up to August 2024) | |
|---|---|
| "The price will not change" | 15.0% |
| Seasonal calendar | 14.4% |
| Machine learning | 14.0% |

### Corrections

| Problem found | Decision |
|---|---|
| 3 prices more than 3 times away from the market's usual level | Removed |
| "Market Average" listed as a market | Removed |
| Oum Hadjer placed more than 300 km away and spelled two ways | Moved to the town and merged |
| Latitude and longitude swapped for Kalait | Put back in order |

## Run it

You need Python 3.10 or later. The data is included.

```bash
git clone https://github.com/fmarazi/chad-food-prices
cd chad-food-prices
pip install -r requirements.txt
python run_all.py
```

The code comments are in French. The columns are explained in [data/README.md](data/README.md).

## Help improve it

Do you know a better predictor, such as rainfall, stocks or border closures? Propose it in the [issues](https://github.com/fmarazi/chad-food-prices/issues). To be useful, it has to beat the one-line rule.

## License

Code: [MIT](LICENSE). Data and results: see [sources and licenses](data/README.md).

Personal project by Florian Ndjerie Marazi, in data science and digital transformation. It does not represent my employer, the World Bank, WFP, FAO or any other organization. The boundaries and names on the map do not imply any opinion on their legal status.
