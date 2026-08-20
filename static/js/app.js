/**
 * Interview Accelerator - Frontend Logic
 * Handles upload, analysis, interview flow, voice, and results.
 */

const API_BASE = '';

let state = {
    interviewId: null,
    currentLevel: 1,
    questionNumber: 0,
    totalQuestions: 0,
    voiceMode: false,
    recognition: null,
    synthesis: window.speechSynthesis,
    isListening: false,
    roleAnalysis: null,
    candidateAnalysis: null,
    jobFit: null,
    interviewComplete: false
};

// ===== Navigation =====

function showSection(name) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(`section-${name}`).classList.add('active');
    
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelector(`.nav-btn[onclick="showSection('${name}')"]`)?.classList.add('active');
}

function enableNav(name) {
    const btn = document.getElementById(`nav-${name}`);
    if (btn) btn.disabled = false;
}

// ===== Upload & Analysis =====

// File drag & drop
document.querySelectorAll('.upload-area').forEach(area => {
    area.addEventListener('dragover', e => {
        e.preventDefault();
        area.classList.add('drag-over');
    });
    area.addEventListener('dragleave', () => area.classList.remove('drag-over'));
    area.addEventListener('drop', e => {
        e.preventDefault();
        area.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file) {
            const input = area.querySelector('input[type="file"]');
            input.files = e.dataTransfer.files;
            handleFileSelect(input);
        }
    });
});

document.getElementById('jd-file').addEventListener('change', function() {
    handleFileSelect(this);
});

document.getElementById('resume-file').addEventListener('change', function() {
    handleFileSelect(this);
});

function handleFileSelect(input) {
    const fileName = input.files[0]?.name || '';
    const label = input.id === 'jd-file' ? 'jd-file-name' : 'resume-file-name';
    document.getElementById(label).textContent = fileName ? `📎 ${fileName}` : '';
}

function showStatus(msg, type) {
    const el = document.getElementById('upload-status');
    el.textContent = msg;
    el.className = `status-message ${type}`;
}

async function uploadAndAnalyze() {
    const jdText = document.getElementById('jd-text').value.trim();
    const resumeText = document.getElementById('resume-text').value.trim();
    const jdFile = document.getElementById('jd-file').files[0];
    const resumeFile = document.getElementById('resume-file').files[0];

    if (!jdText && !jdFile) {
        showStatus('Please provide a Job Description', 'error');
        return;
    }
    if (!resumeText && !resumeFile) {
        showStatus('Please provide your Resume', 'error');
        return;
    }

    showStatus('📤 Uploading documents...', 'loading');
    document.getElementById('btn-analyze').disabled = true;

    try {
        // Upload
        const formData = new FormData();
        if (jdFile) formData.append('jd_file', jdFile);
        else formData.append('jd_text', jdText);
        if (resumeFile) formData.append('resume_file', resumeFile);
        else formData.append('resume_text', resumeText);

        const uploadRes = await fetch(`${API_BASE}/api/upload`, {
            method: 'POST',
            body: formData
        });
        const uploadData = await uploadRes.json();

        if (uploadRes.status !== 200) throw new Error(uploadData.error);
        state.interviewId = uploadData.interview_id;

        // Analyse
        showStatus('🔍 Analysing JD and Resume...', 'loading');

        const analyzeRes = await fetch(`${API_BASE}/api/analyze/${state.interviewId}`, {
            method: 'POST'
        });
        const analyzeData = await analyzeRes.json();

        if (analyzeRes.status !== 200) throw new Error(analyzeData.error);

        state.roleAnalysis = analyzeData.role_analysis;
        state.candidateAnalysis = analyzeData.candidate_analysis;
        state.jobFit = analyzeData.job_fit;

        // Render analysis
        renderAnalysis();

        showStatus('✅ Analysis complete!', 'success');
        enableNav('analysis');
        enableNav('interview');

        setTimeout(() => showSection('analysis'), 800);

    } catch (err) {
        showStatus(`❌ Error: ${err.message}`, 'error');
    } finally {
        document.getElementById('btn-analyze').disabled = false;
    }
}

// ===== Render Analysis =====

function renderAnalysis() {
    const role = state.roleAnalysis;
    const cand = state.candidateAnalysis;
    const fit = state.jobFit;

    // Job Fit Score
    const scoreEl = document.getElementById('fit-score');
    animateNumber(scoreEl, 0, fit.overall_score, 1500);
    document.querySelector('.fit-score-circle').style.setProperty('--score', fit.overall_score);
    
    const fitDetails = document.getElementById('fit-details');
    fitDetails.innerHTML = `
        <h3>${fit.fit_level}</h3>
        <p style="color: var(--text-secondary); margin-top: 4px;">
            ${fit.experience_match || ''}
        </p>
    `;

    // Role Analysis
    const roleContent = document.getElementById('role-analysis-content');
    roleContent.innerHTML = `
        <div class="analysis-item">
            <div class="analysis-label">Role</div>
            <div class="analysis-value" style="font-size:16px;font-weight:600;">${role.role_title || 'N/A'}</div>
        </div>
        ${role.company ? `<div class="analysis-item">
            <div class="analysis-label">Company</div>
            <div class="analysis-value">${role.company}</div>
        </div>` : ''}
        <div class="analysis-item">
            <div class="analysis-label">Required Skills</div>
            <div class="tag-list">${(role.required_skills || []).map(s => `<span class="tag required">${s}</span>`).join('')}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Preferred Skills</div>
            <div class="tag-list">${(role.preferred_skills || []).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Experience Level</div>
            <div class="analysis-value">${role.experience_level || 'N/A'} (${role.experience_years || 'N/A'} years)</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Technical Competencies</div>
            <div class="tag-list">${(role.technical_competencies || []).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Behavioural Competencies</div>
            <div class="tag-list">${(role.behavioral_competencies || []).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
    `;

    // Candidate Analysis
    const candContent = document.getElementById('candidate-analysis-content');
    candContent.innerHTML = `
        <div class="analysis-item">
            <div class="analysis-label">Candidate</div>
            <div class="analysis-value" style="font-size:16px;font-weight:600;">${cand.candidate_name || 'N/A'}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Skills</div>
            <div class="tag-list">${(cand.skills || []).slice(0, 12).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Projects</div>
            <div class="analysis-value">${(cand.projects || []).map(p => p.name).join(', ') || 'N/A'}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Key Strengths</div>
            <div class="tag-list">${(cand.key_strengths || []).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
        <div class="analysis-item">
            <div class="analysis-label">Potential Gaps</div>
            <div class="tag-list">${(cand.potential_gaps || []).map(s => `<span class="tag">${s}</span>`).join('')}</div>
        </div>
    `;

    // Skills Match
    document.getElementById('strong-matches').innerHTML = 
        (fit.strong_matches || []).map(s => `<span class="skill-pill match">${s}</span>`).join('') || '<span style="color:var(--text-muted)">None found</span>';
    
    document.getElementById('partial-matches').innerHTML = 
        (fit.partial_matches || []).map(s => `<span class="skill-pill partial">${s}</span>`).join('') || '<span style="color:var(--text-muted)">None found</span>';
    
    document.getElementById('missing-skills').innerHTML = 
        (fit.missing_skills || []).map(s => `<span class="skill-pill missing">${s}</span>`).join('') || '<span style="color:var(--text-muted)">None found</span>';
}

function animateNumber(el, start, end, duration) {
    const startTime = performance.now();
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(start + (end - start) * eased);
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}

// ===== Interview Flow =====

async function startInterview() {
    showSection('interview');
    document.getElementById('chat-messages').innerHTML = '';
    state.questionNumber = 0;
    state.currentLevel = 1;
    state.interviewComplete = false;
    
    updateLevelIndicator(1);
    addSystemMessage('Starting Interview... Get ready! 🎤');

    try {
        const res = await fetch(`${API_BASE}/api/interview/start/${state.interviewId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ level: 1 })
        });
        const data = await res.json();

        if (res.status !== 200) throw new Error(data.error);

        state.currentLevel = data.level;
        state.questionNumber = 1;
        updateLevelIndicator(data.level);
        updateProgress(data.question_number, 5);

        addChatMessage('assistant', data.question, `${data.level_name}`);
        
        if (state.voiceMode) speakText(data.question);

    } catch (err) {
        addSystemMessage(`Error: ${err.message}`);
    }
}

async function submitAnswer() {
    const input = document.getElementById('answer-input');
    const answer = input.value.trim();
    if (!answer || state.interviewComplete) return;

    addChatMessage('user', answer);
    input.value = '';

    try {
        const res = await fetch(`${API_BASE}/api/interview/answer/${state.interviewId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answer })
        });
        const data = await res.json();

        if (res.status !== 200) throw new Error(data.error);

        if (data.interview_complete) {
            state.interviewComplete = true;
            addSystemMessage('Interview complete! Generating your performance report... 📊');
            setTimeout(() => finishInterview(), 1500);
            return;
        }

        if (data.level_changed) {
            state.currentLevel = data.new_level;
            state.questionNumber = 1;
            updateLevelIndicator(data.new_level);
            addSystemMessage(`📢 ${data.message}`);
        } else {
            state.questionNumber++;
        }

        updateProgress(data.question_number, 5);
        addChatMessage('assistant', data.next_question, data.level_changed ? data.new_level_name : null);

        if (state.voiceMode) speakText(data.next_question);

    } catch (err) {
        addSystemMessage(`Error: ${err.message}`);
    }
}

async function skipQuestion() {
    if (state.interviewComplete) return;
    addChatMessage('user', '[Skipped]');
    
    try {
        const res = await fetch(`${API_BASE}/api/interview/answer/${state.interviewId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answer: "I'm not sure about this. Let's move to the next question." })
        });
        const data = await res.json();
        
        if (data.interview_complete) {
            state.interviewComplete = true;
            addSystemMessage('Interview complete! Generating your performance report... 📊');
            setTimeout(() => finishInterview(), 1500);
            return;
        }

        if (data.level_changed) {
            state.currentLevel = data.new_level;
            state.questionNumber = 1;
            updateLevelIndicator(data.new_level);
            addSystemMessage(`📢 ${data.message}`);
        } else {
            state.questionNumber++;
        }

        updateProgress(data.question_number, 5);
        addChatMessage('assistant', data.next_question);
    } catch (err) {
        addSystemMessage(`Error: ${err.message}`);
    }
}

async function finishInterview() {
    try {
        const res = await fetch(`${API_BASE}/api/interview/finish/${state.interviewId}`, {
            method: 'POST'
        });
        const data = await res.json();

        if (res.status !== 200) throw new Error(data.error);

        renderResults(data);
        enableNav('results');
        showSection('results');

    } catch (err) {
        addSystemMessage(`Error generating report: ${err.message}`);
    }
}

// ===== Chat UI =====

function addChatMessage(role, content, levelName) {
    const chat = document.getElementById('chat-messages');
    const avatar = role === 'assistant' ? '🤖' : '👤';
    const levelBadge = levelName ? `<div class="msg-level">${levelName}</div>` : '';
    
    const msgEl = document.createElement('div');
    msgEl.className = `chat-msg ${role}`;
    msgEl.innerHTML = `
        <div class="msg-avatar">${avatar}</div>
        <div class="msg-content">${escapeHtml(content)}${levelBadge}</div>
    `;
    chat.appendChild(msgEl);
    chat.scrollTop = chat.scrollHeight;
}

function addSystemMessage(text) {
    const chat = document.getElementById('chat-messages');
    const msgEl = document.createElement('div');
    msgEl.style.cssText = 'text-align:center;padding:8px;color:var(--text-muted);font-size:13px;';
    msgEl.textContent = text;
    chat.appendChild(msgEl);
    chat.scrollTop = chat.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function updateLevelIndicator(level) {
    for (let i = 1; i <= 3; i++) {
        const el = document.getElementById(`level-${i}-indicator`);
        el.classList.remove('active', 'completed');
        if (i < level) el.classList.add('completed');
        else if (i === level) el.classList.add('active');
    }
}

function updateProgress(current, total) {
    const pct = (current / total) * 100;
    document.getElementById('progress-bar').style.width = `${pct}%`;
    document.getElementById('progress-text').textContent = `Question ${current} / ${total}`;
}

// ===== Voice =====

function toggleVoice() {
    state.voiceMode = !state.voiceMode;
    const btn = document.getElementById('btn-voice');
    const listenBtn = document.getElementById('btn-listen');
    
    if (state.voiceMode) {
        btn.classList.add('active');
        listenBtn.style.display = 'flex';
        document.getElementById('voice-status').textContent = 'Voice mode ON — questions will be spoken aloud';
        
        // Check speech recognition support
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            document.getElementById('voice-status').textContent = '⚠️ Speech recognition not supported in this browser. Try Chrome.';
            state.voiceMode = false;
            btn.classList.remove('active');
            listenBtn.style.display = 'none';
        }
    } else {
        btn.classList.remove('active');
        listenBtn.style.display = 'none';
        document.getElementById('voice-status').textContent = '';
        stopListening();
    }
}

function speakText(text) {
    if (!state.synthesis) return;
    state.synthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.95;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    // Try to pick a good voice
    const voices = state.synthesis.getVoices();
    const preferred = voices.find(v => v.name.includes('Google') && v.lang.startsWith('en'));
    if (preferred) utterance.voice = preferred;
    
    state.synthesis.speak(utterance);
}

function startListening() {
    if (state.isListening) {
        stopListening();
        return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        document.getElementById('voice-status').textContent = 'Speech recognition not supported';
        return;
    }

    state.recognition = new SpeechRecognition();
    state.recognition.continuous = false;
    state.recognition.interimResults = true;
    state.recognition.lang = 'en-US';

    const btn = document.getElementById('btn-listen');
    const status = document.getElementById('voice-status');
    const input = document.getElementById('answer-input');

    btn.classList.add('listening');
    status.textContent = '🎤 Listening...';
    state.isListening = true;

    let finalTranscript = '';

    state.recognition.onresult = (event) => {
        let interim = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            if (event.results[i].isFinal) {
                finalTranscript += event.results[i][0].transcript;
            } else {
                interim += event.results[i][0].transcript;
            }
        }
        input.value = finalTranscript + interim;
    };

    state.recognition.onend = () => {
        state.isListening = false;
        btn.classList.remove('listening');
        status.textContent = finalTranscript ? '✅ Captured!' : '⏹️ Stopped';
        if (finalTranscript) {
            setTimeout(() => submitAnswer(), 300);
        }
    };

    state.recognition.onerror = (event) => {
        state.isListening = false;
        btn.classList.remove('listening');
        status.textContent = `❌ Error: ${event.error}`;
    };

    state.recognition.start();
}

function stopListening() {
    if (state.recognition) {
        state.recognition.stop();
    }
    state.isListening = false;
    document.getElementById('btn-listen')?.classList.remove('listening');
}

// ===== Results =====

function renderResults(data) {
    // Overall Score
    const scoreEl = document.getElementById('overall-score');
    animateNumber(scoreEl, 0, data.overall_score, 2000);

    // Readiness Badge
    const badge = document.getElementById('readiness-badge');
    const readiness = data.interview_readiness || {};
    badge.className = `readiness-badge ${readiness.level || 'ready'}`;
    badge.textContent = `${readiness.emoji || '🟡'} ${readiness.label || 'Interview Ready'}`;

    // Competency Scores
    const compGrid = document.getElementById('competency-scores');
    const comps = data.competency_scores || {};
    const compNames = {
        role_fit: 'Role Fit',
        technical_knowledge: 'Technical Knowledge',
        problem_solving: 'Problem Solving',
        communication: 'Communication',
        confidence: 'Confidence',
        depth_of_understanding: 'Depth of Understanding',
        behavioral_fit: 'Behavioural Fit'
    };
    
    compGrid.innerHTML = Object.entries(comps).map(([key, val]) => {
        const name = compNames[key] || key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
        const color = val >= 80 ? 'var(--success)' : val >= 60 ? 'var(--warning)' : 'var(--danger)';
        return `
            <div class="competency-card">
                <div class="comp-name">${name}</div>
                <div class="comp-score" style="color:${color}">${val}</div>
                <div class="comp-bar">
                    <div class="comp-bar-fill" style="width:${val}%;background:${color}"></div>
                </div>
            </div>
        `;
    }).join('');

    // Question Feedback
    const feedbackEl = document.getElementById('question-feedback');
    const feedback = data.question_feedback || [];
    feedbackEl.innerHTML = feedback.map((f, i) => `
        <div class="feedback-card">
            <div class="feedback-question">Q${i+1}: ${escapeHtml(f.question || '')}</div>
            <div class="feedback-answer">${escapeHtml(f.candidate_answer || '')}</div>
            <div style="margin-bottom:8px;font-size:13px;color:var(--text-muted)">
                Assessment: ${escapeHtml(f.assessment || '')} — Score: ${f.score || 'N/A'}/100
            </div>
            <div class="feedback-grid">
                <div class="feedback-item good">
                    <span class="label">What Was Good</span>
                    ${escapeHtml(f.what_was_good || '')}
                </div>
                <div class="feedback-item better">
                    <span class="label">What Could Be Better</span>
                    ${escapeHtml(f.what_could_be_better || '')}
                </div>
                <div class="feedback-item ideal">
                    <span class="label">Ideal Direction</span>
                    ${escapeHtml(f.ideal_direction || '')}
                </div>
            </div>
        </div>
    `).join('') || '<p style="color:var(--text-muted)">No detailed feedback available</p>';

    // Strengths
    document.getElementById('strengths-list').innerHTML = 
        (data.strengths || []).map(s => `<div class="sw-item">💪 ${escapeHtml(s)}</div>`).join('');

    // Weaknesses
    document.getElementById('weaknesses-list').innerHTML = 
        (data.weaknesses || []).map(w => `<div class="sw-item">⚠️ ${escapeHtml(w)}</div>`).join('');

    // Preparation Gaps
    document.getElementById('prep-gaps').innerHTML = 
        (data.preparation_gaps || []).map(g => `
            <div class="prep-card">
                <div class="prep-header">
                    <span class="prep-topic">${escapeHtml(g.topic || '')}</span>
                    <span class="prep-priority p${g.priority || 2}">Priority ${g.priority || 'N/A'}</span>
                </div>
                <p style="font-size:13px;color:var(--text-secondary);margin-bottom:8px;">${escapeHtml(g.why || '')}</p>
                <ul class="prep-items">
                    ${(g.review_items || []).map(item => `<li>${escapeHtml(item)}</li>`).join('')}
                </ul>
            </div>
        `).join('');
}

function retakeInterview() {
    if (state.interviewId) {
        startInterview();
    } else {
        showSection('upload');
    }
}

function downloadReport() {
    // Build a text report
    const report = document.getElementById('section-results').innerText;
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `interview-report-${state.interviewId}.txt`;
    a.click();
    URL.revokeObjectURL(url);
}

// ===== Keyboard shortcuts =====
document.getElementById('answer-input')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        submitAnswer();
    }
});

// Load voices for TTS
if (window.speechSynthesis) {
    window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
}
