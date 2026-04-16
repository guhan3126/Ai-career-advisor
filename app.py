from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


# -----------------------------
# Knowledge Base: Rule Definitions
# -----------------------------

def build_knowledge_base():
    """
    Knowledge base for the expert system.

    Each rule has:
    - name: label for the rule
    - condition: function that checks if the rule applies for a given profile
    - effects: how much to add to each branch's score
    - reason: human-readable explanation for why this rule fired
    """
    rules = [
        {
            "name": "Interest: Coding",
            "condition": lambda p: p["interest"] == "coding",
            "effects": {
                "CSE": 3,
                "IT": 3,
                "ACCOUNTING": 1,
                "COMMERCE": 1,
            },
            "reason": "You prefer coding, which strongly matches software tracks (CSE/IT) and can also help with analytics in commerce/accounts.",
        },
        {
            "name": "Interest: Hardware",
            "condition": lambda p: p["interest"] == "hardware",
            "effects": {
                "ECE": 4,
                "CIVIL": 2,
                "MECH": 3,
            },
            "reason": "You enjoy hardware/electronics, which fits embedded/electronics plus mechanical/civil engineering work.",
        },
        {
            "name": "Interest: Mixed",
            "condition": lambda p: p["interest"] == "mixed",
            "effects": {
                "CSE": 2,
                "IT": 2,
                "ECE": 2,
                "CIVIL": 1,
                "MECH": 1,
                "MEDICAL": 1,
            },
            "reason": "Mixed interest supports cross-domain work: computing + applied engineering, and some healthcare/biotech roles too.",
        },
        {
            "name": "Math: High",
            "condition": lambda p: p["math_level"] == "high",
            "effects": {
                "CSE": 2,
                "IT": 1,
                "ECE": 2,
                "CIVIL": 2,
                "MECH": 2,
                "MEDICAL": 2,
            },
            "reason": "High math comfort helps across advanced engineering (ECE/CIVIL/MECH) and analytical healthcare tracks.",
        },
        {
            "name": "Math: Medium",
            "condition": lambda p: p["math_level"] == "medium",
            "effects": {
                "CSE": 1,
                "IT": 2,
                "ECE": 1,
                "CIVIL": 1,
                "MECH": 1,
                "MEDICAL": 1,
                "COMMERCE": 1,
                "ACCOUNTING": 1,
            },
            "reason": "With medium math, you can do well in IT/CSE and also in commerce/accounting and many healthcare programs.",
        },
        {
            "name": "Math: Low",
            "condition": lambda p: p["math_level"] == "low",
            "effects": {
                "IT": 2,
                "COMMERCE": 2,
                "ACCOUNTING": 3,
                "MEDICAL": 1,
            },
            "reason": "Lower math comfort usually fits commerce/accounting tracks well, while IT remains manageable.",
        },
        {
            "name": "Communication: High",
            "condition": lambda p: p["communication"] == "high",
            "effects": {
                "COMMERCE": 3,
                "ACCOUNTING": 3,
                "MEDICAL": 2,
                "IT": 1,
                "CSE": 1,
            },
            "reason": "Strong communication helps in healthcare and business roles (commerce/accounting), plus teamwork-heavy software.",
        },
        {
            "name": "Communication: Low",
            "condition": lambda p: p["communication"] == "low",
            "effects": {
                "ECE": 1.5,
                "CIVIL": 1.5,
                "MECH": 1.5,
                "IT": 0.5,
            },
            "reason": "Lower communication comfort can still work in technical/lab/field-heavy tracks like engineering labs and mechanics/civil sites.",
        },
        {
            "name": "Communication: Medium",
            "condition": lambda p: p["communication"] == "medium",
            "effects": {
                "COMMERCE": 2,
                "ACCOUNTING": 1.5,
                "MEDICAL": 1,
                "IT": 1,
                "CSE": 0.5,
            },
            "reason": "Medium communication supports a mix: business-friendly roles and collaborative engineering/healthcare work.",
        },
        {
            "name": "Problem Solving: High",
            "condition": lambda p: p["problem_solving"] == "high",
            "effects": {
                "CSE": 3,
                "IT": 2,
                "ECE": 2,
                "CIVIL": 1.5,
                "MECH": 1.5,
                "MEDICAL": 2,
                "ACCOUNTING": 0.5,
            },
            "reason": "High problem-solving is great for engineering design and also for diagnostic/analytical thinking in healthcare.",
        },
        {
            "name": "Problem Solving: Medium",
            "condition": lambda p: p["problem_solving"] == "medium",
            "effects": {
                "CSE": 1.5,
                "IT": 1.5,
                "ECE": 1,
                "CIVIL": 1,
                "MECH": 1,
                "MEDICAL": 1,
                "COMMERCE": 0.8,
                "ACCOUNTING": 0.8,
            },
            "reason": "Medium problem-solving fits most tracks: engineering foundations plus business/finance decision-making and healthcare logic.",
        },
        {
            "name": "Problem Solving: Low",
            "condition": lambda p: p["problem_solving"] == "low",
            "effects": {
                "COMMERCE": 1.5,
                "ACCOUNTING": 2,
                "MEDICAL": 0.8,
                "IT": 0.3,
            },
            "reason": "If debugging/logic is hard right now, business and accounting pathways can be more approachable while you build confidence step-by-step.",
        },
        {
            "name": "Career Goal: Job",
            "condition": lambda p: p["career_goal"] == "job",
            "effects": {
                "IT": 3,
                "CSE": 2,
                "ECE": 1.5,
                "CIVIL": 2,
                "MECH": 1.5,
                "MEDICAL": 2.5,
                "COMMERCE": 2.5,
                "ACCOUNTING": 2,
            },
            "reason": "For job-focused goals, most fields offer entry roles; IT/CSE and healthcare/business tracks are especially common.",
        },
        {
            "name": "Career Goal: Startup",
            "condition": lambda p: p["career_goal"] == "startup",
            "effects": {
                "CSE": 3,
                "IT": 2.5,
                "COMMERCE": 1.5,
                "ACCOUNTING": 1,
                "MECH": 0.5,
                "ECE": 0.5,
            },
            "reason": "Startup paths often reward software-product thinking, but business/commerce skills also help with marketing and operations.",
        },
        {
            "name": "Career Goal: Research",
            "condition": lambda p: p["career_goal"] == "research",
            "effects": {
                "CSE": 2,
                "ECE": 3,
                "MEDICAL": 3,
                "CIVIL": 1.2,
                "MECH": 1,
                "IT": 1,
            },
            "reason": "Research goals align with advanced engineering (ECE/CSE) and also healthcare/medical analysis and lab work.",
        },
    ]
    return rules


RULES = build_knowledge_base()

# -----------------------------
# Career content (fast + original)
# -----------------------------
CAREER_CONTENT = {
    "CSE": {
        "roles": [
            "Software Engineer (Backend / Full-Stack)",
            "Application Developer",
            "Data/ML Engineer (entry track)",
            "DevOps / Automation Engineer (junior)",
            "Systems Engineer (support track)",
        ],
        "roadmap": [
            "0-3 months: Pick one language deeply + revise DSA basics + build 1 mini project.",
            "3-6 months: Learn databases + APIs; ship 2 portfolio projects end-to-end.",
            "6-12 months: Practice system design basics; contribute to an open-source/community project.",
            "12+ months: Prepare for interviews (DSA + projects) and internships with strong GitHub demos.",
        ],
        "projects": [
            "College hiring assistant (job feeds + filter + saved lists).",
            "Campus events planner (calendar + reminders + admin panel).",
            "Personal analytics dashboard (data import + charts + exports).",
            "Career recommender (rule-based or ML-lite) with explainable output.",
        ],
    },
    "IT": {
        "roles": [
            "Software Engineer (IT-focused applications)",
            "Systems / Network Analyst (entry track)",
            "Cloud Support / Cloud Engineer (junior)",
            "Product Support Engineer",
            "Implementation / Integration Engineer",
        ],
        "roadmap": [
            "0-3 months: Strengthen programming + focus on web/API basics + version control.",
            "3-6 months: Learn databases + deployment basics (Linux + Docker basics).",
            "6-12 months: Build integration projects (APIs + automation); do one cloud lab + document it.",
            "12+ months: Prepare for interviews and internships using 2-3 strong deployment-ready projects.",
        ],
        "projects": [
            "Internship tracker (applications + status + reminders + analytics).",
            "IT automation bot (scripts + API calls + reports).",
            "Mini helpdesk system (tickets + status + role-based views).",
            "Cloud deployment demo (CI/CD + monitoring dashboard).",
        ],
    },
    "ECE": {
        "roles": [
            "Embedded Systems Engineer (entry track)",
            "IoT Engineer",
            "Hardware Design Engineer (junior track)",
            "VLSI / Digital Design (entry track)",
            "Signal Processing / Robotics (beginner track)",
        ],
        "roadmap": [
            "0-3 months: Core electronics fundamentals + start one microcontroller/embedded tutorial series.",
            "3-6 months: Build 1-2 embedded/IoT projects with sensors + data logging.",
            "6-12 months: Learn basic digital design concepts + practice debugging with test boards.",
            "12+ months: Prepare portfolio with demos, documentation, and internship-ready lab skills.",
        ],
        "projects": [
            "Smart sensor node (temperature/humidity + dashboard + alerts).",
            "IoT-based plant monitor (data logging + thresholds).",
            "Simple embedded car/robot controller (with clear testing notes).",
            "Digital logic practice set (simulations + explanation write-ups).",
        ],
    },
    "MEDICAL": {
        "roles": [
            "Medical Lab Technologist (entry track)",
            "Healthcare Assistant / Nurse (entry track)",
            "Clinical Research Assistant",
            "Health Data / Analytics Associate (entry)",
            "Medical Coding / Documentation (entry)",
        ],
        "roadmap": [
            "0-3 months: Strengthen biology/chemistry basics + learn core medical terms.",
            "3-6 months: Practice case studies + basic lab/clinical workflow concepts.",
            "6-12 months: Build a mini portfolio (projects + notes + short certifications).",
            "12+ months: Prepare for higher studies / internships with strong documentation and references.",
        ],
        "projects": [
            "Personal health journal (symptoms + logs + simple insights).",
            "Medicine reminder + visit tracker (with timeline + export).",
            "Medical FAQ assistant (rule-based answers + printable summary).",
            "Health data dashboard (CSV import + charts + trends).",
        ],
    },
    "ACCOUNTING": {
        "roles": [
            "Junior Accountant",
            "Account Assistant / Bookkeeping trainee",
            "Financial Analyst (entry track)",
            "Tax Associate (entry track)",
            "Auditor trainee",
        ],
        "roadmap": [
            "0-3 months: Learn fundamentals (journals, ledgers, ratios, basic taxation idea).",
            "3-6 months: Master spreadsheets + accounting formats + reconciliation basics.",
            "6-12 months: Build real-style case projects (invoices, payments, statements).",
            "12+ months: Prepare for internships + certifications (as required by your country).",
        ],
        "projects": [
            "Expense & income ledger (categories + monthly summaries).",
            "Invoice generator + payment status tracker.",
            "Reconciliation helper (bank CSV -> match + report).",
            "Mini audit checklist tool (rule-based + export).",
        ],
    },
    "COMMERCE": {
        "roles": [
            "Business Analyst (entry track)",
            "Business Development Associate",
            "Marketing / Sales Operations trainee",
            "Supply Chain / Operations coordinator",
            "E-commerce coordinator",
        ],
        "roadmap": [
            "0-3 months: Learn commerce basics (economics, business models, markets).",
            "3-6 months: Practice communication + basic finance concepts + Excel dashboards.",
            "6-12 months: Build portfolio projects (dashboards, trackers, growth experiments).",
            "12+ months: Interview prep + internships with measurable outcomes.",
        ],
        "projects": [
            "E-commerce product tracker (prices, availability, notifications).",
            "Internship/job application tracker + analytics.",
            "Marketing campaign dashboard (inputs -> performance summary).",
            "Business idea validator (survey + scoring template).",
        ],
    },
    "CIVIL": {
        "roles": [
            "Site / Junior Civil Engineer",
            "Structural design intern (entry track)",
            "Surveyor / Measurement trainee",
            "Transportation / Infrastructure assistant",
            "Water resources / environmental assistant",
        ],
        "roadmap": [
            "0-3 months: Basics of engineering mechanics + surveying fundamentals.",
            "3-6 months: Learn CAD fundamentals + construction workflow basics.",
            "6-12 months: Build 1-2 civil-style calculators/planners (estimation + schedules).",
            "12+ months: Prepare portfolio with drawings, documentation, and internship proof.",
        ],
        "projects": [
            "Material estimator (cement/sand/steel -> rough estimation).",
            "Construction timeline planner (tasks + milestones + reminders).",
            "Site survey note organizer (data capture + report export).",
            "Water tank sizing calculator (basic physics-based tool).",
        ],
    },
    "MECH": {
        "roles": [
            "Mechanical Design Engineer (entry track)",
            "Manufacturing / Production trainee",
            "Maintenance / Reliability engineer (entry track)",
            "CAD Technician (mechanical)",
            "Robotics (mechanical) assistant",
        ],
        "roadmap": [
            "0-3 months: Learn core mechanics basics + reading engineering diagrams.",
            "3-6 months: Practice CAD + basic manufacturing concepts.",
            "6-12 months: Build practical mini-tools (calculators + simulations with assumptions).",
            "12+ months: Prepare portfolio demos + internship-ready explanations and testing notes.",
        ],
        "projects": [
            "Thermodynamics helper (temperature/heat calculations with assumptions).",
            "Machine maintenance scheduler (parts + intervals + reminders).",
            "CAD-to-project documentation template (report generator).",
            "Mechanical design quiz + explanation system (rule-based).",
        ],
    },
}

BRANCH_LABELS = {
    "CSE": "Computer Science (CSE)",
    "IT": "Information Technology (IT)",
    "ECE": "Electronics (ECE)",
    "MEDICAL": "Medical / Healthcare",
    "ACCOUNTING": "Accounting / Finance",
    "COMMERCE": "Commerce / Business",
    "CIVIL": "Civil Engineering",
    "MECH": "Mechanical Engineering",
}


def get_career_plan(branch):
    """
    Return a structured career plan used by the frontend.
    Kept rule-based/offline so it works fast without external APIs.
    """
    return CAREER_CONTENT.get(
        branch,
        {"roles": [], "roadmap": [], "projects": []},
    )


# -----------------------------
# Inference Engine
# -----------------------------

def run_inference(profile):
    """
    Inference engine that applies the rules to the user profile.

    Returns:
    - result_branch: recommended branch (string)
    - explanations: list of textual reasons
    - confidence: confidence percentage (0-100)
    - alternative_branch: second-best branch based on score
    """
    scores = {k: 0 for k in BRANCH_LABELS.keys()}
    explanations = []

    # Apply each rule to update scores and collect explanations.
    for rule in RULES:
        if rule["condition"](profile):
            for branch, delta in rule["effects"].items():
                scores[branch] += delta
            explanations.append(rule["reason"])

    # If no rule fired (very unlikely with given inputs), provide a default message.
    if not explanations:
        explanations.append(
            "Your profile is balanced and does not strongly favor any single branch."
        )

    # Determine best and alternative branches.
    sorted_branches = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    best_branch, best_score = sorted_branches[0]
    alt_branch, alt_score = sorted_branches[1]

    total_score = sum(scores.values())
    if total_score == 0:
        confidence = 0
    else:
        # Confidence is proportional to how dominant the best branch is.
        confidence = int(round((best_score / total_score) * 100))

    return best_branch, explanations, confidence, alt_branch, scores


# -----------------------------
# Flask Routes
# -----------------------------

@app.route("/")
def index():
    """Render the main UI page."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Analyze the user's profile and return an AI-style decision report.

    Expects JSON with:
    - interest: coding/hardware/mixed
    - math_level: low/medium/high
    - communication: low/medium/high
    - problem_solving: low/medium/high
    - career_goal: job/startup/research
    """
    data = request.get_json(silent=True) or {}

    required_fields = [
        "interest",
        "math_level",
        "communication",
        "problem_solving",
        "career_goal",
    ]

    missing = [f for f in required_fields if f not in data or not data[f]]
    if missing:
        return (
            jsonify(
                {
                    "status": "error",
                    "message": f"Missing fields: {', '.join(missing)}",
                }
            ),
            400,
        )

    profile = {
        "interest": data["interest"],
        "math_level": data["math_level"],
        "communication": data["communication"],
        "problem_solving": data["problem_solving"],
        "career_goal": data["career_goal"],
    }

    best_branch, explanations, confidence, alt_branch, scores = run_inference(profile)

    career_plan = get_career_plan(best_branch)
    alternative_career_plan = get_career_plan(alt_branch)

    response = {
        "status": "ok",
        "result_branch": best_branch,
        "explanations": explanations,
        "confidence": confidence,
        "alternative_branch": alt_branch,
        "raw_scores": scores,
        "branch_labels": BRANCH_LABELS,
        "career_plan": career_plan,
        "alternative_career_plan": alternative_career_plan,
    }
    return jsonify(response)


if __name__ == "__main__":
    # Run on localhost:8888 for demo purposes.
    app.run(host="0.0.0.0", port=8888, debug=True)

