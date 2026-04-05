let sessionId = "ui_session_123";
let currentTask = "easy";
let totalReward = 0.0;
let activeEmailId = null;

// On load
document.addEventListener('DOMContentLoaded', () => {
    runSelectedTask();
});

function runSelectedTask() {
    currentTask = document.getElementById('task-dropdown').value;
    totalReward = 0.0;
    activeEmailId = null;
    updateRewardUI();
    hideScoreOverlay();
    hideEmailContent();
    
    // Call Reset
    document.getElementById('system-status').innerText = "Initializing Environment...";
    fetch(`/reset/${currentTask}?session_id=${sessionId}`, { method: 'POST' })
        .then(r => r.json())
        .then(obs => {
            document.getElementById('system-status').innerText = obs.last_action_status;
            renderObservation(obs);
        })
        .catch(err => {
            console.error(err);
            document.getElementById('system-status').innerText = "Network Error connecting to OpenEnv";
        });
}

function sendAction(actionData) {
    document.getElementById('system-status').innerText = `Executing ${actionData.action_type}...`;
    
    fetch(`/step/${sessionId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(actionData)
    })
    .then(r => r.json())
    .then(data => {
        totalReward += data.reward;
        updateRewardUI();
        document.getElementById('system-status').innerText = data.observation.last_action_status;
        
        if (data.done) {
            showScore(data.info.success_score);
        } else {
            renderObservation(data.observation);
            // Hide reading pane if the active email was moved out of folder
            if (activeEmailId) {
                const stillHere = data.observation.emails.find(e => e.id === activeEmailId);
                if (!stillHere) hideEmailContent();
            }
        }
    })
    .catch(err => console.error(err));
}

// ---------------- UI Mapping Functions ---------------- //

function renderObservation(obs) {
    // 1. Update Folder active states
    document.querySelectorAll('.folder-list li').forEach(li => li.classList.remove('active'));
    const safeId = "btn-" + obs.current_folder.toLowerCase();
    const btn = document.getElementById(safeId);
    if(btn) btn.classList.add('active');
    
    document.getElementById('current-folder-title').innerText = obs.current_folder;

    // 2. Render Emails
    const container = document.getElementById('email-list-container');
    container.innerHTML = "";
    
    if (obs.emails.length === 0) {
        container.innerHTML = `<div style="text-align:center; padding: 20px; color: var(--text-secondary)">Folder is empty</div>`;
        return;
    }

    obs.emails.forEach(email => {
        const div = document.createElement('div');
        div.className = `email-card ${email.is_read ? '' : 'unread'}`;
        div.onclick = () => openEmail(email);
        
        div.innerHTML = `
            <h4>${email.subject}</h4>
            <p>${email.sender}</p>
        `;
        container.appendChild(div);
    });
}

function openEmail(email) {
    activeEmailId = email.id;
    document.getElementById('no-selection').classList.add('hidden');
    document.getElementById('email-content').classList.remove('hidden');
    
    document.getElementById('email-subject').innerText = email.subject;
    document.getElementById('email-sender').innerText = email.sender;
    document.getElementById('email-time').innerText = email.timestamp;
    document.getElementById('email-body-text').innerText = email.body;
    document.getElementById('reply-input').value = ""; // clear reply
    
    // Only send READ action if it's currently unread (small reward point)
    if (!email.is_read) {
        sendAction({ action_type: "READ", email_id: email.id });
    }
}

function hideEmailContent() {
    activeEmailId = null;
    document.getElementById('no-selection').classList.remove('hidden');
    document.getElementById('email-content').classList.add('hidden');
}

// ---------------- Action Triggers ---------------- //

function switchFolder(folderStr) {
    hideEmailContent();
    sendAction({ action_type: "SWITCH_FOLDER", folder_name: folderStr });
}

function moveEmail(folderStr) {
    if (!activeEmailId) return;
    sendAction({ action_type: "MOVE", email_id: activeEmailId, folder_name: folderStr });
}

function deleteEmail() {
    if (!activeEmailId) return;
    sendAction({ action_type: "DELETE", email_id: activeEmailId });
}

function submitReply() {
    if (!activeEmailId) return;
    const body = document.getElementById('reply-input').value;
    if (!body) {
        alert("Please type a reply first.");
        return;
    }
    sendAction({ action_type: "REPLY", email_id: activeEmailId, reply_body: body });
}

function markDone() {
    sendAction({ action_type: "DONE" });
}

// ---------------- Scoring UI ---------------- //

function updateRewardUI() {
    document.getElementById('reward-counter').innerText = totalReward.toFixed(2);
}

function showScore(score) {
    const overlay = document.getElementById('score-overlay');
    const text = document.getElementById('score-text');
    overlay.classList.remove('hidden');
    text.innerText = (score !== undefined ? score.toFixed(2) : "0.0");
    
    if(score >= 1.0) {
        text.style.color = "#10b981"; // green success
    } else if (score > 0) {
        text.style.color = "#fbbf24"; // yellow warning
    } else {
        text.style.color = "#ef4444"; // red fail
    }
}

function hideScoreOverlay() {
    document.getElementById('score-overlay').classList.add('hidden');
}
