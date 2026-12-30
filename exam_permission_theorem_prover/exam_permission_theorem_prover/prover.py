"""
prover.py
Pure-Python forward-chaining propositional theorem prover (Horn clauses)
for formal exam permission verification with step-by-step proof traces.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple


@dataclass
class Rule:
    """Represents a logical Horn clause: (premises) -> conclusion."""
    rule_id: str
    premises: Tuple[str, ...]
    conclusion: str
    description: str

    def format_logic(self) -> str:
        lhs = " ∧ ".join(self.premises)
        return f"{lhs}  →  {self.conclusion}"


@dataclass
class ProofStep:
    """Captures a single inference step during forward chaining."""
    step_num: int
    rule_id: str
    logic: str
    derived_fact: str
    explanation: str


@dataclass
class ProofResult:
    """Complete result of proving whether a student has ExamPermission."""
    goal: str
    proved: bool
    initial_facts: Set[str]
    derived_facts: Set[str]
    proof_steps: List[ProofStep] = field(default_factory=list)
    missing_conditions: List[str] = field(default_factory=list)


def build_default_rules() -> List[Rule]:
    """Return the default formal rule base for exam permission eligibility."""
    return [
        Rule(
            "R1",
            ("GoodAttendance",),
            "AttendanceCleared",
            "Students meeting the minimum attendance threshold clear the attendance requirement.",
        ),
        Rule(
            "R2",
            ("MedicalExemption", "MinCondonationAttendance"),
            "AttendanceCleared",
            "Approved medical exemption with condonation-level attendance clears the attendance requirement.",
        ),
        Rule(
            "R3",
            ("FeesPaid", "NoDuesCleared"),
            "FinancialCleared",
            "Paid tuition fees and cleared department/library dues satisfy financial clearance.",
        ),
        Rule(
            "R4",
            ("NoDisciplinaryHold", "PrerequisitesMet", "LabCompleted"),
            "AcademicStandingCleared",
            "Good conduct, completed prerequisites, and lab sign-off establish academic standing.",
        ),
        Rule(
            "R5",
            ("InternalScorePassed", "AcademicStandingCleared"),
            "AcademicCleared",
            "Passing internal assessments alongside good academic standing clears academics.",
        ),
        Rule(
            "R6",
            ("AttendanceCleared", "FinancialCleared", "AcademicCleared"),
            "ExamPermission",
            "Clearing attendance, financial, and academic pillars proves ExamPermission.",
        ),
    ]


def extract_facts(
    student: Dict,
    min_attendance: float = 75.0,
    condonation_attendance: float = 65.0,
    min_internal_score: float = 40.0,
) -> Set[str]:
    """Convert a student record dictionary into propositional base facts."""
    facts: Set[str] = set()

    att = float(student.get("attendance_pct", 0.0))
    if att >= min_attendance:
        facts.add("GoodAttendance")
    if att >= condonation_attendance:
        facts.add("MinCondonationAttendance")

    if bool(student.get("medical_exemption", False)):
        facts.add("MedicalExemption")
    if bool(student.get("fees_paid", False)):
        facts.add("FeesPaid")
    if bool(student.get("no_dues_cleared", False)):
        facts.add("NoDuesCleared")
    if not bool(student.get("disciplinary_hold", False)):
        facts.add("NoDisciplinaryHold")
    if bool(student.get("prerequisites_met", False)):
        facts.add("PrerequisitesMet")
    if bool(student.get("lab_completed", False)):
        facts.add("LabCompleted")
    if float(student.get("min_internal_score", 0.0)) >= min_internal_score:
        facts.add("InternalScorePassed")

    return facts


def prove_goal(
    initial_facts: Set[str],
    rules: List[Rule],
    goal: str = "ExamPermission",
) -> ProofResult:
    """
    Execute forward chaining (data-driven deduction) to derive all reachable facts
    from `initial_facts` and `rules`, recording every inference step.
    """
    known: Set[str] = set(initial_facts)
    derived: Set[str] = set()
    steps: List[ProofStep] = []
    fired_rules: Set[str] = set()

    changed = True
    while changed:
        changed = False
        for rule in rules:
            if rule.rule_id in fired_rules:
                continue
            if all(p in known for p in rule.premises):
                fired_rules.add(rule.rule_id)
                if rule.conclusion not in known:
                    known.add(rule.conclusion)
                    derived.add(rule.conclusion)
                    steps.append(
                        ProofStep(
                            step_num=len(steps) + 1,
                            rule_id=rule.rule_id,
                            logic=rule.format_logic(),
                            derived_fact=rule.conclusion,
                            explanation=rule.description,
                        )
                    )
                    changed = True

    proved = goal in known

    # Identify missing leaf/intermediate conditions for the goal rule if not proved
    missing: List[str] = []
    if not proved:
        goal_rules = [r for r in rules if r.conclusion == goal]
        if goal_rules:
            for premise in goal_rules[0].premises:
                if premise not in known:
                    missing.append(premise)
                    # Drill down one level to show actionable base failures
                    sub_rules = [r for r in rules if r.conclusion == premise]
                    for sr in sub_rules:
                        for sp in sr.premises:
                            if sp not in known and sp not in missing:
                                missing.append(sp)

    return ProofResult(
        goal=goal,
        proved=proved,
        initial_facts=set(initial_facts),
        derived_facts=derived,
        proof_steps=steps,
        missing_conditions=missing,
    )
