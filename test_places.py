
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_MAPS_API_KEY")

if not api_key:
    raise ValueError("Google Places API key not found in .env")

url = "https://places.googleapis.com/v1/places:searchText"

headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": api_key,
    "X-Goog-FieldMask": "places.displayName,places.formattedAddress"
}

data = {
    "textQuery": "coffee shops in Atlanta, Georgia",
    "pageSize": 3
}

response = requests.post(
    url,
    headers=headers,
    json=data,
    timeout=15
)

response.raise_for_status()

for place in response.json().get("places", []):
    print(place["displayName"]["text"])
    print(place.get("formattedAddress", "Address unavailable"))
    print("---")
