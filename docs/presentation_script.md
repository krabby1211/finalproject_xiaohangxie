# 2–3 Minute Presentation Script

## Slide 1 — Title
My final project is an AI Resume Screening and Ranking Assistant. It is designed for one narrow business workflow: helping an HR recruiter do first-pass screening for entry-level Data Analyst resumes.

## Slide 2 — Context, user, and problem
The user is a recruiter who has to review many resumes for one role. This workflow matters because manual screening is time-consuming and can be inconsistent. The goal is not to replace the recruiter. The goal is to make the first-pass review faster, more structured, and easier to audit.

## Slide 3 — Solution and design
I built a Streamlit app. The recruiter pastes a job description, uploads resumes, and chooses either GenAI scoring or a keyword baseline. The GenAI version uses a structured prompt and rubric. It returns JSON with a candidate score, recommendation, matched skills, strengths, gaps, and a short explanation. I kept the scope narrow so the system focuses on entry-level Data Analyst hiring instead of general recruiting.

## Slide 4 — Evaluation and results
For evaluation, I created six synthetic resumes with manual rankings. I compared the app against a simple keyword baseline. The baseline had decent rank alignment in this small test, but it still failed in important ways: it could not understand context very well, it sometimes gave weak scores to transferable experience, and it produced less useful explanations. This shows why GenAI can add value, but also why human review is still necessary.

## Slide 5 — Artifact snapshot
The repository includes the Streamlit app, scoring functions, prompts, an evaluation script, sample resumes, a job description, and a README. The app produces a ranked table and a downloadable CSV. The most important governance point is that the AI output is only a screening aid. A human recruiter still needs to verify evidence, check for bias, and make final decisions.
