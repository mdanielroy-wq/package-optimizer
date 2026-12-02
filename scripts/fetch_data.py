"""Refresh the offline snapshot used when the live Cerebro API can't be reached.
Run daily by .github/workflows/deploy.yml.

Usage:
    python scripts/fetch_data.py            # fetch all cities from the API
    python scripts/fetch_data.py raw_dir    # slim already-downloaded <city>.json files

Writes data/<city>.json with only the fields the app uses.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://cerebro.orangehealth.in/api/v3/search/aggregated?query=a&city_code={city}&limit=1000"
CITIES = ["del", "blr", "hyd", "mum", "pnq", "chn"]
OUT = Path(__file__).resolve().parent.parent / "data"


def names(items):
    return [p["name"] for p in (items or []) if p.get("name")]


def slim_test(t):
    return {
        "orangeTestId": t.get("orangeTestId") or t.get("id"),
        "testName": (t.get("testName") or "").strip(),
        "testAlias": t.get("testAlias") or [],
        "groupTests": t.get("groupTests") or [],
        "parameters": [{"name": n} for n in names(t.get("parameters"))],
        "consumerPrice": t.get("consumerPrice"),
        "strikeOffPrice": t.get("strikeOffPrice"),
        "isFastingRequired": t.get("isFastingRequired"),
        "genderDescription": t.get("genderDescription"),
        "labTatString": t.get("labTatString"),
        "labTat": t.get("labTat"),
        "numberOfParameters": t.get("numberOfParameters"),
        "collectableSample": t.get("collectableSample") or [],
    }


def slim_package(p):
    return {
        "id": p.get("id"),
        "orangePackageId": p.get("orangePackageId"),
        "packageName": (p.get("packageName") or "").strip(),
        "consumerPrice": p.get("consumerPrice"),
        "totalTestsPrice": p.get("totalTestsPrice"),
        "genderDescription": p.get("genderDescription"),
        "isFastingRequired": p.get("isFastingRequired"),
        "labTatString": p.get("labTatString"),
        "labTat": p.get("labTat"),
        "numberOfParameters": p.get("numberOfParameters"),
        "parameters": [{"name": n} for n in names(p.get("parameters"))],
        "testsMetadata": [slim_test(t) for t in p.get("testsMetadata") or []],
    }


def slim(raw):
    return {
        "fetchedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "logisticTat": raw.get("logisticTat", 0),
        "packages": [slim_package(p) for p in raw.get("packages", [])],
        "tests": [slim_test(t) for t in raw.get("tests", [])],
    }


def main():
    OUT.mkdir(exist_ok=True)
    raw_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    for city in CITIES:
        if raw_dir:
            raw = json.loads((raw_dir / f"{city}.json").read_text())
        else:
            req = urllib.request.Request(API.format(city=city), headers={"User-Agent": "package-optimizer"})
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = json.load(r)
            if not raw.get("packages"):
                print(f"{city}: empty response, keeping old snapshot")
                continue
        data = slim(raw)
        (OUT / f"{city}.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
        print(f"{city}: {len(data['packages'])} packages, {len(data['tests'])} tests")


if __name__ == "__main__":
    main()
