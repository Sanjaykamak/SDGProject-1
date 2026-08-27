# SDG mapping

AI FloodSafe is an academic decision-support prototype. It does **not** claim to solve flooding, climate change, or urban inequality. It contributes to the SDGs by improving **information quality** for preparedness.

## SDG 11 — Sustainable Cities and Communities (primary)

**Target alignment (interpretive, academic):** make cities more inclusive, safe, resilient, and sustainable, including disaster risk reduction.

**How the application contributes:**

- Neighbourhood-scale risk instead of a single city-wide banner
- Visible shelters and remaining capacity
- Evacuation routes that avoid high-risk road segments
- Historical flood memory for local planning discussions

**Honest boundary:** authorities still operate official warnings, rescue, and shelter logistics. This tool only supports earlier, more localized assessment.

## SDG 13 — Climate Action (primary)

**Target alignment (interpretive):** strengthen resilience and adaptive capacity to climate-related hazards.

**How the application contributes:**

- Uses rainfall, river stage, soil saturation, and historical flood frequency
- Scenario mode shows how risk changes under heavier rain or river overflow
- Communicates uncertainty (probability, confidence, disclaimer)

**Honest boundary:** it does not reduce greenhouse-gas emissions or physically protect infrastructure.

## SDG 9 — Industry, Innovation and Infrastructure (supporting)

**How the application contributes:**

- Open local stack (FastAPI, SQLite, scikit-learn, OSM)
- Service abstractions so live weather/river/GIS/routing APIs can be added later without rewriting the product
- Data upload for analysts to inspect additional CSV sources

## Language to use in reports

Preferred: *“a decision-support and early-risk-assessment system that contributes to SDG 11 and SDG 13 by improving hyperlocal flood information and evacuation planning.”*

Avoid: *“this AI solves urban flooding”* or *“this system issues official emergency warnings.”*
