from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from resume_screener import baseline_keyword_score, genai_score_resume, read_text_file, results_to_dicts


def spearman_rank_corr(x, y):
    """Small no-scipy Spearman correlation for complete rank lists."""
    n = len(x)
    if n < 2:
        return 0.0
    d2 = sum((a - b) ** 2 for a, b in zip(x, y))
    return 1 - (6 * d2) / (n * (n**2 - 1))


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Evaluate resume screening against manual ranking.")
    parser.add_argument("--use-llm", action="store_true", help="Use GenAI scoring instead of keyword baseline.")
    parser.add_argument("--model", default="gpt-4o-mini")
    args = parser.parse_args()

    root = Path(__file__).parent
    jd = read_text_file(root / "data" / "job_description.txt")
    manual = pd.read_csv(root / "data" / "manual_rankings.csv")

    results = []
    for _, row in manual.iterrows():
        path = root / "data" / "sample_resumes" / row["file_name"]
        text = read_text_file(path)
        if args.use_llm:
            result = genai_score_resume(text, jd, filename=row["file_name"], model=args.model)
        else:
            result = baseline_keyword_score(text, jd, filename=row["file_name"])
        results.append(result)

    output = pd.DataFrame(results_to_dicts(results))
    output = output.merge(manual, left_on="candidate_name", right_on="candidate_name", how="left")

    # predicted rank from app output; manual_rank: 1 means best candidate
    output["predicted_rank"] = output["rank"]
    output = output.sort_values("manual_rank")
    rho = spearman_rank_corr(output["manual_rank"].tolist(), output["predicted_rank"].tolist())

    os.makedirs(root / "outputs", exist_ok=True)
    out_path = root / "outputs" / ("evaluation_results_genai.csv" if args.use_llm else "evaluation_results_baseline.csv")
    output.to_csv(out_path, index=False)

    print(f"Saved results to {out_path}")
    print(f"Spearman rank correlation vs manual ranking: {rho:.2f}")
    print(output[["candidate_name", "manual_rank", "predicted_rank", "score", "recommendation", "method"]].to_string(index=False))


if __name__ == "__main__":
    main()
