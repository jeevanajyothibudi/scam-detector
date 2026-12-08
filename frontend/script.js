const messageInput = document.getElementById("message");
const analyzeBtn = document.getElementById("analyzeBtn");
const clearBtn = document.getElementById("clearBtn");
const resultDiv = document.getElementById("result");
const charCount = document.getElementById("charCount");

const totalScansEl = document.getElementById("totalScans");
const threatScansEl = document.getElementById("threatScans");
const safeScansEl = document.getElementById("safeScans");
const historyList = document.getElementById("historyList");
const historyCount = document.getElementById("historyCount");

let sessionScans = 0;
let threatScans = 0;
let safeScans = 0;
const recentScans = [];

messageInput.addEventListener("input", () => {
    charCount.textContent = `${messageInput.value.length} / 10000`;
});

clearBtn.addEventListener("click", clearScanner);
analyzeBtn.addEventListener("click", analyzeMessage);

messageInput.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        analyzeMessage();
    }
});

function clearScanner() {
    messageInput.value = "";
    charCount.textContent = "0 / 10000";
    resultDiv.replaceChildren();
    resultDiv.className = "";
    messageInput.focus();
}

function addTextElement(parent, tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = text;
    parent.appendChild(element);
    return element;
}

function verdictClass(verdict) {
    const value = String(verdict || "").toUpperCase();
    if (value.includes("LIKELY SCAM")) return "scam";
    if (value.includes("SUSPICIOUS")) return "suspicious";
    if (value.includes("INCONCLUSIVE") || value.includes("UNAVAILABLE")) return "inconclusive";
    if (value === "LOOKS SAFE") return "safe";
    return "inconclusive";
}

function prettyLabel(label) {
    const value = String(label || "unknown").toLowerCase();
    if (value === "skipped") return "SKIPPED";
    if (value === "unavailable") return "UNAVAILABLE";
    return value.toUpperCase();
}

function renderResult(data) {
    resultDiv.replaceChildren();

    const finalVerdict = String(data.final_verdict || "INCONCLUSIVE");
    const state = verdictClass(finalVerdict);
    resultDiv.className = `result-panel ${state}`;

    const top = document.createElement("div");
    top.className = "verdict-top";
    const verdictBlock = document.createElement("div");
    addTextElement(verdictBlock, "p", "eyebrow", "FINAL SECURITY ASSESSMENT");
    addTextElement(verdictBlock, "h2", "verdict-title", finalVerdict);
    top.appendChild(verdictBlock);
    addTextElement(top, "span", `verdict-pill ${state}`, state.replace("-", " ").toUpperCase());
    resultDiv.appendChild(top);

    let intro = "The analysis is incomplete. Treat this message cautiously and verify it through an official channel.";
    if (state === "scam") intro = "Strong scam indicators were detected. Do not follow the message's instructions.";
    if (state === "suspicious") intro = "This message contains warning signs. Verify it independently before taking action.";
    if (state === "safe") intro = "No warning signs were returned by the checks. This is not a guarantee that the message is safe.";
    addTextElement(resultDiv, "p", "result-intro", intro);

    const engines = document.createElement("div");
    engines.className = "engine-grid";

    const rulesCard = document.createElement("article");
    rulesCard.className = "engine-card rules-card";
    const rules = data.rules || {};
    addTextElement(rulesCard, "p", "engine-kicker", "01 / RULE ENGINE");
    addTextElement(rulesCard, "h3", "engine-result", `${Number(rules.score) || 0} risk points`);
    addTextElement(rulesCard, "p", "engine-description", `Rule verdict: ${rules.verdict || "Not provided"}`);

    const warningsWrap = document.createElement("div");
    warningsWrap.className = "signals-wrap";
    addTextElement(warningsWrap, "span", "mini-label", "DETECTED SIGNALS");
    const found = Array.isArray(rules.found) ? rules.found : [];
    if (found.length) {
        const chips = document.createElement("div");
        chips.className = "signal-chips";
        found.forEach(signal => addTextElement(chips, "span", "signal-chip", signal));
        warningsWrap.appendChild(chips);
    } else {
        addTextElement(warningsWrap, "p", "muted-copy", "No predefined signals matched.");
    }
    rulesCard.appendChild(warningsWrap);
    engines.appendChild(rulesCard);

    const aiCard = document.createElement("article");
    aiCard.className = "engine-card ai-card";
    const ai = data.ai || {};
    const aiLabel = String(ai.label || "unknown");
    addTextElement(aiCard, "p", "engine-kicker", "02 / GEMINI AI");
    addTextElement(aiCard, "h3", "engine-result", prettyLabel(aiLabel));
    let aiDescription = `AI classification: ${aiLabel}`;
    if (aiLabel.toLowerCase() === "skipped") aiDescription = "AI was skipped because the rule engine already identified a high-risk message.";
    if (aiLabel.toLowerCase() === "unavailable") aiDescription = "AI analysis could not be completed for this scan.";
    addTextElement(aiCard, "p", "engine-description", aiDescription);
    addTextElement(aiCard, "p", "ai-reason", ai.reason || "No explanation was returned.");
    engines.appendChild(aiCard);

    resultDiv.appendChild(engines);

    const safetyNote = document.createElement("div");
    safetyNote.className = "safety-note";
    addTextElement(safetyNote, "strong", "", "SAFETY REMINDER");
    addTextElement(safetyNote, "p", "", "Never share an OTP, password, UPI PIN or banking details. If a message claims to be from an organization, contact it using its official app or website.");
    resultDiv.appendChild(safetyNote);

    const actions = document.createElement("div");
    actions.className = "result-actions";
    const rescanBtn = document.createElement("button");
    rescanBtn.type = "button";
    rescanBtn.className = "secondary-button";
    rescanBtn.textContent = "SCAN ANOTHER MESSAGE";
    rescanBtn.addEventListener("click", clearScanner);
    actions.appendChild(rescanBtn);
    resultDiv.appendChild(actions);
}

function updateStats(data) {
    sessionScans += 1;
    const state = verdictClass(data.final_verdict);
    if (state === "scam" || state === "suspicious") threatScans += 1;
    if (state === "safe") safeScans += 1;

    totalScansEl.textContent = sessionScans;
    threatScansEl.textContent = threatScans;
    safeScansEl.textContent = safeScans;
}

function updateHistory(message, verdict) {
    recentScans.unshift({ message, verdict });
    if (recentScans.length > 5) recentScans.pop();

    historyList.replaceChildren();
    historyCount.textContent = `${recentScans.length} recent`;

    recentScans.forEach((scan) => {
        const item = document.createElement("article");
        item.className = "history-item";

        const copy = document.createElement("div");
        copy.className = "history-copy";
        addTextElement(copy, "p", "history-message", scan.message);
        addTextElement(copy, "span", "history-verdict", scan.verdict);
        item.appendChild(copy);

        const button = document.createElement("button");
        button.type = "button";
        button.className = "history-open";
        button.textContent = "LOAD";
        button.addEventListener("click", () => {
            messageInput.value = scan.message;
            charCount.textContent = `${scan.message.length} / 10000`;
            messageInput.focus();
        });
        item.appendChild(button);
        historyList.appendChild(item);
    });
}

async function analyzeMessage() {
    const message = messageInput.value.trim();

    if (!message) {
        resultDiv.replaceChildren();
        resultDiv.className = "result-panel error";
        addTextElement(resultDiv, "p", "", "Please enter a message before starting the scan.");
        messageInput.focus();
        return;
    }

    analyzeBtn.disabled = true;
    clearBtn.disabled = true;
    analyzeBtn.textContent = "ANALYZING...";
    resultDiv.replaceChildren();
    resultDiv.className = "result-panel loading";
    addTextElement(resultDiv, "p", "", "Analyzing message with the available detection engines...");

    try {
        const response = await fetch("/check", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: message })
        });

        if (!response.ok) {
            const detail = await response.text();
            throw new Error(`Server error (${response.status}): ${detail.slice(0, 180)}`);
        }

        const data = await response.json();
        if (!data || !data.rules || !data.ai || !data.final_verdict) {
            throw new Error("The server response did not contain the expected analysis fields.");
        }

        renderResult(data);
        updateStats(data);
        updateHistory(message, data.final_verdict);
    } catch (error) {
        console.error("ScamGuard scan failed:", error);
        resultDiv.replaceChildren();
        resultDiv.className = "result-panel error";
        addTextElement(resultDiv, "h2", "verdict-title", "SCAN FAILED");
        addTextElement(resultDiv, "p", "", "Could not complete the scan. Check that the FastAPI server is running, then try again.");
        addTextElement(resultDiv, "p", "muted-copy", error.message);
    } finally {
        analyzeBtn.disabled = false;
        clearBtn.disabled = false;
        analyzeBtn.innerHTML = '<span aria-hidden="true">⌕</span> INITIATE SCAN <span aria-hidden="true">→</span>';
    }
}
