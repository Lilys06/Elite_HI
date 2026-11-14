# Python data-structure pattern

# Tiers functionality: Core, Applied, Advanced

def get_categories(): 
    return [
        {
            "id": "core",
            "title": "Core",
            "tier": 1, 
            "tagline": "Fundamental skills for all learners.",

        },
        {
            "id": "applied",
            "title": "Applied",
            "tier": 2,
            "tagline": "Practical application of core skills.",

        },
        {
            "id": "advanced",
            "title": "Advanced",
            "tier": 3,
            "tagline": "Advanced problem-solving and critical thinking.",

        },
    ]


GATING_RULES = {
    "applied": {"requires": ["core"], "threshold": 100},
    "advanced": {"requires": ["core", "applied"], "threshold": 100},
}

# One module holding COMPETENCIES (inclduing Core: clincial informatics, Core: project management, Applied: data mining, Applied: Process Development, Advanced: AI prompting, Advanced: Develop an App) as a list of dicts — each with id, title, tier, tagline, and challenges as nested dicts with type and the answer key or rubric. 

def get_competencies():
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
            "id": "project_management",
            "title": "Project Management",
            "tier": 1,
            "tagline": "Planning and executing projects effectively.",
            "challenges": [
                {"type": "auto-graded", "answer_key": {"q1": "C", "q2": "D"}},
                {"type": "rubric-scored", "rubric": {"criteria1": 8, "criteria2": 12}},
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
    ]


# Three small functions to write:
# * score_challenge() — grades one submission (auto-graded or rubric-scored)

#NOTES for this function the exact name comparsion may not work because of the types in the HTML docs
# Either change the exact type wording or string parse here

def score_challenge(challenge, submission):
    if challenge["type"] == "auto_graded":
        score = sum (1 for q, ans in challenge["answer_key"].items() if submission.get (q) == ans)
        return score / len (challenge["answer_key"]) * 100 # percentage
    elif challenge["type"] == "rubric-scored":
        score = sum(submission.get(criteria, 0)) #fix
        max_score = sum(challenge["rubric"].values())
        return score / max_score * 100 # percentage
    else:
        raise ValueError ("Unknown challenge type")

# * compute_progress(student_id) — returns per-competency and overall percentages

def compute_progress(student_id):
    

# * check_gating(student_id) — implements the concept's rule: both Core mastered unlocks Applied; Core + Applied unlocks Advanced

def check_gating(student_id):
    
