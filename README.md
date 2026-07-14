# 🌍 Personal Carbon Footprint Calculator

A command-line tool for tracking your carbon footprint across transportation,
home energy, and diet — with real, cited emission factors (not made-up
numbers), benchmark comparisons against global/national averages, and
personalized reduction recommendations.

---

## 📋 Table of Contents

- [Features](#-features)
- [Data Sources](#-data-sources-read-this)
- [Demo](#-demo)
- [Folder Structure](#-folder-structure)
- [Technologies](#-technologies)
- [Installation](#-installation)
- [Usage](#-usage)
- [How Diet History Blending Works](#-how-diet-history-blending-works)
- [Known Limitations](#-known-limitations)
- [Running Tests](#-running-tests)
- [Troubleshooting / FAQ](#-troubleshooting--faq)
- [Future Work](#-future-work)
- [License](#-license)
- [Author](#-author)

---

## ✨ Features

- ✅ Log transportation activities (car, bus, train, flights) by distance
- ✅ Log home energy use (electricity with selectable grid intensity, natural gas)
- ✅ Track diet type over time with **full history** — correctly blends
  emissions across a period where your diet actually changed, rather than
  applying one diet type to the whole range
- ✅ Footprint summaries by category and date range
- ✅ **Benchmark comparison** — see how your annualized footprint compares
  to the global average, US average, and the IPCC 1.5°C target
- ✅ **Personalized recommendations** targeting your biggest contributor first
- ✅ Reduction goal tracking with pace-based progress
- ✅ 66 unit tests, including a real regression test for a bug caught during
  manual testing (see below)

---

## 📊 Data Sources (read this)

Every number this app uses is cited, not guessed. Verify or update these in
`config/emission_factors.json` if you want higher precision for your region:

| Category | Source |
|---|---|
| Car emissions (per gallon → per km) | EPA Greenhouse Gas Equivalencies Calculator (8,887 g CO2/gallon gasoline; 22.2 mpg average passenger vehicle) |
| Bus, train, flight (per passenger-km) | UK DESNZ/DEFRA Greenhouse Gas Conversion Factors 2025 |
| Electricity grid intensity | IEA Electricity 2025 report (global average ~445 g CO2/kWh); country figures compiled from IEA/EPA eGRID/DEFRA data |
| Natural gas | UK DESNZ/DEFRA Greenhouse Gas Conversion Factors 2025 (0.183 kg CO2e/kWh, gross CV basis) |
| Diet emissions | **Scarborough et al. 2014**, *"Dietary greenhouse gas emissions of meat-eaters, fish-eaters, vegetarians and vegans in the UK,"* Climatic Change — based on the EPIC-Oxford cohort study of 55,504 participants, standardized to a 2,000 kcal/day diet |
| Benchmarks (global/US average, IPCC target) | Global Carbon Project 2025 / Our World in Data; University of Michigan Center for Sustainable Systems; IPCC AR6 |

**Important caveat on precision:** car and electricity emission factors
vary enormously by vehicle efficiency and regional grid mix (electricity
alone ranges from ~0.03 kg/kWh in hydro-heavy Norway to ~0.70 kg/kWh in
coal-heavy grids). The figures here are reasonable defaults with selectable
tiers, not a substitute for your specific vehicle's fuel economy or your
utility's published emissions factor if you want higher accuracy.

---

## 🖥 Demo

```
Choose an option: 5
Start date (YYYY-MM-DD): 2026-07-01
End date (YYYY-MM-DD): 2026-07-10

=== Footprint Summary (2026-07-01 to 2026-07-10) ===
  Transportation: 9.5 kg CO2e
  Home Energy: 45.0 kg CO2e
  Diet: 56.3 kg CO2e

Total: 110.8 kg CO2e (0.111 tonnes CO2e)

How many days did that period cover? (for annualizing)
Days: 10

Annualized estimate: 4.04 tonnes CO2e/year
  vs Global Average (4.7t): 14% BELOW (-0.66t)
  vs US Average (16.0t): 75% BELOW (-11.96t)
  vs IPCC 1.5C Target (2030) (2.3t): 76% ABOVE (+1.74t)
```

---

## 📁 Folder Structure

```
carbon-calculator/
├── src/
│   ├── __init__.py
│   ├── main.py                    # CLI entry point
│   ├── models.py                    # ActivityLogEntry, DietHistoryEntry, ReductionGoal
│   ├── database.py                  # SQLite: activities, diet history, goal
│   ├── emissions_calculator.py       # Pure calc logic + diet-history blending
│   ├── benchmarks.py                 # Annualizing, benchmark comparison, recommendations
│   ├── validators.py                 # Input validation
│   ├── config.py                     # Settings + emission factors loader
│   └── logger_setup.py               # Logging configuration
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_database.py
│   ├── test_emissions_calculator.py     # Hand-verified diet-blending math
│   ├── test_benchmarks.py
│   ├── test_config.py                    # Regression test for the _comment leak bug
│   └── test_validators.py
├── config/
│   ├── settings.json                 # App paths
│   └── emission_factors.json          # Cited emission factor reference data
├── data/                              # SQLite DB created here at runtime (gitignored)
├── logs/                              # App logs (gitignored)
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🛠 Technologies

- **Python 3.11+**
- **SQLite3** (built-in `sqlite3`)
- **unittest** for testing
- Standard library only — no external dependencies to run the app

---

## ⚙️ Installation

```bash
git clone https://github.com/<your-username>/carbon-calculator.git
cd carbon-calculator

python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

pip install -r requirements.txt   # optional - only needed for coverage tool
```

---

## ▶️ Usage

```bash
python3 -m src.main
```

Suggested first run: log a few real transportation and energy activities
(options 1-2), set your current diet (option 3), then check option 5 to
see how you compare to global/national averages.

---

## 🧮 How Diet History Blending Works

Diet emissions aren't logged per-meal like a transportation trip — they're
a continuous daily rate. So instead of overwriting a single "current diet"
value, every diet change is appended to a history table with an effective
date. When summarizing a date range, the app walks day-by-day and applies
whichever diet was actually in effect on each individual day.

**Example:** if you were a "Medium Meat-Eater" through July 5th, then
switched to "Vegetarian" on July 6th, a summary for July 1–10 correctly
uses 5 days at the meat-eater rate and 5 days at the vegetarian rate —
not one rate applied to the whole 10 days. See
`tests/test_emissions_calculator.py::TestDietEmissionsForPeriod` for the
exact worked example this was verified against.

---

## ⚠️ Known Limitations

- **Car/electricity figures are tiered estimates, not your exact vehicle
  or utility.** See [Data Sources](#-data-sources-read-this) above.
- **No unit conversion** — home energy quantities must be entered in kWh;
  check your utility bill or convert (1 therm ≈ 29.3 kWh, 1 m³ natural gas ≈ 10.55 kWh).
- **"Compare to Benchmarks" and "Get Recommendations" each prompt for
  their own date range** rather than reusing one from a prior menu
  selection in the same session — a minor UX friction point, not a bug
  (see Future Work).

---

## 🧪 Running Tests

```bash
python3 -m unittest discover -s tests -v
```

Expected: **66 tests, all passing** — including a real regression test
(`test_config.py`) for a bug caught during manual CLI testing: nested
"_comment" documentation keys inside the emission factors JSON were
leaking into the CLI menus as if they were real selectable options,
which corrupted the numbering of every menu built from that data. Fixed
by making the comment-stripping logic recursive instead of top-level-only.

---

## ❓ Troubleshooting / FAQ

**Q: `ModuleNotFoundError: No module named 'src'`**
A: Run with `python3 -m src.main` from the project root, not `python3 src/main.py`.

**Q: My footprint seems way off from what I'd expect.**
A: Double check you selected the right vehicle size/grid tier, and that
home energy quantities are genuinely in kWh (not therms or cubic meters -
see Known Limitations).

**Q: Can I add my exact vehicle's fuel economy instead of a tier?**
A: Yes — edit `config/emission_factors.json` directly and add your own
entry to `transport_kg_per_km` with your vehicle's real g CO2/km figure
(usually on the manufacturer's spec sheet or your country's fuel economy label).

---

## 🚀 Future Work

- [ ] Remember the last-used date range within a session
- [ ] Unit conversion for energy (therms, cubic meters → kWh)
- [ ] Monthly/yearly trend charts
- [ ] CSV export of activity log and summaries
- [ ] Support for multiple household members

---

## 📄 License

MIT License — see [LICENSE](LICENSE).

---

## 👤 Author

**[Your Name]**
GitHub: [@your-username](https://github.com/your-username)
