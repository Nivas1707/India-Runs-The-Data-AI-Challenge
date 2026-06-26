import json
import gzip
from datetime import datetime

candidates_path = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge/candidates.jsonl"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

# We want to identify the ~80 honeypots with "subtly impossible profiles"
# Let's inspect the types of anomalies we can find and check their count.

honeypots = []
keyword_stuffers = []

with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        cid = c.get("candidate_id")
        profile = c.get("profile", {})
        career = c.get("career_history", [])
        skills = c.get("skills", [])
        signals = c.get("redrob_signals", {})
        education = c.get("education", [])
        
        # Honeypot checks:
        reasons = []
        
        # Check 1: 8 years of experience at a company founded 3 years ago
        # Let's look for a job where duration_months is much greater than the difference between start_date and end_date,
        # OR maybe there's a company name and another candidate says the company was founded in 2023, but this candidate worked there in 2015?
        # Or let's look for a single job where duration_months is, say, 8 years (96 months), but the start and end dates only span 3 years.
        for job in career:
            sd = parse_date(job.get("start_date"))
            ed = parse_date(job.get("end_date"))
            dur = job.get("duration_months", 0)
            if sd and ed:
                span_months = (ed.year - sd.year) * 12 + (ed.month - sd.month)
                # If duration_months is 96 (8 years) but the date span is only 36 months (3 years)
                # Let's check for any case where duration is significantly larger than the date span.
                if dur > span_months + 12 and dur >= 60 and span_months <= 36:
                    reasons.append(f"Job at {job.get('company')} has duration_months={dur} (>=5 years) but dates span only {span_months} months (<=3 years)")
        
        # Check 2: 'expert' proficiency in 10 skills with 0 years used
        expert_zero_dur = sum(1 for s in skills if s.get("proficiency") == "expert" and s.get("duration_months") == 0)
        if expert_zero_dur >= 10:
            reasons.append(f"Has {expert_zero_dur} expert skills with 0 duration_months")
            
        # Check 3: Signup date after last active date
        # (Though this could be a minor anomaly, let's see how many have it. We saw Rajesh Desai has it)
        signup = parse_date(signals.get("signup_date"))
        last_act = parse_date(signals.get("last_active_date"))
        if signup and last_act and signup > last_act:
            # Let's see if this is an impossible date error
            reasons.append(f"Signup date {signals.get('signup_date')} is after last active date {signals.get('last_active_date')}")

        # Check 4: Education start/end year contradiction
        for edu in education:
            sy = edu.get("start_year")
            ey = edu.get("end_year")
            if sy and ey and sy > ey:
                reasons.append(f"Education start_year {sy} after end_year {ey}")

        if reasons:
            honeypots.append((cid, reasons, c))

print(f"Total potential honeypots found: {len(honeypots)}")
# Print details of first 10
for cid, reasons, c in honeypots[:20]:
    print(f"\nCandidate: {cid} - {c['profile']['anonymized_name']}")
    print(f"Reasons: {reasons}")
