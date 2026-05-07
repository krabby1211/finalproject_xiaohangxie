# AI Resume Screening and Ranking Assistant

## 1. Context, user, and problem

**User:** An HR recruiter screening candidates for one entry-level Data Analyst role.

**Workflow improved:** The recruiter uploads a job description and a batch of resumes. The tool extracts resume text, scores each candidate against the job description, ranks candidates, and provides concise explanations, strengths, gaps, and a recommendation category.

**Why this matters:** Early resume screening can be slow and inconsistent. A narrow GenAI workflow can reduce first-pass review time and make the reasoning more transparent, while still keeping a human recruiter responsible for final decisions.

## 2. Solution and design

This project is a small **Streamlit app** plus an evaluation script.

### What the app does

1. Recruiter pastes one job description.
2. Recruiter uploads one or more resumes as `.txt`, `.pdf`, or `.docx` files.
3. The app can run in two modes:
   - **GenAI scoring:** uses an OpenAI model with a structured HR screening prompt.
   - **Baseline keyword scoring:** uses weighted keyword matching as a simpler status quo comparison.
4. The app outputs a ranked table with candidate name, score, recommendation, matched skills, strengths, gaps, and explanation.
5. Results can be downloaded as CSV.

### Key GenAI design choices

- **Narrow use case:** entry-level Data Analyst screening only.
- **Structured JSON output:** makes the model response easier to parse and evaluate.
- **Rubric-based scoring:** required skills, relevant experience, communication/business fit, evidence quality, and risk flags.
- **Human-in-the-loop:** the app explicitly warns that scores should not be used as final hiring decisions.
- **No secrets in repo:** API keys are loaded from environment variables only.

## 3. Evaluation and results

### Baseline compared against

The baseline is a **keyword scoring system**. It counts weighted matches for terms such as SQL, Excel, Python, Power BI, Tableau, dashboards, data cleaning, reporting, and communication.

### Test cases

The project includes six synthetic resumes:

1. Strong relevant experience
2. Strong but slightly less quantified experience
3. Transferable finance/reporting experience
4. Technical Python experience with weaker business fit
5. Communication-heavy but technically weak experience
6. Minimal relevant experience

The manual ranking is stored in:

```text
data/manual_rankings.csv
```

### What counted as good output

Good output should:

- Rank candidates close to the manual ranking.
- Explain the score using resume evidence.
- Identify both strengths and gaps.
- Avoid unsupported claims.
- Make clear that a human recruiter must review the result.

### Evaluation command

Run the baseline evaluation:

```bash
python evaluate.py
```

Run the GenAI evaluation with an API key:

```bash
python evaluate.py --use-llm
```

The output is saved in:

```text
outputs/evaluation_results_baseline.csv
outputs/evaluation_results_genai.csv
```

A local baseline run on the included synthetic data produced a Spearman rank correlation of **0.83** against the manual ranking. However, the baseline explanations and recommendation categories are less useful than the GenAI design because the baseline mainly sees keyword overlap.

### Expected comparison

The keyword baseline is fast and transparent, but it can miss context. For example, it may underrank transferable experience or overreward resumes that simply repeat keywords. The GenAI version should provide better explanations and handle transferable experience more carefully, but it can still hallucinate, over-score vague resumes, or show bias if the prompt and human review process are weak.

## 4. Artifact snapshot

Example output format:

| Rank | Candidate | Score | Recommendation | Main reason |
|---:|---|---:|---|---|
| 1 | Alice Chen | High | Strong interview | SQL, Excel, Python, Power BI, quantified reporting impact |
| 2 | Carla Patel | High | Strong/Possible interview | SQL, Tableau, data cleaning, stakeholder reports |
| 3 | Brian Davis | Medium | Possible interview/Hold | Strong Excel and finance reporting, weaker SQL/Python evidence |

The Streamlit interface includes:

- Job description text box
- Resume file uploader
- Screening method selector
- Ranked candidate table
- CSV download button
- Human review checklist

## Setup and usage

### 1. Clone or download this repository

```bash
git clone <your-github-repo-link>
cd resume-screening-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add API key for GenAI mode

Create a `.env` file based on `.env.example`:

```bash
OPENAI_API_KEY=your_api_key_here
```

Do **not** commit `.env` to GitHub.

You can still run **Baseline keyword scoring** without an API key.

### 5. Run the app

```bash
streamlit run app.py
```

Open the local Streamlit URL, paste the job description from `data/job_description.txt`, upload resumes from `data/sample_resumes/`, and click **Screen resumes**.

## Governance and limitations

- This tool is for first-pass support only, not final hiring decisions.
- Use only synthetic, public, or anonymized resumes.
- The model may hallucinate, miss context, or overvalue polished wording.
- Human review is required to check accuracy, fairness, and business judgment.
- The tool should not use protected characteristics such as age, race, gender, nationality, disability, or other legally protected traits.

## Presentation support

A 2–3 minute slide script is included in `docs/presentation_script.md`.
