import argparse
import csv
import json
import os
import sys
import gzip
from scoring import score_candidate
from reasoning import generate_reasoning

def main():
    parser = argparse.ArgumentParser(description="Redrob hackathon candidate ranking script.")
    parser.add_argument("--candidates", required=True, help="Path to candidates.jsonl or candidates.jsonl.gz")
    parser.add_argument("--out", required=True, help="Path to output CSV file")
    args = parser.parse_args()

    candidates_path = args.candidates
    out_path = args.out

    if not os.path.exists(candidates_path):
        print(f"Error: Candidate file '{candidates_path}' does not exist.")
        sys.exit(1)

    print(f"Loading candidates from {candidates_path}...")
    candidates = []
    
    # Check if file is gzipped
    is_gzip = candidates_path.endswith(".gz")
    open_func = gzip.open if is_gzip else open
    mode = "rt" if is_gzip else "r"

    try:
        with open_func(candidates_path, mode, encoding="utf-8") as f:
            for i, line in enumerate(f):
                line = line.strip()
                if line:
                    c = json.loads(line)
                    candidates.append(c)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)

    total_candidates = len(candidates)
    print(f"Loaded {total_candidates} candidates. Scoring...")

    scored_candidates = []
    for i, c in enumerate(candidates):
        cid = c.get("candidate_id")
        score, details = score_candidate(c)
        if score > 0.0:
            scored_candidates.append((score, cid, details))
            
        if (i + 1) % 20000 == 0:
            print(f"Scored {i + 1}/{total_candidates} candidates...")

    print(f"Total matching candidates with positive score: {len(scored_candidates)}")

    # Sort: score descending (primary, rounded to 4 decimals), candidate_id ascending (secondary for tie-break)
    scored_candidates.sort(key=lambda x: (-round(x[0], 4), x[1]))

    # Take top 100
    top_100 = scored_candidates[:100]
    
    if len(top_100) < 100:
        print(f"Warning: Only found {len(top_100)} candidates with a positive score. Filling remaining with zero-scored candidates.")
        # If we have less than 100, we fill up using remaining candidates
        seen_ids = {x[1] for x in top_100}
        for c in candidates:
            if len(top_100) >= 100:
                break
            cid = c.get("candidate_id")
            if cid not in seen_ids:
                # Give a small neutral score for filler
                score = 0.001
                details = {
                    "name": c.get("profile", {}).get("anonymized_name"),
                    "title": c.get("profile", {}).get("current_title"),
                    "yoe": c.get("profile", {}).get("years_of_experience", 0),
                    "location": c.get("profile", {}).get("location", "India"),
                    "country": c.get("profile", {}).get("country", "India"),
                    "companies": [],
                    "skills": [s.get("name") for s in c.get("skills", [])[:2]],
                    "response_rate": 0.0,
                    "notice_days": 90,
                    "last_active": "2025-01-01",
                    "otw": False,
                    "is_job_hopper": False
                }
                top_100.append((score, cid, details))

    # Re-sort just in case filler candidates were added
    top_100.sort(key=lambda x: (-round(x[0], 4), x[1]))

    # Generate reasoning and format rows
    rows = []
    for rank, (score, cid, details) in enumerate(top_100, 1):
        reasoning = generate_reasoning(cid, score, rank, details)
        # Format score to 4 decimal places
        formatted_score = f"{score:.4f}"
        rows.append([cid, rank, formatted_score, reasoning])

    # Write output to CSV
    print(f"Writing ranked shortlist to {out_path}...")
    try:
        with open(out_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            # Write header
            writer.writerow(["candidate_id", "rank", "score", "reasoning"])
            writer.writerows(rows)
        print("Successfully generated submission CSV.")
        
        # Write to XLSX automatically
        if out_path.endswith(".csv"):
            xlsx_path = out_path.replace(".csv", ".xlsx")
            try:
                import pandas as pd
                df = pd.DataFrame(rows, columns=["candidate_id", "rank", "score", "reasoning"])
                df.to_excel(xlsx_path, index=False)
                print(f"Successfully generated submission Excel at {xlsx_path}.")
            except Exception as ex:
                print(f"Could not write Excel file: {ex}")
    except Exception as e:
        print(f"Error writing output: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
