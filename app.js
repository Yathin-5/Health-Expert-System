(() => {
  const streamInner = document.querySelector(".stream-inner");
  const streamContainer = document.getElementById("consultation-stream");
  const form = document.getElementById("symptom-form");
  const notesInput = document.getElementById("symptom-notes");
  const severitySelect = document.getElementById("severity-select");
  const triggerButtons = document.querySelectorAll(".symptom-trigger-btn");
  const newCheckBtn = document.querySelector(".btn-new-consult");

  let activeSymptomId = "fever";

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function scrollToBottom() {
    if (streamContainer) {
      streamContainer.scrollTo({ top: streamContainer.scrollHeight, behavior: "smooth" });
    }
  }

  function appendUserBubble(text) {
    const now = new Date();
    const time = now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    const article = document.createElement("article");
    article.className = "msg msg--user";
    article.innerHTML = `
      <div class="msg-avatar msg-avatar--user" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>
          <circle cx="12" cy="7" r="4"/>
        </svg>
      </div>
      <div class="msg-body">
        <div class="msg-meta">
          <span class="msg-author">Patient / Student Input</span>
          <span class="msg-time mono">${escapeHtml(time)}</span>
        </div>
        <div class="msg-bubble msg-bubble--user">
          <p>${escapeHtml(text)}</p>
        </div>
      </div>
    `;
    streamInner.appendChild(article);
    scrollToBottom();
  }

  function appendFollowupPrompt(data) {
    const article = document.createElement("article");
    article.className = "msg msg--expert";

    const normalHtml = data.normal_followups
      .map(
        (item) => `
          <label class="followup-option">
            <input type="checkbox" name="followup" value="${escapeHtml(item.id)}">
            <span>${escapeHtml(item.label)}</span>
          </label>
        `
      )
      .join("");

    const dangerHtml = data.dangerous_followups
      .map(
        (item) => `
          <label class="followup-option followup-option--danger">
            <input type="checkbox" name="followup" value="${escapeHtml(item.id)}">
            <span>${escapeHtml(item.label)}</span>
          </label>
        `
      )
      .join("");

    article.innerHTML = `
      <div class="msg-avatar msg-avatar--expert" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>
          <path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>
          <circle cx="20" cy="10" r="2"/>
        </svg>
      </div>
      <div class="msg-body">
        <div class="msg-meta">
          <span class="msg-author">MediRule Doctor Verification</span>
          <span class="msg-time mono">Follow-up Check · ${escapeHtml(data.label)}</span>
        </div>
        <div class="followup-card">
          <p class="followup-prompt">${escapeHtml(data.doctor_prompt)}</p>
          <div class="followup-group">
            <h3 class="followup-group-title">Common Accompanying Symptoms</h3>
            <div class="followup-options">${normalHtml}</div>
          </div>
          <div class="followup-group">
            <h3 class="followup-group-title followup-group-title--danger">Warning / Dangerous Symptoms (Check if any apply)</h3>
            <div class="followup-options">${dangerHtml}</div>
          </div>
          <div class="followup-actions">
            <button type="button" class="btn-submit js-verify-btn">Verify &amp; Get Advisory</button>
            <button type="button" class="btn-secondary js-only-btn">Only ${escapeHtml(data.label)} (No Other Symptoms)</button>
          </div>
        </div>
      </div>
    `;

    streamInner.appendChild(article);
    scrollToBottom();

    const verifyBtn = article.querySelector(".js-verify-btn");
    const onlyBtn = article.querySelector(".js-only-btn");

    verifyBtn.addEventListener("click", async () => {
      const checked = Array.from(article.querySelectorAll('input[name="followup"]:checked'));
      const ids = checked.map((el) => el.value);
      const labels = checked.map((el) => el.nextElementSibling.textContent.trim());
      const summary = labels.length
        ? `Selected with ${data.label}: ${labels.join(", ")}`
        : `Only ${data.label} (no other symptoms)`;
      appendUserBubble(summary);
      await submitAdvisory(data.symptom_id, ids);
    });

    onlyBtn.addEventListener("click", async () => {
      appendUserBubble(`Only ${data.label} — no other accompanying or dangerous symptoms.`);
      await submitAdvisory(data.symptom_id, []);
    });
  }

  function appendAdvisoryResult(result) {
    const triageClass =
      result.triage_level === "urgent"
        ? "triage-banner--urgent"
        : result.triage_level === "caution"
        ? "triage-banner--caution"
        : "triage-banner--routine";

    const panelClass =
      result.triage_level === "urgent" ? "advisory-panel advisory-panel--urgent" : "advisory-panel";

    const considerationsHtml = (result.considerations || [])
      .map(
        (c) => `
          <div class="consideration-item">
            <div class="consideration-top">
              <span class="consideration-name">${escapeHtml(c.name)}</span>
              <span class="consideration-score mono">Weight ${escapeHtml(c.weight)}</span>
            </div>
            <p class="consideration-note">${escapeHtml(c.note)}</p>
          </div>
        `
      )
      .join("");

    const dosHtml = (result.dos || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
    const dontsHtml = (result.donts || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");

    const traceRowsHtml = (result.rule_trace || [])
      .map((row) => {
        const statusClass = row.outcome.includes("RED FLAG")
          ? "trace-status--caution"
          : row.outcome.includes("Cleared")
          ? "trace-status--pass"
          : "trace-status--match";
        return `
          <tr>
            <td class="mono">${escapeHtml(row.rule_id)}</td>
            <td><code>${escapeHtml(row.antecedent)}</code></td>
            <td><span class="trace-status ${statusClass}">${escapeHtml(row.outcome)}</span></td>
            <td class="mono">${escapeHtml(row.weight)}</td>
          </tr>
        `;
      })
      .join("");

    const article = document.createElement("article");
    article.className = "msg msg--expert";
    article.innerHTML = `
      <div class="msg-avatar msg-avatar--expert" aria-hidden="true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>
          <path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>
          <circle cx="20" cy="10" r="2"/>
        </svg>
      </div>
      <div class="msg-body">
        <div class="msg-meta">
          <span class="msg-author">MediRule Expert System</span>
          <span class="msg-time mono">FastAPI Rule Engine · ${escapeHtml(result.symptom_label)}</span>
        </div>
        <div class="${panelClass}">
          <div class="triage-banner ${triageClass}">
            <div class="triage-status">
              <span>${escapeHtml(result.triage_title)}</span>
            </div>
            <span class="confidence-pill mono">${escapeHtml(result.match_score)}</span>
          </div>

          <div class="advisory-section">
            <h2 class="advisory-heading">Advisory Assessment</h2>
            <p class="advisory-text">${escapeHtml(result.assessment)}</p>
          </div>

          <div class="advisory-section">
            <h2 class="advisory-heading">Rule-Matched Considerations</h2>
            <div class="consideration-list">${considerationsHtml}</div>
          </div>

          <div class="advisory-columns">
            <div class="advisory-col">
              <h2 class="advisory-heading">What to Do</h2>
              <ul class="guidance-list">${dosHtml}</ul>
            </div>
            <div class="advisory-col advisory-col--alert">
              <h2 class="advisory-heading">What to Avoid &amp; Watch For</h2>
              <ul class="guidance-list">${dontsHtml}</ul>
            </div>
          </div>

          <details class="rule-trace" open>
            <summary class="rule-trace-summary">
              <span class="rule-trace-title">Inference Rule Trace (Forward Chaining)</span>
              <span class="rule-trace-hint mono">${result.rule_trace.length} rules evaluated</span>
            </summary>
            <div class="rule-trace-body">
              <table class="trace-table">
                <thead>
                  <tr>
                    <th scope="col">Rule ID</th>
                    <th scope="col">Condition Antecedent</th>
                    <th scope="col">Outcome</th>
                    <th scope="col">Weight</th>
                  </tr>
                </thead>
                <tbody>${traceRowsHtml}</tbody>
              </table>
            </div>
          </details>
        </div>
      </div>
    `;
    streamInner.appendChild(article);
    scrollToBottom();
  }

  async function startSymptomCheck(symptomId, label) {
    activeSymptomId = symptomId;
    triggerButtons.forEach((btn) => {
      btn.classList.toggle("is-selected", btn.dataset.symptom === symptomId);
    });

    appendUserBubble(`I am experiencing ${label}.`);

    try {
      const res = await fetch(`/api/followups/${encodeURIComponent(symptomId)}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      appendFollowupPrompt(data);
    } catch (err) {
      appendUserBubble("Could not reach FastAPI backend (/api/followups). Make sure uvicorn is running.");
    }
  }

  async function submitAdvisory(symptomId, followups) {
    try {
      const res = await fetch("/api/advise", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          symptom_id: symptomId,
          followups,
          severity: severitySelect ? severitySelect.value : "moderate",
          notes: notesInput ? notesInput.value : "",
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      appendAdvisoryResult(data);
      if (notesInput) notesInput.value = "";
    } catch (err) {
      appendUserBubble("Could not reach FastAPI backend (/api/advise). Make sure uvicorn is running.");
    }
  }

  triggerButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      startSymptomCheck(btn.dataset.symptom, btn.textContent.trim());
    });
  });

  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = notesInput ? notesInput.value.trim() : "";
      if (text) {
        appendUserBubble(text);
      }
      await submitAdvisory(activeSymptomId, []);
    });
  }

  if (newCheckBtn) {
    newCheckBtn.addEventListener("click", () => {
      if (notesInput) notesInput.focus();
    });
  }
})();
