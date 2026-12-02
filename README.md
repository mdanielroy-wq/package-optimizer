# Package Optimizer

Four tabs:

- **Test lookup** — type any test, short name or parameter (TFT, CBC, Ferritin) and see each matching test with all its parameters, price, TAT, fasting and sample type.
- **Browse packages** — search or pick a group (Men, Women, Full body, Senior citizen, Kids, Diabetes, Allergy…) to see only those packages, then check tests against them in Package finder.
- **Compare packages** — pick 2 or 3 packages (search, or "+ Compare" on any card) to see price, MRP, savings, TAT, tests, parameters and price per parameter side by side, plus which parameters each package has that the others don't.
- **Package finder** — search a test to see every Orange Health package that includes it, with all its parameters. Add more tests and it finds the cheapest way to cover them: one package plus add-on tests, or booking the tests on their own.

## How it works

- Data comes live from the Cerebro search API (`/api/v3/search/aggregated`), which returns the full package and test catalogue for a city.
- If the API can't be reached, the page falls back to the snapshot in `data/<city>.json`.
- A package "includes" a test when the test is in the package, or when every parameter of that test is somewhere in the package. Some but not all parameters counts as a partial match.
- Best plan = the lowest of (package price + price of tests it doesn't fully cover) across all packages, compared with booking the tests on their own.

TAT = lab TAT + logistics TAT (both from the API), shown in hours up to 48 and in days after that. With live data, longer TATs also show the expected report day. In a plan with add-on tests, TAT is the longest one in the plan.

Cities: Delhi NCR (`del`), Bangalore (`blr`), Hyderabad (`hyd`), Mumbai (`mum`), Pune (`pnq`), Chennai (`chn`).

## Run locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Deploy

`.github/workflows/deploy.yml` deploys to GitHub Pages on every push to `main` (Settings → Pages → Source: GitHub Actions). It also runs daily at 05:47 IST to refresh the snapshot in `data/`.

Live site: https://mdanielroy-wq.github.io/package-optimizer/

## Refresh the snapshot

```bash
python3 scripts/fetch_data.py
```
