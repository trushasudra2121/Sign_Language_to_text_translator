// SignSpeak — Frontend JS
// Enhanced for continuous multi-sign detection

const $ = id => document.getElementById(id);

const handDot = $("handDot");
const handLabel = $("handLabel");
const detGesture = $("detGesture");
const detConf = $("detConf");
const detHands = $("detHands");
const gestureBadge = $("gestureBadge");
const badgeName = $("badgeName");
const badgeConf = $("badgeConf");
const sentenceText = $("sentenceText");
const currentWord = $("currentWord");
const editArea = $("editArea");
const emptyState = $("emptyState");
const wordChips = $("wordChips");
const statWords = $("statWords");
const statChars = $("statChars");
const statSigns = $("statSigns");
const toast = $("toast");
const themeToggle = $("themeToggle");
const themeIcon = $("themeIcon");
const themeLabel = $("themeLabel");

let prevSentence = "", lastCorrected = "", editMode = false, signCount = 0;
let lastAddedWord = ""; // Track last added word for animation purposes

function getPreferredTheme() {
  return document.documentElement.dataset.theme || "dark";
}

function syncThemeUI(theme) {
  const isLight = theme === "light";
  document.documentElement.dataset.theme = theme;
  themeToggle.setAttribute("aria-pressed", String(isLight));
  themeIcon.textContent = isLight ? "☀" : "☾";
  themeLabel.textContent = isLight ? "Light" : "Dark";
}

function setTheme(theme) {
  syncThemeUI(theme);
  localStorage.setItem("theme", theme);
}

syncThemeUI(getPreferredTheme());

function clearVisualState() {
  wordChips.innerHTML = "";
  signCount = 0;
  statSigns.textContent = 0;
  sentenceText.textContent = "";
  currentWord.textContent = "";
  editArea.value = "";
  detGesture.textContent = "—";
  detConf.textContent = "—";
  detHands.textContent = "0";
  handLabel.textContent = "No hand";
  handDot.className = "dot dot-gray";
  gestureBadge.style.display = "none";
  document.querySelectorAll(".gesture-pill").forEach(p => p.classList.remove("active"));
  statWords.textContent = 0;
  statChars.textContent = 0;
  emptyState.style.display = "flex";
  lastCorrected = "";
  prevSentence = "";
  lastAddedWord = "";
}

window.addEventListener("load", async () => {
  clearVisualState();
  try {
    await fetch("/clear", { method: "POST" });
  } catch (e) { }
});

themeToggle.addEventListener("click", () => {
  const nextTheme = getPreferredTheme() === "light" ? "dark" : "light";
  setTheme(nextTheme);
});

// ── Poll server ────────────────────────────────────────────────────────────
setInterval(async () => {
  if (editMode) return;
  try {
    const d = await (await fetch("/state")).json();
    updateUI(d);
  } catch (e) { }
}, 150); // Increased poll frequency for smoother updates

function updateUI(d) {
  const { gesture, confidence, sentence, current_word,
    hand_detected, num_hands, word_history,
    corrected, correcting } = d;

  // Hand indicator
  handDot.className = hand_detected ? "dot dot-active" : "dot dot-gray";
  handLabel.textContent = num_hands === 0 ? "No hand"
    : num_hands === 1 ? "1 hand detected" : "2 hands detected";
  detHands.textContent = num_hands;

  // Gesture badge + pill highlight
  if (gesture) {
    gestureBadge.style.display = "block";
    badgeName.textContent = gesture;
    badgeConf.textContent = confidence + "%";
    detGesture.textContent = gesture;
    detConf.textContent = confidence + "%";
    detGesture.style.color = "var(--accent2)";

    // Highlight active pill
    document.querySelectorAll(".gesture-pill").forEach(p => p.classList.remove("active"));
    const pill = document.getElementById("pill-" + gesture);
    if (pill) pill.classList.add("active");
  } else {
    gestureBadge.style.display = "none";
    detGesture.textContent = "—";
    detConf.textContent = "—";
    detGesture.style.color = "var(--text-muted)";
    document.querySelectorAll(".gesture-pill").forEach(p => p.classList.remove("active"));
  }

  // Word chips — update when new words committed (continuous appending)
  if (word_history && word_history.length > wordChips.children.length) {
    const newWord = word_history[word_history.length - 1];
    addChip(newWord);
    signCount++;
    statSigns.textContent = signCount;
    lastAddedWord = newWord;
  }

  // Sentence display — shows accumulated words
  sentenceText.textContent = sentence;
  currentWord.textContent = current_word ? " " + current_word : "";

  // Sync edit area
  if (document.activeElement !== editArea) {
    editArea.value = sentence;
  }

  // Empty state
  const hasContent = sentence.trim().length > 0 || current_word;
  emptyState.style.display = hasContent ? "none" : "flex";

  // Stats
  statWords.textContent = sentence.trim() ? sentence.trim().split(/\s+/).length : 0;
  statChars.textContent = sentence.length;
}

function addChip(word) {
  const chip = document.createElement("div");
  chip.className = "word-chip";
  chip.textContent = word;
  chip.style.animation = "slideUp 0.3s ease-out";
  wordChips.appendChild(chip);
  // Keep last 20 chips visible
  while (wordChips.children.length > 20) wordChips.removeChild(wordChips.firstChild);
}

// ── Buttons ────────────────────────────────────────────────────────────────
$("backspaceBtn").addEventListener("click", async () => {
  await fetch("/backspace", { method: "POST" });
  if (wordChips.lastChild) wordChips.removeChild(wordChips.lastChild);
});

$("clearBtn").addEventListener("click", async () => {
  await fetch("/clear", { method: "POST" });
  clearVisualState();
  showToast("Cleared ✓");
});

$("copyBtn").addEventListener("click", () => {
  const t = editArea.value.trim();
  if (!t) { showToast("Nothing to copy"); return; }
  navigator.clipboard.writeText(t).then(() => showToast("Copied! ✓"));
});

$("speakBtn").addEventListener("click", async () => {
  const t = editArea.value.trim();
  if (!t) { showToast("Nothing to speak"); return; }
  // Browser TTS
  const u = new SpeechSynthesisUtterance(t);
  u.rate = 0.9;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
  showToast("Speaking…");
});

// Edit sync
editArea.addEventListener("focus", () => editMode = true);
editArea.addEventListener("blur", () => editMode = false);
editArea.addEventListener("input", async () => {
  await fetch("/set_sentence", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: editArea.value })
  });
});

// Keyboard shortcuts
document.addEventListener("keydown", e => {
  if (document.activeElement === editArea) return;
  if (e.key === "Backspace") { e.preventDefault(); $("backspaceBtn").click(); }
  else if (e.key === "Delete") { e.preventDefault(); $("clearBtn").click(); }
});

// Toast
let toastTimer;
function showToast(msg) {
  toast.textContent = msg;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2200);
}
