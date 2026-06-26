import re
from datetime import datetime

# Services and consulting firms list
SERVICES_COMPANIES = {
    "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini", "wipro limited", 
    "tata consultancy services", "tata consultancy services limited", "infosys limited",
    "cognizant technology solutions", "tech mahindra", "hcl", "hcl technologies", "l&t", "lnt",
    "deloitte", "pwc", "ey", "kpmg", "mckinsey", "boston consulting", "bcg", "bain", "mphasis",
    "mindtree", "genpact", "wns", "exl", "cognizant technology", "tata", "capgemini india"
}

SERVICES_INDUSTRIES = {"it services", "consulting", "ai services", "it consulting"}

# Disqualified current titles (non-tech)
DISQUALIFIED_CURRENT_TITLES = {
    "business analyst", "hr manager", "mechanical engineer", "accountant", "project manager",
    "customer support", "operations manager", "content writer", "sales executive", "civil engineer",
    "graphic designer", "marketing manager", "product manager", "scrum master", "agile coach",
    "recruiter", "talent acquisition", "hr specialist", "account manager", "sales representative",
    "customer success manager", "ux researcher"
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
    
    has_product_job = False
    for job in career:
        comp = job.get("company", "").lower().strip()
        ind = job.get("industry", "").lower().strip()
        
        is_services_job = ind in SERVICES_INDUSTRIES
        for s in SERVICES_COMPANIES:
            if s in comp:
                is_services_job = True
                break
                
        if not is_services_job:
            has_product_job = True
            break
            
    return not has_product_job

def check_duration_honeypot(career):
    for job in career:
        sd = parse_date(job.get("start_date"))
        ed = parse_date(job.get("end_date")) or datetime(2026, 6, 26)
        dur = job.get("duration_months", 0)
        if sd and ed:
            span_months = (ed.year - sd.year) * 12 + (ed.month - sd.month)
            if dur > span_months + 12:
                return True
    return False

def check_skill_honeypot(skills):
    expert_zero = sum(1 for s in skills if s.get("proficiency") == "expert" and s.get("duration_months", 0) == 0)
    if expert_zero >= 4:
        return True
    return False

def has_ai_title(title):
    if not title:
        return False
    title_lower = title.lower()
    keywords = ["ml", "machine learning", "ai ", "artificial intelligence", "nlp", "natural language", "search", "recommendation", "retrieval", "data scientist", "applied scientist", "speech", "vision"]
    for kw in keywords:
        if kw in title_lower:
            return True
    return False

def get_title_fit(current_title, career):
    title_lower = current_title.lower().strip()
    
    for dq_title in DISQUALIFIED_CURRENT_TITLES:
        if dq_title in title_lower:
            return 0.0
            
    is_current_ai = has_ai_title(current_title)
    is_past_ai = any(has_ai_title(job.get("title", "")) for job in career)
    
    if is_current_ai:
        if "senior" in title_lower or "lead" in title_lower or "staff" in title_lower or "principal" in title_lower:
            return 1.0
        return 0.9
        
    if is_past_ai:
        if "software engineer" in title_lower or "backend" in title_lower or "developer" in title_lower or "data engineer" in title_lower:
            return 0.8
        return 0.6
        
    if "software engineer" in title_lower or "backend" in title_lower or "developer" in title_lower or "data engineer" in title_lower:
        return 0.5
        
    return 0.1

def get_yoe_score(yoe):
    if 5.0 <= yoe <= 9.0:
        return 1.0
    elif 4.0 <= yoe < 5.0:
        return 0.8
    elif 9.0 < yoe <= 12.0:
        return 0.8
    elif 3.0 <= yoe < 4.0:
        return 0.4
    elif 12.0 < yoe <= 15.0:
        return 0.4
    return 0.0

def get_skills_score(skills, career_desc_text):
    skills_map = {s.get("name").lower(): s for s in skills}
    
    embeddings_skills = {"sentence transformers", "embeddings", "semantic search", "retrieval", "information retrieval", "hugging face transformers", "rag"}
    has_embeddings = any(sk in skills_map for sk in embeddings_skills)
    
    vector_db_skills = {"pinecone", "faiss", "milvus", "qdrant", "weaviate", "vector search", "search engine", "elasticsearch", "opensearch"}
    has_vector_db = any(sk in skills_map for sk in vector_db_skills)
    
    has_python = "python" in skills_map or "python" in career_desc_text
    
    eval_skills = {"ndcg", "mrr", "map", "evaluation", "mlops", "mlflow", "weights & biases"}
    has_eval = any(sk in skills_map for sk in eval_skills)
    
    core_score = 0.0
    if has_embeddings: core_score += 0.25
    if has_vector_db: core_score += 0.25
    if has_python: core_score += 0.25
    if has_eval: core_score += 0.25
    
    bonus_score = 0.0
    bonus_skills = {"lora", "qlora", "peft", "llms", "fine-tuning llms", "xgboost", "recommendation systems", "neural search", "nlp"}
    for sk in bonus_skills:
        if sk in skills_map:
            prof = skills_map[sk].get("proficiency", "beginner")
            if prof == "expert": bonus_score += 0.05
            elif prof == "advanced": bonus_score += 0.04
            elif prof == "intermediate": bonus_score += 0.03
            else: bonus_score += 0.01
    bonus_score = min(bonus_score, 0.2)
    
    cv_skills = {"yolo", "opencv", "image classification", "cnn", "object detection", "gans", "diffusion models", "speech recognition", "asr", "tts"}
    has_cv = any(sk in skills_map for sk in cv_skills)
    if has_cv and not (has_embeddings or has_vector_db or "nlp" in skills_map or "information retrieval" in skills_map):
        return (core_score + bonus_score) * 0.2
        
    if not (has_embeddings or has_vector_db):
        return (core_score + bonus_score) * 0.3
        
    return core_score + bonus_score

def get_behavioral_score(signals, location, country):
    # Recruiter response rate
    response_rate = signals.get("recruiter_response_rate", 0)
    if response_rate < 0.20:
        response_val = 0.1
    elif response_rate < 0.40:
        response_val = 0.5
    elif response_rate >= 0.70:
        response_val = 1.0
    else:
        response_val = 0.8

    # Notice period
    notice_days = signals.get("notice_period_days", 0)
    if notice_days <= 30:
        notice_val = 1.0
    elif notice_days > 90:
        notice_val = 0.2
    elif notice_days > 60:
        notice_val = 0.5
    else:
        notice_val = 0.8

    # Location alignment
    relocate = signals.get("willing_to_relocate", False)
    work_mode = signals.get("preferred_work_mode", "")
    
    location_val = 0.5
    if country.lower().strip() == "india":
        loc_lower = location.lower()
        if "noida" in loc_lower or "pune" in loc_lower:
            location_val = 1.0
        elif "delhi" in loc_lower or "gurgaon" in loc_lower or "mumbai" in loc_lower or "hyderabad" in loc_lower or "bangalore" in loc_lower:
            location_val = 0.9
        else:
            if relocate or work_mode == "remote":
                location_val = 0.8
            else:
                location_val = 0.4
    else:
        location_val = 0.1
        
    # Last Active Date recency
    last_act = parse_date(signals.get("last_active_date"))
    activity_val = 0.5
    if last_act:
        days_inactive = (datetime(2026, 6, 26) - last_act).days
        if days_inactive > 180:
            activity_val = 0.1
        elif days_inactive > 90:
            activity_val = 0.4
        elif days_inactive <= 30:
            activity_val = 1.0
            
    # Open to work flag
    otw = signals.get("open_to_work_flag", False)
    otw_val = 1.0 if otw else 0.7
    
    # Weight and average the behavioral signals to get a score from 0.0 to 1.0
    # Response rate and notice period are highest priority (30% each), location 20%, activity/otw 10% each
    beh_score = 0.30 * response_val + 0.30 * notice_val + 0.20 * location_val + 0.10 * activity_val + 0.10 * otw_val
    return beh_score

def check_title_chasers(career):
    if len(career) < 3:
        return False
    total_duration = sum(job.get("duration_months", 0) for job in career)
    avg_duration = total_duration / len(career)
    if avg_duration < 18.0:
        return True
    return False

def score_candidate(c):
    cid = c.get("candidate_id")
    profile = c.get("profile", {})
    career = c.get("career_history", [])
    skills = c.get("skills", [])
    signals = c.get("redrob_signals", {})
    education = c.get("education", [])
    
    # 1. Honeypots
    if check_duration_honeypot(career) or check_skill_honeypot(skills):
        return 0.0, None
        
    # 2. Services-only disqualifier
    if is_services_only(career):
        return 0.0, None
        
    # 3. Title fit
    current_title = profile.get("current_title", "")
    title_fit = get_title_fit(current_title, career)
    if title_fit == 0.0:
        return 0.0, None
        
    # 4. Title Chaser check (penalty)
    if check_title_chasers(career):
        title_fit *= 0.7
        
    # 5. Experience Years fit
    yoe = profile.get("years_of_experience", 0)
    yoe_score = get_yoe_score(yoe)
    if yoe_score == 0.0:
        return 0.0, None

    # 6. Skill Fit
    career_desc_text = " ".join([job.get("description", "").lower() for job in career])
    skill_score = get_skills_score(skills, career_desc_text)
    
    if skill_score < 0.25:
        return 0.0, None

    # 7. Behavioral Score
    location = profile.get("location", "")
    country = profile.get("country", "")
    behavioral_score = get_behavioral_score(signals, location, country)
    
    # Combine Technical score and Behavioral score using a weighted sum
    # Technical score is 70% of final score, Behavioral is 30%
    technical_score = 0.40 * title_fit + 0.20 * yoe_score + 0.40 * skill_score
    
    final_score = 0.70 * technical_score + 0.30 * behavioral_score
    final_score = max(0.0, min(1.0, final_score))
    
    details = {
        "name": profile.get("anonymized_name"),
        "title": current_title,
        "yoe": yoe,
        "location": location,
        "country": country,
        "companies": [job.get("company") for job in career],
        "skills": [s.get("name") for s in skills],
        "response_rate": signals.get("recruiter_response_rate", 0),
        "notice_days": signals.get("notice_period_days", 0),
        "last_active": signals.get("last_active_date"),
        "otw": signals.get("open_to_work_flag", False),
        "is_job_hopper": check_title_chasers(career),
        "willing_to_relocate": signals.get("willing_to_relocate", False),
        "preferred_work_mode": signals.get("preferred_work_mode", ""),
        "github_score": signals.get("github_activity_score", -1)
    }
    
    return final_score, details
