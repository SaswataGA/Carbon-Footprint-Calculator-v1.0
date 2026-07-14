"""
benchmarks.py
-------------
Pure functions for annualizing a footprint, comparing it to reference
benchmarks, and generating simple, actionable reduction recommendations.
"""


def annualize(total_kg: float, period_days: int) -> float:
    """Project a period's footprint to a 365-day equivalent, in tonnes CO2e."""
    if period_days <= 0:
        raise ValueError("period_days must be positive.")
    daily_average_kg = total_kg / period_days
    return round((daily_average_kg * 365) / 1000, 2)


def compare_to_benchmark(annualized_tonnes: float, benchmark_tonnes: float) -> dict:
    """Compare an annualized footprint to a benchmark figure."""
    if benchmark_tonnes <= 0:
        raise ValueError("benchmark_tonnes must be positive.")

    diff = annualized_tonnes - benchmark_tonnes
    percent_diff = (diff / benchmark_tonnes) * 100

    if diff > 0:
        comparison_text = f"{abs(percent_diff):.0f}% ABOVE"
    elif diff < 0:
        comparison_text = f"{abs(percent_diff):.0f}% BELOW"
    else:
        comparison_text = "equal to"

    return {
        "annualized_tonnes": annualized_tonnes,
        "benchmark_tonnes": benchmark_tonnes,
        "difference_tonnes": round(diff, 2),
        "percent_difference": round(percent_diff, 1),
        "comparison_text": comparison_text,
    }


def generate_recommendations(by_category_kg: dict) -> list[str]:
    """
    Return simple, actionable recommendations targeting the largest
    contributing category first - a straightforward but genuinely
    useful "focus your effort where it matters most" heuristic.
    """
    if not any(v > 0 for v in by_category_kg.values()):
        return ["Log some activities first to get personalized recommendations."]

    tips = {
        "Transportation": ("Your biggest source is transportation - consider combining trips, "
                            "using public transit, or carpooling for regular routes."),
        "Home Energy": ("Your biggest source is home energy - check if your utility offers a "
                         "renewable energy plan, and consider efficiency upgrades like LED bulbs "
                         "or better insulation."),
        "Diet": ("Your biggest source is diet - even cutting back from daily to occasional red "
                 "meat can meaningfully reduce this category."),
    }

    sorted_categories = sorted(by_category_kg.items(), key=lambda item: item[1], reverse=True)
    recommendations = [tips[sorted_categories[0][0]]]

    for category, value in sorted_categories[1:]:
        if value > 0:
            recommendations.append(
                f"Your {category.lower()} footprint is also worth a look "
                f"({value:.1f} kg CO2e this period)."
            )

    return recommendations
