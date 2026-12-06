"""Rule-based knowledge base and forward-chaining inference engine
for the Symptom-Based Health Advisory Expert System.
"""

from typing import Any

SYMPTOM_RULES: dict[str, dict[str, Any]] = {
    "fever": {
        "id": "fever",
        "label": "Fever",
        "doctor_prompt": (
            "You selected Fever. Like a doctor's initial check, please let me know: "
            "are you experiencing any other symptoms below, or only fever?"
        ),
        "normal_followups": [
            {"id": "chills", "label": "Mild chills or shivering"},
            {"id": "body_ache", "label": "Body ache or joint soreness"},
            {"id": "fatigue", "label": "Fatigue / weakness"},
            {"id": "loss_appetite", "label": "Loss of appetite"},
            {"id": "mild_headache", "label": "Mild headache"},
        ],
        "dangerous_followups": [
            {
                "id": "high_fever_39_5",
                "label": "Very high fever (> 39.5 °C / 103 °F)",
                "rule_id": "RF-FEV-01",
                "reason": "Hyperpyrexia risks dehydration and requires prompt medical evaluation.",
            },
            {
                "id": "breathing_difficulty",
                "label": "Shortness of breath or chest pain",
                "rule_id": "RF-FEV-02",
                "reason": "Cardiopulmonary red flag that may indicate pneumonia or systemic distress.",
            },
            {
                "id": "stiff_neck_confusion",
                "label": "Stiff neck, confusion, or severe drowsiness",
                "rule_id": "RF-FEV-03",
                "reason": "Neurological red flag requiring urgent clinical rule-out.",
            },
            {
                "id": "persistent_vomiting",
                "label": "Persistent vomiting or inability to keep fluids down",
                "rule_id": "RF-FEV-04",
                "reason": "High risk of rapid dehydration requiring clinical fluid support.",
            },
            {
                "id": "fever_5_days",
                "label": "Fever lasting more than 5 days",
                "rule_id": "RF-FEV-05",
                "reason": "Prolonged pyrexia requires diagnostic lab workup.",
            },
        ],
        "normal_assessment": (
            "Your symptoms align with a standard uncomplicated fever presentation with no "
            "dangerous red-flag signs detected. Everything appears within normal fever patterns, "
            "and we recommend visiting a general physician (normal doctor) for a routine check-up "
            "and proper medication."
        ),
        "considerations": [
            {
                "name": "Uncomplicated Viral Fever",
                "weight": "0.86",
                "note": "Consistent with elevated temperature and typical systemic viral response.",
            },
            {
                "name": "Early Upper Respiratory / Seasonal Febrile Illness",
                "weight": "0.74",
                "note": "Common when accompanied by mild fatigue, chills, or body ache.",
            },
        ],
        "dos": [
            "Drink warm water, warm broth, herbal tea, or oral rehydration solution (ORS).",
            "Take full bed rest and wear light, breathable cotton clothing.",
            "Eat light, warm, easily digestible meals (soft rice, porridge, clear soup).",
            "Check and record your temperature every 6–8 hours before your doctor visit.",
        ],
        "donts": [
            "Do not drink cold water, iced beverages, or refrigerated juices.",
            "Avoid oily, fried, spicy, or heavy restaurant/street food.",
            "Do not take antibiotics or leftover medicines without a doctor's advice.",
            "Avoid cold showers or heavy physical exercise while febrile.",
        ],
    },
    "cough": {
        "id": "cough",
        "label": "Dry Cough",
        "doctor_prompt": (
            "You selected Dry Cough. Please check any accompanying symptoms below "
            "so we can verify whether this is a routine irritation or needs urgent care."
        ),
        "normal_followups": [
            {"id": "throat_tickle", "label": "Throat irritation or mild soreness"},
            {"id": "runny_nose", "label": "Nasal congestion or runny nose"},
            {"id": "mild_fatigue", "label": "Mild tiredness"},
        ],
        "dangerous_followups": [
            {
                "id": "coughing_blood",
                "label": "Coughing up blood or pink-tinged sputum",
                "rule_id": "RF-COUGH-01",
                "reason": "Hemoptysis requires immediate medical assessment.",
            },
            {
                "id": "dyspnea_wheeze",
                "label": "Difficulty breathing, wheezing, or chest tightness",
                "rule_id": "RF-COUGH-02",
                "reason": "Indicates possible airway compromise or lower respiratory involvement.",
            },
        ],
        "normal_assessment": (
            "No dangerous respiratory red flags were found. This pattern fits a mild upper "
            "airway irritation or post-viral dry cough. A routine visit to a general doctor "
            "is recommended if it persists beyond a week."
        ),
        "considerations": [
            {
                "name": "Acute Upper Airway Irritation / Post-Viral Cough",
                "weight": "0.82",
                "note": "Supported by dry cough without dyspnea or hemoptysis.",
            },
        ],
        "dos": [
            "Sip warm water or warm honey-lemon water to soothe the throat.",
            "Use steam inhalation or a clean cool-mist humidifier.",
            "Keep your head slightly elevated when resting.",
        ],
        "donts": [
            "Do not drink ice-cold water or carbonated cold drinks.",
            "Avoid smoke, dust, strong perfumes, and deep-fried snacks.",
            "Do not suppress a productive cough with unprescribed sedatives.",
        ],
    },
    "headache": {
        "id": "headache",
        "label": "Headache",
        "doctor_prompt": (
            "You selected Headache. Are you having any additional symptoms below, "
            "or only a mild/moderate headache?"
        ),
        "normal_followups": [
            {"id": "neck_tension", "label": "Mild shoulder or scalp tightness"},
            {"id": "screen_fatigue", "label": "Eye strain or tiredness"},
            {"id": "light_sensitivity", "label": "Mild sensitivity to bright light"},
        ],
        "dangerous_followups": [
            {
                "id": "thunderclap",
                "label": "Sudden 'worst-ever' explosive headache",
                "rule_id": "RF-HEAD-01",
                "reason": "Sudden-onset severe headache is a neurological emergency.",
            },
            {
                "id": "neuro_deficit",
                "label": "Vision loss, slurred speech, numbness, or fever + stiff neck",
                "rule_id": "RF-HEAD-02",
                "reason": "Focal neurological signs require immediate emergency evaluation.",
            },
        ],
        "normal_assessment": (
            "No neurological red-flag symptoms were reported. The presentation is consistent "
            "with a routine tension-type headache. Consult a normal physician if headaches "
            "become frequent or interfere with daily activities."
        ),
        "considerations": [
            {
                "name": "Tension-Type Headache",
                "weight": "0.80",
                "note": "Bilateral ache without focal neurological deficits.",
            },
        ],
        "dos": [
            "Rest in a quiet, dimly lit room and hydrate with plain water.",
            "Apply a cool or warm compress to the forehead or neck.",
            "Take regular screen breaks and maintain consistent sleep.",
        ],
        "donts": [
            "Do not skip meals or stay dehydrated.",
            "Avoid excessive caffeine or energy drinks.",
            "Do not overuse over-the-counter painkillers without medical guidance.",
        ],
    },
    "stomach_pain": {
        "id": "stomach_pain",
        "label": "Stomach Pain",
        "doctor_prompt": (
            "You selected Stomach Pain. Please select any other symptoms you notice "
            "so we can rule out urgent abdominal warning signs."
        ),
        "normal_followups": [
            {"id": "bloating", "label": "Mild bloating or gas"},
            {"id": "mild_nausea", "label": "Mild nausea or acidity"},
            {"id": "loose_stools", "label": "1–2 episodes of mild loose stools"},
        ],
        "dangerous_followups": [
            {
                "id": "severe_rlq_pain",
                "label": "Severe sharp pain in lower right abdomen or rigid belly",
                "rule_id": "RF-GI-01",
                "reason": "Acute surgical abdomen must be ruled out urgently.",
            },
            {
                "id": "blood_stool_vomit",
                "label": "Blood in vomit/stool or black tarry stools",
                "rule_id": "RF-GI-02",
                "reason": "Indicates possible gastrointestinal bleeding.",
            },
        ],
        "normal_assessment": (
            "No acute abdominal red flags were selected. Symptoms resemble mild gastritis or "
            "dietary indigestion. Visit a general doctor if pain worsens or lasts over 48 hours."
        ),
        "considerations": [
            {
                "name": "Mild Gastritis / Functional Dyspepsia",
                "weight": "0.79",
                "note": "Supported by mild discomfort/bloating without peritoneal signs.",
            },
        ],
        "dos": [
            "Sip warm water or oral rehydration solution in small amounts.",
            "Eat bland, soft foods (bananas, plain rice, toast, yogurt).",
            "Rest comfortably after light meals.",
        ],
        "donts": [
            "Do not eat spicy, greasy, fried, or very acidic foods.",
            "Avoid carbonated sodas, alcohol, and ice-cold drinks.",
            "Do not take NSAID painkillers (like ibuprofen) on an empty stomach.",
        ],
    },
    "sore_throat": {
        "id": "sore_throat",
        "label": "Sore Throat",
        "doctor_prompt": (
            "You selected Sore Throat. Let's check for any accompanying or urgent symptoms."
        ),
        "normal_followups": [
            {"id": "scratchy_voice", "label": "Scratchy throat or hoarse voice"},
            {"id": "mild_swallow", "label": "Mild discomfort when swallowing"},
            {"id": "nasal_drip", "label": "Post-nasal drip"},
        ],
        "dangerous_followups": [
            {
                "id": "drooling_airway",
                "label": "Inability to swallow saliva, drooling, or muffled voice",
                "rule_id": "RF-ENT-01",
                "reason": "Airway or deep-space throat infection emergency.",
            },
            {
                "id": "stridor",
                "label": "Noisy breathing (stridor) or difficulty opening mouth",
                "rule_id": "RF-ENT-02",
                "reason": "Requires urgent emergency airway assessment.",
            },
        ],
        "normal_assessment": (
            "No airway red flags detected. This aligns with mild pharyngitis or throat dryness. "
            "See a general doctor if throat pain is severe or lasts more than 3–4 days."
        ),
        "considerations": [
            {
                "name": "Mild Viral Pharyngitis",
                "weight": "0.81",
                "note": "Consistent with scratchy throat without airway compromise.",
            },
        ],
        "dos": [
            "Gargle with warm salt water 2–3 times a day.",
            "Drink warm water, clear soups, or caffeine-free herbal tea.",
            "Rest your voice and stay hydrated.",
        ],
        "donts": [
            "Do not drink cold water, ice cream, or chilled beverages.",
            "Avoid spicy, crunchy, or very dry foods that scratch the throat.",
            "Avoid smoking or exposure to secondhand smoke.",
        ],
    },
}


def list_primary_symptoms() -> list[dict[str, str]]:
    """Return available primary symptoms for the UI."""
    return [
        {"id": item["id"], "label": item["label"]}
        for item in SYMPTOM_RULES.values()
    ]


def get_followups(symptom_id: str) -> dict[str, Any] | None:
    """Return doctor follow-up questions for a given primary symptom."""
    rule = SYMPTOM_RULES.get(symptom_id)
    if not rule:
        return None
    return {
        "symptom_id": rule["id"],
        "label": rule["label"],
        "doctor_prompt": rule["doctor_prompt"],
        "normal_followups": rule["normal_followups"],
        "dangerous_followups": rule["dangerous_followups"],
    }


def evaluate_advisory(
    symptom_id: str,
    selected_followups: list[str],
    severity: str = "moderate",
    notes: str = "",
) -> dict[str, Any]:
    """Run forward-chaining rule evaluation: red-flag check first, then routine advisory."""
    rule = SYMPTOM_RULES.get(symptom_id, SYMPTOM_RULES["fever"])
    selected_set = set(selected_followups)

    triggered_red_flags = [
        rf for rf in rule["dangerous_followups"] if rf["id"] in selected_set
    ]
    triggered_normal = [
        nf for nf in rule["normal_followups"] if nf["id"] in selected_set
    ]

    rule_trace: list[dict[str, str]] = []

    # 1. Priority Red-Flag Check
    if triggered_red_flags:
        for rf in triggered_red_flags:
            rule_trace.append(
                {
                    "rule_id": rf["rule_id"],
                    "antecedent": f"{rule['id']} == true AND {rf['id']} == true",
                    "outcome": "RED FLAG: Urgent Care",
                    "weight": "1.00",
                }
            )
        reasons = " ".join(rf["reason"] for rf in triggered_red_flags)
        return {
            "symptom_id": rule["id"],
            "symptom_label": rule["label"],
            "triage_level": "urgent",
            "triage_title": "Triage Level: Immediate Emergency Evaluation",
            "match_score": "Priority Override",
            "assessment": (
                f"Dangerous warning symptom(s) detected alongside {rule['label']}. "
                f"{reasons} Please seek emergency medical care or go to the nearest urgent clinic immediately."
            ),
            "considerations": [
                {
                    "name": rf["label"],
                    "weight": "1.00",
                    "note": rf["reason"],
                }
                for rf in triggered_red_flags
            ],
            "dos": [
                "Seek immediate in-person emergency or urgent medical evaluation.",
                "Have someone accompany you or call local emergency services if symptoms worsen.",
                "Keep a list of your symptom onset time and any medications taken.",
            ],
            "donts": [
                "Do not wait at home hoping red-flag symptoms will resolve on their own.",
                "Do not drive yourself if you feel dizzy, confused, or short of breath.",
            ],
            "rule_trace": rule_trace,
        }

    # 2. All Red-Flags Cleared -> Routine / General Doctor Recommendation
    rule_trace.append(
        {
            "rule_id": f"RF-{rule['id'].upper()[:4]}-CLR",
            "antecedent": f"{rule['id']} == true AND red_flags == none",
            "outcome": "Cleared",
            "weight": "0.00",
        }
    )

    normal_names = ", ".join(nf["label"] for nf in triggered_normal) or "Only primary symptom"
    rule_trace.append(
        {
            "rule_id": f"RL-{rule['id'].upper()[:4]}-01",
            "antecedent": f"{rule['id']} == true ({normal_names})",
            "outcome": "Fired: Normal Pattern",
            "weight": rule["considerations"][0]["weight"],
        }
    )

    if severity == "severe":
        triage_level = "caution"
        triage_title = "Triage Level: Prompt General Doctor Visit (Within 24h)"
        rule_trace.append(
            {
                "rule_id": "RL-SEV-02",
                "antecedent": "severity == severe AND red_flags == none",
                "outcome": "Escalate: Prompt Review",
                "weight": "+0.10",
            }
        )
    else:
        triage_level = "routine"
        triage_title = "Triage Level: Normal Pattern · Consult a General Doctor"

    note_suffix = f" (User note recorded: \"{notes.strip()}\")" if notes.strip() else ""

    return {
        "symptom_id": rule["id"],
        "symptom_label": rule["label"],
        "triage_level": triage_level,
        "triage_title": triage_title,
        "match_score": f"Match Score: {rule['considerations'][0]['weight']}",
        "assessment": rule["normal_assessment"] + note_suffix,
        "considerations": rule["considerations"],
        "dos": rule["dos"],
        "donts": rule["donts"],
        "rule_trace": rule_trace,
    }
