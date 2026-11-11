
from math import radians, sin, cos, asin, sqrt


# Activity suggestions and spending priorities
ACTIVITY_IDEAS = {
    "cafe": {
        "idea": "Treat yourself to a matcha, coffee, or pastry and enjoy a little break.",
        "weight": 1,
    },
    "bookstore": {
        "idea": "Browse the shelves, check out staff picks, or look for a new paperback.",
        "weight": 2,
    },
    "craft": {
        "idea": "Explore yarn, art supplies, or materials for your next creative project.",
        "weight": 2,
    },
    "nature": {
        "idea": "Take a relaxing walk, enjoy the scenery, or bring a journal.",
        "weight": 0,
    },
    "food": {
        "idea": "Try a snack, dessert, or something new on the menu.",
        "weight": 2,
    },
    "shopping": {
        "idea": "Browse clothing stores, try on outfits, or look for accessories.",
        "weight": 2,
    },
    "museum": {
        "idea": "Explore an exhibit or discover something interesting.",
        "weight": 1,
    },
}


def distance_miles(place_a, place_b):
    """Calculate straight-line distance between two places."""

    lat1 = place_a.get("latitude")
    lon1 = place_a.get("longitude")
    lat2 = place_b.get("latitude")
    lon2 = place_b.get("longitude")

    if None in (lat1, lon1, lat2, lon2):
        return None

    radius = 3958.8

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    return 2 * radius * asin(sqrt(a))


def get_activity_idea(stop):
    """Choose an activity suggestion based on category and place name."""

    category = stop.get("category", "activity")
    name = stop.get("name", "").lower()

    if category == "shopping":
        if any(
            word in name
            for word in ["thrift", "vintage", "secondhand"]
        ):
            return (
                "Browse secondhand clothing, hunt for vintage finds, "
                "or look for a unique accessory."
            )

        if any(
            word in name
            for word in ["mall", "plaza", "station", "center"]
        ):
            return (
                "Explore the clothing stores, try on a few outfits, "
                "or browse accessories and new arrivals."
            )

        return (
            "Browse the shops and see if anything catches your eye."
        )

    return ACTIVITY_IDEAS.get(
        category, {}
    ).get(
        "idea",
        "Explore the area and enjoy something new."
    )


def add_budget_recommendations(itinerary, budget):
    """
    Add activity ideas and suggested spending amounts.
    Uses only local Python logic, not Google Places.
    """

    budget = max(0, float(budget or 0))

    # Recommend spending at most 80% of the user's budget.
    spending_budget = round(budget * 0.80, 2)

    weights = [
        ACTIVITY_IDEAS.get(stop["category"], {}).get("weight", 1)
        for stop in itinerary
    ]

    total_weight = sum(weights)
    remaining = spending_budget

    for index, stop in enumerate(itinerary):
        stop["activity_idea"] = get_activity_idea(stop)

        if total_weight == 0:
            amount = 0

        elif index == len(itinerary) - 1:
            amount = remaining if weights[index] > 0 else 0

        else:
            amount = round(
                spending_budget * weights[index] / total_weight, 2
            )
            amount = min(amount, remaining)

        stop["suggested_spending"] = round(amount, 2)
        remaining = round(remaining - amount, 2)

    return itinerary


def create_itinerary(places, free_time, budget, transportation):
    """
    Build a suggested 2–3 stop itinerary.
    Include activity ideas and budget recommendations.
    """

    hours = max(0.5, min(float(free_time), 8))
    minutes = int(hours * 60)

    travel_buffer = {
        "Driving": 30,
        "Walking": 20,
        "Public Transit": 40,
    }.get(transportation, 30)

    available_minutes = max(0, minutes - travel_buffer)

    # Short outings have two stops; longer outings can have three.
    stop_count = 2 if minutes < 120 else 3
    stop_count = min(stop_count, len(places))

    if stop_count == 0:
        return []

    # Choose places from different interest categories first.
    selected = []
    used_categories = set()

    for place in places:
        category = place.get("category", "activity")

        if category not in used_categories:
            selected.append(place)
            used_categories.add(category)

        if len(selected) >= stop_count:
            break

    # Fill remaining spots with nearby places.
    remaining_places = [
        place for place in places if place not in selected
    ]

    while len(selected) < stop_count and remaining_places:

        if selected:
            remaining_places.sort(
                key=lambda place: (
                    distance_miles(selected[-1], place)
                    if distance_miles(selected[-1], place) is not None
                    else float("inf")
                )
            )

        selected.append(remaining_places.pop(0))

    visit_minutes = (
        available_minutes // len(selected)
        if selected else 0
    )

    itinerary = []

    for index, place in enumerate(selected, start=1):
        itinerary.append({
            "stop": index,
            "name": place["name"],
            "address": place["address"],
            "category": place.get("category", "activity"),
            "minutes": visit_minutes,
            "maps_url": place.get("maps_url", ""),
        })

    # Add activity and spending recommendations.
    return add_budget_recommendations(itinerary, budget)

