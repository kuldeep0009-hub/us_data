# US Flight Price Scraper

A Python-based flight price scraping pipeline for major US domestic routes. The scraper collects flight pricing and schedule data using a rolling-window approach and generates machine learning-ready datasets for airfare forecasting, pricing analysis, and market research.

## Features

* Scrapes flight prices for major US routes
* Automatically includes return routes (A → B and B → A)
* Rolling-window data collection
* Airline categorization (Legacy, Full Service, Low Cost)
* Machine learning-ready output
* Configurable scraping duration
* Automatic CSV generation
* Logging and error handling

---

## Project Structure

```text
us-flight-price-scraper/
│
├── flight_scraper.py
├── us_flights_data.csv
├── requirements.txt
└── README.md
```

---

## Routes Covered

The scraper monitors major domestic US routes, including:

* Los Angeles (LAX) ↔ New York (JFK)
* Los Angeles (LAX) ↔ Chicago (ORD)
* Atlanta (ATL) ↔ Los Angeles (LAX)
* Atlanta (ATL) ↔ Dallas (DFW)
* Las Vegas (LAS) ↔ Los Angeles (LAX)
* Denver (DEN) ↔ Chicago (ORD)
* San Francisco (SFO) ↔ New York (JFK)
* Seattle (SEA) ↔ Denver (DEN)
* Miami (MIA) ↔ New York (JFK)

Return routes are generated automatically.

---

## Collected Data

Each flight record includes:

```text
search_date
departure_date
days_before_departure
origin
destination
route
airline_code
airline_name
airline_type
departure_time
arrival_time
duration_minutes
min_price
max_price
avg_price
departure_hour
day_of_week
is_weekend
month
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/your-username/us-flight-price-scraper.git

cd us-flight-price-scraper
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Requirements

```txt
requests
```

---

## Usage

Run with default settings (30-day collection):

```bash
python flight_scraper.py
```

Run for a custom number of days:

```bash
python flight_scraper.py --days 15
```

---

## Output

The scraper generates:

```text
us_flights_data.csv
```

Example:

```csv
search_date,departure_date,route,airline_name,min_price
2025-07-01,2025-07-20,LAX-JFK,American Airlines,342
2025-07-01,2025-07-20,LAX-JFK,Delta Air Lines,358
```


