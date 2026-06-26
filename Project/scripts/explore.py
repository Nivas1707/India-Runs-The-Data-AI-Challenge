import json
import gzip
import os
from datetime import datetime

candidates_path = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge/candidates.jsonl"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

def check_anomalies(c):
    anomalies = []
    cid = c.get("candidate_id")
    profile = c.get("profile", {})
    yoe = profile.get("years_of_experience", 0)
    career = c.get("career_history", [])
    skills = c.get("skills", [])
    education = c.get("education", [])
    signals = c.get("redrob_signals", {})
    
    # 1. Check years_of_experience vs career duration
    total_months = 0
    overlapping = False
    for job in career:
        sd = parse_date(job.get("start_date"))
        ed = parse_date(job.get("end_date"))
        dur = job.get("duration_months", 0)
        
        # Check start vs end date
        if sd and ed and sd > ed:
            anomalies.append(f"Job start_date {job.get('start_date')} after end_date {job.get('end_date')}")
            
        # Check if duration_months matches date diff (approx)
        if sd and ed:
            diff_months = (ed.year - sd.year) * 12 + (ed.month - sd.month)
            if abs(diff_months - dur) > 3:
                anomalies.append(f"Job duration {dur} months doesn't match date diff {diff_months} months")
        
        total_months += dur
    
    # Compare total career duration to yoe
    if yoe > 0 and (total_months / 12.0) > (yoe + 3.0):
        anomalies.append(f"Total job duration ({total_months/12:.1f} yrs) exceeds years_of_experience ({yoe} yrs)")
        
    # 2. Check skill durations vs yoe
    for s in skills:
        s_dur = s.get("duration_months", 0)
        s_name = s.get("name")
        s_prof = s.get("proficiency")
        
        if s_dur / 12.0 > yoe + 1.0:
            anomalies.append(f"Skill {s_name} duration ({s_dur/12:.1f} yrs) exceeds years_of_experience ({yoe} yrs)")
            
        # expert proficiency with 0 years used
        if s_prof == "expert" and s_dur == 0:
            anomalies.append(f"Skill {s_name} marked expert with 0 duration_months")
            
        # Many expert/advanced skills with 0 duration
        # We can also check skill_assessment_scores for contradictions
        
    # 3. Check education contradictions
    for edu in education:
        sy = edu.get("start_year")
        ey = edu.get("end_year")
        if sy and ey and sy > ey:
            anomalies.append(f"Education start_year {sy} after end_year {ey}")
            
        # If they graduated recently but claim many years of experience
        # Assuming current year is 2026
        if ey and ey > 2026:
            # Future graduation is fine if it's currently ongoing, but let's check
            pass
            
    # 4. Check redrob_signals contradictions
    # Notice period vs preferred work mode? Probably not contradiction.
    # What about expected salary vs years of experience? e.g., expecting 150 LPA for 0 yoe?
    # Or signup_date / last_active_date after current date?
    signup = parse_date(signals.get("signup_date"))
    last_act = parse_date(signals.get("last_active_date"))
    if signup and last_act and signup > last_act:
        anomalies.append(f"Signup date {signals.get('signup_date')} is after last active date {signals.get('last_active_date')}")
        
    # Let's count expert skills with 0 duration
    expert_zero_dur = sum(1 for s in skills if s.get("proficiency") in ["expert", "advanced"] and s.get("duration_months") == 0)
    if expert_zero_dur >= 5:
        anomalies.append(f"Has {expert_zero_dur} expert/advanced skills with 0 duration")

    return anomalies

# Open file and scan a subset
count = 0
anomalous_candidates = []
with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        count += 1
        c = json.loads(line)
        anom = check_anomalies(c)
        if anom:
            anomalous_candidates.append((c.get("candidate_id"), anom, c))
        if count >= 1000:
            pass # we can check all of them or a subset

print(f"Scanned first {count} candidates.")
print(f"Found {len(anomalous_candidates)} candidates with anomalies.")
for i in range(min(10, len(anomalous_candidates))):
    cid, anoms, c = anomalous_candidates[i]
    print(f"\nCandidate: {cid}")
    print(f"Name: {c['profile']['anonymized_name']}, YOE: {c['profile']['years_of_experience']}, Title: {c['profile']['current_title']}")
    for a in anoms:
        print(f" - {a}")
