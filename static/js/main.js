/* ─── PETPAL MAIN.JS ─────────────────────────────────────────────── */

let selectedPet = null;
let selectedSymptoms = new Set();
let allSymptoms = [];

// ─── INIT ────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  loadPets();
  // Show chatbot window with delay on first visit
  setTimeout(() => {
    document.getElementById("chat-window").classList.remove("hidden");
    document.getElementById("chat-notif").classList.add("hidden");
  }, 3500);
});

// ─── PET LOADING ─────────────────────────────────────────────────────
async function loadPets() {
  try {
    const res = await fetch("/api/pets");
    const data = await res.json();
    const grid = document.getElementById("pet-grid");
    grid.innerHTML = "";
    data.pets.forEach(pet => {
      const card = document.createElement("div");
      card.className = "pet-card";
      card.dataset.petId = pet.id;
      card.innerHTML = `<span class="pet-emoji">${pet.emoji}</span><div class="pet-name">${pet.name}</div>`;
      card.onclick = () => selectPet(pet.id, pet.name, card);
      grid.appendChild(card);
    });
  } catch (e) {
    console.error("Failed to load pets:", e);
  }
}

// ─── PET SELECTION ───────────────────────────────────────────────────
async function selectPet(petId, petName, cardEl) {
  // Highlight selected card
  document.querySelectorAll(".pet-card").forEach(c => c.classList.remove("selected"));
  cardEl.classList.add("selected");
  selectedPet = petId;
  selectedSymptoms.clear();

  // Brief delay for visual feedback
  await delay(250);

  // Load symptoms
  try {
    const res = await fetch(`/api/symptoms/${petId}`);
    const data = await res.json();
    allSymptoms = data.symptoms;

    // Update symptom panel
    document.getElementById("symptom-pet-name").textContent = `— ${petName}`;
    renderSymptoms(allSymptoms);
    updateSelectedCount();

    // Switch panels
    showPanel("panel-symptoms");
  } catch (e) {
    alert("Failed to load symptoms. Please try again.");
  }
}

// ─── RENDER SYMPTOMS ─────────────────────────────────────────────────
function renderSymptoms(symptoms) {
  const grid = document.getElementById("symptoms-grid");
  grid.innerHTML = "";
  symptoms.forEach(s => {
    const chip = document.createElement("div");
    chip.className = "symptom-chip";
    chip.dataset.symptomId = s.id;
    chip.textContent = s.label;
    chip.onclick = () => toggleSymptom(s.id, chip);
    if (selectedSymptoms.has(s.id)) chip.classList.add("selected");
    grid.appendChild(chip);
  });
}

// ─── SYMPTOM SEARCH ──────────────────────────────────────────────────
document.addEventListener("input", (e) => {
  if (e.target.id === "symptom-search") {
    const query = e.target.value.toLowerCase().trim();
    document.querySelectorAll(".symptom-chip").forEach(chip => {
      const text = chip.textContent.toLowerCase();
      chip.classList.toggle("hidden", query && !text.includes(query));
    });
  }
});

// ─── TOGGLE SYMPTOM ──────────────────────────────────────────────────
function toggleSymptom(symptomId, chip) {
  if (selectedSymptoms.has(symptomId)) {
    selectedSymptoms.delete(symptomId);
    chip.classList.remove("selected");
  } else {
    selectedSymptoms.add(symptomId);
    chip.classList.add("selected");
  }
  updateSelectedCount();
}

function updateSelectedCount() {
  document.getElementById("selected-count").textContent = selectedSymptoms.size;
}

function clearSymptoms() {
  selectedSymptoms.clear();
  document.querySelectorAll(".symptom-chip.selected").forEach(c => c.classList.remove("selected"));
  updateSelectedCount();
}

// ─── NAVIGATION ──────────────────────────────────────────────────────
function goBack() {
  showPanel("panel-pet");
  // Re-render pets to preserve selection state
}

function goToSymptoms() {
  showPanel("panel-symptoms");
}

function restartDiagnosis() {
  selectedPet = null;
  selectedSymptoms.clear();
  document.querySelectorAll(".pet-card").forEach(c => c.classList.remove("selected"));
  showPanel("panel-pet");
}

function showPanel(panelId) {
  const panels = ["panel-pet", "panel-symptoms", "panel-results", "panel-loading"];
  panels.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = id === panelId ? "block" : "none";
  });
}

// ─── RUN DIAGNOSIS ───────────────────────────────────────────────────
async function runDiagnosis() {
  if (selectedSymptoms.size < 2) {
    shakeElement(document.getElementById("diagnose-btn"));
    showToast("Please select at least 2 symptoms for accurate diagnosis 🔍");
    return;
  }

  showPanel("panel-loading");

  try {
    const res = await fetch("/api/diagnose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pet_type: selectedPet,
        symptoms: Array.from(selectedSymptoms)
      })
    });

    const data = await res.json();

    if (!res.ok) {
      showPanel("panel-results");
      document.getElementById("results-content").innerHTML = `
        <div class="error-box">⚠️ ${data.error || "Diagnosis failed. Please try again."}</div>
      `;
      return;
    }

    renderResults(data);
    showPanel("panel-results");

    // Scroll to results
    setTimeout(() => {
      document.getElementById("panel-results").scrollIntoView({ behavior: "smooth", block: "start" });
    }, 100);

  } catch (e) {
    showPanel("panel-results");
    document.getElementById("results-content").innerHTML = `
      <div class="error-box">⚠️ Connection error. Please ensure the server is running.</div>
    `;
  }
}

// ─── RENDER RESULTS ──────────────────────────────────────────────────
function renderResults(data) {
  const container = document.getElementById("results-content");
  const petEmojis = { dog: "🐕", cat: "🐈", bird: "🦜", rabbit: "🐇", fish: "🐟", hamster: "🐹" };
  const petEmoji = petEmojis[data.pet_type] || "🐾";
  const symptomsText = Array.from(selectedSymptoms).map(s => {
    const found = allSymptoms.find(a => a.id === s);
    return found ? found.label : s;
  }).join(", ");

  let html = `
    <div class="results-intro">
      ${petEmoji} Diagnosis for <strong>${capitalize(data.pet_type)}</strong> based on:
      <em style="color:var(--text-soft);font-size:0.82rem;">${symptomsText}</em>
    </div>
  `;

  const ranks = ["🥇 Top Match", "🥈 2nd Likely", "🥉 3rd Likely"];
  const severityOrder = { Critical: 3, Moderate: 2, Mild: 1 };

  data.diagnoses.forEach((d, i) => {
    const isPrimary = i === 0;
    const barWidth = Math.min(100, Math.max(5, d.confidence));
    const matchedLabels = d.matched_symptoms.map(s => {
      const found = allSymptoms.find(a => a.id === s);
      return found ? found.label : s.replace(/_/g, " ");
    });

    html += `
      <div class="diagnosis-card ${isPrimary ? "primary" : ""}">
        <div class="diagnosis-header" onclick="toggleDiagBody(${i})">
          <span class="diagnosis-rank">${ranks[i] || `Match ${i + 1}`}</span>
          <span class="diagnosis-name">${d.disease}</span>
          <span class="sev-badge ${d.severity}">${d.severity}</span>
          <div class="diagnosis-conf">
            <div class="conf-label">${d.confidence}% match</div>
            <div class="conf-bar-wrap"><div class="conf-bar" style="width:${barWidth}%"></div></div>
          </div>
        </div>
        <div class="diagnosis-body" id="diag-body-${i}" style="${isPrimary ? '' : 'display:none;'}">
          <div class="diagnosis-desc">${d.description}</div>
          ${matchedLabels.length > 0 ? `
          <div class="matched-symptoms">
            <span class="matched-label">Matching symptoms:</span>
            ${matchedLabels.map(l => `<span class="matched-chip">✓ ${l}</span>`).join("")}
          </div>` : ""}
          <div class="suggestions-list">
            <div class="suggestions-label">💊 Recommended Actions</div>
            ${d.suggestions.map(s => `<div class="suggestion-item">${s}</div>`).join("")}
          </div>
        </div>
      </div>
    `;
  });

  // Emergency alert if top result is critical
  if (data.diagnoses[0] && data.diagnoses[0].severity === "Critical") {
    html = `
      <div style="background:#FEF2F2;border:2px solid #DC2626;border-radius:12px;padding:14px 18px;margin-bottom:1.2rem;display:flex;gap:10px;align-items:center;font-size:0.88rem;font-weight:700;color:#DC2626;">
        🚨 <span>High-severity condition detected. Please consult a veterinarian immediately!</span>
      </div>
    ` + html;
  }

  container.innerHTML = html;

  // Animate confidence bars
  setTimeout(() => {
    document.querySelectorAll(".conf-bar").forEach(bar => {
      const w = bar.style.width;
      bar.style.width = "0%";
      requestAnimationFrame(() => {
        bar.style.transition = "width 0.8s cubic-bezier(0.34,1.2,0.64,1)";
        bar.style.width = w;
      });
    });
  }, 100);
}

function toggleDiagBody(idx) {
  const body = document.getElementById(`diag-body-${idx}`);
  if (body) body.style.display = body.style.display === "none" ? "block" : "none";
}

// ─── CHATBOT ─────────────────────────────────────────────────────────
let chatOpen = true;

function toggleChat() {
  chatOpen = !chatOpen;
  const win = document.getElementById("chat-window");
  const notif = document.getElementById("chat-notif");
  if (chatOpen) {
    win.classList.remove("hidden");
    notif.classList.add("hidden");
  } else {
    win.classList.add("hidden");
  }
}

function sendQuick(text) {
  document.getElementById("chat-input").value = text;
  sendChat();
  // Remove quick buttons after first use
  const qb = document.getElementById("quick-btns");
  if (qb) qb.remove();
}

async function sendChat() {
  const input = document.getElementById("chat-input");
  const msg = input.value.trim();
  if (!msg) return;

  input.value = "";
  appendChatMsg(msg, "user");

  // Show typing indicator
  const typingId = appendTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg })
    });
    const data = await res.json();

    // Remove typing indicator
    removeTypingIndicator(typingId);
    appendChatMsg(data.response || "I'm not sure about that. Please try asking differently.", "bot");
  } catch (e) {
    removeTypingIndicator(typingId);
    appendChatMsg("Sorry, I'm having trouble connecting. Please try again!", "bot");
  }
}

function appendChatMsg(text, sender) {
  const messages = document.getElementById("chat-messages");
  const div = document.createElement("div");
  div.className = `chat-msg ${sender}`;
  div.innerHTML = `
    ${sender === "bot" ? '<span class="msg-avatar">🐾</span>' : ""}
    <div class="msg-bubble">${text}</div>
    ${sender === "user" ? '<span class="msg-avatar">👤</span>' : ""}
  `;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
}

function appendTypingIndicator() {
  const messages = document.getElementById("chat-messages");
  const id = "typing-" + Date.now();
  const div = document.createElement("div");
  div.id = id;
  div.className = "chat-msg bot msg-typing";
  div.innerHTML = `<span class="msg-avatar">🐾</span><div class="msg-bubble"><div class="typing-dots"><span></span><span></span><span></span></div></div>`;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ─── UTILS ───────────────────────────────────────────────────────────
function delay(ms) { return new Promise(r => setTimeout(r, ms)); }

function capitalize(str) { return str.charAt(0).toUpperCase() + str.slice(1); }

function shakeElement(el) {
  el.style.animation = "none";
  el.offsetHeight; // reflow
  el.style.animation = "shake 0.4s ease";
  el.addEventListener("animationend", () => el.style.animation = "", { once: true });
}

function showToast(msg) {
  const toast = document.createElement("div");
  toast.style.cssText = `
    position:fixed;bottom:100px;right:2rem;z-index:9999;
    background:var(--text-dark);color:white;
    border-radius:12px;padding:12px 20px;font-size:0.88rem;font-weight:700;
    box-shadow:0 8px 24px rgba(0,0,0,0.25);
    animation:toastIn 0.3s cubic-bezier(0.34,1.56,0.64,1);
    font-family:'Nunito',sans-serif;max-width:280px;
  `;
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

// ─── ADDITIONAL CSS ANIMATIONS ────────────────────────────────────────
const styleEl = document.createElement("style");
styleEl.textContent = `
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20% { transform: translateX(-8px); }
  40% { transform: translateX(8px); }
  60% { transform: translateX(-5px); }
  80% { transform: translateX(5px); }
}
@keyframes toastIn {
  from { opacity: 0; transform: translateY(20px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
`;
document.head.appendChild(styleEl);

// ─── SMOOTH SCROLL HEADER ─────────────────────────────────────────────
document.querySelectorAll('.header-nav a').forEach(link => {
  link.addEventListener('click', (e) => {
    const href = link.getAttribute('href');
    if (href.startsWith('#')) {
      e.preventDefault();
      document.querySelector(href)?.scrollIntoView({ behavior: 'smooth' });
    }
  });
});
