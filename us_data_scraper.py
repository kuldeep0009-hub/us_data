#!/usr/bin/env python3
"""
Flight Price Scraper (US Routes – Bidirectional)
==============================================
• Scrapes flight prices for given US routes
• Automatically adds return routes (A→B and B→A)
• Rolling window scraping (default 30 days)
• Rich airline type mapping (FullService / Legacy / LowCost)
• Output CSV is ML-ready
"""

import requests
import csv
import os
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import argparse

# =========================
# API CONFIG
# =========================
API_URL = "https://www.nomadiq.co.in/api/search"
API_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json"
}

REQUEST_DELAY = 5
DEFAULT_DAYS = 30

OUTPUT_FILE = "us_flights_data.csv"

# =========================
# BASE ROUTES (ONE SIDE)
# =========================
BASE_ROUTES = [
    ("LAX", "JFK"),
    ("LAX", "ORD"),
    ("ORD", "JFK"),
    ("ATL", "LAX"),
    ("ATL", "ORD"),
    ("ATL", "DFW"),
    ("LAS", "LAX"),
    ("LAS", "ORD"),
    ("DEN", "LAX"),
    ("DEN", "ORD"),
    ("DFW", "LAX"),
    ("SFO", "LAX"),
    ("SFO", "JFK"),
    ("SEA", "LAX"),
    ("SEA", "DEN"),
    ("MIA", "JFK"),
    ("MIA", "ATL"),
    ("DCA", "LGA"),
    ("IAD", "ORD"),
    ("SFO", "SEA"),
]

# 🔁 AUTO ADD RETURN ROUTES
ROUTES = BASE_ROUTES + [(b, a) for a, b in BASE_ROUTES]

# =========================
# AIRLINE TYPE MAPPING
# =========================
AIRLINE_TYPES = {

    # Middle East / Asia – Full Service
    "EK": "FullService",
    "QR": "FullService",
    "EY": "FullService",
    "SQ": "FullService",
    "CX": "FullService",
    "NH": "FullService",
    "JL": "FullService",
    "KE": "FullService",
    "MH": "FullService",
    "TG": "FullService",
    "QF": "FullService",
    "BR": "FullService",

    # China
    "CA": "FullService",
    "MU": "FullService",
    "CZ": "FullService",

    # Europe
    "TK": "FullService",
    "LH": "FullService",
    "AF": "FullService",
    "KL": "FullService",
    "BA": "FullService",
    "LX": "FullService",
    "VS": "FullService",
    "IB": "FullService",
    "AY": "FullService",

    # North America
    "DL": "Legacy",
    "UA": "Legacy",
    "AA": "Legacy",
    "AC": "Legacy",
    "AS": "Legacy",

    # Low Cost
    "AK": "LowCost",
    "TR": "LowCost",
    "JQ": "LowCost",
    "FR": "UltraLowCost",
    "U2": "LowCost",
    "W6": "UltraLowCost",
}

# =========================
# LOGGING
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

# =========================
# API CALL
# =========================
def fetch_data(origin: str, destination: str, date: datetime) -> Optional[Dict]:
    payload = {
        "UserIp": "127.0.0.1",
        "Adult": 1,
        "Child": 0,
        "Infant": 0,
        "JourneyType": 1,
        "CabinClass": 1,
        "DirectFlight": True,
        "PreferredCarriers": [],
        "AirSegments": [{
            "Origin": origin,
            "Destination": destination,
            "PreferredTime": date.strftime("%Y-%m-%dT00:00:00")
        }]
    }

    try:
        r = requests.post(API_URL, headers=API_HEADERS, json=payload, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        logger.error(f"API failed {origin}-{destination}: {e}")
        return None

# =========================
# PARSER
# =========================
def parse_flights(data: Dict, origin: str, dest: str,
                  search_date: datetime, dep_date: datetime) -> List[Dict]:

    rows = []

    if not data or "Result" not in data:
        return rows

    days_before = (dep_date.date() - search_date.date()).days

    for group in data["Result"]:
        for flight in group:
            try:
                seg = flight["Segments"][0][0]
                airline = seg["Airline"]["AirlineCode"]

                prices = [f["PublishedPrice"] for f in flight.get("FareList", [])]
                if not prices:
                    continue

                rows.append({
                    "search_date": search_date.strftime("%Y-%m-%d"),
                    "departure_date": dep_date.strftime("%Y-%m-%d"),
                    "days_before_departure": days_before,
                    "origin": origin,
                    "destination": dest,
                    "route": f"{origin}-{dest}",
                    "airline_code": airline,
                    "airline_name": seg["Airline"]["AirlineName"],
                    "airline_type": AIRLINE_TYPES.get(airline, "Unknown"),
                    "departure_time": seg["Origin"]["DepartTime"],
                    "arrival_time": seg["Destination"]["ArrivalTime"],
                    "duration_minutes": seg["Duration"],
                    "min_price": min(prices),
                    "max_price": max(prices),
                    "avg_price": sum(prices) / len(prices),
                    "departure_hour": int(seg["Origin"]["DepartTime"].split("T")[1][:2]),
                    "day_of_week": dep_date.weekday(),
                    "is_weekend": dep_date.weekday() >= 5,
                    "month": dep_date.month
                })
            except:
                continue

    return rows

# =========================
# CSV SAVE
# =========================
def save_csv(rows: List[Dict]):
    if not rows:
        return

    file_exists = os.path.isfile(OUTPUT_FILE)

    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        if not file_exists:
            writer.writeheader()
        writer.writerows(rows)

# =========================
# SCRAPER LOOP
# =========================
def scrape(days: int):
    logger.info(f"Total Routes (Bidirectional): {len(ROUTES)}")
    logger.info(f"Total API Calls ≈ {len(ROUTES) * days}")

    search_date = datetime.now()

    for d in range(days):
        dep_date = search_date + timedelta(days=d)
        logger.info(f"📅 Departure Date: {dep_date.date()}")

        daily_rows = []

        for i, (o, dst) in enumerate(ROUTES, 1):
            logger.info(f"{i}/{len(ROUTES)} {o} → {dst}")
            data = fetch_data(o, dst, dep_date)
            daily_rows.extend(parse_flights(data, o, dst, search_date, dep_date))
            time.sleep(REQUEST_DELAY)

        save_csv(daily_rows)
        logger.info(f" Saved {len(daily_rows)} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS)
    args = parser.parse_args()

    scrape(args.days)
