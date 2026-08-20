"""
Database module for Interview Accelerator.
SQLite-based storage for interviews, analysis, and results.
"""
import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'interviews.db')


def get_db():
    """Get database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database schema."""
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        jd_text TEXT NOT NULL,
        resume_text TEXT NOT NULL,
        role_analysis TEXT,
        candidate_analysis TEXT,
        job_fit_score REAL,
        job_fit_details TEXT,
        interview_level TEXT DEFAULT 'pending',
        interview_transcript TEXT DEFAULT '[]',
        current_question TEXT,
        interview_complete INTEGER DEFAULT 0,
        overall_score REAL,
        competency_scores TEXT,
        question_feedback TEXT,
        strengths TEXT,
        weaknesses TEXT,
        preparation_gaps TEXT,
        readiness_level TEXT,
        readiness_notes TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS interview_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        interview_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        level TEXT,
        question_index INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (interview_id) REFERENCES interviews(id)
    )''')

    conn.commit()
    conn.close()


def create_interview(jd_text, resume_text):
    """Create a new interview record."""
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO interviews (jd_text, resume_text) VALUES (?, ?)",
        (jd_text, resume_text)
    )
    interview_id = c.lastrowid
    conn.commit()
    conn.close()
    return interview_id


def update_interview(interview_id, **kwargs):
    """Update interview record with given fields."""
    conn = get_db()
    c = conn.cursor()
    set_clause = ', '.join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [interview_id]
    c.execute(f"UPDATE interviews SET {set_clause} WHERE id = ?", values)
    conn.commit()
    conn.close()


def get_interview(interview_id):
    """Get interview by ID."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM interviews WHERE id = ?", (interview_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def add_message(interview_id, role, content, level=None, question_index=None):
    """Add a message to the interview transcript."""
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO interview_messages (interview_id, role, content, level, question_index) VALUES (?, ?, ?, ?, ?)",
        (interview_id, role, content, level, question_index)
    )
    conn.commit()
    conn.close()


def get_messages(interview_id):
    """Get all messages for an interview."""
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM interview_messages WHERE interview_id = ? ORDER BY timestamp",
        (interview_id,)
    )
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_interviews():
    """Get all interviews."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, created_at, job_fit_score, overall_score, readiness_level, interview_complete FROM interviews ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# Initialize on import
init_db()
