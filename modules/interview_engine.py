"""
AI Interview Engine.
Generates adaptive, personalized interview questions across 3 levels.
"""
import json
import re
from .analyzer import call_llm


LEVEL_CONFIG = {
    1: {
        "name": "Screening Interview",
        "description": "First-round screening evaluating basics, motivation, and role fit",
        "target_questions": 5,
        "difficulty": "moderate",
        "focus": ["resume", "motivation", "basic understanding", "role fit", "communication"]
    },
    2: {
        "name": "Competency Interview",
        "description": "Evaluating technical depth, problem-solving, and behavioral fit",
        "target_questions": 6,
        "difficulty": "challenging",
        "focus": ["technical knowledge", "problem solving", "previous experience", "behavioral"]
    },
    3: {
        "name": "Deep-Dive Interview",
        "description": "Challenging questions testing depth, reasoning, and real-world application",
        "target_questions": 5,
        "difficulty": "demanding",
        "focus": ["technical depth", "reasoning", "edge cases", "scenarios", "inconsistencies"]
    }
}


def generate_first_question(interview_id, role_analysis, candidate_analysis, job_fit, level=1):
    """Generate the first question for a level."""
    config = LEVEL_CONFIG[level]

    system_prompt = f"""You are an expert technical interviewer conducting a {config['name']}.

CONTEXT:
Job Role: {role_analysis.get('role_title', 'the position')}
Required Skills: {', '.join(role_analysis.get('required_skills', [])[:8])}
Candidate: {candidate_analysis.get('candidate_name', 'the candidate')}
Candidate Skills: {', '.join(candidate_analysis.get('skills', [])[:8])}
Job Fit Score: {job_fit.get('overall_score', 'N/A')}%

LEVEL {level} FOCUS: {', '.join(config['focus'])}
DIFFICULTY: {config['difficulty']}

INSTRUCTIONS:
- Generate ONE interview question appropriate for {config['name']}
- The question should be personalized based on the candidate's resume
- Reference specific projects, skills, or experience from the resume
- Make it conversational and natural
- Do NOT ask "Tell me about yourself" - be more specific
- Start with a warm but professional opening if this is the first question

Return a JSON object:
{{
    "question": "the question text",
    "context": "brief note on what this question tests",
    "follow_up_hints": ["potential follow-up areas"],
    "evaluation_criteria": ["what to look for in a good answer"]
}}
Only return valid JSON."""

    user_prompt = f"Generate the opening question for a {config['name']} for this candidate."

    response = call_llm(system_prompt, user_prompt)

    try:
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group())
    except (json.JSONDecodeError, TypeError):
        pass

    return get_fallback_first_question(role_analysis, candidate_analysis, level)


def generate_follow_up(question, answer, conversation_history, role_analysis, candidate_analysis, level):
    """Generate a dynamic follow-up based on the candidate's answer."""
    config = LEVEL_CONFIG[level]

    history_text = ""
    for msg in conversation_history[-6:]:  # Last 6 messages for context
        role_label = "Interviewer" if msg['role'] == 'assistant' else "Candidate"
        history_text += f"{role_label}: {msg['content']}\n\n"

    system_prompt = f"""You are an expert interviewer conducting a {config['name']}.

RULES:
- Generate the NEXT question based on the candidate's previous answer
- If the answer was good, go deeper or move to a new topic
- If the answer was weak, probe the gap or ask a simpler clarification
- If the candidate made a claim, ask for evidence/details
- If the answer was vague, ask for specifics
- Vary between technical and behavioral questions
- Be conversational but professional
- Level {level} difficulty: {config['difficulty']}

DIFFICULTY GUIDELINES:
- Level 1 (Screening): Basic understanding, motivation, resume verification
- Level 2 (Competency): Technical depth, problem-solving, scenarios
- Level 3 (Deep-Dive): Challenge assumptions, edge cases, counter-questions

Return a JSON object:
{{
    "question": "the follow-up question",
    "intent": "what this question aims to discover",
    "difficulty_change": "increase/same/decrease",
    "topic_shift": true/false
}}
Only return valid JSON."""

    user_prompt = f"""Previous question: {question}
Candidate's answer: {answer}

Conversation so far:
{history_text}

Generate the next question. Be dynamic and adaptive."""

    response = call_llm(system_prompt, user_prompt)

    try:
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group())
    except (json.JSONDecodeError, TypeError):
        pass

    return get_fallback_follow_up(answer, level, len(conversation_history))


def should_advance_level(current_level, answers_scores):
    """Determine if the interview should advance to the next level."""
    if not answers_scores:
        return False
    
    avg_score = sum(answers_scores) / len(answers_scores) if answers_scores else 0
    
    # Advance if average score is decent and we've asked enough questions
    config = LEVEL_CONFIG[current_level]
    min_questions = config['target_questions'] - 2

    if len(answers_scores) >= min_questions:
        if current_level == 1 and avg_score >= 50:
            return True
        elif current_level == 2 and avg_score >= 40:
            return True
    
    # Always advance after target questions regardless
    if len(answers_scores) >= config['target_questions']:
        return True
    
    return False


def get_level_status(current_level, questions_asked):
    """Get current interview level status."""
    config = LEVEL_CONFIG[current_level]
    progress = min(questions_asked / config['target_questions'], 1.0)

    return {
        "level": current_level,
        "name": config['name'],
        "description": config['description'],
        "progress": progress,
        "questions_asked": questions_asked,
        "target_questions": config['target_questions']
    }


# --- Fallback functions ---

def get_fallback_first_question(role_analysis, candidate_analysis, level):
    """Generate fallback first question."""
    skills = candidate_analysis.get('skills', [])
    projects = candidate_analysis.get('projects', [])
    role = role_analysis.get('role_title', 'the role')

    if level == 1:
        if projects:
            proj = projects[0]
            return {
                "question": f"I see you worked on {proj['name']}. Can you walk me through what that project was about and what your specific contribution was?",
                "context": "Resume verification and communication skills",
                "follow_up_hints": ["technical details", "challenges faced", "results"],
                "evaluation_criteria": ["clarity", "specific contribution", "technical depth"]
            }
        elif skills:
            return {
                "question": f"I notice you have experience with {skills[0]}. Can you tell me about a specific project where you used it and what challenges you faced?",
                "context": "Technical experience verification",
                "follow_up_hints": ["project context", "challenges", "outcomes"],
                "evaluation_criteria": ["depth of knowledge", "problem-solving", "results"]
            }
        else:
            return {
                "question": f"What specifically attracted you to this {role} position, and how do you see your background fitting the requirements?",
                "context": "Motivation and role fit assessment",
                "follow_up_hints": ["career goals", "company knowledge", "skill alignment"],
                "evaluation_criteria": ["genuine interest", "self-awareness", "preparation"]
            }
    elif level == 2:
        req_skills = role_analysis.get('required_skills', ['Python', 'Machine Learning'])
        return {
            "question": f"Let's dive deeper into your technical skills. Can you explain how you would approach building a production system that uses {req_skills[0] if req_skills else 'Python'}?",
            "context": "Technical depth assessment",
            "follow_up_hints": ["architecture", "trade-offs", "scale"],
            "evaluation_criteria": ["system thinking", "technical depth", "practical experience"]
        }
    else:
        return {
            "question": f"Let me challenge you on something. If you had to redesign your approach to a project from scratch with different constraints, what would you do differently and why?",
            "context": "Critical thinking and adaptability",
            "follow_up_hints": ["decision-making", "trade-offs", "learning"],
            "evaluation_criteria": ["self-reflection", "growth mindset", "technical maturity"]
        }


def get_fallback_follow_up(answer, level, history_len):
    """Generate fallback follow-up question."""
    answer_lower = answer.lower()

    if any(word in answer_lower for word in ['explain', 'because', 'approach', 'used', 'built']):
        return {
            "question": "Can you go deeper on that? What were the key trade-offs you considered, and how did you validate your approach?",
            "intent": "Test depth of understanding and decision-making process",
            "difficulty_change": "increase",
            "topic_shift": False
        }
    elif any(word in answer_lower for word in ['not sure', "don't know", 'maybe', 'i think']):
        return {
            "question": "That's okay. Let me rephrase — can you describe what you DO know about this topic and where your understanding ends?",
            "intent": "Assess self-awareness and honesty",
            "difficulty_change": "decrease",
            "topic_shift": False
        }
    else:
        questions = [
            "Interesting. Can you give me a specific example from your experience that demonstrates this?",
            "How would you handle a situation where this approach doesn't work? What's your fallback?",
            "What would you do differently if you had to do it again with better resources?",
        ]
        idx = history_len % len(questions)
        return {
            "question": questions[idx],
            "intent": "Probe for practical experience and adaptability",
            "difficulty_change": "same",
            "topic_shift": history_len > 8
        }
