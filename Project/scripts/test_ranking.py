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

def is_services_only(career):
    if not career:
        return True
    services_companies = [
        "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini",
        "mindtree", "tech mahindra", "hcl", "l&t", "lnt", "deloitte", "pwc",
        "ey", "kpmg", "mckinsey", "boston consulting", "bcg", "bain", "mphasis"
    ]
    services_industries = {"it services", "consulting", "ai services"}
    has_product_job = False
    for job in career:
        comp = job.get("company", "").lower().strip()
        ind = job.get("industry", "").lower().strip()
        is_services_job = ind in services_industries
        for s in services_companies:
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
            span = (ed.year - sd.year) * 12 + (ed.month - sd.month)
            if dur > span + 12:
                return True
    return False

def check_skill_honeypot(skills):
    expert_zero = sum(1 for s in skills if s.get("proficiency") == "expert" and s.get("duration_months", 0) == 0)
    if expert_zero >= 5:
        return True
    return False

def has_ai_title(title):
    if not title:
        return False
    title_lower = title.lower()
    keywords = ["ml", "machine learning", "ai ", "artificial intelligence", "nlp", "natural language", "search", "recommendation", "retrieval", "data scientist", "applied scientist"]
    for kw in keywords:
        if kw in title_lower:
            return True
    return False

def score_candidate(c):
    cid = c.get("candidate_id")
    profile = c.get("profile", {})
    career = c.get("career_history", [])
    skills = c.get("skills", [])
    signals = c.get("redrob_signals", {})
    education = c.get("education", [])
    
    # 1. Honeypot checks
    if check_duration_honeypot(career) or check_skill_honeypot(skills):
        return 0.0, None
        
    # 2. Services only check
    if is_services_only(career):
        return 0.0, None

    # 3. Title/Role fit
    current_title = profile.get("current_title", "")
    has_current_ai = has_ai_title(current_title)
    has_past_ai = any(has_ai_title(job.get("title", "")) for job in career)
    
    title_score = 0.0
    if has_current_ai:
        # Boost specific AI titles
        title_lower = current_title.lower()
        if "senior" in title_lower or "lead" in title_lower or "staff" in title_lower:
            title_score = 1.0
        else:
            title_score = 0.9
    elif has_past_ai:
        title_score = 0.7
    elif current_title in {"Software Engineer", "Backend Engineer", "Full Stack Developer", "Data Engineer", "Senior Software Engineer"}:
        title_score = 0.5
    else:
        return 0.0, None

    # 4. Years of experience (YoE)
    yoe = profile.get("years_of_experience", 0)
    if 5.0 <= yoe <= 9.0:
        yoe_score = 1.0
    elif 4.0 <= yoe < 5.0:
        yoe_score = 0.8
    elif 9.0 < yoe <= 12.0:
        yoe_score = 0.8
    elif 3.0 <= yoe < 4.0:
        yoe_score = 0.5
    elif 12.0 < yoe <= 15.0:
        yoe_score = 0.5
    else:
        yoe_score = 0.1

    # 5. Core skills score
    skills_map = {s.get("name").lower(): s for s in skills}
    
    embeddings_skills = {"sentence transformers", "embeddings", "semantic search", "retrieval", "information retrieval", "hugging face transformers"}
    has_embeddings = any(sk in skills_map for sk in embeddings_skills)
    
    vector_db_skills = {"pinecone", "faiss", "milvus", "qdrant", "weaviate", "vector search", "search engine", "elasticsearch", "opensearch"}
    has_vector_db = any(sk in skills_map for sk in vector_db_skills)
    
    has_python = "python" in skills_map or "python" in profile.get("summary", "").lower() or any("python" in job.get("description", "").lower() for job in career)
    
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
    
    skill_score = core_score + bonus_score
    
    cv_skills = {"yolo", "opencv", "image classification", "cnn", "object detection", "gans", "diffusion models", "speech recognition", "asr", "tts"}
    has_cv = any(sk in skills_map for sk in cv_skills)
    if has_cv and not (has_embeddings or has_vector_db or "nlp" in skills_map):
        skill_score *= 0.2

    # 6. Behavioral signals modifier
    response_rate = signals.get("recruiter_response_rate", 0)
    response_modifier = 1.0
    if response_rate < 0.20:
        response_modifier = 0.5
    elif response_rate < 0.40:
        response_modifier = 0.8
    elif response_rate >= 0.70:
        response_modifier = 1.15

    notice_days = signals.get("notice_period_days", 0)
    notice_modifier = 1.0
    if notice_days <= 30:
        notice_modifier = 1.15
    elif notice_days > 90:
        notice_modifier = 0.7
    elif notice_days > 60:
        notice_modifier = 0.9

    location = profile.get("location", "")
    country = profile.get("country", "")
    relocate = signals.get("willing_to_relocate", False)
    work_mode = signals.get("preferred_work_mode", "")
    
    location_modifier = 1.0
    if country.lower().strip() == "india":
        loc_lower = location.lower()
        if "noida" in loc_lower or "pune" in loc_lower:
            location_modifier = 1.2
        elif "delhi" in loc_lower or "gurgaon" in loc_lower or "mumbai" in loc_lower or "hyderabad" in loc_lower or "bangalore" in loc_lower:
            location_modifier = 1.1
        else:
            if relocate or work_mode == "remote":
                location_modifier = 1.0
            else:
                location_modifier = 0.7
    else:
        location_modifier = 0.3
        
    last_act = parse_date(signals.get("last_active_date"))
    activity_modifier = 1.0
    if last_act:
        days_inactive = (datetime(2026, 6, 26) - last_act).days
        if days_inactive > 180:
            activity_modifier = 0.5
        elif days_inactive > 90:
            activity_modifier = 0.8
        elif days_inactive <= 30:
            activity_modifier = 1.1
            
    otw = signals.get("open_to_work_flag", False)
    otw_modifier = 1.1 if otw else 0.95
    
    behavioral_modifier = response_modifier * notice_modifier * location_modifier * activity_modifier * otw_modifier
    
    base_score = 0.4 * title_score + 0.2 * yoe_score + 0.4 * skill_score
    final_score = base_score * behavioral_modifier
    final_score = max(0.0, min(1.0, final_score))
    
    details = {
        "name": profile.get("anonymized_name"),
        "title": current_title,
        "yoe": yoe,
        "location": location,
        "companies": [job.get("company") for job in career[:2]],
        "skills": [s.get("name") for s in skills[:3]],
        "response_rate": response_rate,
        "notice_days": notice_days,
        "last_active": signals.get("last_active_date"),
        "otw": otw
    }
    
    return final_score, details

# Run on all candidates and sort
ranked = []
with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        score, details = score_candidate(c)
        if score > 0:
            ranked.append((score, c.get("candidate_id"), details))

ranked.sort(key=lambda x: (x[0], x[1]), reverse=True) # Sort score desc, then candidate_id desc (wait, validate_submission.py says tie-breaker is candidate_id ASCENDING, but here we sort score desc, we'll handle ties properly)

print(f"Total ranked candidates: {len(ranked)}")
print("Top 15 candidates:")
for i, (score, cid, details) in enumerate(ranked[:15]):
    print(f"\n{i+1}. Candidate: {cid} (Score: {score:.4f})")
    print(f"   Name: {details['name']}, Title: {details['title']}, YOE: {details['yoe']}, Location: {details['location']}")
    print(f"   Companies: {details['companies']}")
    print(f"   Skills: {details['skills']}")
    print(f"   Response Rate: {details['response_rate']:.2f}, Notice Days: {details['notice_days']}, Last Active: {details['last_active']}, Open to work: {details['otw']}")
