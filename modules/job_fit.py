"""
Job Fit Scoring Engine.
Calculates how well a candidate matches a job description.
"""
import json
from .analyzer import call_llm


def calculate_job_fit(role_analysis, candidate_analysis):
    """Calculate job fit score between JD and resume."""
    
    # Extract skills from both
    jd_skills = set()
    for skill_list_key in ['required_skills', 'preferred_skills', 'technical_competencies', 'keywords']:
        for skill in role_analysis.get(skill_list_key, []):
            jd_skills.add(skill.lower().strip())

    candidate_skills = set()
    for skill in candidate_analysis.get('skills', []):
        candidate_skills.add(skill.lower().strip())

    # Also check project technologies and experience
    for project in candidate_analysis.get('projects', []):
        for tech in project.get('technologies', []):
            candidate_skills.add(tech.lower().strip())

    # Calculate skill overlap
    matched_skills = jd_skills.intersection(candidate_skills)
    
    # Weight required skills more heavily
    required = set(s.lower().strip() for s in role_analysis.get('required_skills', []))
    preferred = set(s.lower().strip() for s in role_analysis.get('preferred_skills', []))
    
    required_matched = required.intersection(candidate_skills)
    preferred_matched = preferred.intersection(candidate_skills)
    
    # Score calculation
    if required:
        required_score = (len(required_matched) / len(required)) * 60  # 60% weight for required
    else:
        required_score = 30  # default if no required skills specified
    
    if preferred:
        preferred_score = (len(preferred_matched) / len(preferred)) * 20  # 20% weight for preferred
    else:
        preferred_score = 10
    
    # Experience level match
    exp_level_map = {'entry': 1, 'mid': 2, 'senior': 3}
    jd_exp = exp_level_map.get(role_analysis.get('experience_level', 'mid'), 2)
    candidate_exp_text = candidate_analysis.get('years_of_experience', '1-3')
    try:
        if '-' in str(candidate_exp_text):
            candidate_years = int(str(candidate_exp_text).split('-')[-1])
        else:
            candidate_years = int(candidate_exp_text)
    except (ValueError, TypeError):
        candidate_years = 2
    
    if jd_exp == 1 and candidate_years <= 3:
        exp_score = 20
    elif jd_exp == 2 and 1 <= candidate_years <= 5:
        exp_score = 20
    elif jd_exp == 3 and candidate_years >= 3:
        exp_score = 20
    else:
        exp_score = 10

    # Education match
    edu_score = 15 if candidate_analysis.get('education') else 5
    
    # Project relevance
    project_score = min(len(candidate_analysis.get('projects', [])) * 3, 15)
    
    total_score = min(required_score + preferred_score + exp_score + edu_score + project_score, 100)
    total_score = round(total_score, 1)

    # Build detailed breakdown
    strong_matches = []
    partial_matches = []
    missing_skills = []

    for skill in required:
        skill_display = skill.title()
        if skill in candidate_skills:
            strong_matches.append(skill_display)
        else:
            missing_skills.append(skill_display)

    for skill in preferred:
        skill_display = skill.title()
        if skill in candidate_skills:
            strong_matches.append(skill_display)
        else:
            partial_matches.append(skill_display)

    # Use LLM for detailed fit analysis if available
    llm_analysis = get_llm_fit_analysis(role_analysis, candidate_analysis)

    result = {
        "overall_score": total_score,
        "fit_level": get_fit_level(total_score),
        "strong_matches": strong_matches,
        "partial_matches": partial_matches,
        "missing_skills": missing_skills,
        "experience_match": get_experience_match_text(role_analysis, candidate_analysis),
        "education_match": "Relevant" if candidate_analysis.get('education') else "Not specified",
        "strengths": candidate_analysis.get('key_strengths', []),
        "gaps": candidate_analysis.get('potential_gaps', []) + missing_skills[:3],
        "recommendations": llm_analysis.get("recommendations", []),
        "detailed_breakdown": {
            "required_skills_match": f"{len(required_matched)}/{len(required) if required else 'N/A'}",
            "preferred_skills_match": f"{len(preferred_matched)}/{len(preferred) if preferred else 'N/A'}",
            "experience_fit": exp_score,
            "education_fit": edu_score,
            "project_relevance": project_score
        }
    }

    return result


def get_llm_fit_analysis(role_analysis, candidate_analysis):
    """Use LLM for detailed fit analysis."""
    system_prompt = """You are a career advisor. Analyze how well a candidate fits a job role.
Return a JSON object with:
{
    "fit_summary": "brief 2-3 sentence summary",
    "top_strengths": ["strength 1", "strength 2", "strength 3"],
    "key_gaps": ["gap 1", "gap 2"],
    "recommendations": ["recommendation 1", "recommendation 2", "recommendation 3"]
}
Only return valid JSON."""

    user_prompt = f"""Job Requirements:
Role: {role_analysis.get('role_title', 'Unknown')}
Required Skills: {', '.join(role_analysis.get('required_skills', []))}
Preferred Skills: {', '.join(role_analysis.get('preferred_skills', [])[:5])}
Experience: {role_analysis.get('experience_level', 'mid')} level, {role_analysis.get('experience_years', 'N/A')} years

Candidate Profile:
Name: {candidate_analysis.get('candidate_name', 'Unknown')}
Skills: {', '.join(candidate_analysis.get('skills', []))}
Experience: {candidate_analysis.get('years_of_experience', 'N/A')} years
Projects: {len(candidate_analysis.get('projects', []))} projects
Education: {json.dumps(candidate_analysis.get('education', [])[:2])}"""

    response = call_llm(system_prompt, user_prompt)

    try:
        import re
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group())
    except (json.JSONDecodeError, TypeError):
        pass

    return {
        "fit_summary": f"Strong match in core technical skills. Some gaps in experience areas.",
        "top_strengths": ["Technical skill alignment", "Project experience"],
        "key_gaps": ["May need more production experience"],
        "recommendations": ["Prepare examples from past projects", "Review missing technical topics"]
    }


def get_fit_level(score):
    """Get human-readable fit level."""
    if score >= 85:
        return "🟢 Strong Match"
    elif score >= 70:
        return "🟡 Good Match"
    elif score >= 50:
        return "🟠 Partial Match"
    else:
        return "🔴 Weak Match"


def get_experience_match_text(role_analysis, candidate_analysis):
    """Get experience match description."""
    jd_level = role_analysis.get('experience_level', 'mid')
    jd_years = role_analysis.get('experience_years', 'N/A')
    cand_years = candidate_analysis.get('years_of_experience', 'N/A')
    return f"Role requires {jd_level} level ({jd_years} years). Candidate has ~{cand_years} years."
