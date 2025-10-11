// API Configuration
const API_BASE_URL = 'http://localhost:5001/api';

// Global State
let myTeam = [];
let draftHistory = [];
let recommendations = [];
let allPlayers = [];

// ============================================================================
// API Functions
// ============================================================================

async function fetchAPI(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showAlert(`Error: ${error.message}`, 'error');
        return null;
    }
}

async function getTeam() {
    return await fetchAPI('/team');
}

async function getRecommendations(topN = 20) {
    return await fetchAPI(`/recommendations?top_n=${topN}`);
}

async function addPlayerToTeam(playerName) {
    return await fetchAPI('/team/add-player', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_name: playerName })
    });
}

async function removePlayerFromTeam(playerName) {
    return await fetchAPI('/team/remove-player', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_name: playerName })
    });
}

async function markPlayerDrafted(playerName, teamName) {
    return await fetchAPI('/draft/mark-drafted', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_name: playerName, team: teamName })
    });
}

async function getRecentPicks(limit = 10) {
    return await fetchAPI(`/draft/recent-picks?limit=${limit}`);
}

async function getAlerts() {
    return await fetchAPI('/alerts');
}

async function searchPlayers(query) {
    return await fetchAPI(`/search?query=${query}&limit=20`);
}

async function getCategoryBalance() {
    return await fetchAPI('/category-balance');
}

async function resetDraft() {
    return await fetchAPI('/reset', { method: 'POST' });
}

// ============================================================================
// UI Rendering Functions
// ============================================================================

function showAlert(message, type = 'info') {
    const alertsContainer = document.getElementById('alerts');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    alertsContainer.appendChild(alert);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

function renderMyTeam(teamData) {
    const roster = document.getElementById('my-roster');

    if (!teamData.players || teamData.players.length === 0) {
        roster.innerHTML = '<p class="empty-state">No players drafted yet</p>';
        return;
    }

    roster.innerHTML = teamData.players.map((player, index) => `
        <div class="roster-player">
            <span class="player-number">${index + 1}</span>
            <span class="player-name">${player}</span>
            <button class="btn-remove" onclick="undoPlayerPick('${player}')">✕</button>
        </div>
    `).join('');

    // Update header stats
    document.getElementById('team-size').textContent = `Team: ${teamData.players.length}/13`;
    document.getElementById('pick-number').textContent = `Pick #${teamData.picks_made + 1}`;
}

function renderCategoryBalance(balance) {
    const container = document.getElementById('category-balance');

    if (!balance || Object.keys(balance).length === 0) {
        container.innerHTML = '<p class="empty-state">Draft players to see balance</p>';
        return;
    }

    const strengthEmoji = {
        2: '💪💪',
        1: '💪',
        0: '➖',
        '-1': '⚠️',
        '-2': '🚨'
    };

    const strengthColor = {
        2: 'very-strong',
        1: 'strong',
        0: 'average',
        '-1': 'weak',
        '-2': 'very-weak'
    };

    container.innerHTML = Object.entries(balance).map(([cat, data]) => `
        <div class="category-item ${strengthColor[data.strength]}">
            <span class="cat-name">${cat.toUpperCase().replace('_', ' ')}</span>
            <span class="cat-strength">${strengthEmoji[data.strength]}</span>
            <span class="cat-value">${data.avg_z_score.toFixed(2)}</span>
        </div>
    `).join('');
}

function renderRecommendations(recs) {
    const container = document.getElementById('recommendations-list');

    if (!recs || recs.length === 0) {
        container.innerHTML = '<p class="empty-state">No recommendations available</p>';
        return;
    }

    container.innerHTML = recs.map((rec, index) => `
        <div class="player-card" onclick="draftPlayer('${rec.name}')">
            <div class="player-rank">${index + 1}</div>
            <div class="player-info">
                <div class="player-name">${rec.name}</div>
                <div class="player-position">${rec.position}</div>
            </div>
            <div class="player-stats">
                <div class="stat">
                    <span class="stat-label">Score</span>
                    <span class="stat-value">${rec.recommendation_score.toFixed(1)}</span>
                </div>
                <div class="stat">
                    <span class="stat-label">Rank</span>
                    <span class="stat-value">#${rec.adjusted_rank}</span>
                </div>
            </div>
            <div class="player-reason">${rec.reason}</div>
            <div class="player-actions">
                <button class="btn btn-primary" onclick="event.stopPropagation(); draftPlayer('${rec.name}')">
                    Draft
                </button>
                <button class="btn btn-secondary" onclick="event.stopPropagation(); markAsOtherTeam('${rec.name}')">
                    Other Team
                </button>
            </div>
        </div>
    `).join('');
}

function renderRecentPicks(picks) {
    const container = document.getElementById('recent-picks');

    if (!picks || picks.length === 0) {
        container.innerHTML = '<p class="empty-state">No picks yet</p>';
        return;
    }

    container.innerHTML = picks.map(pick => `
        <div class="pick-item ${pick.team === 'My Team' ? 'my-pick' : ''}">
            <span class="pick-number">#${pick.pick_number}</span>
            <span class="pick-player">${pick.player_name}</span>
            <span class="pick-position">${pick.position}</span>
            <span class="pick-team">${pick.team}</span>
        </div>
    `).join('');
}

function renderAlerts(alerts) {
    const container = document.getElementById('alerts');
    container.innerHTML = '';

    if (!alerts || alerts.length === 0) return;

    alerts.forEach(alert => {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${alert.severity}`;
        alertDiv.innerHTML = `
            <span>${alert.message}</span>
            <button class="alert-close" onclick="this.parentElement.remove()">✕</button>
        `;
        container.appendChild(alertDiv);
    });
}

// ============================================================================
// User Actions
// ============================================================================

async function draftPlayer(playerName) {
    const result = await addPlayerToTeam(playerName);

    if (result && result.success) {
        showAlert(`✅ Drafted ${playerName}!`, 'success');
        await refreshData();
    }
}

async function undoPlayerPick(playerName) {
    if (!confirm(`Remove ${playerName} from your team?`)) return;

    const result = await removePlayerFromTeam(playerName);

    if (result && result.success) {
        showAlert(`Removed ${playerName} from team`, 'info');
        await refreshData();
    }
}

async function markAsOtherTeam(playerName) {
    const teamName = prompt('Which team drafted this player?', 'Team 2');
    if (!teamName) return;

    const result = await markPlayerDrafted(playerName, teamName);

    if (result && result.success) {
        showAlert(`Marked ${playerName} as drafted by ${teamName}`, 'info');
        await refreshData();
    }
}

async function handleSearch(query) {
    if (query.length < 2) {
        await refreshRecommendations();
        return;
    }

    const results = await searchPlayers(query);
    if (results) {
        renderRecommendations(results.map((player, index) => ({
            name: player.name,
            position: player.position,
            recommendation_score: player.adjusted_value,
            adjusted_rank: player.adjusted_rank,
            reason: 'Search result'
        })));
    }
}

async function handlePositionFilter(position) {
    // Refresh recommendations (API will handle filtering)
    await refreshRecommendations();
}

async function handleResetDraft() {
    if (!confirm('Are you sure you want to reset the entire draft? This cannot be undone.')) {
        return;
    }

    const result = await resetDraft();

    if (result && result.success) {
        showAlert('Draft reset successfully', 'success');
        await refreshData();
    }
}

// ============================================================================
// Data Refresh
// ============================================================================

async function refreshData() {
    await Promise.all([
        refreshTeam(),
        refreshRecommendations(),
        refreshRecentPicks(),
        refreshAlerts()
    ]);
}

async function refreshTeam() {
    const teamData = await getTeam();
    if (teamData) {
        renderMyTeam(teamData);
    }

    const balance = await getCategoryBalance();
    if (balance) {
        renderCategoryBalance(balance);
    }
}

async function refreshRecommendations() {
    const recs = await getRecommendations(20);
    if (recs) {
        recommendations = recs;
        renderRecommendations(recs);
    }
}

async function refreshRecentPicks() {
    const picks = await getRecentPicks(10);
    if (picks) {
        draftHistory = picks;
        renderRecentPicks(picks);

        // Enable/disable undo button
        const undoBtn = document.getElementById('undo-btn');
        const lastPick = picks.length > 0 ? picks[0] : null;
        if (lastPick && lastPick.team === 'My Team') {
            undoBtn.disabled = false;
            undoBtn.onclick = () => undoPlayerPick(lastPick.player_name);
        } else {
            undoBtn.disabled = true;
        }
    }
}

async function refreshAlerts() {
    const alerts = await getAlerts();
    if (alerts) {
        renderAlerts(alerts);
    }
}

// ============================================================================
// Event Listeners
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Search input
    const searchInput = document.getElementById('search-input');
    let searchTimeout;
    searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            handleSearch(e.target.value);
        }, 300); // Debounce 300ms
    });

    // Position filter
    const positionFilter = document.getElementById('position-filter');
    positionFilter.addEventListener('change', (e) => {
        handlePositionFilter(e.target.value);
    });

    // Reset button
    const resetBtn = document.getElementById('reset-btn');
    resetBtn.addEventListener('click', handleResetDraft);

    // Modal close
    const modal = document.getElementById('player-modal');
    const closeBtn = modal.querySelector('.close');
    closeBtn.onclick = () => {
        modal.style.display = 'none';
    };

    window.onclick = (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    };

    // Initial data load
    refreshData();

    // Auto-refresh every 30 seconds
    setInterval(refreshAlerts, 30000);
});
