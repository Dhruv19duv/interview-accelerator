"""
Interview Accelerator - Flask Backend
AI-powered interview preparation system.
"""
import os
import json
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
from modules.database import create_interview, update_interview, get_interview, add_message, get_messages, get_all_interviews
from modules.analyzer import analyze_job_description, analyze_resume, extract_text_from_file
from modules.job_fit import calculate_job_fit
from modules.interview_engine import generate_first_question, generate_follow_up, should_advance_level, get_level_status, LEVEL_CONFIG
from modules.evaluator import evaluate_interview

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# In-memory interview state for active sessions
active_interviews = {}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_documents():
    """Upload JD and Resume (text or files)."""
    try:
        jd_text = request.form.get('jd_text', '')
        resume_text = request.form.get('resume_text', '')

        # Handle file uploads
        if 'jd_file' in request.files:
            jd_file = request.files['jd_file']
            if jd_file.filename:
                jd_text = extract_text_from_file(jd_file)

        if 'resume_file' in request.files:
            resume_file = request.files['resume_file']
            if resume_file.filename:
                resume_text = extract_text_from_file(resume_file)

        if not jd_text.strip():
            return jsonify({"error": "Job Description is required"}), 400
        if not resume_text.strip():
            return jsonify({"error": "Resume is required"}), 400

        # Create interview record
        interview_id = create_interview(jd_text, resume_text)

        return jsonify({
            "interview_id": interview_id,
            "message": "Documents uploaded successfully"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/analyze/<int:interview_id>', methods=['POST'])
def analyze_documents(interview_id):
    """Analyze JD and Resume."""
    try:
        interview = get_interview(interview_id)
        if not interview:
            return jsonify({"error": "Interview not found"}), 404

        jd_text = interview['jd_text']
        resume_text = interview['resume_text']

        # Analyze JD
        role_analysis = analyze_job_description(jd_text)

        # Analyze Resume
        candidate_analysis = analyze_resume(resume_text)

        # Calculate Job Fit
        job_fit = calculate_job_fit(role_analysis, candidate_analysis)

        # Save to database
        update_interview(
            interview_id,
            role_analysis=json.dumps(role_analysis),
            candidate_analysis=json.dumps(candidate_analysis),
            job_fit_score=job_fit['overall_score'],
            job_fit_details=json.dumps(job_fit)
        )

        return jsonify({
            "role_analysis": role_analysis,
            "candidate_analysis": candidate_analysis,
            "job_fit": job_fit
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/interview/start/<int:interview_id>', methods=['POST'])
def start_interview(interview_id):
    """Start the AI interview."""
    try:
        interview = get_interview(interview_id)
        if not interview:
            return jsonify({"error": "Interview not found"}), 404

        role_analysis = json.loads(interview['role_analysis'])
        candidate_analysis = json.loads(interview['candidate_analysis'])
        job_fit = json.loads(interview['job_fit_details'])

        # Initialize interview state
        level = request.json.get('level', 1) if request.is_json else 1
        first_question = generate_first_question(interview_id, role_analysis, candidate_analysis, job_fit, level)

        # Store state
        active_interviews[interview_id] = {
            "level": level,
            "questions_asked": 0,
            "answers_scores": [],
            "transcript": []
        }

        # Add to transcript
        q_text = first_question['question']
        add_message(interview_id, 'assistant', q_text, level=LEVEL_CONFIG[level]['name'], question_index=1)

        update_interview(
            interview_id,
            interview_level=f"level_{level}",
            current_question=q_text
        )

        # Store question context
        active_interviews[interview_id]['last_question'] = q_text
        active_interviews[interview_id]['transcript'].append({"role": "assistant", "content": q_text})

        return jsonify({
            "question": q_text,
            "level": level,
            "level_name": LEVEL_CONFIG[level]['name'],
            "level_description": LEVEL_CONFIG[level]['description'],
            "question_number": 1,
            "context": first_question.get('context', ''),
            "interview_id": interview_id
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/interview/answer/<int:interview_id>', methods=['POST'])
def submit_answer(interview_id):
    """Submit an answer and get next question."""
    try:
        if interview_id not in active_interviews:
            return jsonify({"error": "No active interview session"}), 400

        data = request.json
        answer = data.get('answer', '').strip()
        if not answer:
            return jsonify({"error": "Answer cannot be empty"}), 400

        state = active_interviews[interview_id]
        interview = get_interview(interview_id)

        role_analysis = json.loads(interview['role_analysis'])
        candidate_analysis = json.loads(interview['candidate_analysis'])

        # Record answer
        add_message(interview_id, 'user', answer, level=LEVEL_CONFIG[state['level']]['name'])
        state['transcript'].append({"role": "user", "content": answer})
        state['questions_asked'] += 1

        # Simple scoring based on response quality
        score = min(max(len(answer.split()) * 2, 30), 95)
        state['answers_scores'].append(score)

        # Check if we should advance to next level
        advance = should_advance_level(state['level'], state['answers_scores'])
        
        if advance and state['level'] < 3:
            state['level'] += 1
            state['questions_asked'] = 0
            state['answers_scores'] = []
            
            # Generate first question for new level
            question_data = generate_first_question(
                interview_id, role_analysis, candidate_analysis,
                json.loads(interview['job_fit_details']),
                state['level']
            )
            
            q_text = question_data['question']
            add_message(interview_id, 'assistant', q_text, level=LEVEL_CONFIG[state['level']]['name'], question_index=1)
            
            state['last_question'] = q_text
            state['transcript'].append({"role": "assistant", "content": q_text})
            
            return jsonify({
                "answer_recorded": True,
                "next_question": q_text,
                "level_changed": True,
                "new_level": state['level'],
                "new_level_name": LEVEL_CONFIG[state['level']]['name'],
                "question_number": 1,
                "message": f"Advancing to Level {state['level']}: {LEVEL_CONFIG[state['level']]['name']}"
            })

        # Check if interview is complete (all 3 levels done)
        if state['level'] == 3 and state['questions_asked'] >= LEVEL_CONFIG[3]['target_questions']:
            # Complete interview
            return jsonify({
                "answer_recorded": True,
                "interview_complete": True,
                "message": "Interview complete! Generating your performance report..."
            })

        # Generate follow-up question
        question_data = generate_follow_up(
            state['last_question'],
            answer,
            state['transcript'],
            role_analysis,
            candidate_analysis,
            state['level']
        )

        q_text = question_data['question']
        add_message(interview_id, 'assistant', q_text, level=LEVEL_CONFIG[state['level']]['name'],
                    question_index=state['questions_asked'] + 1)

        state['last_question'] = q_text
        state['transcript'].append({"role": "assistant", "content": q_text})

        # Update progress
        update_interview(interview_id, current_question=q_text)

        level_status = get_level_status(state['level'], state['questions_asked'])

        return jsonify({
            "answer_recorded": True,
            "next_question": q_text,
            "level_changed": False,
            "level": state['level'],
            "question_number": state['questions_asked'] + 1,
            "progress": level_status,
            "intent": question_data.get('intent', '')
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/interview/finish/<int:interview_id>', methods=['POST'])
def finish_interview(interview_id):
    """Finish interview and generate evaluation."""
    try:
        interview = get_interview(interview_id)
        if not interview:
            return jsonify({"error": "Interview not found"}), 404

        role_analysis = json.loads(interview['role_analysis'])
        candidate_analysis = json.loads(interview['candidate_analysis'])
        job_fit = json.loads(interview['job_fit_details'])

        # Get full transcript
        messages = get_messages(interview_id)
        transcript = [{"role": m['role'], "content": m['content']} for m in messages]

        if len(transcript) < 2:
            return jsonify({"error": "Not enough interview data for evaluation"}), 400

        # Generate evaluation
        evaluation = evaluate_interview(transcript, role_analysis, candidate_analysis, job_fit)

        # Save evaluation
        update_interview(
            interview_id,
            overall_score=evaluation['overall_score'],
            competency_scores=json.dumps(evaluation['competency_scores']),
            question_feedback=json.dumps(evaluation.get('question_feedback', [])),
            strengths=json.dumps(evaluation['strengths']),
            weaknesses=json.dumps(evaluation['weaknesses']),
            preparation_gaps=json.dumps(evaluation['preparation_gaps']),
            readiness_level=evaluation['interview_readiness']['level'],
            readiness_notes=evaluation['interview_readiness']['notes'],
            interview_complete=1,
            interview_transcript=json.dumps(transcript)
        )

        # Clean up active state
        active_interviews.pop(interview_id, None)

        return jsonify(evaluation)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/results/<int:interview_id>', methods=['GET'])
def get_results(interview_id):
    """Get interview results."""
    try:
        interview = get_interview(interview_id)
        if not interview:
            return jsonify({"error": "Interview not found"}), 404

        return jsonify({
            "overall_score": interview['overall_score'],
            "competency_scores": json.loads(interview['competency_scores']) if interview['competency_scores'] else {},
            "question_feedback": json.loads(interview['question_feedback']) if interview['question_feedback'] else [],
            "strengths": json.loads(interview['strengths']) if interview['strengths'] else [],
            "weaknesses": json.loads(interview['weaknesses']) if interview['weaknesses'] else [],
            "preparation_gaps": json.loads(interview['preparation_gaps']) if interview['preparation_gaps'] else [],
            "readiness_level": interview['readiness_level'],
            "readiness_notes": interview['readiness_notes'],
            "transcript": json.loads(interview['interview_transcript']) if interview['interview_transcript'] else []
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get all past interviews."""
    interviews = get_all_interviews()
    return jsonify(interviews)


@app.route('/api/interview/transcript/<int:interview_id>', methods=['GET'])
def get_transcript(interview_id):
    """Get full interview transcript."""
    messages = get_messages(interview_id)
    return jsonify([{
        "role": m['role'],
        "content": m['content'],
        "level": m['level'],
        "timestamp": m['timestamp']
    } for m in messages])


# --- Serve static files ---

@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)


if __name__ == '__main__':
    print("🎤 Interview Accelerator starting...")
    print("📍 Open http://localhost:5000 in your browser")
    app.run(debug=True, port=5000)
