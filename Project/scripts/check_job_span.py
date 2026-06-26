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

count = 0
discrepancies = []
with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        cid = c.get("candidate_id")
        career = c.get("career_history", [])
        for job in career:
            sd = parse_date(job.get("start_date"))
            ed = parse_date(job.get("end_date"))
            dur = job.get("duration_months", 0)
            if sd and ed:
                span_months = (ed.year - sd.year) * 12 + (ed.month - sd.month)
                # Let's check if the duration is significantly larger than the span
                if dur > span_months + 6:
                    discrepancies.append((cid, job.get("company"), sd.strftime("%Y-%m-%d"), ed.strftime("%Y-%m-%d"), span_months, dur))
            elif sd and job.get("is_current"):
                # Job is current, end date is null, let's assume end date is current date (2026-06-26)
                ed = datetime(2026, 6, 26)
                span_months = (ed.year - sd.year) * 12 + (ed.month - sd.month)
                if dur > span_months + 6:
                    discrepancies.append((cid, job.get("company"), sd.strftime("%Y-%m-%d"), "Current (2026-06)", span_months, dur))

print(f"Total jobs with duration > date span: {len(discrepancies)}")
for d in discrepancies[:20]:
    print(d)
