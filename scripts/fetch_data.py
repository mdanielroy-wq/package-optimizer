"""Fetch Orange Health catalog per city from Cerebro and save trimmed snapshots to data/<city>.json.

Snapshots keep the API's own field names, so the web app reads live and snapshot data the same way.
Usage: python scripts/fetch_data.py
"""
import json
import pathlib
import urllib.request
from datetime import datetime, timezone

API = "https://cerebro.orangehealth.in/api/v3/search/aggregated?query=&city_code={city}&limit=1000"
CITIES = ["blr", "del", "hyd", "mum", "pnq", "chn"]
OUT = pathlib.Path(__file__).resolve().parent.parent / "data"

TEST_KEYS = ["id", "testName", "testAlias", "consumerPrice", "strikeOffPrice", "isFastingRequired",
             "genderDescription", "collectableSample", "labTatString", "slug", "hasProductPage", "frequency"]
PKG_KEYS = ["id", "packageName", "packageAlias", "consumerPrice", "totalTestsPrice", "isFastingRequired",
            "genderDescription", "collectableSample", "labTatString", "slug", "hasProductPage",
            "numberOfParameters", "frequency", "isCampSpecific"]


def params(item):
    return [{"name": p["name"].strip()} for p in (item.get("parameters") or []) if p.get("name")]


def trim_test(t):
    out = {k: t.get(k) for k in TEST_KEYS}
    out["parameters"] = params(t)
    return out


def trim_pkg(p):
    out = {k: p.get(k) for k in PKG_KEYS}
    out["bodySystems"] = [{"bodySystemName": b.get("bodySystemName")} for b in (p.get("bodySystems") or [])]
    out["testsMetadata"] = [trim_test(t) for t in (p.get("testsMetadata") or [])]
    out["parameters"] = params(p)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    meta = {"fetchedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"), "cities": {}}
    for city in CITIES:
        req = urllib.request.Request(API.format(city=city), headers={"User-Agent": "package-optimizer"})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
        snap = {"packages": [trim_pkg(p) for p in d.get("packages", [])],
                "tests": [trim_test(t) for t in d.get("tests", [])]}
        if not snap["packages"]:
            print(f"{city}: empty response, keeping old snapshot")
            continue
        (OUT / f"{city}.json").write_text(json.dumps(snap, separators=(",", ":"), ensure_ascii=False))
        meta["cities"][city] = {"packages": len(snap["packages"]), "tests": len(snap["tests"])}
        print(city, meta["cities"][city])
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
