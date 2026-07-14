"""
main.py
-------
Command-line entry point for the Personal Carbon Footprint Calculator.

Run with:
    python -m src.main
"""

import sys
import os
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import load_config, load_emission_factors
from src.logger_setup import setup_logging
from src.database import Database
from src.models import ActivityLogEntry, DietHistoryEntry, ReductionGoal
from src.validators import is_valid_date, is_positive_number, is_valid_choice_number, choice_from_number
from src.emissions_calculator import (
    calculate_transport_emissions, calculate_electricity_emissions,
    calculate_natural_gas_emissions, summarize_footprint,
)
from src.benchmarks import annualize, compare_to_benchmark, generate_recommendations

MENU = """
==================================
   Personal Carbon Footprint Calculator
==================================
1. Log Transportation Activity
2. Log Home Energy Usage
3. Set/Update Diet Type
4. View Footprint Summary (Date Range)
5. Compare to Benchmarks
6. Get Reduction Recommendations
7. Set Reduction Goal
8. View Progress Toward Goal
9. View Activity Log
10. Delete Activity
11. Exit
==================================
"""


def prompt(text: str) -> str:
    return input(text).strip()


def choose_from_list(label: str, options: list) -> str:
    print(f"\n{label}:")
    for i, opt in enumerate(options, start=1):
        print(f"  {i}. {opt}")
    choice = prompt("Choose: ")
    while not is_valid_choice_number(choice, options):
        print("Invalid choice.")
        choice = prompt("Choose: ")
    return choice_from_number(choice, options)


def log_transportation_flow(db: Database, factors: dict):
    transport_options = list(factors["transport_kg_per_km"].keys())
    activity_type = choose_from_list("Transportation type", transport_options)

    km_str = prompt("Distance (km): ")
    while not is_positive_number(km_str):
        print("Must be a positive number.")
        km_str = prompt("Distance (km): ")
    km = float(km_str)

    date_str = prompt(f"Date (YYYY-MM-DD) [{date.today().isoformat()}]: ") or date.today().isoformat()
    while not is_valid_date(date_str):
        print("Invalid date.")
        date_str = prompt("Date (YYYY-MM-DD): ")

    co2e = calculate_transport_emissions(activity_type, km, factors["transport_kg_per_km"])
    entry = ActivityLogEntry(id=None, date=date_str, category="Transportation",
                              activity_type=activity_type, quantity=km, unit="km",
                              co2e_kg=co2e, notes="")
    db.add_activity(entry)
    print(f"✅ Logged: {km}km by {activity_type} = {co2e} kg CO2e")


def log_home_energy_flow(db: Database, factors: dict):
    energy_type = choose_from_list("Energy type", ["Electricity", "Natural Gas"])

    quantity_str = prompt("Quantity (kWh): ")
    while not is_positive_number(quantity_str):
        print("Must be a positive number.")
        quantity_str = prompt("Quantity (kWh): ")
    quantity = float(quantity_str)

    date_str = prompt(f"Date (YYYY-MM-DD) [{date.today().isoformat()}]: ") or date.today().isoformat()
    while not is_valid_date(date_str):
        print("Invalid date.")
        date_str = prompt("Date (YYYY-MM-DD): ")

    if energy_type == "Electricity":
        grid_options = list(factors["electricity_grid_kg_per_kwh"].keys())
        grid_choice = choose_from_list("Your electricity grid (closest match)", grid_options)
        grid_factor = factors["electricity_grid_kg_per_kwh"][grid_choice]
        co2e = calculate_electricity_emissions(quantity, grid_factor)
        activity_type = f"Electricity ({grid_choice})"
    else:
        co2e = calculate_natural_gas_emissions(quantity, factors["natural_gas_kg_per_kwh"])
        activity_type = "Natural Gas"

    entry = ActivityLogEntry(id=None, date=date_str, category="Home Energy",
                              activity_type=activity_type, quantity=quantity, unit="kWh",
                              co2e_kg=co2e, notes="")
    db.add_activity(entry)
    print(f"✅ Logged: {quantity}kWh {activity_type} = {co2e} kg CO2e")


def set_diet_flow(db: Database, factors: dict):
    diet_options = list(factors["diet_kg_per_day"].keys())
    diet_type = choose_from_list("Current diet type", diet_options)
    effective_date = prompt(f"Effective from (YYYY-MM-DD) [{date.today().isoformat()}]: ") or date.today().isoformat()
    while not is_valid_date(effective_date):
        print("Invalid date.")
        effective_date = prompt("Effective from (YYYY-MM-DD): ")

    db.add_diet_entry(DietHistoryEntry(id=None, effective_date=effective_date, diet_type=diet_type))
    print(f"✅ Diet set to '{diet_type}' effective {effective_date}.")


def get_date_range() -> tuple:
    start = prompt("Start date (YYYY-MM-DD): ")
    end = prompt("End date (YYYY-MM-DD): ")
    if not (is_valid_date(start) and is_valid_date(end)):
        print("❌ Invalid date(s).")
        return None, None
    return start, end


def view_summary_flow(db: Database, factors: dict) -> dict | None:
    start, end = get_date_range()
    if not start:
        return None

    activities = db.get_activities_in_range(start, end)
    diet_history = db.get_all_diet_history()
    summary = summarize_footprint(activities, diet_history, date.fromisoformat(start),
                                   date.fromisoformat(end), factors["diet_kg_per_day"])

    print(f"\n=== Footprint Summary ({start} to {end}) ===")
    for category, kg in summary["by_category_kg"].items():
        print(f"  {category}: {kg} kg CO2e")
    print(f"\nTotal: {summary['total_kg']} kg CO2e ({summary['total_tonnes']} tonnes CO2e)")
    if summary["diet_days_without_data"] > 0:
        print(f"  ⚠️  {summary['diet_days_without_data']} day(s) in this range have no diet data recorded.")

    return summary


def compare_benchmarks_flow(db: Database, factors: dict):
    summary = view_summary_flow(db, factors)
    if not summary:
        return

    print("\nHow many days did that period cover? (for annualizing)")
    days_str = prompt("Days: ")
    if not days_str.isdigit() or int(days_str) <= 0:
        print("❌ Invalid number of days.")
        return

    annualized = annualize(summary["total_kg"], int(days_str))
    print(f"\nAnnualized estimate: {annualized} tonnes CO2e/year")

    for label, benchmark in factors["benchmarks_tonnes_per_year"].items():
        result = compare_to_benchmark(annualized, benchmark)
        print(f"  vs {label} ({benchmark}t): {result['comparison_text']} ({result['difference_tonnes']:+.2f}t)")


def recommendations_flow(db: Database, factors: dict):
    summary = view_summary_flow(db, factors)
    if not summary:
        return
    print("\n-- Recommendations --")
    for rec in generate_recommendations(summary["by_category_kg"]):
        print(f"  💡 {rec}")


def set_goal_flow(db: Database):
    target_str = prompt("\nTarget annual footprint (tonnes CO2e/year): ")
    if not is_positive_number(target_str):
        print("❌ Must be a positive number.")
        return
    goal = ReductionGoal(target_tonnes_per_year=float(target_str), set_date=date.today().isoformat())
    db.set_goal(goal)
    print(f"✅ Goal set: {target_str} tonnes CO2e/year.")


def view_goal_progress_flow(db: Database, factors: dict):
    goal = db.get_goal()
    if not goal:
        print("\nNo goal set yet - use option 7 first.")
        return

    activities = db.get_all_activities()
    diet_history = db.get_all_diet_history()
    if not activities and not diet_history:
        print("\nNo activity logged yet.")
        return

    start = goal.set_date
    end = date.today().isoformat()
    days_elapsed = (date.today() - date.fromisoformat(start)).days + 1

    range_activities = db.get_activities_in_range(start, end)
    summary = summarize_footprint(range_activities, diet_history, date.fromisoformat(start),
                                   date.fromisoformat(end), factors["diet_kg_per_day"])
    annualized = annualize(summary["total_kg"], days_elapsed)

    print(f"\n-- Goal Progress (since {start}) --")
    print(f"Target: {goal.target_tonnes_per_year} tonnes/year")
    print(f"Current pace: {annualized} tonnes/year (based on {days_elapsed} day(s) logged)")
    if annualized <= goal.target_tonnes_per_year:
        print("✅ On track to meet your goal!")
    else:
        over_by = annualized - goal.target_tonnes_per_year
        print(f"⚠️  {over_by:.2f} tonnes/year over target - see recommendations (option 6).")


def view_activity_log_flow(db: Database):
    activities = db.get_all_activities()
    if not activities:
        print("\nNo activities logged yet.")
        return
    print(f"\n{'ID':<5}{'Date':<12}{'Category':<16}{'Type':<25}{'CO2e (kg)'}")
    print("-" * 75)
    for a in activities:
        print(f"{a.id:<5}{a.date:<12}{a.category:<16}{a.activity_type:<25}{a.co2e_kg}")


def delete_activity_flow(db: Database):
    activity_id_str = prompt("\nEnter activity ID to delete: ")
    if not activity_id_str.isdigit():
        print("❌ Invalid ID.")
        return
    if db.delete_activity(int(activity_id_str)):
        print("✅ Activity deleted.")
    else:
        print("❌ No activity found with that ID.")


def main():
    config = load_config()
    logger = setup_logging(config["log_file"])
    logger.info("Application started.")

    try:
        factors = load_emission_factors()
    except (FileNotFoundError, ValueError, KeyError) as e:
        print(f"❌ Could not load emission factors config: {e}")
        print("The app cannot calculate anything without this file. Exiting.")
        return

    db = Database(config["database_path"])

    try:
        while True:
            print(MENU)
            choice = prompt("Choose an option: ")

            if choice == "1":
                log_transportation_flow(db, factors)
            elif choice == "2":
                log_home_energy_flow(db, factors)
            elif choice == "3":
                set_diet_flow(db, factors)
            elif choice == "4":
                view_summary_flow(db, factors)
            elif choice == "5":
                compare_benchmarks_flow(db, factors)
            elif choice == "6":
                recommendations_flow(db, factors)
            elif choice == "7":
                set_goal_flow(db)
            elif choice == "8":
                view_goal_progress_flow(db, factors)
            elif choice == "9":
                view_activity_log_flow(db)
            elif choice == "10":
                delete_activity_flow(db)
            elif choice == "11":
                print("Goodbye! 🌍")
                logger.info("Application exited normally.")
                break
            else:
                print("❌ Invalid option, try again.")

    except KeyboardInterrupt:
        print("\nInterrupted. Exiting safely.")
        logger.warning("Application interrupted by user.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
