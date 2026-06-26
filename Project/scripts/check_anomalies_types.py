import json
from datetime import datetime

candidates_path = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge/candidates.jsonl"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

anomalies_summary = {
    "duration_exceeds_span": [],
    "skill_exceeds_yoe": [],
    "expert_zero_duration": [],
    "education_start_after_end": [],
    "future_dates": [],
    "signup_after_active": [],
    "many_expert_skills_no_duration": [],
    "yoe_vs_education": []
}

with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        cid = c.get("candidate_id")
        profile = c.get("profile", {})
        yoe = profile.get("years_of_experience", 0)
        career = c.get("career_history", [])
        skills = c.get("skills", [])
        education = c.get("education", [])
        signals = c.get("redrob_signals", {})
        
        # 1. Job duration exceeds date span (major)
        for job in career:
            sd = parse_date(job.get("start_date"))
            ed = parse_date(job.get("end_date")) or datetime(2026, 6, 26)
            dur = job.get("duration_months", 0)
            if sd and ed:
                span = (ed.year - sd.year) * 12 + (ed.month - sd.month)
                if dur > span + 12: # more than 1 year discrepancy
                    anomalies_summary["duration_exceeds_span"].append((cid, job.get("company"), span, dur))
                    
        # 2. Skill duration exceeds yoe by a lot (major)
        for s in skills:
            s_dur = s.get("duration_months", 0)
            s_name = s.get("name")
            s_prof = s.get("proficiency")
            if s_dur / 12.0 > yoe + 2.0:
                anomalies_summary["skill_exceeds_yoe"].append((cid, s_name, yoe, s_dur/12.0))
                
        # 3. Expert skills with 0 duration
        expert_zero = sum(1 for s in skills if s.get("proficiency") in ["expert", "advanced"] and s.get("duration_months", 0) == 0)
        if expert_zero > 0:
            anomalies_summary["expert_zero_duration"].append((cid, expert_zero))
            if expert_zero >= 5:
                anomalies_summary["many_expert_skills_no_duration"].append((cid, expert_zero))
                
        # 4. Education start year after end year
        for edu in education:
            sy = edu.get("start_year")
            ey = edu.get("end_year")
            if sy and ey and sy > ey:
                anomalies_summary["education_start_after_end"].append((cid, sy, ey))
                
        # 5. YOE vs Education (e.g. graduated recently but claims 15 years experience)
        # Find latest graduation year
        grad_years = [edu.get("end_year") for edu in education if edu.get("end_year")]
        if grad_years:
            latest_grad = max(grad_years)
            # years since graduation (assuming 2026)
            yrs_since_grad = 2026 - latest_grad
            if yoe > yrs_since_grad + 4.0 and yoe > 8.0:
                anomalies_summary["yoe_vs_education"].append((cid, latest_grad, yoe))

print("Anomalies Counts:")
for k, v in anomalies_summary.items():
    print(f"{k}: {len(v)}")

# Let's inspect "yoe_vs_education"
print("\nSample yoe_vs_education:")
print(anomalies_summary["yoe_vs_education"][:20])

# Let's inspect "many_expert_skills_no_duration"
print("\nSample many_expert_skills_no_duration:")
print(anomalies_summary["many_expert_skills_no_duration"][:20])

# Let's inspect "skill_exceeds_yoe"
print("\nSample skill_exceeds_yoe:")
print(anomalies_summary["skill_exceeds_yoe"][:20])
