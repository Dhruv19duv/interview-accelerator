"""
Interview Evaluator.
Generates comprehensive performance reports after interview completion.
"""
import json
import re
from .analyzer import call_llm


def evaluate_interview(interview_transcript, role_analysis, candidate_analysis, job_fit):
    """Generate comprehensive interview evaluation."""
    
    # Build conversation summary
    conversation = ""
    for msg in interview_transcript:
        role_label = "AI Interviewer" if msg['role'] == 'assistant' else "Candidate"
        conversation += f"{role_label}: {msg['content']}\n\n"

    system_prompt = """You are an expert interview evaluator. Analyze the complete interview 
transcript and generate a detailed performance report.

Return a JSON object with these exact fields:
{
    "overall_score": number 0-100,
    "overall_assessment": "2-3 sentence summary",
    "competency_scores": {
        "role_fit": number 0-100,
        "technical_knowledge": number 0-100,
        "problem_solving": number 0-100,
        "communication": number 0-100,
        "confidence": number 0-100,
        "depth_of_understanding": number 0-100,
        "behavioral_fit": number 0-100
    },
    "question_feedback": [
        {
            "question": "the question asked",
            "candidate_answer": "what the candidate answered",
            "assessment": "brief assessment",
            "score": number 0-100,
            "what_was_good": "specific strengths",
            "what_could_be_better": "specific improvements",
            "ideal_direction": "what a stronger answer should cover"
        }
    ],
    "strengths": ["strength 1", "strength 2", ...],
    "weaknesses": ["weakness 1", "weakness 2", ...],
    "preparation_gaps": [
        {
            "topic": "topic name",
            "priority": 1-3,
            "review_items": ["item 1", "item 2", "item 3"],
            "why": "why this is important for the role"
        }
    ],
    "interview_readiness": {
        "level": "strong/ready/needs_preparation/not_ready",
        "emoji": "🟢/🟡/🟠/🔴",
        "label": "Strong Candidate / Interview Ready / Needs Preparation / Not Ready",
        "notes": "explanation of readiness assessment"
    },
    "key_insights": ["insight 1", "insight 2"],
    "recommended_resources": ["resource 1", "resource 2"]
}
Only return valid JSON.
IMPORTANT: Evaluate honestly. Give specific, actionable feedback. Not generic advice."""

    user_prompt = f"""Interview Transcript:
{conversation}

Job Role: {role_analysis.get('role_title', 'Unknown')}
Required Skills: {', '.join(role_analysis.get('required_skills', [])[:8])}

Candidate: {candidate_analysis.get('candidate_name', 'Unknown')}
Candidate Skills: {', '.join(candidate_analysis.get('skills', [])[:8])}

Job Fit Score: {job_fit.get('overall_score', 'N/A')}%

Please provide a comprehensive evaluation of this interview."""

    response = call_llm(system_prompt, user_prompt, temperature=0.2)

    try:
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            result = json.loads(json_match.group())
            # Validate and ensure all fields exist
            return validate_evaluation(result, interview_transcript, role_analysis, candidate_analysis)
    except (json.JSONDecodeError, TypeError):
        pass

    return generate_fallback_evaluation(interview_transcript, role_analysis, candidate_analysis, job_fit)


def validate_evaluation(result, transcript, role_analysis, candidate_analysis):
    """Ensure evaluation has all required fields with valid values."""
    defaults = {
        "overall_score": 65,
        "overall_assessment": "The interview demonstrated moderate competency with room for improvement.",
        "competency_scores": {
            "role_fit": 70,
            "technical_knowledge": 65,
            "problem_solving": 60,
            "communication": 75,
            "confidence": 65,
            "depth_of_understanding": 60,
            "behavioral_fit": 70
        },
        "strengths": ["Good communication", "Relevant project experience"],
        "weaknesses": ["Needs more technical depth", "Should provide more specific examples"],
        "preparation_gaps": [],
        "question_feedback": []
    }

    for key, default_val in defaults.items():
        if key not in result:
            result[key] = default_val

    # Ensure competency scores are valid
    for comp, default in defaults["competency_scores"].items():
        if comp not in result.get("competency_scores", {}):
            result.setdefault("competency_scores", {})[comp] = default
        else:
            result["competency_scores"][comp] = max(0, min(100, result["competency_scores"][comp]))

    # Ensure overall score is valid
    result["overall_score"] = max(0, min(100, result.get("overall_score", 65)))

    # Ensure readiness level exists
    if "interview_readiness" not in result:
        score = result["overall_score"]
        if score >= 80:
            result["interview_readiness"] = {"level": "strong", "emoji": "🟢", "label": "Strong Candidate", "notes": "Demonstrates strong readiness for the role."}
        elif score >= 65:
            result["interview_readiness"] = {"level": "ready", "emoji": "🟡", "label": "Interview Ready", "notes": "Can reasonably attempt the interview with some preparation."}
        elif score >= 45:
            result["interview_readiness"] = {"level": "needs_preparation", "emoji": "🟠", "label": "Needs Preparation", "notes": "Some important gaps remain that need addressing."}
        else:
            result["interview_readiness"] = {"level": "not_ready", "emoji": "🔴", "label": "Not Ready", "notes": "Significant preparation required before the real interview."}

    # Generate preparation gaps if missing
    if not result.get("preparation_gaps"):
        result["preparation_gaps"] = generate_preparation_gaps(result, role_analysis, candidate_analysis)

    return result


def generate_preparation_gaps(evaluation, role_analysis, candidate_analysis):
    """Generate prioritized preparation gaps based on evaluation."""
    gaps = []

    # Check each competency
    competency_importance = {
        "technical_knowledge": ("Technical Skills", 1),
        "problem_solving": ("Problem Solving", 2),
        "depth_of_understanding": ("Deep Technical Knowledge", 1),
        "behavioral_fit": ("Behavioral Questions", 3),
        "communication": ("Communication Skills", 2),
    }

    for comp, (topic, priority) in competency_importance.items():
        score = evaluation.get("competency_scores", {}).get(comp, 50)
        if score < 70:
            gaps.append({
                "topic": topic,
                "priority": priority,
                "review_items": get_review_items(comp, role_analysis),
                "why": f"Your score was {score}/100. This is important for the {role_analysis.get('role_title', 'role')}."
            })

    # Add skill-specific gaps
    missing = []
    required = set(s.lower() for s in role_analysis.get('required_skills', []))
    candidate = set(s.lower() for s in candidate_analysis.get('skills', []))
    for skill in required - candidate:
        missing.append(skill.title())
    
    if missing:
        gaps.append({
            "topic": "Missing Technical Skills",
            "priority": 1,
            "review_items": missing[:5],
            "why": f"These skills are required but not on your resume. Interviewers may ask about them."
        })

    return sorted(gaps, key=lambda x: x['priority'])[:5]


def get_review_items(competency, role_analysis):
    """Get review items for a competency area."""
    review_map = {
        "technical_knowledge": [
            "Review core concepts in " + (role_analysis.get('required_skills', ['your field'])[0]),
            "Practice explaining technical concepts clearly",
            "Prepare specific examples from projects"
        ],
        "problem_solving": [
            "Practice breaking down complex problems",
            "Review common system design patterns",
            "Prepare STAR-format examples"
        ],
        "depth_of_understanding": [
            "Go beyond surface-level knowledge",
            "Understand 'why' behind technical decisions",
            "Review trade-offs in your technical choices"
        ],
        "behavioral_fit": [
            "Prepare STAR-format behavioral answers",
            "Practice leadership and teamwork examples",
            "Review conflict resolution scenarios"
        ],
        "communication": [
            "Practice explaining complex ideas simply",
            "Structure answers clearly (situation, task, action, result)",
            "Prepare concise summaries of your work"
        ]
    }
    return review_map.get(competency, ["Review relevant topics", "Practice with mock interviews"])


def generate_fallback_evaluation(transcript, role_analysis, candidate_analysis, job_fit):
    """Generate evaluation without LLM."""
    num_messages = len(transcript)
    candidate_msgs = [m for m in transcript if m['role'] == 'user']
    
    # Simple scoring based on response lengths and question count
    avg_response_len = sum(len(m['content']) for m in candidate_msgs) / max(len(candidate_msgs), 1)
    
    if avg_response_len > 200:
        base_score = 72
    elif avg_response_len > 100:
        base_score = 65
    else:
        base_score = 55

    base_score += min(num_messages * 2, 15)  # Bonus for engagement
    base_score = min(base_score, 95)

    return {
        "overall_score": base_score,
        "overall_assessment": f"The interview covered {num_messages} exchanges. The candidate provided {'detailed' if avg_response_len > 150 else 'moderate'} responses. {'Shows good engagement and communication.' if num_messages > 8 else 'Could benefit from more detailed answers.'}",
        "competency_scores": {
            "role_fit": min(base_score + 5, 95),
            "technical_knowledge": max(base_score - 5, 40),
            "problem_solving": max(base_score - 3, 40),
            "communication": min(base_score + 8, 95),
            "confidence": base_score,
            "depth_of_understanding": max(base_score - 8, 35),
            "behavioral_fit": min(base_score + 3, 90)
        },
        "question_feedback": [
            {
                "question": msg['content'] if msg['role'] == 'assistant' else transcript[i-1]['content'],
                "candidate_answer": msg['content'] if msg['role'] == 'user' else "",
                "assessment": "Response provided" if msg['role'] == 'user' else "",
                "score": min(base_score + (5 if len(msg['content']) > 100 else -5), 95),
                "what_was_good": "Provided a relevant response" if len(msg['content']) > 50 else "Attempted an answer",
                "what_could_be_better": "Include more specific examples and details" if len(msg['content']) < 150 else "Good detail level",
                "ideal_direction": "A stronger answer would include specific project examples, metrics, and technical details."
            }
            for i, msg in enumerate(candidate_msgs[:5])
        ],
        "strengths": candidate_analysis.get('key_strengths', [])[:5] or [
            "Relevant technical skills", "Shows interest in the role", "Clear communication"
        ],
        "weaknesses": [
            "Could provide more detailed technical examples",
            "Should quantify impact in past projects",
            "Needs to demonstrate deeper system thinking"
        ],
        "preparation_gaps": generate_preparation_gaps(
            {"competency_scores": {"technical_knowledge": base_score - 5, "problem_solving": base_score - 3, 
             "depth_of_understanding": base_score - 8, "behavioral_fit": base_score + 3, "communication": base_score + 8}},
            role_analysis, candidate_analysis
        ),
        "interview_readiness": {
            "level": "ready" if base_score >= 65 else "needs_preparation",
            "emoji": "🟡" if base_score >= 65 else "🟠",
            "label": "Interview Ready" if base_score >= 65 else "Needs Preparation",
            "notes": f"Score: {base_score}/100. {'Reasonable readiness with some preparation gaps.' if base_score >= 65 else 'Some important areas need more preparation.'}"
        },
        "key_insights": [
            f"Response detail level: {'Good' if avg_response_len > 150 else 'Moderate'}",
            f"Interview engagement: {'High' if num_messages > 8 else 'Moderate'}",
            "Recommend preparing specific examples for technical questions"
        ],
        "recommended_resources": [
            "Practice mock interviews on Pramp or Interviewing.io",
            "Review system design fundamentals",
            "Prepare STAR-format behavioral examples"
        ]
    }
