"""Free official US economic data (no API keys): US Treasury Fiscal Data + BLS (v1, no registration).
Gives the script real, dated numbers with official sources."""
from __future__ import annotations

import datetime as dt

import requests

UA = {"User-Agent": "ai-creator-agent/1.0 (https://github.com/Ashish121930/ai-creator-agent)"}
TREASURY = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"


def national_debt() -> dict | None:
    try:
        r = requests.get(TREASURY + "/v2/accounting/od/debt_to_penny", headers=UA, timeout=30,
                         params={"sort": "-record_date", "page[size]": 1})
        d = r.json()["data"][0]
        amt = float(d["tot_pub_debt_out_amt"])
        return {"title": f"US national debt: ${amt/1e12:.2f} trillion (as of {d['record_date']})",
                "authors": "US Treasury, Fiscal Data", "year": d["record_date"], "venue": "fiscaldata.treasury.gov",
                "url": "https://fiscaldata.treasury.gov/datasets/debt-to-the-penny/",
                "text": f"Total public debt outstanding was ${amt:,.0f} on {d['record_date']}."}
    except Exception as e:
        print(f"   Treasury failed: {e}")
        return None


def bls_series(series_id: str, label: str, url: str, yoy: bool = False) -> dict | None:
    """BLS Public Data API v1 (no key). yoy=True computes the 12-month % change (for CPI)."""
    try:
        y = dt.date.today().year
        r = requests.get(f"https://api.bls.gov/publicAPI/v1/timeseries/data/{series_id}", headers=UA, timeout=30,
                         params={"startyear": y - 2, "endyear": y})
        rows = r.json()["Results"]["series"][0]["data"]
        rows = [x for x in rows if x["period"].startswith("M") and x["period"] != "M13"]
        latest = rows[0]
        when = f"{latest['periodName']} {latest['year']}"
        if yoy:
            prev = next(x for x in rows if x["year"] == str(int(latest["year"]) - 1) and x["period"] == latest["period"])
            chg = (float(latest["value"]) / float(prev["value"]) - 1) * 100
            text = f"{label} rose {chg:.1f}% over the 12 months to {when} (index {latest['value']})."
        else:
            text = f"{label} was {latest['value']}% in {when}."
        return {"title": text, "authors": "US Bureau of Labor Statistics", "year": when, "venue": "bls.gov",
                "url": url, "text": text}
    except Exception as e:
        print(f"   BLS {series_id} failed: {e}")
        return None


FRED = {  # series id: (label, unit, yoy, page)
    "CPIAUCSL": ("US consumer prices (CPI)", "index", True, "https://fred.stlouisfed.org/series/CPIAUCSL"),
    "UNRATE": ("The US unemployment rate", "%", False, "https://fred.stlouisfed.org/series/UNRATE"),
    "FEDFUNDS": ("The effective federal funds rate", "%", False, "https://fred.stlouisfed.org/series/FEDFUNDS"),
    "MORTGAGE30US": ("The average 30-year fixed US mortgage rate", "%", False, "https://fred.stlouisfed.org/series/MORTGAGE30US"),
}


def fred_series(sid: str) -> dict | None:
    """FRED (St. Louis Fed) public CSV download — no API key."""
    label, unit, yoy, page = FRED[sid]
    try:
        r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": sid},
                         headers=UA, timeout=45)
        rows = [l.split(",") for l in r.text.strip().splitlines()[1:]]
        rows = [(d, float(v)) for d, v in rows if v not in (".", "")]
        d, v = rows[-1]
        if yoy:
            target = str(int(d[:4]) - 1) + d[4:]
            older = [(day, val) for day, val in rows if day <= target]   # nearest month a year back
            if older:
                pd_, prev = older[-1]
                text = f"{label} were up {(v / prev - 1) * 100:.1f}% from {pd_} to {d}."
            else:
                text = f"{label}: {v} on {d}."
        else:
            text = f"{label} was {v}{unit} as of {d}."
        return {"title": text, "authors": "Federal Reserve Bank of St. Louis (FRED)", "year": d,
                "venue": "FRED", "url": page, "text": text}
    except Exception as e:
        print(f"   FRED {sid} failed: {e}")
        return None


def snapshot() -> list[dict]:
    """A few always-useful official numbers (dated) the script may use when relevant."""
    out = [national_debt()]
    fred = {sid: fred_series(sid) for sid in FRED}
    out += [x for x in fred.values() if x]
    if not fred.get("CPIAUCSL"):
        out.append(bls_series("CUUR0000SA0", "Consumer prices (CPI-U, all items)", "https://www.bls.gov/cpi/", yoy=True))
    if not fred.get("UNRATE"):
        out.append(bls_series("LNS14000000", "The US unemployment rate", "https://www.bls.gov/cps/"))
    out = [x for x in out if x]
    for x in out:
        x["kind"] = "official data"
        x["cited_by"] = ""
    return out
