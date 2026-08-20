# 🎤 Interview Accelerator

An AI-powered interview preparation system that helps students and job candidates prepare for job interviews through personalised, adaptive, voice-enabled mock interviews.

## 🎯 What It Does

1. **Upload** your Job Description + Resume
2. **AI Analyses** the role and your profile
3. **Job Fit Score** shows how well you match
4. **3-Level AI Interview** adapts to your answers
5. **Voice Mode** for realistic interview simulation
6. **Performance Report** with detailed feedback
7. **Preparation Plan** to close your skill gaps

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Frontend    │────▶│  Flask API   │────▶│  LLM Engine │
│  (HTML/JS)   │◀────│  (app.py)    │◀────│  (OpenAI)   │
└─────────────┘     └──────────────┘     └─────────────┘
       │                   │                     │
       │              ┌────┴────┐                │
       │              │ SQLite  │                │
       │              │   DB    │                │
       │              └─────────┘                │
       │                                         │
   ┌───┴────┐                            ┌──────┴──────┐
   │ Voice  │                            │  Evaluation │
   │(Web API)│                           │   Engine    │
   └────────┘                            └─────────────┘
```

## 📦 Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, Flask |
| Database | SQLite |
| AI/LLM | OpenAI API (GPT-4o-mini) |
| Voice Input | Web Speech API (browser) |
| Voice Output | SpeechSynthesis API (browser) |
| Frontend | HTML5, CSS3, Vanilla JS |
| File Parsing | PyPDF2, python-docx |

## 🚀 Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API Key (Optional)
```bash
# System works in demo mode without API key
# For better results, set your OpenAI key:
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Application
```bash
python app.py
```

### 4. Open in Browser
```
http://localhost:5000
```

## 📋 Features

### 🔍 JD + Resume Analysis
- Extracts role requirements, skills, competencies
- Analyses candidate profile, projects, experience
- Calculates detailed job fit score

### 🎤 3-Level Adaptive Interview
| Level | Name | Focus |
|-------|------|-------|
| 1 | Screening | Resume, motivation, basic fit |
| 2 | Competency | Technical depth, problem-solving |
| 3 | Deep-Dive | Challenges, reasoning, edge cases |

### 🗣️ Voice Interview
- AI speaks questions aloud (TTS)
- Candidate speaks answers (STT)
- Real-time transcription

### 📊 Performance Report
- Overall score (0-100)
- 7 competency scores
- Question-level feedback
- Strengths & weaknesses
- Prioritised preparation plan
- Interview readiness assessment

## 🔧 Configuration

Edit `modules/analyzer.py` to configure:
- `OPENAI_BASE_URL` — custom API endpoint
- `LLM_MODEL` — model name (default: gpt-4o-mini)

### Using Alternative LLMs
The system supports any OpenAI-compatible API:
```bash
# Ollama (local)
export OPENAI_BASE_URL=http://localhost:11434/v1
export OPENAI_KEY=ollama
export LLM_MODEL=llama3.1

# Google Gemini (via OpenAI wrapper)
export OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
export OPENAI_KEY=your-gemini-key
export LLM_MODEL=gemini-1.5-flash
```

## 📁 Project Structure

```
interview-accelerator/
├── app.py                    # Flask backend + API routes
├── requirements.txt          # Python dependencies
├── README.md                # This file
├── modules/
│   ├── __init__.py
│   ├── database.py          # SQLite storage
│   ├── analyzer.py          # JD + Resume analysis
│   ├── job_fit.py           # Job fit scoring
│   ├── interview_engine.py  # Adaptive interview logic
│   └── evaluator.py         # Performance evaluation
├── static/
│   ├── css/style.css        # UI styles
│   └── js/app.js            # Frontend logic + voice
├── templates/
│   └── index.html           # Main page
└── data/
    └── interviews.db        # SQLite database
```

## 🎯 Evaluation Criteria Alignment

| Criteria | Implementation |
|----------|---------------|
| Product Functionality | Complete flow from upload to report |
| AI Quality | LLM-powered analysis and questions |
| Personalisation | Resume-based dynamic questions |
| Adaptive Interviewing | 3 levels with difficulty adjustment |
| Voice Experience | Web Speech API (STT + TTS) |
| Technical Implementation | Modular Flask + SQLite |
| UX/UI | Clean dark theme, responsive |
| Evaluation Quality | 7-competency scoring + actionable feedback |

## ⚠️ Limitations

- Voice features work best in Chrome/Edge
- Without OpenAI key, runs in demo/simulation mode
- Video interview not yet implemented (bonus feature)
- No interview history persistence across restarts

## 📝 License

Built for EDXSO AI Engineer Intern Assignment 3.

