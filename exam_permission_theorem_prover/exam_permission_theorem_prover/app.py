"""
app.py - Exam Permission Theorem Prover
=======================================
Summary:
    An interactive Streamlit web application that uses a forward-chaining
    propositional theorem prover (Horn clauses) to formally verify student
    exam eligibility. Generates human-readable proof traces, diagnoses
    missing preconditions, and supports batch CSV verification.
"""

import os
import pandas as pd
import streamlit as st

from prover import build_default_rules, extract_facts, prove_goal

st.set_page_config(
    page_title="Exam Permission Theorem Prover",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Header styling
st.markdown(
    """
    <style>
    .hero {
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        background: linear-gradient(120deg, #0f172a 0%, #1e3a8a 60%, #0284c7 100%);
        color: #ffffff;
        margin-bottom: 1.2rem;
    }
    .hero h1 { margin: 0; font-size: 1.95rem; }
    .hero p { margin: 0.35rem 0 0; opacity: 0.9; font-size: 0.96rem; }
    </style>
    <div class="hero">
        <h1>🧠 Exam Permission Theorem Prover</h1>
        <p>Formal Forward-Chaining Logic Engine for Transparent, Auditable Exam Eligibility Proofs</p>
    </div>
    """,
    unsafe_allow_html=True,
)

DATA_PATH = os.path.join("data", "sample_students.csv")


@st.cache_data
def load_students() -> pd.DataFrame:
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()


rules = build_default_rules()
df_students = load_students()

# Sidebar: Configurable Policy Thresholds
with st.sidebar:
    st.header("Policy Thresholds")
    min_attendance = st.slider("Min Regular Attendance (%)", 60, 90, 75)
    condonation_att = st.slider("Medical Condonation Min (%)", 50, 75, 65)
    min_internal = st.slider("Min Internal Score", 25, 60, 40)
    st.divider()
    st.caption(
        "All deductions run locally in pure Python using forward-chaining Horn clause resolution."
    )

# Tabs
tab_single, tab_batch, tab_rules = st.tabs(
    ["🔍 Interactive Proof", "📊 Batch Verification (CSV)", "📜 Formal Rule Base"]
)

# -------------------- TAB 1: INTERACTIVE PROOF --------------------
with tab_single:
    col_in, col_out = st.columns([1, 1.35], gap="large")

    with col_in:
        st.subheader("Student Facts")
        mode = st.radio(
            "Input Mode", ["Select Sample Student", "Custom Student"], horizontal=True
        )

        if mode == "Select Sample Student" and not df_students.empty:
            labels = [
                f"{row['student_id']} — {row['name']}"
                for _, row in df_students.iterrows()
            ]
            chosen = st.selectbox("Choose Student", labels)
            sid = chosen.split(" — ")[0]
            rec = df_students[df_students["student_id"] == sid].iloc[0].to_dict()
        else:
            rec = {
                "student_id": "CUSTOM",
                "name": "Custom Candidate",
                "attendance_pct": 72.0,
                "fees_paid": True,
                "no_dues_cleared": True,
                "disciplinary_hold": False,
                "medical_exemption": True,
                "prerequisites_met": True,
                "min_internal_score": 58,
                "lab_completed": True,
            }

        attendance_pct = st.number_input(
            "Attendance (%)", 0.0, 100.0, float(rec["attendance_pct"]), step=0.5
        )
        internal_score = st.number_input(
            "Internal Assessment Score", 0, 100, int(rec["min_internal_score"]), step=1
        )
        c1, c2 = st.columns(2)
        fees_paid = c1.checkbox("Fees Paid", value=bool(rec["fees_paid"]))
        no_dues = c2.checkbox("No Dues Cleared", value=bool(rec["no_dues_cleared"]))
        medical_ex = c1.checkbox("Medical Exemption", value=bool(rec["medical_exemption"]))
        disc_hold = c2.checkbox("Disciplinary Hold", value=bool(rec["disciplinary_hold"]))
        prereqs = c1.checkbox("Prerequisites Met", value=bool(rec["prerequisites_met"]))
        lab_done = c2.checkbox("Lab Completed", value=bool(rec["lab_completed"]))

        active_student = {
            "student_id": rec["student_id"],
            "name": rec["name"],
            "attendance_pct": attendance_pct,
            "min_internal_score": internal_score,
            "fees_paid": fees_paid,
            "no_dues_cleared": no_dues,
            "medical_exemption": medical_ex,
            "disciplinary_hold": disc_hold,
            "prerequisites_met": prereqs,
            "lab_completed": lab_done,
        }

    with col_out:
        st.subheader("Proof Result")
        facts = extract_facts(active_student, min_attendance, condonation_att, min_internal)
        result = prove_goal(facts, rules, goal="ExamPermission")

        if result.proved:
            st.success(
                f"✅ **PROVED:** `⊢ ExamPermission` holds for **{active_student['name']}** ({active_student['student_id']})."
            )
        else:
            st.error(
                f"❌ **NOT PROVED:** `⊬ ExamPermission` for **{active_student['name']}** ({active_student['student_id']})."
            )

        m1, m2, m3 = st.columns(3)
        m1.metric("Base Facts True", len(result.initial_facts))
        m2.metric("Derived Facts", len(result.derived_facts))
        m3.metric("Inference Steps", len(result.proof_steps))

        st.markdown("#### Step-by-Step Proof Trace")
        if result.proof_steps:
            for step in result.proof_steps:
                with st.container(border=True):
                    st.markdown(f"**Step {step.step_num} [{step.rule_id}]:** `{step.logic}`")
                    st.caption(step.explanation)
        else:
            st.info("No inference rules could be fired from the current base facts.")

        if not result.proved and result.missing_conditions:
            st.markdown("#### Unsatisfied Conditions (Diagnostic)")
            st.warning(", ".join(f"`{m}`" for m in result.missing_conditions))

        st.markdown("#### Active Base Facts")
        st.write(", ".join(f"`{f}`" for f in sorted(result.initial_facts)) or "None")

# -------------------- TAB 2: BATCH VERIFICATION --------------------
with tab_batch:
    st.subheader("Batch Theorem Proving")
    uploaded = st.file_uploader("Upload Student CSV (optional)", type=["csv"])
    batch_df = pd.read_csv(uploaded) if uploaded is not None else df_students.copy()

    if not batch_df.empty:
        rows = []
        for _, r in batch_df.iterrows():
            f = extract_facts(r.to_dict(), min_attendance, condonation_att, min_internal)
            res = prove_goal(f, rules, goal="ExamPermission")
            rows.append(
                {
                    "student_id": r["student_id"],
                    "name": r["name"],
                    "attendance_pct": r["attendance_pct"],
                    "internal_score": r["min_internal_score"],
                    "status": "PROVED (Eligible)" if res.proved else "NOT PROVED (Denied)",
                    "proof_steps": len(res.proof_steps),
                    "missing_conditions": ", ".join(res.missing_conditions) if res.missing_conditions else "None",
                }
            )
        out_df = pd.DataFrame(rows)

        s1, s2, s3 = st.columns(3)
        eligible_count = (out_df["status"] == "PROVED (Eligible)").sum()
        s1.metric("Total Students", len(out_df))
        s2.metric("Eligible (Proved)", int(eligible_count))
        s3.metric("Denied (Unproved)", int(len(out_df) - eligible_count))

        st.dataframe(out_df, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download Proof Audit (CSV)",
            data=out_df.to_csv(index=False),
            file_name="exam_permission_proof_audit.csv",
            mime="text/csv",
        )
    else:
        st.info("Upload a CSV file or restore `data/sample_students.csv` to run batch verification.")

# -------------------- TAB 3: FORMAL RULE BASE --------------------
with tab_rules:
    st.subheader("Horn Clause Knowledge Base")
    st.markdown(
        "The prover applies **Modus Ponens** repeatedly (forward chaining) until a fixed point is reached."
    )
    rule_rows = [
        {"Rule ID": r.rule_id, "Logical Implication": r.format_logic(), "Description": r.description}
        for r in rules
    ]
    st.table(pd.DataFrame(rule_rows))
