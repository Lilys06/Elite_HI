import sqlite3
import os

GATING_RULES = {
    "applied":  {"requires": ["core"], "threshold": 100},
    "advanced": {"requires": ["core", "applied"], "threshold": 100}
}

def get_categories():
    # Tier metadata only, no challenge data lives here.
    return [
        {"id": "core", "title": "Core", "tier": 1, "tagline": "Fundamental skills for all learners."},
        {"id": "applied",  "title": "Applied", "tier": 2, "tagline": "Practical application of core skills."},
        {"id": "advanced", "title": "Advanced", "tier": 3, "tagline": "Advanced problem-solving and critical thinking."},
    ]

def get_competencies():
    """The six playable competencies, each with its challenges.
    A challenge's id is built as f'{competency_id}_{index}' so it
    matches the challenge_id column in the progress table."""
    return [
        {
            "id": "clinical_informatics",
            "title": "Clinical Informatics",
            "tier": 1,
            "tagline": "Understanding healthcare data and systems.",
            "challenges": [
                {"type": "auto-graded", "answer_key": {"q1": "A", "q2": "B"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 5, "criteria2": 10}},
            ],
        },
        {
            "id": "health_standards",  
            "title": "Health Standards & Vocabulary",
            "tier": 1,
            "tagline": "The standards stack every HI student needs.",
            "challenges": [
                {"type": "auto-graded", "answer_key": {"q1": "A", "q2": "B"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 5, "criteria2": 10}},
            ],
        },
        {
            "id": "data_mining",
            "title": "Data Mining",
            "tier": 2,
            "tagline": "Extracting insights from large datasets.",
            "challenges": [
                {"type": "auto-graded", "answer_key": {"q1": "E", "q2": "F"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 10, "criteria2": 15}},
            ],
        },
        {
            "id": "process_development",
            "title": "Process Development",
            "tier": 2,
            "tagline": "Designing and improving workflows.",
            "challenges": [
                {"type": "auto-graded", "answer_key": {"q1": "G", "q2": "H"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 12, "criteria2": 18}},
            ],
        },
        {
            "id": "ai_prompting",
            "title": "AI Prompting",
            "tier": 3,
            "tagline": "Prompt design, LLM use in healthcare.",
            "challenges": [  # placeholder keys — swap in the real ones later
                {"type": "auto-graded", "answer_key": {"q1": "G", "q2": "H"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 12, "criteria2": 18}},
            ],
        },
        {
            "id": "develop_an_app",
            "title": "Develop an App",
            "tier": 3,
            "tagline": "Build and demo a small health app prototype.",
            "challenges": [  # placeholder keys — swap in the real ones later
                {"type": "auto-graded", "answer_key": {"q1": "G", "q2": "H"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 12, "criteria2": 18}},
            ],
        },
    ]

# ============================================================
# SCORING — two functions, one dispatcher
# ============================================================

def score_auto_graded(challenge, submission):
    """Grade one auto-graded challenge: count answers that match
    the answer key, return a percentage (0-100)."""
    answer_key = challenge["answer_key"]
    correct = sum(1 for q, ans in answer_key.items() if submission.get(q) == ans)
    return correct / len(answer_key) * 100

def score_rubric(challenge, submission):
    """Grade one rubric-scored challenge: the submission holds the
    awarded points per criterion, challenge['rubric'] holds the max
    per criterion. Returns a percentage (0-100).
    Works with any rubric maxes (5/10, 12/18, whatever) because it
    normalizes by the total."""
    rubric = challenge["rubric"]
    awarded = sum(submission.get(criterion, 0) for criterion in rubric)
    max_score = sum(rubric.values())
    if max_score == 0:
        return 0
    return awarded / max_score * 100

def score_challenge(challenge, submission):
    """Dispatcher: route by challenge['type'].
    The type string must match the HTML exactly —
    'auto-graded' or 'rubric-scored', hyphens included."""
    challenge_type = challenge["type"]
    if challenge_type == "auto-graded":
        return score_auto_graded(challenge, submission)
    elif challenge_type == "rubric-scored":
        return score_rubric(challenge, submission)
    else:
        raise ValueError(f"Unknown challenge type: {challenge_type!r}")

# ============================================================
# PROGRESS — SQLite stores the state, Python computes the %s
# ============================================================

def record_progress(student_id, competency_id, challenge_index, score, db_path = "Elite_HI.db"):
    """Store one graded challenge score in the progress table.
    challenge_id follows the f'{competency_id}_{index}' pattern so
    compute_progress() can find it again. Re-submitting the same
    challenge updates the row (composite key) and bumps attempts."""
    
    challenge_id = f"{competency_id}_{challenge_index}"
    status = "mastered" if score >= 100 else "submitted"

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "SELECT attempts FROM progress WHERE student_id = ? AND challenge_id = ?",
        (student_id, challenge_id),
    )
    row = cur.fetchone()
    attempts = (row[0] + 1) if row else 1
    cur.execute(
        """INSERT OR REPLACE INTO progress
           (student_id, challenge_id, status, score, attempts, submitted_at)
           VALUES (?, ?, ?, ?, ?, datetime('now'))""",
        (student_id, challenge_id, status, score, attempts),
    )
    conn.commit()
    conn.close()

def _progress_label(percent):
    """Display-ready label for a percentage."""
    if percent >= 100:
        return "Mastered"
    if percent == 0:
        return "Not started"
    return "In progress"

def compute_progress(student_id, db_path="Elite_HI.db"):
    """Per-competency + overall percentages for one student.
    Each challenge's stored score (0-100) is averaged within its
    competency; the overall % is the average across competencies.
    Returns {"per_competency": {id: {"percent": n, "label": "..."}},
             "overall": {"percent": n, "label": "..."}}"""

    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "SELECT challenge_id, score FROM progress WHERE student_id = ?",
        (student_id,),
    )
    scores = {row[0]: (row[1] or 0) for row in cur.fetchall()}
    conn.close()

    per_competency = {}
    for comp in get_competencies():
        challenge_scores = [
            scores.get(f"{comp['id']}_{i}", 0)
            for i in range(len(comp["challenges"]))
        ]
        percent = round(sum(challenge_scores) / len(challenge_scores))
        per_competency[comp["id"]] = {
            "percent": percent,
            "label": _progress_label(percent),
        }

    overall_percent = round(
        sum(v["percent"] for v in per_competency.values()) / len(per_competency)
    )
    return {
        "per_competency": per_competency,
        "overall": {"percent": overall_percent, "label": _progress_label(overall_percent)},
    }

def _tier_number(tier_id):
    """Map a tier id ('core') to its number (1)."""
    return {c["id"]: c["tier"] for c in get_categories()}[tier_id]

def check_gating(student_id, db_path="elite_hi.db"):
    """Which tiers can this student enter right now?
    Core is always open. Applied needs every Core competency at the
    threshold; Advanced needs Core AND Applied there."""
    
    progress = compute_progress(student_id, db_path)["per_competency"]
    unlocked = {"core": True}
    for tier_id, rules in GATING_RULES.items():
        ok = True
        for required_tier in rules["requires"]:
            for comp in get_competencies():
                if comp["tier"] == _tier_number(required_tier):
                    if progress[comp["id"]]["percent"] < rules["threshold"]:
                        ok = False
        unlocked[tier_id] = ok
    return unlocked


