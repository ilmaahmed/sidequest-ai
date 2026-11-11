
import json
import csv
from pathlib import Path
from collections import Counter

from planner import create_itinerary

BASE_DIR = Path(__file__).resolve().parent
RUNS_PER_CASE = 3


def make_test_places(categories):
    """Create example places without using Google Places."""
    places = []

    for index, category in enumerate(categories):
        places.append({
            "name": f"Test {category.title()} {index + 1}",
            "address": f"{index + 1} Example Street, Atlanta, GA",
            "category": category,
            "latitude": 33.75 + index * 0.001,
            "longitude": -84.39 + index * 0.001,
            "maps_url": ""
        })

    return places


def evaluate_case(case):
    """Run one test and check the itinerary rules."""
    places = make_test_places(case["categories"])

    try:
        itinerary = create_itinerary(
            places,
            case["free_time"],
            case["budget"],
            case["transportation"]
        )

        total_minutes = round(float(case["free_time"]) * 60)

        activity_minutes = sum(
            stop["minutes"] for stop in itinerary
        )

        suggested_spending = sum(
            stop["suggested_spending"] for stop in itinerary
        )

        budget = float(case["budget"])

        checks = {
            "expected_stop_count": (
                len(itinerary) == case["expected_stops"]
            ),
            "within_time_budget": (
                activity_minutes <= total_minutes
            ),
            "within_money_budget": (
                suggested_spending <= budget + 0.01
            ),
            "has_activity_ideas": all(
                bool(stop.get("activity_idea"))
                for stop in itinerary
            ),
            "valid_stop_data": all(
                bool(stop.get("name"))
                and bool(stop.get("address"))
                and stop.get("minutes", -1) >= 0
                for stop in itinerary
            ),
            "no_duplicate_places": (
                len({stop["name"] for stop in itinerary})
                == len(itinerary)
            )
        }

        # For an empty result, don't count missing ideas as a failure.
        if not itinerary and not places:
            checks["has_activity_ideas"] = True

        passed = all(checks.values())

        return {
            "passed": passed,
            "checks": checks,
            "stops": len(itinerary),
            "activity_minutes": activity_minutes,
            "suggested_spending": round(suggested_spending, 2),
            "error": ""
        }

    except Exception as error:
        return {
            "passed": False,
            "checks": {},
            "stops": 0,
            "activity_minutes": 0,
            "suggested_spending": 0,
            "error": str(error)
        }


def main():
    with open(BASE_DIR / "test_cases.json", encoding="utf-8") as file:
        cases = json.load(file)

    results = []

    print("\nSIDEQUEST EVALUATION")
    print("=" * 45)

    for case in cases:
        for run in range(1, RUNS_PER_CASE + 1):
            result = evaluate_case(case)

            row = {
                "case_id": case["id"],
                "case_name": case["name"],
                "run": run,
                "passed": result["passed"],
                "stops": result["stops"],
                "activity_minutes": result["activity_minutes"],
                "suggested_spending": result["suggested_spending"],
                "failed_checks": ", ".join(
                    key
                    for key, passed in result["checks"].items()
                    if not passed
                ),
                "error": result["error"]
            }

            results.append(row)

            status = "PASS" if row["passed"] else "FAIL"
            print(
                f"Case {case['id']:02d}, Run {run}: {status}"
            )

    output_file = BASE_DIR / "evaluation_results.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )
        writer.writeheader()
        writer.writerows(results)

    total_runs = len(results)
    successful_runs = sum(row["passed"] for row in results)

    pass_at_1 = successful_runs / total_runs

    case_results = {}
    for row in results:
        case_results.setdefault(row["case_id"], []).append(
            row["passed"]
        )

    all_three_pass = sum(
        all(runs) for runs in case_results.values()
    )

    pass_cubed = all_three_pass / len(case_results)

    print("\n" + "=" * 45)
    print(f"Total runs: {total_runs}")
    print(f"Successful runs: {successful_runs}")
    print(f"Pass@1: {pass_at_1:.1%}")
    print(f"Pass^3: {pass_cubed:.1%}")
    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    main()
