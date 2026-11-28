# generate_progress.py — writes progress.json + progress.js for the HTML pages
# Run this after any score changes; the HTML always shows the last generated numbers.

import json
from datetime import datetime

import elite_hi  # our own module — reuse its functions, don't duplicate logic

# --- Settings: set DB_PATH to your actual database filename ---
DB_PATH = "Elite_HI.db"
STUDENT_ID = 1  # the test student 
OUTPUT_JSON = "progress.json"
OUTPUT_JS = "progress.js"


def main():
    # Pull the numbers from elite_hi.py itself — one source of truth.
    progress = elite_hi.compute_progress(STUDENT_ID, DB_PATH)
    gating = elite_hi.check_gating(STUDENT_ID, DB_PATH)

    data = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "student_id": STUDENT_ID,
        "per_competency": progress["per_competency"],
        "overall": progress["overall"],
        "tiers_unlocked": gating,
    }

    # File 1: plain JSON — handy for reading by hand or a future fetch().
    with open(OUTPUT_JSON, "w") as f:
        json.dump(data, f, indent=2)

    # File 2: the same data as a JS variable. WHY both files exist:
    # browsers block fetch() on pages opened by double-click (file://),
    # but a <script src="progress.js"> always works — so the HTML
    # gets the numbers either way.
    
    with open(OUTPUT_JS, "w") as f:
        f.write("const ELITE_HI_PROGRESS = ")
        json.dump(data, f, indent=2)
        f.write(";\n")

    print(f"Done — overall: {data['overall']['percent']}%")


if __name__ == "__main__":
    main()