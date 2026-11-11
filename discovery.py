
import os
import re
import sqlite3
import threading
from datetime import date
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "usage.db"
DAILY_LIMIT = 50

PLACES_URL = "https://places.googleapis.com/v1/places:searchText"

LOCK = threading.Lock()

ACTIVITY_CATEGORIES = {
    "cafe": ["cafe", "cafes", "coffee", "matcha", "tea", "boba"],
    "bookstore": ["book", "books", "bookstore", "reading"],
    "craft": ["craft", "crafts", "knitting", "crochet", "art", "pottery"],
    "nature": ["nature", "park", "parks", "garden", "outdoors", "walking"],
    "food": ["food", "brunch", "dessert", "bakery", "restaurant"],
    "shopping": ["shopping", "thrift", "vintage", "boutique" , "department store"],
    "museum": ["museum", "history", "gallery"],
}


def reserve_request():
    """Reserve one Google Places request from the daily limit."""
    with LOCK:
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS usage "
                "(day TEXT PRIMARY KEY, requests INTEGER NOT NULL)"
            )

            today = date.today().isoformat()

            conn.execute(
                "INSERT OR IGNORE INTO usage (day, requests) VALUES (?, 0)",
                (today,)
            )

            count = conn.execute(
                "SELECT requests FROM usage WHERE day = ?",
                (today,)
            ).fetchone()[0]

            if count >= DAILY_LIMIT:
                return False

            conn.execute(
                "UPDATE usage SET requests = requests + 1 WHERE day = ?",
                (today,)
            )

            return True


def identify_interests(interests):
    """Turn a user's interests into activity categories."""
    text = (interests or "").lower()
    categories = []

    for category, keywords in ACTIVITY_CATEGORIES.items():
        if any(
            re.search(r"\b" + re.escape(word) + r"\b", text)
            for word in keywords
        ):
            categories.append(category)

    return categories[:2] or ["cafe", "nature"]


def search_google_places(query, page_size=4):
    """Search Google Places for one category."""

    import os
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")

    if not api_key:
        raise RuntimeError("Google Places API key is missing.")
    if not reserve_request():
        raise RuntimeError(
            "SideQuest has reached its daily search limit. "
            "Please try again tomorrow."
        )

    response = requests.post(
        PLACES_URL,
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": api_key,
            "X-Goog-FieldMask": (
                "places.displayName,"
                "places.formattedAddress,"
                "places.googleMapsUri,"
                "places.location"
            ),
        },
        json={
            "textQuery": query,
            "pageSize": min(max(int(page_size), 1), 5),
        },
        timeout=15,
    )

    response.raise_for_status()

    results = []

    for place in response.json().get("places", []):
        results.append({
            "name": place.get("displayName", {}).get("text", "Unnamed place"),
            "address": place.get("formattedAddress", "Address unavailable"),
            "maps_url": place.get("googleMapsUri", ""),
            "latitude": place.get("location", {}).get("latitude"),
            "longitude": place.get("location", {}).get("longitude"),
        })

    return results


def find_places(location, interests, page_size=4):
    """
    Find places in up to two categories.
    Maximum two Google Places requests per itinerary.
    """
    location = (location or "").strip()[:120]

    if not location:
        raise ValueError("Please enter a starting location.")

    categories = identify_interests(interests)
    all_places = []
    seen = set()

    for category in categories:
        query = f"{category} near {location}, Georgia"

        places = search_google_places(query, page_size)

        for place in places:
            unique_key = (place["name"].lower(), place["address"].lower())

            if unique_key not in seen:
                place["category"] = category
                all_places.append(place)
                seen.add(unique_key)

    return all_places


