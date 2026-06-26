import json
import os
from collections import Counter
from datetime import datetime

candidates_path = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge/candidates.jsonl"

# Let's list some services companies to look for
SERVICES_COMPANIES = {
    "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini", "wipro limited", 
    "tata consultancy services", "tata consultancy services limited", "infosys limited",
    "cognizant technology solutions", "tech mahindra", "hcl", "hcl technologies", "l&t", "lnt"
}

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

def is_services_only(career):
    if not career:
        return True
    
    all_services = True
    has_any_company = False
    for job in career:
        comp = job.get("company", "").lower().strip()
        if not comp:
            continue
        has_any_company = True
        
        # Check if the company is services
        # If any company is not in the services list, it might be a product company
        # We can also check the industry field
        ind = job.get("industry", "").lower().strip()
        if "services" not in ind and "consulting" not in ind:
            # Let's check if company is in our services list
            is_serv = False
            for s in SERVICES_COMPANIES:
                if s in comp:
                    is_serv = True
                    break
            if not is_serv:
                all_services = False
                break
        else:
            # If the industry says IT Services or Consulting, it's likely a services company
            # but let's check if the company is explicitly a product company
            # We will classify as services if it's in the list or has services in the industry
            pass
            
    # If the candidate has worked in a company that is not a services company, all_services is False.
    # If they only worked at services companies, all_services is True.
    # Note: "People who have only worked at consulting firms... in their entire career. If you're currently at one of these but have prior product-company experience, that's fine."
    # So if all_services is True, they are disqualified.
    return has_any_company and all_services

def check_duration_honeypot(career):
    for job in career:
        sd = parse_date(job.get("start_date"))
        ed = parse_date(job.get("end_date")) or datetime(2026, 6, 26)
        dur = job.get("duration_months", 0)
        if sd and ed:
            span = (ed.year - sd.year) * 12 + (ed.month - sd.month)
            if dur > span + 12:
                return True
    return False

def check_skill_honeypot(skills):
    # Check if there are expert skills with 0 duration
    expert_zero = sum(1 for s in skills if s.get("proficiency") == "expert" and s.get("duration_months", 0) == 0)
    if expert_zero >= 5:
        return True
    return False

def has_ai_title(title):
    if not title:
        return False
    title_lower = title.lower()
    keywords = ["ml", "machine learning", "ai ", "artificial intelligence", "nlp", "natural language", "search", "recommendation", "retrieval", "data scientist", "applied scientist"]
    # Check if any keyword matches
    for kw in keywords:
        if kw in title_lower:
            return True
    return False

ai_candidates = []
filtered_reasons = Counter()

with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        cid = c.get("candidate_id")
        profile = c.get("profile", {})
        title = profile.get("current_title", "")
        career = c.get("career_history", [])
        skills = c.get("skills", [])
        signals = c.get("redrob_signals", {})
        
        # Check if the candidate has ever had an AI title (current or historical)
        current_ai = has_ai_title(title)
        past_ai = any(has_ai_title(job.get("title", "")) for job in career)
        
        if not (current_ai or past_ai):
            continue
            
        # We have an AI candidate!
        # Now let's apply our filters and see why they might get filtered out:
        
        # 1. Honeypots
        if check_duration_honeypot(career) or check_skill_honeypot(skills):
            filtered_reasons["honeypot"] += 1
            continue
            
        # 2. Services only
        if is_services_only(career):
            filtered_reasons["services_only"] += 1
            continue
            
        # 3. Experience years check (5-9 preferred, outside band considered but let's see)
        yoe = profile.get("years_of_experience", 0)
        if yoe < 3.0:
            filtered_reasons["too_junior"] += 1
            continue
        if yoe > 15.0:
            filtered_reasons["too_senior"] += 1
            continue
            
        # Let's save the clean AI candidates
        ai_candidates.append(c)

print(f"Total candidates with AI titles: {len(ai_candidates) + sum(filtered_reasons.values())}")
print(f"Filtered reasons:")
for r, cnt in filtered_reasons.items():
    print(f"  {r}: {cnt}")
print(f"Clean AI candidates remaining: {len(ai_candidates)}")

# Print some details of the first 5 clean AI candidates
for c in ai_candidates[:5]:
    profile = c.get("profile", {})
    signals = c.get("redrob_signals", {})
    print(f"\nCandidate: {c['candidate_id']} - {profile['anonymized_name']}")
    print(f"  Title: {profile['current_title']}, YOE: {profile['years_of_experience']}, Location: {profile['location']}, Country: {profile['country']}")
    print(f"  Summary: {profile['summary']}")
    print(f"  Signals: Response Rate={signals.get('recruiter_response_rate')}, Last Active={signals.get('last_active_date')}, Open to work={signals.get('open_to_work_flag')}")
    print(f"  Career Companies: {[job.get('company') for job in c.get('career_history', [])]}")
