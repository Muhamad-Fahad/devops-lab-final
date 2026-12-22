// Apex Sports Club - Frontend Controller
let allPlayers = [];

document.addEventListener('DOMContentLoaded', () => {
  fetchServerStatus();
  loadPlayers();
});

// Fetch Server Status (ALB / Host Telemetry)
async function fetchServerStatus() {
  try {
    const res = await fetch('/health');
    const data = await res.json();
    const hostLabel = document.getElementById('hostLabel');
    const dbStatus = document.getElementById('dbStatus');
    const statusDot = document.getElementById('statusDot');

    if (data.hostname) {
      hostLabel.textContent = `Host: ${data.hostname}`;
    }

    if (data.database === 'connected') {
      dbStatus.textContent = 'Online';
      statusDot.style.background = '#10b981';
      statusDot.style.boxShadow = '0 0 8px #10b981';
    } else {
      dbStatus.textContent = 'Connecting...';
      statusDot.style.background = '#f59e0b';
    }
  } catch (err) {
    console.warn('Could not fetch server health:', err);
  }
}

// Load Players from MongoDB
async function loadPlayers() {
  const listEl = document.getElementById('playersList');
  const countEl = document.getElementById('memberCount');

  try {
    const res = await fetch('/api/players');
    const data = await res.json();

    allPlayers = data.players || [];
    renderPlayersList(allPlayers);
    countEl.textContent = allPlayers.length;
  } catch (err) {
    console.error('Failed to load players:', err);
    listEl.innerHTML = `<div class="empty-state" style="color: #ef4444;">Failed to connect to database.</div>`;
  }
}

// Render Players List
function renderPlayersList(players) {
  const listEl = document.getElementById('playersList');
  const countEl = document.getElementById('memberCount');
  countEl.textContent = players.length;

  if (players.length === 0) {
    listEl.innerHTML = `
      <div class="empty-state">
        No players registered yet.<br>
        Fill out the form to register your first team member!
      </div>`;
    return;
  }

  listEl.innerHTML = players.map(p => `
    <div class="player-card" id="player-${p.id}">
      <div class="player-info">
        <h4>${escapeHtml(p.name)}</h4>
        <div class="player-email">${escapeHtml(p.email)}</div>
        <div class="player-details">
          <span class="tag-sport">${escapeHtml(p.sport)}</span>
          <span class="tag-skill">${escapeHtml(p.skill_level)}</span>
          <span style="font-size: 11px; color: #94a3b8;">📅 ${escapeHtml(p.slot)}</span>
        </div>
        ${p.notes ? `<div class="player-notes">Note: ${escapeHtml(p.notes)}</div>` : ''}
      </div>
      <button class="btn-delete" title="Delete Registration" onclick="deletePlayer('${p.id}')">✕</button>
    </div>
  `).join('');
}

// Filter Players
function filterPlayers() {
  const query = document.getElementById('searchFilter').value.toLowerCase().trim();
  if (!query) {
    renderPlayersList(allPlayers);
    return;
  }
  const filtered = allPlayers.filter(p => 
    (p.name && p.name.toLowerCase().includes(query)) ||
    (p.sport && p.sport.toLowerCase().includes(query)) ||
    (p.email && p.email.toLowerCase().includes(query))
  );
  renderPlayersList(filtered);
}

// Handle Form Submission
async function handleRegistration(e) {
  e.preventDefault();

  const submitBtn = document.getElementById('submitBtn');
  const btnText = document.getElementById('btnText');
  const alertBox = document.getElementById('alertBox');

  const payload = {
    name: document.getElementById('playerName').value.trim(),
    email: document.getElementById('playerEmail').value.trim(),
    sport: document.getElementById('sportCategory').value,
    skill_level: document.getElementById('skillLevel').value,
    slot: document.getElementById('trainingSlot').value,
    notes: document.getElementById('additionalNotes').value.trim()
  };

  submitBtn.disabled = true;
  btnText.textContent = 'Saving to Database...';

  try {
    const res = await fetch('/api/players', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const result = await res.json();

    if (result.status === 'success') {
      alertBox.style.display = 'block';
      alertBox.style.background = 'rgba(16, 185, 129, 0.15)';
      alertBox.style.color = '#34d399';
      alertBox.style.border = '1px solid rgba(16, 185, 129, 0.3)';
      alertBox.id = 'submissionSuccessMsg';
      alertBox.innerHTML = `✓ Registered <strong>${escapeHtml(payload.name)}</strong> for ${escapeHtml(payload.sport)}!`;

      // Reset form
      document.getElementById('sportsForm').reset();

      // Refresh list
      await loadPlayers();
    } else {
      throw new Error(result.message || 'Registration failed');
    }
  } catch (err) {
    alertBox.style.display = 'block';
    alertBox.style.background = 'rgba(239, 68, 68, 0.15)';
    alertBox.style.color = '#f87171';
    alertBox.style.border = '1px solid rgba(239, 68, 68, 0.3)';
    alertBox.textContent = `Error: ${err.message}`;
  } finally {
    submitBtn.disabled = false;
    btnText.textContent = 'Register Player';
  }
}

// Delete Player
async function deletePlayer(playerId) {
  if (!confirm('Are you sure you want to remove this registration?')) return;

  try {
    const res = await fetch(`/api/players/${playerId}`, { method: 'DELETE' });
    const result = await res.json();
    if (result.status === 'success') {
      await loadPlayers();
    }
  } catch (err) {
    alert('Failed to delete player registration.');
  }
}

function escapeHtml(text) {
  if (!text) return '';
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
