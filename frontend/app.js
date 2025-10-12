// API Configuration
const API_BASE_URL = 'http://localhost:5001/api';

// Global State
let myTeam = [];
let draftHistory = [];
let recommendations = [];
let allPlayers = [];
let leagueTeams = [];
let teamRosters = {}; // { "Team 1": [...players], "Team 2": [...] }
let currentRecommendations = [];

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

async function getScarcityAnalysis() {
    return await fetchAPI('/scarcity-analysis');
}

async function getNextPickTargets() {
    return await fetchAPI('/next-pick-targets');
}

async function resetDraft() {
    return await fetchAPI('/reset', { method: 'POST' });
}

async function refreshInjuries() {
    return await fetchAPI('/refresh-injuries', { method: 'POST' });
}

async function markDrafted(playerName, teamName) {
    return await markPlayerDrafted(playerName, teamName);
}

// ============================================================================
// UI Rendering Functions
// ============================================================================

function getStatusIcon(status) {
    const icons = {
        'Out': '🔴',
        'Day-To-Day': '🟡',
        'Questionable': '🟠',
        'Probable': '🟢',
        'GTD': '🟡'
    };
    return icons[status] || '';
}

function getUrgencyIcon(level) {
    const icons = {
        'high': '🔥',
        'medium': '⚠️',
        'low': '✅',
        'likely_gone': '❌'
    };
    return icons[level] || '';
}

function getUrgencyText(level) {
    const text = {
        'high': 'DRAFT NOW',
        'medium': 'Consider',
        'low': 'Can Wait',
        'likely_gone': 'Late Value',
        'last_round': ''
    };
    return text[level] || '';
}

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

    // Update header stats with draft timing
    document.getElementById('team-size').textContent = `Team: ${teamData.players.length}/13`;
    
    const currentPick = teamData.current_overall_pick || 1;
    const nextPick = teamData.next_pick;
    const picksUntil = teamData.picks_until_next || 0;
    
    let pickText = `Overall Pick: ${currentPick}`;
    if (nextPick && picksUntil > 0) {
        pickText += ` • Your next: ${nextPick} (${picksUntil} away)`;
    } else if (nextPick && picksUntil === 0) {
        pickText += ` • 🔥 YOUR PICK NOW!`;
    }
    
    document.getElementById('pick-number').textContent = pickText;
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

function renderPositionalScarcity(scarcityData) {
    const container = document.getElementById('positional-scarcity');

    if (!scarcityData || !scarcityData.scarcity) {
        container.innerHTML = '<p class="empty-state">Loading scarcity data...</p>';
        return;
    }

    const scarcity = scarcityData.scarcity;
    const positionRun = scarcityData.position_run;

    let html = '';

    // Show position run alert if detected
    if (positionRun) {
        html += `<div class="scarcity-alert">${positionRun.alert}</div>`;
    }

    // Show position scarcity
    html += Object.entries(scarcity).map(([pos, stats]) => `
        <div class="scarcity-item ${stats.scarcity_level}">
            <div class="scarcity-header">
                <span class="scarcity-pos">${pos}</span>
                <span class="scarcity-indicator">${stats.scarcity_label}</span>
            </div>
            <div class="scarcity-details">
                <div class="scarcity-stat">${stats.drafted} drafted, ${stats.available} left</div>
                <div class="scarcity-roster ${stats.need_priority ? 'need-priority' : ''}">
                    Your roster: ${stats.my_count} ${pos}${stats.need_priority ? ' ⚠️ NEED' : ''}
                </div>
            </div>
        </div>
    `).join('');

    container.innerHTML = html;
}

function renderNextPickTargets(targets) {
    const container = document.getElementById('next-pick-preview');

    if (!targets || targets.length === 0) {
        container.innerHTML = '<p class="empty-state">No targets for next pick</p>';
        return;
    }

    const targetPick = targets[0].target_pick || 'Next';
    const currentPick = document.getElementById('pick-number').textContent.match(/\d+/)?.[0] || '?';
    const picksAway = targetPick - currentPick;

    container.innerHTML = `
        <div class="next-pick-header">
            <span class="next-pick-title">Pick #${targetPick} Targets</span>
            <span class="next-pick-distance">${picksAway} picks away</span>
        </div>
        ${targets.map((target, index) => {
            const injuryBadge = target.injury_status && target.injury_status !== 'Healthy'
                ? `<span class="injury-badge injury-${target.injury_status.toLowerCase().replace(/\s+/g, '-')}">${getStatusIcon(target.injury_status)}</span>`
                : '';

            return `
                <div class="next-pick-target">
                    <div class="target-rank">${index + 1}</div>
                    <div class="target-info">
                        <div class="target-name">
                            ${target.name} ${injuryBadge}
                        </div>
                        <div class="target-details">
                            ${target.position} • ADP: ${target.adp.toFixed(1)} • Score: ${target.recommendation_score.toFixed(1)}
                        </div>
                        <div class="target-reason">${target.reason}</div>
                    </div>
                </div>
            `;
        }).join('')}
    `;
}

function renderRecommendations(recs) {
    const container = document.getElementById('recommendations-list');

    if (!recs || recs.length === 0) {
        container.innerHTML = '<p class="empty-state">No recommendations available</p>';
        return;
    }

    // Store for later use
    currentRecommendations = recs;

    container.innerHTML = recs.map((rec, index) => {
        const injuryBadge = rec.injury_status && rec.injury_status !== 'Healthy'
            ? `<span class="injury-badge injury-${rec.injury_status.toLowerCase().replace(/\s+/g, '-')}">${getStatusIcon(rec.injury_status)} ${rec.injury_status}</span>`
            : '';

        // Urgency badge
        const urgencyBadge = rec.urgency_level ? 
            `<span class="urgency-badge urgency-${rec.urgency_level}">${getUrgencyIcon(rec.urgency_level)} ${getUrgencyText(rec.urgency_level)}</span>`
            : '';

        // Build team dropdown options (exclude "Kris" since that's My Team at position 4)
        const myTeamName = leagueTeams.length >= 4 ? leagueTeams[3] : 'My Team'; // Position 4 = index 3
        const otherTeams = leagueTeams.filter((team, idx) => idx !== 3); // Remove position 4
        const teamOptions = otherTeams.map(team => `<option value="${team}">${team}</option>`).join('');

        return `
            <div class="player-card ${rec.urgency_level === 'high' ? 'urgent' : ''}">
                <div class="player-rank">${index + 1}</div>
                <div class="player-info">
                    <div class="player-name">
                        ${rec.name}
                        ${injuryBadge}
                        ${urgencyBadge}
                    </div>
                    <div class="player-position">${rec.position} • ADP: ${rec.adp ? rec.adp.toFixed(1) : 'N/A'}</div>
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
                    <div class="stat">
                        <span class="stat-label">Next Pick</span>
                        <span class="stat-value">${rec.picks_until_next ? `${rec.picks_until_next} away` : 'Now'}</span>
                    </div>
                </div>
                <div class="player-reason">${rec.reason}</div>
                ${rec.ai_insight ? `
                    <div class="player-ai-insight">
                        <span class="ai-icon">🤖</span>
                        <span class="ai-text">${rec.ai_insight}</span>
                    </div>
                ` : ''}
                <div class="player-actions">
                    ${leagueTeams.length > 0 ? `
                        <select class="team-draft-select" data-player="${rec.name}">
                            <option value="">Draft as...</option>
                            <option value="my-team">🏀 ${myTeamName}</option>
                            ${teamOptions}
                        </select>
                    ` : `
                        <button class="btn btn-primary" onclick="draftPlayer('${rec.name}')">
                            Draft
                        </button>
                        <button class="btn btn-secondary" onclick="markAsOtherTeam('${rec.name}')">
                            Other Team
                        </button>
                    `}
                </div>
            </div>
        `;
    }).join('');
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

async function handleRefreshInjuries() {
    console.log('🏥 handleRefreshInjuries called');

    if (!confirm('This will scrape the latest injury data from ESPN.\n\nThis may take 10-15 seconds. Continue?')) {
        console.log('User cancelled confirmation');
        return;
    }

    console.log('User confirmed, updating button state...');
    const btn = document.getElementById('refresh-injuries-btn');
    const originalText = btn.textContent;
    btn.textContent = '⏳ Updating...';
    btn.disabled = true;

    try {
        console.log('Calling refreshInjuries API...');
        const result = await refreshInjuries();
        console.log('API Response:', result);

        if (result && result.success) {
            console.log('Building success message...');
            const status = result.status_counts || {};
            let message = `✅ Injuries Updated!\n\n`;
            message += `Total: ${result.injuries_found} injuries found\n`;
            message += `Updated: ${result.players_updated} players\n\n`;
            message += `Breakdown:\n`;

            if (status.Out) message += `❌ Out: ${status.Out}\n`;
            if (status.DTD) message += `🤕 Day-to-Day: ${status.DTD}\n`;
            if (status.Questionable) message += `⚠️ Questionable: ${status.Questionable}\n`;
            if (status.Probable) message += `🟡 Probable: ${status.Probable}\n`;

            console.log('Final message:', message);
            console.log('Showing alert...');
            showAlert(message, 'success');
            console.log('Alert shown, refreshing recommendations...');

            await refreshRecommendations();
            console.log('Recommendations refreshed');
        } else {
            console.log('API returned failure:', result);
            showAlert(`❌ Failed to update injuries: ${result?.error || 'Unknown error'}`, 'error');
        }
    } catch (error) {
        console.error('Error in handleRefreshInjuries:', error);
        showAlert('❌ Failed to connect to injury data source', 'error');
    } finally {
        console.log('Restoring button state...');
        btn.textContent = originalText;
        btn.disabled = false;
        console.log('Done');
    }
}

// ============================================================================
// Team Management Functions
// ============================================================================

function showTeamSetupModal() {
    const modal = document.getElementById('team-setup-modal');
    modal.classList.remove('hidden');

    // Load saved teams if they exist
    const savedTeams = localStorage.getItem('leagueTeams');
    if (savedTeams) {
        const teams = JSON.parse(savedTeams);
        teams.forEach((team, index) => {
            const input = document.getElementById(`team-${index + 1}`);
            if (input) input.value = team;
        });
    }
}

function saveTeams() {
    leagueTeams = [];
    teamRosters = {};

    for (let i = 1; i <= 12; i++) {
        const input = document.getElementById(`team-${i}`);
        const teamName = input.value.trim() || `Team ${i}`;
        leagueTeams.push(teamName);
        teamRosters[teamName] = [];
    }

    // Save to localStorage
    localStorage.setItem('leagueTeams', JSON.stringify(leagueTeams));
    localStorage.setItem('teamRosters', JSON.stringify(teamRosters));

    // Close modal
    document.getElementById('team-setup-modal').classList.add('hidden');

    // Render team tabs
    renderTeamTabs();

    // Refresh recommendations to show new dropdowns
    refreshRecommendations();

    showAlert(`✅ Saved ${leagueTeams.length} teams!`, 'success');
}

function loadTeams() {
    const savedTeams = localStorage.getItem('leagueTeams');
    const savedRosters = localStorage.getItem('teamRosters');

    if (savedTeams) {
        leagueTeams = JSON.parse(savedTeams);
        teamRosters = savedRosters ? JSON.parse(savedRosters) : {};
        renderTeamTabs();
    }
}

function renderTeamTabs() {
    const container = document.getElementById('team-tabs');
    if (!container) return;

    if (leagueTeams.length === 0) {
        container.innerHTML = '<p class="empty-state">Setup teams to view rosters</p>';
        return;
    }

    container.innerHTML = leagueTeams.map(team => `
        <button class="team-tab" data-team="${team}">
            ${team} (${(teamRosters[team] || []).length})
        </button>
    `).join('');

    // Add click handlers
    document.querySelectorAll('.team-tab').forEach(btn => {
        btn.addEventListener('click', () => showTeamRoster(btn.dataset.team));
    });
}

function showTeamRoster(teamName) {
    const container = document.getElementById('team-roster-display');
    const roster = teamRosters[teamName] || [];

    // Highlight active tab
    document.querySelectorAll('.team-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.team === teamName);
    });

    if (roster.length === 0) {
        container.innerHTML = `<p class="empty-state">${teamName} hasn't drafted yet</p>`;
        return;
    }

    container.innerHTML = `
        <h4>${teamName} Roster (${roster.length})</h4>
        <div class="roster-players">
            ${roster.map(player => `
                <div class="roster-player">
                    <strong>${player.name}</strong>
                    <span class="position-badge">${player.position}</span>
                </div>
            `).join('')}
        </div>
    `;
}

async function handleTeamDraft(playerName, teamName) {
    try {
        // Mark as drafted by other team
        await markDrafted(playerName, teamName);

        // Add to team roster locally
        if (!teamRosters[teamName]) teamRosters[teamName] = [];

        // Get player details
        const player = currentRecommendations.find(p => p.name === playerName);
        if (player) {
            teamRosters[teamName].push(player);
            localStorage.setItem('teamRosters', JSON.stringify(teamRosters));
        }

        // Refresh data
        await refreshData();

        // Update team tabs
        renderTeamTabs();

        // Show notification
        showNotification(`${teamName} drafted ${playerName}`);

    } catch (error) {
        console.error('Error drafting player:', error);
        showAlert(`Failed to draft ${playerName} for ${teamName}`, 'error');
    }
}

function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'notification';
    notification.textContent = message;
    document.body.appendChild(notification);

    setTimeout(() => notification.classList.add('show'), 10);
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ============================================================================
// Data Refresh
// ============================================================================

async function refreshData() {
    await Promise.all([
        refreshTeam(),
        refreshRecommendations(),
        refreshRecentPicks(),
        refreshAlerts(),
        refreshScarcity(),
        refreshNextPickTargets()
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

async function refreshScarcity() {
    const scarcityData = await getScarcityAnalysis();
    if (scarcityData) {
        renderPositionalScarcity(scarcityData);
    }
}

async function refreshNextPickTargets() {
    const targets = await getNextPickTargets();
    if (targets) {
        renderNextPickTargets(targets);
    }
}

// ============================================================================
// Event Listeners
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    // Load teams first
    loadTeams();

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

    // Refresh injuries button
    const refreshInjuriesBtn = document.getElementById('refresh-injuries-btn');
    refreshInjuriesBtn.addEventListener('click', handleRefreshInjuries);

    // Setup teams button
    const setupTeamsBtn = document.getElementById('setup-teams-btn');
    if (setupTeamsBtn) {
        setupTeamsBtn.addEventListener('click', showTeamSetupModal);
    }

    // Save teams button
    const saveTeamsBtn = document.getElementById('save-teams-btn');
    if (saveTeamsBtn) {
        saveTeamsBtn.addEventListener('click', saveTeams);
    }

    // Close team setup modal on overlay click
    const teamSetupModal = document.getElementById('team-setup-modal');
    const modalOverlay = teamSetupModal?.querySelector('.modal-overlay');
    if (modalOverlay) {
        modalOverlay.addEventListener('click', () => {
            teamSetupModal.classList.add('hidden');
        });
    }

    // Event delegation for team draft dropdowns
    document.addEventListener('change', async (e) => {
        if (e.target.classList.contains('team-draft-select')) {
            const playerName = e.target.dataset.player;
            const teamName = e.target.value;

            if (!teamName) return;

            if (teamName === 'my-team') {
                await draftPlayer(playerName);
            } else {
                await handleTeamDraft(playerName, teamName);
            }

            // Reset dropdown
            e.target.value = '';
        }
    });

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
