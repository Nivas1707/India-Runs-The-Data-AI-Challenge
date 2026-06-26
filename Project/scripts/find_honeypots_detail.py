import json
from collections import defaultdict
from datetime import datetime

candidates_path = "/Users/nivasp/Documents/India Runs Ai Project/India_runs_data_and_ai_challenge/candidates.jsonl"

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return None

# Let's collect all start dates per company to see if there are global constraints on company foundation dates.
company_start_dates = defaultdict(list)
company_candidates = defaultdict(set)

# Let's scan all candidates and populate company info
with open(candidates_path, "r", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        cid = c.get("candidate_id")
        career = c.get("career_history", [])
        for job in career:
            comp = job.get("company")
            sd_str = job.get("start_date")
            sd = parse_date(sd_str)
            if comp and sd:
                company_start_dates[comp].append((sd, cid))
                company_candidates[comp].add(cid)

# For each company, find the minimum start date and the candidate who had it.
company_founding_dates = {}
for comp, dates in company_start_dates.items():
    dates.sort(key=lambda x: x[0])
    # Find the earliest start date
    earliest_date = dates[0][0]
    # Let's also look at the distribution of start dates. If a company was founded 3 years ago (say, 2023), 
    # then 99% of people started there after 2023. But one honeypot candidate claims to have worked there in 2015.
    # Let's check if there are such outliers.
    # Let's find companies with a large gap between the earliest start date and the 2nd earliest start date,
    # or where one start date is way out of line with the rest.
    company_founding_dates[comp] = dates

# Let's print companies with potential outliers
outliers = []
for comp, dates in company_founding_dates.items():
    if len(dates) > 10:
        # Sort dates
        sorted_dates = [d[0] for d in dates]
        cids = [d[1] for d in dates]
        # Let's see if the first date is way earlier than the second date
        diff_years = (dates[1][0] - dates[0][0]).days / 365.25
        if diff_years > 3.0:
            outliers.append((comp, dates[0], dates[1], diff_years, len(dates)))

print(f"Companies with outlier early start dates: {len(outliers)}")
for comp, first, second, diff, total in outliers[:20]:
    print(f"Company: {comp}")
    print(f"  First: {first[0].strftime('%Y-%m-%d')} (Candidate: {first[1]})")
    print(f"  Second: {second[0].strftime('%Y-%m-%d')} (Candidate: {second[1]})")
    print(f"  Difference: {diff:.1f} years, Total entries: {total}")
