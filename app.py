"""
Relu Consultancy Hiring Challenge — Bonus Challenge Web App
===========================================================
Flask web application displaying cleaned datasets from:
  1) Challenge 1: Disney Cruise Line (disney_results.csv)
  2) Challenge 2: Ingredients Network (ingredients_results.csv)

Supports Supabase (via SUPABASE_URL + SUPABASE_KEY env vars) with automatic
fallback to the bundled cleaned CSV files.
"""

import csv
import os
from pathlib import Path
from typing import Any, Dict, List

import requests
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

app = Flask(__name__)

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")


def fetch_from_supabase(table_name: str) -> List[Dict[str, Any]]:
    """Fetch all rows from a Supabase table via PostgREST."""
    url = f"{SUPABASE_URL}/rest/v1/{table_name}?select=*"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Accept": "application/json",
    }
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.json()


def load_csv_records(filename: str) -> List[Dict[str, Any]]:
    """Load cleaned CSV from bonus_app/data or parent workspace using stdlib csv."""
    path = DATA_DIR / filename
    if not path.exists():
        path = BASE_DIR.parent / filename
    with open(path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [{k: (v if v not in (None, "") else "Not Listed") for k, v in row.items()} for row in reader]


def get_datasets() -> Dict[str, Any]:
    """Load Disney Cruise and Ingredients Network records from Supabase or CSV."""
    source = "Cleaned CSV"
    if SUPABASE_URL and SUPABASE_KEY:
        try:
            disney_rows = fetch_from_supabase("disney_cruises")
            ing_rows = fetch_from_supabase("ingredients_suppliers")
            if disney_rows and ing_rows:
                source = "Supabase"
                return {"disney": disney_rows, "ingredients": ing_rows, "source": source}
        except Exception as exc:
            print(f"Supabase fetch failed, falling back to CSV: {exc}")

    return {
        "disney": load_csv_records("disney_results.csv"),
        "ingredients": load_csv_records("ingredients_results.csv"),
        "source": source,
    }


@app.route("/")
def index():
    datasets = get_datasets()
    disney = datasets["disney"]
    ingredients = datasets["ingredients"]

    total_sailings = sum(int(r.get("Available Dates Count", 0) or 0) for r in disney)
    pacific_sailings = sum(
        int(r.get("Available Dates Count", 0) or 0)
        for r in disney
        if "pacific" in str(r.get("Destination", "")).lower()
    )

    stats = {
        "disney_cards": len(disney),
        "disney_sailings": total_sailings,
        "disney_pacific": pacific_sailings,
        "ingredients_companies": len(ingredients),
        "source": datasets["source"],
    }
    return render_template("index.html", stats=stats)


@app.route("/api/disney")
def api_disney():
    rows = get_datasets()["disney"]
    q = request.args.get("q", "").strip().lower()
    if q:
        rows = [
            r for r in rows
            if any(q in str(v).lower() for v in r.values())
        ]
    return jsonify({"count": len(rows), "data": rows})


@app.route("/api/ingredients")
def api_ingredients():
    rows = get_datasets()["ingredients"]
    q = request.args.get("q", "").strip().lower()
    if q:
        rows = [
            r for r in rows
            if any(q in str(v).lower() for v in r.values())
        ]
    return jsonify({"count": len(rows), "data": rows})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
