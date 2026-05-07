SYSTEM_PROMPT = """
You are an HR screening assistant for entry-level hiring. Your job is to help a recruiter
review resumes against one job description. You must be consistent, conservative, and
transparent. Do not make final hiring decisions. Do not infer protected characteristics.
Return only valid JSON.
"""

SCORING_PROMPT = """
Screen the candidate for the following job description.

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}

Use this rubric:
1. Required skills match, 0-40 points: SQL, Excel, Python, dashboards/BI, data cleaning, analytics.
2. Relevant experience, 0-25 points: internship, class project, business analysis, operations, finance, or data work.
3. Communication and business fit, 0-15 points: stakeholder communication, reports, presentation, teamwork.
4. Evidence quality, 0-10 points: specific outcomes, tools, metrics, project details.
5. Risk flags, -10 to 0 points: missing core requirements, vague claims, unrelated background, poor formatting.

Return JSON with exactly these keys:
{{
  "candidate_name": "string or Unknown",
  "score": integer from 0 to 100,
  "recommendation": "Strong interview / Possible interview / Hold / Not recommended",
  "matched_skills": ["skill 1", "skill 2"],
  "strengths": ["short bullet", "short bullet"],
  "gaps": ["short bullet", "short bullet"],
  "explanation": "2-4 sentence explanation for a recruiter"
}}

Rules:
- Base your answer only on the resume and job description.
- If evidence is missing, say it is missing instead of guessing.
- Do not mention gender, race, age, nationality, disability, or other protected traits.
- Keep the explanation concise and useful for a human recruiter.
"""
