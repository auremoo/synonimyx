// Synonimyx — Auteur : Aurélien Moote - Moo - 2026 — Licence MIT
// Synonimyx - Frontend Game Logic

const API = '/api';
let gameId = null;
let guesses = [];
let isLoading = false;

// DOM elements
const guessForm = document.getElementById('guess-form');
const guessInput = document.getElementById('guess-input');
const guessesList = document.getElementById('guesses-list');
const guessesHeader = document.getElementById('guesses-header');
const messageEl = document.getElementById('message');
const scoreDisplay = document.getElementById('score-display');
const scoreBar = document.getElementById('score-bar');
const scoreWord = document.getElementById('score-word');
const scoreValue = document.getElementById('score-value');
const statGuesses = document.getElementById('stat-guesses');
const statBest = document.getElementById('stat-best');
const statClosest = document.getElementById('stat-closest');
const victoryOverlay = document.getElementById('victory-overlay');
const victoryWord = document.getElementById('victory-word');
const victoryCount = document.getElementById('victory-count');
const confettiCanvas = document.getElementById('confetti-canvas');

// Temperature labels
const tempLabels = {
    'freezing': 'Glace',
    'cold': 'Froid',
    'cool': 'Frais',
    'warm': 'Tiede',
    'hot': 'Chaud',
    'very-hot': 'Brulant',
    'burning': 'Feu',
    'found': 'Trouve!'
};

// Init
document.addEventListener('DOMContentLoaded', () => {
    startNewGame();
    setupEventListeners();
});

function setupEventListeners() {
    guessForm.addEventListener('submit', handleGuess);
    document.getElementById('btn-new').addEventListener('click', startNewGame);
    document.getElementById('btn-new-victory').addEventListener('click', () => {
        victoryOverlay.style.display = 'none';
        startNewGame();
    });
    document.getElementById('btn-giveup').addEventListener('click', handleGiveUp);
    document.getElementById('btn-hint').addEventListener('click', handleHint);
}

async function startNewGame() {
    try {
        const res = await fetch(`${API}/game/new`, { method: 'POST' });
        const data = await res.json();
        gameId = data.game_id;
        guesses = [];
        renderGuesses();
        updateStats();
        hideScore();
        clearMessage();
        victoryOverlay.style.display = 'none';
        guessInput.value = '';
        guessInput.disabled = false;
        guessInput.focus();
        // Re-enable hint button
        const btnHint = document.getElementById('btn-hint');
        btnHint.disabled = false;
        btnHint.style.opacity = '';
        btnHint.style.cursor = '';
        showMessage('Nouvelle partie ! Devine le mot secret.', 'info');
    } catch (err) {
        showMessage('Erreur de connexion au serveur', 'error');
    }
}

async function handleGuess(e) {
    e.preventDefault();
    if (isLoading || !gameId) return;

    const word = guessInput.value.trim().toLowerCase();
    if (!word) return;

    isLoading = true;
    guessInput.value = '';
    clearMessage();

    try {
        const res = await fetch(`${API}/game/${gameId}/guess`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ word })
        });

        if (!res.ok) {
            const err = await res.json();
            if (res.status === 400 && err.detail === 'Mot inconnu du vocabulaire') {
                showMessage(`"${word}" n'est pas dans le vocabulaire`, 'error');
            } else {
                showMessage(err.detail || 'Erreur', 'error');
            }
            isLoading = false;
            guessInput.focus();
            return;
        }

        const data = await res.json();

        if (data.already_guessed) {
            showMessage(`"${word}" a deja ete propose (${data.score.toFixed(2)}%)`, 'info');
            isLoading = false;
            guessInput.focus();
            return;
        }

        // Add to guesses
        guesses.push(data);
        guesses.sort((a, b) => b.score - a.score);
        renderGuesses(data.word);
        showScore(data);
        updateStats();

        if (data.is_correct) {
            showVictory(data.word);
        }
    } catch (err) {
        showMessage('Erreur de connexion', 'error');
    }

    isLoading = false;
    guessInput.focus();
}

async function handleGiveUp() {
    if (!gameId) return;

    try {
        const res = await fetch(`${API}/game/${gameId}/give-up`);
        const data = await res.json();
        showMessage(`Le mot etait : ${data.secret_word.toUpperCase()}`, 'info');
        guessInput.disabled = true;
        setTimeout(() => startNewGame(), 4000);
    } catch (err) {
        showMessage('Erreur', 'error');
    }
}

async function handleHint() {
    if (!gameId) return;

    try {
        const res = await fetch(`${API}/game/${gameId}/hint`, { method: 'POST' });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.detail || 'Indice indisponible', 'error');
            return;
        }
        if (data.hint_word) {
            showMessage(`Indice : essaie un mot proche de "${data.hint_word}" (${data.hint_score.toFixed(1)}%)`, 'hint');
            // Disable hint button
            const btnHint = document.getElementById('btn-hint');
            btnHint.disabled = true;
            btnHint.style.opacity = '0.4';
            btnHint.style.cursor = 'not-allowed';
        } else {
            showMessage('Pas d\'indice disponible', 'info');
        }
    } catch (err) {
        showMessage('Erreur', 'error');
    }
}

function renderGuesses(newWord = null) {
    if (guesses.length === 0) {
        guessesList.innerHTML = '';
        guessesHeader.style.display = 'none';
        return;
    }

    guessesHeader.style.display = 'grid';
    guessesList.innerHTML = guesses.map((g, i) => {
        const isNew = g.word === newWord;
        const tempColor = getTempColor(g.temperature);
        return `
            <div class="guess-row ${isNew ? 'new-guess' : ''} temp-${g.temperature}">
                <span class="guess-rank">${i + 1}</span>
                <span class="guess-word">${escapeHtml(g.word)}</span>
                <span class="guess-score" style="color: ${tempColor}">${g.score.toFixed(2)}%</span>
                <span class="guess-temp">
                    <span class="temp-dot" style="background: ${tempColor}" title="${tempLabels[g.temperature] || g.temperature}"></span>
                </span>
                <span class="guess-proximity">
                    <div class="guess-proximity-fill" style="width: ${g.score}%; background: ${tempColor}"></div>
                </span>
            </div>
        `;
    }).join('');
}

function showScore(data) {
    scoreDisplay.style.display = 'block';
    scoreWord.textContent = data.word;
    const color = getTempColor(data.temperature);
    scoreValue.style.color = color;

    // Animate score bar
    scoreBar.style.width = '0%';
    scoreBar.style.background = color;
    requestAnimationFrame(() => {
        setTimeout(() => {
            scoreBar.style.width = `${data.score}%`;
        }, 50);
    });

    // Animate score number
    animateNumber(scoreValue, data.score);
}

function hideScore() {
    scoreDisplay.style.display = 'none';
    scoreBar.style.width = '0%';
}

function animateNumber(el, target) {
    const duration = 600;
    const start = performance.now();
    const from = 0;

    function tick(now) {
        const elapsed = now - start;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = from + (target - from) * eased;
        el.textContent = current.toFixed(2) + '%';
        if (progress < 1) requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
}

function updateStats() {
    statGuesses.textContent = guesses.length;
    if (guesses.length > 0) {
        const best = guesses[0];
        statBest.textContent = best.score.toFixed(1) + '%';
        statClosest.textContent = best.word;
    } else {
        statBest.textContent = '-';
        statClosest.textContent = '-';
    }
}

function showVictory(word) {
    victoryWord.textContent = word.toUpperCase();
    victoryCount.textContent = guesses.length;
    setTimeout(() => {
        victoryOverlay.style.display = 'flex';
        launchConfetti();
    }, 800);
}

function showMessage(text, type) {
    messageEl.textContent = text;
    messageEl.className = `message ${type}`;
}

function clearMessage() {
    messageEl.textContent = '';
    messageEl.className = 'message';
}

function getTempColor(temp) {
    const colors = {
        'freezing': '#4a90d9',
        'cold': '#5badd9',
        'cool': '#47b89a',
        'warm': '#e8c547',
        'hot': '#e89047',
        'very-hot': '#e85747',
        'burning': '#ff2d55',
        'found': '#50e860'
    };
    return colors[temp] || '#8b90a5';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Confetti
function launchConfetti() {
    const canvas = confettiCanvas;
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const particles = [];
    const colors = ['#f0a030', '#ff2d55', '#50e860', '#4a90d9', '#e8c547', '#e85747'];

    for (let i = 0; i < 150; i++) {
        particles.push({
            x: canvas.width / 2 + (Math.random() - 0.5) * 200,
            y: canvas.height / 2,
            vx: (Math.random() - 0.5) * 15,
            vy: (Math.random() - 1) * 18 - 5,
            size: Math.random() * 8 + 3,
            color: colors[Math.floor(Math.random() * colors.length)],
            rotation: Math.random() * 360,
            rotationSpeed: (Math.random() - 0.5) * 10,
            gravity: 0.3 + Math.random() * 0.2,
            opacity: 1
        });
    }

    let frame = 0;
    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        let alive = false;

        for (const p of particles) {
            p.x += p.vx;
            p.vy += p.gravity;
            p.y += p.vy;
            p.rotation += p.rotationSpeed;
            p.opacity -= 0.008;

            if (p.opacity <= 0) continue;
            alive = true;

            ctx.save();
            ctx.translate(p.x, p.y);
            ctx.rotate(p.rotation * Math.PI / 180);
            ctx.globalAlpha = Math.max(0, p.opacity);
            ctx.fillStyle = p.color;
            ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
            ctx.restore();
        }

        frame++;
        if (alive && frame < 200) {
            requestAnimationFrame(animate);
        } else {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    }

    requestAnimationFrame(animate);
}
