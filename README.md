# Package Optimizer

Search any Orange Health test, alias or parameter and see every package that includes it, with the full test and parameter list. Add several tests and it ranks packages by what the customer actually pays.

## What it does

- **Search** by test name (`Lipid Profile`), alias (`HbA1c`, `TSH`) or parameter (`Ferritin`).
- **Basket**: add one or more tests. Shows the individual price total.
- **Package match**: a package covers a test if it contains that test, or if it contains all of that test's parameters through another test.
- **Total cost** = package price + individual price of any selected tests the package misses. Default sort is lowest total cost, so a cheaper package plus one add-on test can beat a bigger package.
- **Parameters**: expand any package to see every included test and parameter. Matched ones are highlighted.
- Filters for city, gender, sort order (total cost, package price, most parameters, ₹ per parameter) and partial matches.

## Data

Prices come live from the Orange Health catalog API:

```
https://cerebro.orangehealth.in/api/v3/search/aggregated?query=&city_code=<city>&limit=1000
```

Cities: `blr`, `del`, `hyd`, `mum`, `pnq`, `chn`.

If the live call fails, the app falls back to the snapshot in `data/`. The GitHub Action refreshes that snapshot every day.

## Run locally

```
python -m http.server 8000
# open http://localhost:8000
```

Refresh the snapshot by hand: `python scripts/fetch_data.py`

## Deploy

1. Push to `main`.
2. In the repo, go to **Settings → Pages → Build and deployment → Source** and pick **GitHub Actions**.
3. The workflow deploys to `https://<your-username>.github.io/package-optimizer/`.

No build step, no dependencies. One `index.html`, plain JavaScript.
