# Exam Permission Theorem Prover

A lightweight, 100% free and open-source **Streamlit** web application that models exam eligibility policies as **Horn clauses** and verifies student permission using a **forward-chaining propositional theorem prover**.

## Features
- **Interactive Single-Student Proof:** Select a preset student or enter custom facts, tweak policy thresholds in the sidebar, and inspect the complete step-by-step **Modus Ponens** proof trace.
- **Unsatisfied Condition Diagnostics:** When `ExamPermission` cannot be proved (`⊬ ExamPermission`), the prover reports the exact missing base and intermediate conditions.
- **Batch CSV Verification:** Verify an entire roster at once (using the built-in sample dataset or your own uploaded CSV) and export the audit log as CSV.
- **Formal Rule Base Viewer:** Inspect all logical implications (`R1`–`R6`) powering the inference engine.

## Tech Stack
- **Language:** Python 3.9+
- **Web UI:** Streamlit
- **Data Handling:** pandas
- **Inference Engine:** Pure-Python forward-chaining Horn clause prover (`prover.py`)

## Project Structure
```text
exam_permission_theorem_prover/
├── app.py                   # Interactive Streamlit web application
├── prover.py                # Forward-chaining Horn clause theorem prover
├── requirements.txt         # Open-source Python dependencies
├── README.md                # Project documentation
└── data/
    └── sample_students.csv  # Ready-to-run sample student dataset
```

## Setup & Run Locally
1. Extract the `.zip` archive and open a terminal inside the folder:
   ```bash
   cd exam_permission_theorem_prover
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   streamlit run app.py
   ```
