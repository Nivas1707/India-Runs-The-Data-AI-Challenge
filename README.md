# Intelligent Candidate Discovery & Ranking System (Redrob Hackathon v4)

An AI-driven offline candidate discovery and ranking system built for the **Senior AI Engineer — Founding Team** role at Redrob AI.

## Project Structure
- `rank.py`: Main entry point for candidate processing and output CSV generation.
- `scoring.py`: Code for candidate scoring (Honeypot filters, services filters, title weighting, experience scoring, skills matching, behavioral modifier logic).
- `reasoning.py`: Programmatic reasoning generator providing candidate-specific justification for Stage 4 manual reviews.
- `generate_deck.py`: Generates the PDF explanation deck (`explain_approach.pdf`) via ReportLab.
- `submission_metadata.yaml`: Participant and system metadata.
- `requirements.txt`: Project dependencies list.

## Quick Start & Reproduction

### 1. Installation
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

### 2. Run Candidate Ranking
To process the candidate pool and write the top 100 candidate recommendations to a CSV file:
```bash
python rank.py --candidates ../India_runs_data_and_ai_challenge/candidates.jsonl --out team_redrob_ranker.csv
```
Note: You can pass a gzipped candidate pool (`.jsonl.gz`) directly as well:
```bash
python rank.py --candidates ../India_runs_data_and_ai_challenge/candidates.jsonl.gz --out team_redrob_ranker.csv
```

### 3. Generate Explanation PDF
To compile the presentation slide deck:
```bash
python generate_deck.py
```
This generates the file `explain_approach.pdf` in the local directory.

### 4. Validate Submission
Run the hackathon validator script on the generated CSV file:
```bash
python ../India_runs_data_and_ai_challenge/validate_submission.py team_redrob_ranker.csv
```

## Methodology & Design Decisions

### Why Heuristics over Vector Search / LLMs?
1. **Zero Hallucination**: Avoids issues where LLMs invent experience or skills not present in the candidate profile.
2. **Speed & Efficiency**: Scoring 100,000 candidates takes ~12.5 seconds on a single CPU core, consuming < 200 MB of RAM. This meets the 5-minute compute budget easily without any GPU dependencies.
3. **Trap Detection**: Enables explicit rules to filter honeypots (such as candidates whose career durations are longer than calendar spans, or who have multiple expert skills with zero months of experience) and services-only companies.
4. **Behavioral Modifiers**: Explicitly factors in recruiter response rate, notice period, and willingness to relocate, which are harder to weight correctly in raw embeddings.
