"""
JD and Resume Analyzer module.
Analyzes job descriptions and resumes using LLM.
"""
import json
import os
import re
from openai import OpenAI


def simulate_llm_response(system_prompt, user_prompt):
    """Intelligent simulation when no LLM API is available."""
    prompt_lower = (system_prompt + user_prompt).lower()

    # Detect what type of response is needed
    if 'job description' in prompt_lower and 'analyze' in prompt_lower:
        return json.dumps(analyze_jd_simulated(user_prompt))
    elif 'resume' in prompt_lower and 'analyze' in prompt_lower:
        return json.dumps(analyze_resume_simulated(user_prompt))
    elif 'question' in prompt_lower and ('interview' in prompt_lower or 'follow' in prompt_lower):
        return json.dumps(generate_question_simulated(prompt_lower, user_prompt))
    elif 'evaluate' in prompt_lower or 'performance' in prompt_lower:
        return json.dumps(evaluate_simulated(user_prompt))
    elif 'fit' in prompt_lower or 'match' in prompt_lower:
        return json.dumps(fit_analysis_simulated(user_prompt))
    else:
        return json.dumps({"result": "Simulated response"})


def analyze_jd_simulated(text):
    """Simulate JD analysis."""
    import re as _re
    # Strip the prefix 'Analyze this Job Description:\n\n' if present
    if 'analyze' in text.lower()[:50]:
        idx = text.lower().find('\n\n')
        if idx > 0:
            text = text[idx+2:]
    text_lower = text.lower()
    skill_map = {
        'python': 'Python', 'javascript': 'JavaScript', 'java': 'Java',
        'react': 'React', 'node': 'Node.js', 'aws': 'AWS',
        'machine learning': 'Machine Learning', 'ml ': 'ML',
        'deep learning': 'Deep Learning', 'nlp': 'NLP',
        'sql': 'SQL', 'docker': 'Docker', 'kubernetes': 'Kubernetes',
        'git': 'Git', 'api': 'API Development', 'rest': 'REST APIs',
        'fastapi': 'FastAPI', 'flask': 'Flask', 'django': 'Django',
        'tensorflow': 'TensorFlow', 'pytorch': 'PyTorch',
        'transformer': 'Transformers', 'llm': 'LLMs', 'rag': 'RAG',
        'gpt': 'GPT', 'communication': 'Communication',
        'team': 'Teamwork', 'leadership': 'Leadership',
        'problem solving': 'Problem Solving', 'system design': 'System Design',
        'cloud': 'Cloud Computing', 'data': 'Data Analysis',
        'node.js': 'Node.js', 'typescript': 'TypeScript'
    }
    found = []
    for kw, skill in skill_map.items():
        if kw in text_lower and skill not in found:
            found.append(skill)
    exp_match = _re.search(r'(\d+)[\+\s]*(?:years?|yrs?)', text_lower)
    exp_years = exp_match.group(1) if exp_match else '2'
    lines = [l.strip() for l in text.strip().split('\n') if l.strip()]
    role = lines[0][:80] if lines else 'Software Engineer'
    company_match = _re.search(r'company[:\s]+(.+)', text_lower)
    company = company_match.group(1).strip().title() if company_match else None
    return {
        'role_title': role,
        'company': company,
        'key_responsibilities': [l.strip() for l in lines[1:6] if l.strip()][:5] or ['Build and maintain software systems'],
        'required_skills': found[:8] or ['Python', 'Problem Solving'],
        'preferred_skills': found[8:13] or [],
        'technical_competencies': [s for s in found if s in ['Python', 'JavaScript', 'Java', 'SQL', 'AWS', 'Docker', 'React', 'FastAPI', 'PyTorch', 'TensorFlow']],
        'behavioral_competencies': [s for s in found if s in ['Communication', 'Teamwork', 'Leadership', 'Problem Solving']],
        'experience_level': 'entry' if int(exp_years) <= 2 else 'mid',
        'experience_years': exp_years,
        'education_requirements': ["Bachelor's degree in CS or related field"],
        'keywords': found[:15],
        'important_concepts': [],
        'salary_range': None,
        'location': None,
        'employment_type': 'Full-time'
    }


def analyze_resume_simulated(text):
    """Simulate resume analysis."""
    import re as _re
    # Strip the prefix 'Analyze this Resume:\n\n' if present
    if 'analyze' in text.lower()[:50]:
        idx = text.lower().find('\n\n')
        if idx > 0:
            text = text[idx+2:]
    text_lower = text.lower()
    email_match = _re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)
    email = email_match.group() if email_match else None
    phone_match = _re.search(r'[\+]?[(]?\d{1,4}[)]?[-\s.]?\d{1,4}[-\s.]?\d{1,9}', text)
    phone = phone_match.group() if phone_match else None
    lines = [l.strip() for l in text.strip().split('\n') if l.strip()]
    name = lines[0] if lines else 'Candidate'
    if name.startswith(('Email', 'Phone', 'Education', 'Skill')):
        name = 'Candidate'
    skill_map = {
        'python': 'Python', 'javascript': 'JavaScript', 'java': 'Java',
        'react': 'React', 'node': 'Node.js', 'aws': 'AWS',
        'machine learning': 'Machine Learning', 'deep learning': 'Deep Learning',
        'nlp': 'NLP', 'sql': 'SQL', 'docker': 'Docker', 'git': 'Git',
        'api': 'API Development', 'fastapi': 'FastAPI', 'flask': 'Flask',
        'django': 'Django', 'tensorflow': 'TensorFlow', 'pytorch': 'PyTorch',
        'rag': 'RAG', 'llm': 'LLMs', 'gpt': 'GPT APIs',
        'transformer': 'Transformers', 'bert': 'BERT',
        'kubernetes': 'Kubernetes', 'linux': 'Linux',
        'mongodb': 'MongoDB', 'postgresql': 'PostgreSQL',
        'redis': 'Redis', 'html': 'HTML/CSS', 'css': 'HTML/CSS',
        'typescript': 'TypeScript', 'scikit-learn': 'scikit-learn',
        'pandas': 'Pandas', 'numpy': 'NumPy'
    }
    skills = []
    for kw, skill in skill_map.items():
        if kw in text_lower and skill not in skills:
            skills.append(skill)
    projects = []
    proj_lines = [l for l in lines if any(kw in l.lower() for kw in ['project', 'built', 'developed', 'created'])]
    for pl in proj_lines[:5]:
        projects.append({'name': pl[:60].strip('- •*'), 'description': pl, 'technologies': skills[:3]})
    education = []
    edu_match = _re.search(r'((?:b\.?tech|bachelor|m\.?tech|master|mba|bca|mca|phd)[^\n]*?)(?:from|at|@)\s*(.+?)(?:\n|$)', text_lower)
    if edu_match:
        education.append({'degree': edu_match.group(1).strip().title(), 'institution': edu_match.group(2).strip().title(), 'year': '2024'})
    if not education:
        education.append({'degree': 'Bachelor\'s Degree', 'institution': 'University', 'year': 'Recent'})
    return {
        'candidate_name': name,
        'email': email,
        'phone': phone,
        'education': education,
        'skills': skills,
        'projects': projects,
        'experience': [],
        'achievements': [],
        'certifications': [],
        'summary': f'Candidate with skills in {", ".join(skills[:5])}' if skills else 'Experienced professional',
        'years_of_experience': '1-3',
        'key_strengths': skills[:5] or ['Technical Skills', 'Problem Solving'],
        'potential_gaps': ['Production ML experience', 'System Design', 'Cloud Deployment']
    }


def generate_question_simulated(prompt_lower, user_prompt):
    """Simulate interview question generation."""
    if 'screening' in prompt_lower or 'level 1' in prompt_lower:
        return json.dumps({
            'question': 'I see you have experience with several relevant technologies. Can you walk me through a recent project where you applied these skills, and explain what specific challenges you faced and how you overcame them?',
            'context': 'Assess project experience and problem-solving ability',
            'follow_up_hints': ['technical details', 'challenges', 'results'],
            'evaluation_criteria': ['clarity', 'specific contribution', 'technical depth']
        })
    elif 'competency' in prompt_lower or 'level 2' in prompt_lower:
        return json.dumps({
            'question': 'Let\'s dive into your technical skills. How would you approach designing a scalable system that handles real-time data processing? Walk me through your thought process and the trade-offs you\'d consider.',
            'context': 'Technical depth and system thinking',
            'follow_up_hints': ['architecture', 'trade-offs', 'scale'],
            'evaluation_criteria': ['system thinking', 'technical depth', 'practical experience']
        })
    else:
        return json.dumps({
            'question': 'I want to challenge your understanding. If you were given a dataset with significant class imbalance and had to build a production ML model, how would you approach the problem from data preprocessing through to model evaluation?',
            'context': 'Deep technical knowledge and reasoning',
            'follow_up_hints': ['specific techniques', 'justification', 'edge cases'],
            'evaluation_criteria': ['depth of knowledge', 'reasoning', 'practical application']
        })


def evaluate_simulated(text):
    """Simulate interview evaluation."""
    return json.dumps({
        'overall_score': 72,
        'overall_assessment': 'The candidate demonstrated solid technical foundations with good communication skills. Some areas need deeper exploration.',
        'competency_scores': {
            'role_fit': 78, 'technical_knowledge': 70, 'problem_solving': 68,
            'communication': 80, 'confidence': 72, 'depth_of_understanding': 65, 'behavioral_fit': 75
        },
        'question_feedback': [],
        'strengths': ['Good technical foundations', 'Clear communication', 'Relevant project experience'],
        'weaknesses': ['Could provide more specific examples', 'Needs deeper technical explanations', 'Should quantify impact better'],
        'preparation_gaps': [
            {'topic': 'System Design', 'priority': 1, 'review_items': ['Scalability patterns', 'Load balancing', 'Database design'], 'why': 'Important for demonstrating architectural thinking'},
            {'topic': 'Deep Technical Knowledge', 'priority': 2, 'review_items': ['Algorithm complexity', 'Data structures', 'Optimization'], 'why': 'Interviewers expect strong fundamentals'}
        ],
        'interview_readiness': {'level': 'ready', 'emoji': '🟡', 'label': 'Interview Ready', 'notes': 'Good foundation with some preparation gaps to address'},
        'key_insights': ['Strong communication skills', 'Relevant project experience', 'Room for deeper technical exploration'],
        'recommended_resources': ['System design interview prep', 'Practice with mock interviews']
    })


def fit_analysis_simulated(text):
    """Simulate fit analysis."""
    return json.dumps({
        'fit_summary': 'Good overall alignment with the role requirements.',
        'top_strengths': ['Technical skill match', 'Project experience', 'Communication'],
        'key_gaps': ['System design', 'Production experience'],
        'recommendations': ['Prepare system design examples', 'Quantify project impacts']
    })


def get_client():
    """Get OpenAI client - supports any OpenAI-compatible API."""
    api_key = os.environ.get("OPENAI_API_KEY", "demo")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    if api_key == "demo":
        return None
    return OpenAI(api_key=api_key, base_url=base_url)


def call_llm(system_prompt, user_prompt, temperature=0.3):
    """Call LLM with fallback to simulation mode."""
    client = get_client()
    if client is None:
        return simulate_llm_response(system_prompt, user_prompt)

    try:
        response = client.chat.completions.create(
            model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            response_format={"type": "json_object"} if "json" in system_prompt.lower() else None
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"LLM call failed: {e}, using simulation")
        return simulate_llm_response(system_prompt, user_prompt)


def analyze_job_description(jd_text):
    """Analyze a job description and extract structured information."""
    system_prompt = """You are an expert HR analyst. Analyze the following Job Description 
and extract structured information. Return a JSON object with these fields:
{
    "role_title": "string",
    "company": "string or null",
    "key_responsibilities": ["list of responsibilities"],
    "required_skills": ["list of required skills"],
    "preferred_skills": ["list of preferred/nice-to-have skills"],
    "technical_competencies": ["technical skills needed"],
    "behavioral_competencies": ["soft skills and behaviors"],
    "experience_level": "entry/mid/senior",
    "experience_years": "number or range",
    "education_requirements": ["education requirements"],
    "keywords": ["important keywords from JD"],
    "important_concepts": ["key concepts mentioned"],
    "salary_range": "string or null",
    "location": "string or null",
    "employment_type": "string or null"
}
Only return valid JSON. Do not add commentary."""

    response = call_llm(system_prompt, f"Analyze this Job Description:\n\n{jd_text}")

    try:
        # Try to parse as JSON
        # Find JSON in the response
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group())
        return json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return parse_jd_fallback(jd_text)


def parse_jd_fallback(jd_text):
    """Fallback JD parsing without LLM."""
    text_lower = jd_text.lower()

    # Common skill keywords
    skill_keywords = {
        'python': 'Python', 'javascript': 'JavaScript', 'java': 'Java',
        'react': 'React', 'node': 'Node.js', 'aws': 'AWS',
        'machine learning': 'Machine Learning', 'ml': 'ML',
        'deep learning': 'Deep Learning', 'nlp': 'NLP',
        'sql': 'SQL', 'docker': 'Docker', 'kubernetes': 'Kubernetes',
        'git': 'Git', 'api': 'API Development', 'rest': 'REST APIs',
        'fastapi': 'FastAPI', 'flask': 'Flask', 'django': 'Django',
        'tensorflow': 'TensorFlow', 'pytorch': 'PyTorch',
        'rnn': 'RNN', 'rnn': 'RNN', 'transformer': 'Transformers',
        'llm': 'LLMs', 'rag': 'RAG', 'gpt': 'GPT',
        'communication': 'Communication', 'team': 'Teamwork',
        'leadership': 'Leadership', 'problem solving': 'Problem Solving'
    }

    found_skills = []
    for keyword, skill in skill_keywords.items():
        if keyword in text_lower:
            found_skills.append(skill)

    # Extract role title (usually first line or near "title"/"role"/"position")
    lines = jd_text.strip().split('\n')
    role_title = lines[0].strip() if lines else "Unknown Role"

    # Look for experience
    exp_match = re.search(r'(\d+)[\+\s]*(?:years?|yrs?)', text_lower)
    exp_years = exp_match.group(1) if exp_match else "Not specified"

    return {
        "role_title": role_title,
        "company": None,
        "key_responsibilities": ["Analyze job-specific responsibilities from JD"],
        "required_skills": found_skills[:10] if found_skills else ["Technical Skills"],
        "preferred_skills": found_skills[10:] if len(found_skills) > 10 else [],
        "technical_competencies": [s for s in found_skills if s in ['Python', 'JavaScript', 'Java', 'SQL', 'AWS', 'Docker']],
        "behavioral_competencies": [s for s in found_skills if s in ['Communication', 'Teamwork', 'Leadership', 'Problem Solving']],
        "experience_level": "entry" if exp_years in ["1", "2"] else "mid",
        "experience_years": exp_years,
        "education_requirements": ["Bachelor's degree preferred"],
        "keywords": found_skills[:15],
        "important_concepts": [],
        "salary_range": None,
        "location": None,
        "employment_type": None
    }


def analyze_resume(resume_text):
    """Analyze a resume and extract structured information."""
    system_prompt = """You are an expert resume analyst. Analyze the following resume 
and extract structured information. Return a JSON object with these fields:
{
    "candidate_name": "string",
    "email": "string or null",
    "phone": "string or null",
    "education": [{"degree": "string", "institution": "string", "year": "string"}],
    "skills": ["list of all skills mentioned"],
    "projects": [{"name": "string", "description": "string", "technologies": ["list"]}],
    "experience": [{"company": "string", "role": "string", "duration": "string", "description": "string"}],
    "achievements": ["list of achievements"],
    "certifications": ["list of certifications"],
    "summary": "brief professional summary",
    "years_of_experience": "number or estimate",
    "key_strengths": ["top 5 strengths based on resume"],
    "potential_gaps": ["areas that seem weak or missing"]
}
Only return valid JSON."""

    response = call_llm(system_prompt, f"Analyze this Resume:\n\n{resume_text}")

    try:
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            return json.loads(json_match.group())
        return json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return parse_resume_fallback(resume_text)


def parse_resume_fallback(resume_text):
    """Fallback resume parsing without LLM."""
    text_lower = resume_text.lower()

    # Extract email
    email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', resume_text)
    email = email_match.group() if email_match else None

    # Extract phone
    phone_match = re.search(r'[\+]?[(]?\d{1,4}[)]?[-\s.]?\d{1,4}[-\s.]?\d{1,9}', resume_text)
    phone = phone_match.group() if phone_match else None

    # Extract name (first line usually)
    lines = [l.strip() for l in resume_text.strip().split('\n') if l.strip()]
    name = lines[0] if lines else "Candidate"

    # Extract skills
    skill_keywords = {
        'python': 'Python', 'javascript': 'JavaScript', 'java': 'Java',
        'react': 'React', 'node': 'Node.js', 'aws': 'AWS',
        'machine learning': 'Machine Learning', 'deep learning': 'Deep Learning',
        'nlp': 'NLP', 'sql': 'SQL', 'docker': 'Docker',
        'git': 'Git', 'api': 'API Development', 'html': 'HTML/CSS',
        'css': 'HTML/CSS', 'fastapi': 'FastAPI', 'flask': 'Flask',
        'django': 'Django', 'tensorflow': 'TensorFlow', 'pytorch': 'PyTorch',
        'rag': 'RAG', 'llm': 'LLMs', 'gpt': 'GPT APIs',
        'transformer': 'Transformers', 'bert': 'BERT',
        'kubernetes': 'Kubernetes', 'linux': 'Linux',
        'mongodb': 'MongoDB', 'postgresql': 'PostgreSQL',
        'redis': 'Redis', 'celery': 'Celery'
    }

    found_skills = []
    for keyword, skill in skill_keywords.items():
        if keyword in text_lower and skill not in found_skills:
            found_skills.append(skill)

    # Extract projects
    projects = []
    project_section = re.split(r'projects?[:\s]*', text_lower)
    if len(project_section) > 1:
        project_text = project_section[1][:1000]
        project_names = re.findall(r'(?:^|\n)[\s]*[-•*]\s*(.+?)(?:\n|$)', project_text)
        for pname in project_names[:5]:
            projects.append({
                "name": pname.strip().title(),
                "description": "Project details from resume",
                "technologies": [s for s in found_skills[:3]]
            })

    # Extract education
    education = []
    edu_patterns = [
        r'(b\.?tech|bachelor|b\.?s\.?|m\.?tech|master|m\.?s\.?|phd|mba|bca|mca|b\.?e\.?|m\.?e\.?)\s*(?:in\s+)?(\w+[\w\s]*?)?(?:at|from|@)\s*(.+?)(?:\n|$|\d{4})',
        r'(\w+\s+university|\w+\s+institute|\w+\s+college)',
    ]
    for pattern in edu_patterns:
        matches = re.findall(pattern, text_lower)
        for m in matches:
            if isinstance(m, tuple):
                education.append({
                    "degree": m[0].strip().title() if m[0] else "Degree",
                    "institution": m[-1].strip().title() if m[-1] else "Institution",
                    "year": "2024"
                })
                break
    if not education:
        education.append({"degree": "Degree", "institution": "Institution", "year": "Recent"})

    return {
        "candidate_name": name,
        "email": email,
        "phone": phone,
        "education": education,
        "skills": found_skills,
        "projects": projects,
        "experience": [],
        "achievements": [],
        "certifications": [],
        "summary": f"Candidate with skills in {', '.join(found_skills[:5])}" if found_skills else "Experienced professional",
        "years_of_experience": "1-3",
        "key_strengths": found_skills[:5],
        "potential_gaps": ["Production experience", "System design"]
    }


def extract_text_from_file(file_obj):
    """Extract text from uploaded file (PDF, DOCX, or TXT)."""
    filename = file_obj.filename.lower()
    
    if filename.endswith('.txt'):
        return file_obj.read().decode('utf-8', errors='ignore')
    
    elif filename.endswith('.pdf'):
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(file_obj)
            text = ''
            for page in reader.pages:
                text += page.extract_text() or ''
            return text
        except Exception:
            return file_obj.read().decode('utf-8', errors='ignore')
    
    elif filename.endswith('.docx'):
        try:
            from docx import Document
            doc = Document(file_obj)
            return '\n'.join([para.text for para in doc.paragraphs])
        except Exception:
            return file_obj.read().decode('utf-8', errors='ignore')
    
    else:
        # Try as text
        return file_obj.read().decode('utf-8', errors='ignore')
