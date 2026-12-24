# Data sources and licenses

The MIT license of this repository covers the code only.

| File | Source | License |
|---|---|---|
| `raw/rtfp_tchad.csv` | World Bank, [Real Time Food Prices](https://microdata.worldbank.org/catalog/4483) (`WLD_2021_RTFP_v02_M`), Chad, selected columns, read on 24 December 2026 through the World Bank data API. Prices surveyed by WFP and FAO | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `raw/provinces.geojson` | [geoBoundaries](https://www.geoboundaries.org) gbOpen, Chad ADM1, based on OpenStreetMap | [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) |
| `prix.csv` and `../results/*.csv` | Made by the scripts of this repository | CC BY 4.0, credit the World Bank, WFP and FAO |

## Columns

**`raw/rtfp_tchad.csv`**: `maize`, `millet`, `sorghum`, `rice` are surveyed prices in CFA francs per kg. The `_fao` columns come from FAO. The `c_` columns are World Bank estimates and are not used here.

**`prix.csv`**: `marche` (market), `province`, `lat`, `lon`, `mois` (month), `cereale` (`mil` millet, `sorgho` sorghum, `mais` maize), `prix` (surveyed price, CFA francs per kg).

**`results/test_prevision.csv`**: for each period and method, number of forecasts (`previsions`), share of rises in all cases (`hasard`, chance), share of correct flags (`raison`), share of rises that were flagged (`hausses_vues`).

**`results/calendrier.csv`**: for each month (1 to 12), median gap to the average price of the 13 months around it, in %.

**`results/markets.csv`**: `releves` (surveys followed by another one three months later), `hausses_pct` (share of them followed by a rise of 20% or more), `prix_vs_pays_pct` (median gap to the national median price, in %).
