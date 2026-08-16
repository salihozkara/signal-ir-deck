const I18N = {
  tr: {
    tagline: "IR CONTROL DECK",
    volume: "SES",
    link: "BAĞLANTI",
    arduino: "Arduino",
    port: "COM port",
    connect: "Bağlan",
    disconnect: "Kes",
    disconnected: "Bağlı değil",
    connected: "Canlı bağlantı",
    autoConnect: "Portu hatırla ve otomatik bağlan",
    startWithWindows: "Cihaz ile başlat",
    capture: "YAKALA",
    lastSignal: "Son sinyal",
    learn: "Tuş öğren",
    map: "HARİTA",
    mappings: "Kumanda haritası",
    search: "Haritada ara",
    add: "Tuş eşle",
    live: "CANLI",
    feed: "Sinyal günlüğü",
    clear: "Temizle",
    learnTitle: "Kumandayı yönelt",
    learnBody: "Herhangi bir tuşa bas. SIGNAL IR kodunu kilitler.",
    cancel: "Vazgeç",
    name: "Ad",
    captureBtn: "Yakala",
    enabled: "Aktif",
    delete: "Sil",
    save: "Kaydet",
    shutdownTitle: "Bilgisayar kapatılsın mı?",
    shutdownBody: "Windows 5 saniye içinde kapanacak.",
    shutdown: "Kapat",
    empty: "Henüz eşleme yok. Kumandadan bir tuş öğren.",
    press: "BASIŞ",
    hold: "TUTMA",
    release: "BIRAKMA",
    none: "Yok",
    task: "Görev",
    keys: "Klavye",
    app: "Uygulama",
    script: "Python",
    record: "Kaydet",
    test: "Dene",
    editTitle: "Tuşu düzenle",
    addTitle: "Yeni tuş",
    waiting: "Tuşları bas...",
    welcome: "SIGNAL hazır. Arduino'yu bağla, kumandayı haritala.",
    device: "Ses cihazı",
    output: "ÇIKIŞ",
    input: "MİK",
    cycleDevice: "Sıradakine geç",
    captureHint: "Kumandadan bir tuşa bas",
    addAction: "Görev ekle",
    removeAction: "Kaldır",
    addCode: "Tuş ekle",
    irCodes: "Kumanda tuşları",
    emptyCode: "Tuşu yakala",
    notes: "Görev notu",
    notesHint: "Bu eşleme hakkında kısa not",
    codeNote: "Tuş notu",
    codeNoteHint: "Örn. TV · OK",
    pressHint: "Kumandaya ilk basınca",
    holdHint: "Basılı tutunca",
    releaseHint: "Tuşu bırakınca",
    keyMode: "Tuş davranışı",
    keyModeTap: "Bir kez tıkla",
    keyModeRepeat: "Arka arkaya tıkla",
    keyModeHold: "Basılı tut",
    keyModeHintTap: "Bu olayda tuş bir kez basılır ve bırakılır.",
    keyModeHintRepeat: "Kumanda basılı kaldıkça tuş arka arkaya tıklanır.",
    keyModeHintHold: "Tuş basılı kalır; kumandayı bırakınca kalkar.",
    keyModeShortTap: "tık",
    keyModeShortRepeat: "tekrar",
    keyModeShortHold: "tut",
  },
  en: {
    tagline: "IR CONTROL DECK",
    volume: "VOL",
    link: "LINK",
    arduino: "Arduino",
    port: "COM port",
    connect: "Connect",
    disconnect: "Disconnect",
    disconnected: "Not linked",
    connected: "Live link",
    autoConnect: "Remember port and auto-connect",
    startWithWindows: "Start with Windows",
    capture: "CAPTURE",
    lastSignal: "Last signal",
    learn: "Learn a button",
    map: "MAP",
    mappings: "Remote map",
    search: "Search mappings",
    add: "Map button",
    live: "LIVE",
    feed: "Signal log",
    clear: "Clear",
    learnTitle: "Point the remote",
    learnBody: "Press any button. SIGNAL will lock the IR code.",
    cancel: "Cancel",
    name: "Name",
    captureBtn: "Capture",
    enabled: "Enabled",
    delete: "Delete",
    save: "Save",
    shutdownTitle: "Shutdown computer?",
    shutdownBody: "Windows will power off in 5 seconds.",
    shutdown: "Shutdown",
    empty: "No mappings yet. Learn a button from your remote.",
    press: "PRESS",
    hold: "HOLD",
    release: "RELEASE",
    none: "None",
    task: "Task",
    keys: "Keys",
    app: "App",
    script: "Python",
    record: "Record",
    test: "Test",
    editTitle: "Edit button",
    addTitle: "Map button",
    waiting: "Press keys...",
    welcome: "SIGNAL is ready. Link Arduino, then map the remote.",
    device: "Audio device",
    output: "OUT",
    input: "MIC",
    cycleDevice: "Cycle to next",
    captureHint: "Press a button on the remote",
    addAction: "Add action",
    removeAction: "Remove",
    addCode: "Add button",
    irCodes: "Remote buttons",
    emptyCode: "Capture a button",
    notes: "Task note",
    notesHint: "Short note about this mapping",
    codeNote: "Button note",
    codeNoteHint: "e.g. TV · OK",
    pressHint: "On first press",
    holdHint: "While held",
    releaseHint: "When released",
    keyMode: "Key behavior",
    keyModeTap: "Tap once",
    keyModeRepeat: "Repeat taps",
    keyModeHold: "Hold down",
    keyModeHintTap: "The key is pressed and released once for this event.",
    keyModeHintRepeat: "The key is tapped repeatedly while the remote is held.",
    keyModeHintHold: "The key stays down until you release the remote.",
    keyModeShortTap: "tap",
    keyModeShortRepeat: "repeat",
    keyModeShortHold: "hold",
  },
};

const state = {
  lang: "tr",
  catalog: { categories: [], tasks: [] },
  apps: [],
  snapshot: {
    connected: false,
    port: null,
    ports: [],
    learning: false,
    last_code: null,
    settings: {},
    volume: {},
    buttons: [],
  },
  query: "",
  editing: null,
  pendingShutdown: null,
  recordingSlot: null,
  recordedKeys: [],
  capturingCodeInput: null,
};

const $ = (id) => document.getElementById(id);

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function applyI18n() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-lang]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === state.lang);
  });
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || res.statusText);
  }
  return data;
}

function logLine(message, level = "info") {
  const item = document.createElement("li");
  item.className = level;
  const time = document.createElement("time");
  time.textContent = new Date().toLocaleTimeString();
  item.append(time, document.createTextNode(message));
  $("feed").prepend(item);
  while ($("feed").children.length > 200) {
    $("feed").lastChild.remove();
  }
}

function setSnapshot(next) {
  state.snapshot = next;
  if (next.settings && next.settings.language) {
    state.lang = next.settings.language;
  }
  render();
}

function render() {
  applyI18n();
  const snap = state.snapshot;
  const connected = Boolean(snap.connected);
  $("brandLed").classList.toggle("live", connected);
  $("connectBtn").textContent = connected ? t("disconnect") : t("connect");
  $("connectionStatus").textContent = connected
    ? `${t("connected")} · ${snap.port || ""}`
    : t("disconnected");
  $("connectionStatus").className = `status-line ${connected ? "ok" : ""}`;
  $("portSelect").innerHTML = (snap.ports || [])
    .map((port) => {
      const selected = (snap.port || snap.settings.last_port) === port.device ? "selected" : "";
      return `<option value="${port.device}" ${selected}>${port.device} — ${port.description}</option>`;
    })
    .join("");
  $("autoConnect").checked = Boolean(snap.settings.auto_connect);
  $("startWithWindows").checked = Boolean(snap.settings.start_with_windows);
  $("lastCode").textContent = snap.last_code || "————";
  $("learnOverlay").classList.toggle("hidden", !snap.learning);
  renderVolume(snap.volume || {});
  renderAudio(snap.audio || {});
  renderKeys(snap.buttons || []);
}

function renderVolume(volume) {
  const fill = $("volumeFill");
  const value = $("volumeValue");
  $("volumeChip").classList.toggle("muted", Boolean(volume.muted));
  if (!volume.available || volume.level == null) {
    fill.style.width = "0%";
    value.textContent = "--";
    return;
  }
  const pct = Math.round(volume.level * 100);
  fill.style.width = `${pct}%`;
  value.textContent = volume.muted ? "MUTE" : `${pct}%`;
}

function renderAudio(audio) {
  const output = (audio.output && audio.output.name) || "—";
  const input = (audio.input && audio.input.name) || "—";
  $("outputName").textContent = output;
  $("inputName").textContent = input + (audio.mic_muted ? " · MUTE" : "");
  $("routeChip").classList.toggle("muted", Boolean(audio.mic_muted));
}

function taskLabel(id) {
  const found = state.catalog.tasks.find((item) => item.id === id);
  return found ? found[state.lang] || found.en : id;
}

function buttonBindings(btn) {
  if (!btn) return [];
  const raw = btn.ir_codes || (btn.ir_code ? [btn.ir_code] : []);
  return raw
    .map((item) => {
      if (!item) return null;
      if (typeof item === "string") return { code: item, note: "" };
      const code = item.code || item.ir_code || "";
      return code ? { code, note: item.note || "" } : null;
    })
    .filter(Boolean);
}

function buttonCodes(btn) {
  return buttonBindings(btn).map((item) => item.code);
}

function renderKeys(buttons) {
  const q = state.query.trim().toLowerCase();
  const filtered = buttons.filter((btn) => {
    const blob = `${btn.name} ${buttonBindings(btn).map((item) => `${item.code} ${item.note}`).join(" ")} ${btn.description || ""} ${btn.summary || ""}`.toLowerCase();
    return !q || blob.includes(q);
  });
  if (!filtered.length) {
    $("keyGrid").innerHTML = `<div class="empty">${t("empty")}</div>`;
    return;
  }
  $("keyGrid").innerHTML = filtered
    .map((btn) => {
      const bindings = buttonBindings(btn);
      const codes = bindings.map((item) => item.code);
      const summary = [
        describeActions(btn.on_press),
        describeActions(btn.on_hold, "hold "),
        describeActions(btn.on_release, "up "),
      ]
        .filter(Boolean)
        .join(" · ");
      return `
        <article class="key ${btn.enabled ? "" : "off"}" data-code="${escapeHtml(codes[0] || "")}" data-codes="${escapeHtml(codes.join(" "))}">
          <div class="code-pills">${bindings.map((item) => `<span class="pill" title="${escapeHtml(item.code)}">${escapeHtml(item.note || item.code)}</span>`).join("") || `<span class="pill dim">—</span>`}</div>
          <h3>${escapeHtml(btn.name)}</h3>
          ${btn.description ? `<p class="note">${escapeHtml(btn.description)}</p>` : ""}
          <div class="summary">${escapeHtml(summary || "—")}</div>
          <div class="key-actions">
            <button class="tiny-btn" data-test="${escapeHtml(codes[0] || "")}">${t("test")}</button>
          </div>
        </article>`;
    })
    .join("");
}

function asActionList(payload) {
  if (!payload) return [];
  return (Array.isArray(payload) ? payload : [payload]).filter(Boolean);
}

function asActions(payload) {
  const actions = asActionList(payload).map(actionFromPayload);
  return actions.length ? actions : [emptyAction()];
}

function describeActions(payload, prefix = "") {
  const text = asActionList(payload).map(describeAction).filter(Boolean).join(" + ");
  return text ? prefix + text : "";
}

function describeAction(action) {
  if (!action) return "";
  let label = "";
  if (action.type === "task") label = taskLabel(action.task);
  else if (action.type === "keys") label = (action.keys || []).join("+");
  else if (action.type === "app") label = (action.path || "app").split(/\\|\//).pop();
  else if (action.type === "script") label = "Python";
  else if (action.type === "device") {
    const kind = action.kind === "input" ? t("input") : t("output");
    if (!action.device_id) return `${kind} · ${t("cycleDevice")}`;
    const list = action.kind === "input"
      ? (state.snapshot.audio && state.snapshot.audio.inputs) || []
      : (state.snapshot.audio && state.snapshot.audio.outputs) || [];
    const found = list.find((item) => item.id === action.device_id);
    return found ? found.name : kind;
  } else {
    label = action.type;
  }
  if (action.key_mode === "hold") return `${label} · ${t("keyModeShortHold")}`;
  if (action.key_mode === "repeat") return `${label} · ${t("keyModeShortRepeat")}`;
  return label;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function flashCode(code) {
  $("lastCode").textContent = code || "————";
  $("lastCode").parentElement.classList.remove("flash");
  void $("lastCode").parentElement.offsetWidth;
  $("lastCode").parentElement.classList.add("flash");
  document.querySelector(".scope").classList.add("hot");
  setTimeout(() => document.querySelector(".scope").classList.remove("hot"), 500);
  const tile = document.querySelector(`[data-codes~="${code}"]`);
  if (tile) {
    tile.classList.add("fire");
    setTimeout(() => tile.classList.remove("fire"), 420);
  }
}

function emptyAction() {
  return { type: "none", task: "", keys: [], path: "", args: [], admin: false, code: "", kind: "output", device_id: "", key_mode: "" };
}

function actionFromPayload(payload) {
  return payload ? { ...emptyAction(), ...payload } : emptyAction();
}

function renderEditor() {
  const button = state.editing;
  $("editorKicker").textContent = t("map");
  $("editorTitle").textContent = button._existing ? t("editTitle") : t("addTitle");
  $("fieldName").value = button.name || "";
  $("fieldNotes").value = button.description || "";
  $("fieldEnabled").checked = button.enabled !== false;
  $("deleteBtn").classList.toggle("hidden", !button._existing);
  renderCodeSlots(button.ir_codes || []);
  $("eventEditors").innerHTML = ["press", "hold", "release"]
    .map((event) => eventEditorHtml(event, button["on_" + event] || [emptyAction()]))
    .join("");
  $("eventEditors").querySelectorAll("[data-event]").forEach((card) => {
    const actions = button["on_" + card.dataset.event] || [emptyAction()];
    card.querySelectorAll("[data-role='action-slot']").forEach((slot, index) => {
      fillActionSlot(slot, actions[index] || emptyAction());
    });
  });
}

function codeSlotHtml(binding, index) {
  const code = (binding && binding.code) || "";
  const note = (binding && binding.note) || "";
  return `
    <div class="code-slot ${code ? "" : "empty"}" data-role="code-slot" data-code="${escapeHtml(code)}">
      <div class="code-chip">
        <span class="code-index">${index + 1}</span>
        <span class="code-value" data-role="ir-code">${escapeHtml(code || t("emptyCode"))}</span>
      </div>
      <input data-role="code-note" maxlength="80" value="${escapeHtml(note)}" placeholder="${t("codeNoteHint")}" />
      <button type="button" class="ghost-btn slim" data-role="capture-code">${t("captureBtn")}</button>
      <button type="button" class="icon-btn" data-role="remove-code" title="${t("removeAction")}">✕</button>
    </div>`;
}

function renderCodeSlots(bindings) {
  const list = Array.isArray(bindings) && bindings.length ? bindings : [{ code: "", note: "" }];
  $("codeList").innerHTML = list.map((item, index) => codeSlotHtml(normalizeBinding(item), index)).join("");
}

function normalizeBinding(item) {
  if (!item) return { code: "", note: "" };
  if (typeof item === "string") return { code: item, note: "" };
  return { code: item.code || item.ir_code || "", note: item.note || "" };
}

function reindexCodeSlots() {
  $("codeList").querySelectorAll("[data-role='code-slot']").forEach((slot, index) => {
    const badge = slot.querySelector(".code-index");
    if (badge) badge.textContent = String(index + 1);
  });
}

function readIrCodes() {
  return [...$("codeList").querySelectorAll("[data-role='code-slot']")]
    .map((slot) => ({
      code: (slot.dataset.code || "").trim().toUpperCase(),
      note: (slot.querySelector("[data-role='code-note']")?.value || "").trim(),
    }))
    .filter((item) => item.code);
}

function applyLearnedCode(code) {
  if (!state.editing || !code) return;
  const slots = [...$("codeList").querySelectorAll("[data-role='code-slot']")];
  const capturing = state.capturingCodeInput && state.capturingCodeInput.isConnected
    ? state.capturingCodeInput
    : null;
  const target = capturing || slots.find((slot) => !slot.dataset.code);
  if (!target) return;
  target.dataset.code = code;
  target.classList.remove("empty");
  const label = target.querySelector("[data-role='ir-code']");
  if (label) label.textContent = code;
  state.capturingCodeInput = null;
  slots.forEach((slot) => slot.classList.remove("listening"));
}

async function startCodeCapture(slot) {
  if (!slot) return;
  $("codeList").querySelectorAll("[data-role='code-slot']").forEach((item) => item.classList.remove("listening"));
  slot.classList.add("listening");
  state.capturingCodeInput = slot;
  try {
    await api("/api/learn/start", { method: "POST" });
  } catch (err) {
    slot.classList.remove("listening");
    if (state.capturingCodeInput === slot) state.capturingCodeInput = null;
    logLine(err.message, "error");
  }
}

function eventEditorHtml(event, actions) {
  const slots = (actions && actions.length ? actions : [emptyAction()])
    .map((action) => actionSlotHtml(action))
    .join("");
  return `
    <section class="event-card" data-event="${event}">
      <div class="event-head">
        <div>
          <h4>${t(event)}</h4>
          <p class="event-hint">${t(`${event}Hint`)}</p>
        </div>
        <button type="button" class="ghost-btn slim" data-role="add-action">${t("addAction")}</button>
      </div>
      <div class="action-list" data-role="action-list">${slots}</div>
    </section>`;
}

function actionSlotHtml(action) {
  const categories = state.catalog.categories
    .map((cat) => `<option value="${cat.id}">${cat[state.lang] || cat.en}</option>`)
    .join("");
  return `
    <div class="action-slot" data-role="action-slot">
      <div class="row">
        <select data-role="type">
          <option value="none">${t("none")}</option>
          <option value="task">${t("task")}</option>
          <option value="device">${t("device")}</option>
          <option value="keys">${t("keys")}</option>
          <option value="app">${t("app")}</option>
          <option value="script">${t("script")}</option>
        </select>
        <select data-role="category">${categories}</select>
        <button type="button" class="icon-btn" data-role="remove-action" title="${t("removeAction")}">✕</button>
      </div>
      <select data-role="task"></select>
      <div class="row" data-role="device-row">
        <select data-role="kind">
          <option value="output">${t("output")}</option>
          <option value="input">${t("input")}</option>
        </select>
        <select data-role="device">${deviceOptions(action.kind || "output", action.device_id || "")}</select>
      </div>
      <div class="row" data-role="keys-row">
        <input data-role="keys" class="mono" placeholder="ctrl+shift+s" value="${escapeHtml((action.keys || []).join("+"))}" />
        <button type="button" class="ghost-btn slim" data-role="record">${t("record")}</button>
      </div>
      <div class="key-mode-row" data-role="key-mode-row">
        <span class="field-label">${t("keyMode")}</span>
        <select data-role="key-mode">
          <option value="tap">${t("keyModeTap")}</option>
          <option value="repeat">${t("keyModeRepeat")}</option>
          <option value="hold">${t("keyModeHold")}</option>
        </select>
        <p class="hint" data-role="key-mode-hint"></p>
      </div>
      <input data-role="path" list="appList" placeholder="notepad.exe" value="${escapeHtml(action.path || "")}" />
      <textarea data-role="code" placeholder="print('hello')">${escapeHtml(action.code || "")}</textarea>
    </div>`;
}

function deviceOptions(kind, selectedId) {
  const list = kind === "input"
    ? (state.snapshot.audio && state.snapshot.audio.inputs) || []
    : (state.snapshot.audio && state.snapshot.audio.outputs) || [];
  const cycle = `<option value="">${t("cycleDevice")}</option>`;
  const rest = list
    .map((item) => `<option value="${escapeHtml(item.id)}" ${item.id === selectedId ? "selected" : ""}>${escapeHtml(item.name)}</option>`)
    .join("");
  return cycle + rest;
}

function fillActionSlot(slot, action) {
  slot.querySelector('[data-role="type"]').value = action.type || "none";
  const task = state.catalog.tasks.find((item) => item.id === action.task);
  if (task) slot.querySelector('[data-role="category"]').value = task.category;
  if (action.kind) slot.querySelector('[data-role="kind"]').value = action.kind;
  syncEventFields(slot);
  if (action.task) slot.querySelector('[data-role="task"]').value = action.task;
  if (action.type === "device") {
    slot.querySelector('[data-role="device"]').innerHTML = deviceOptions(action.kind || "output", action.device_id || "");
  }
  const modeSelect = slot.querySelector('[data-role="key-mode"]');
  if (modeSelect) {
    modeSelect.value = inferredKeyMode(action, slotEventName(slot));
  }
  updateKeyModeRow(slot);
}

function catalogTask(id) {
  return (state.catalog.tasks || []).find((item) => item.id === id) || null;
}

function slotEventName(slot) {
  return (slot.closest("[data-event]") && slot.closest("[data-event]").dataset.event) || "press";
}

function supportsKeyMode(type, taskId) {
  if (type === "keys") return true;
  if (type !== "task") return false;
  const task = catalogTask(taskId);
  if (!task) return Boolean(taskId) && !String(taskId).startsWith("open:");
  if (["volume", "devices", "programs"].includes(task.category)) return false;
  if (task.category === "system" && ["lock", "sleep", "shutdown", "monitor_off", "brightness_up", "brightness_down"].includes(task.id)) {
    return false;
  }
  return true;
}

function suggestedKeyMode(type, taskId, eventName) {
  const task = catalogTask(taskId);
  if (task && task.default_key_mode) return task.default_key_mode;
  if (eventName === "hold") return "repeat";
  if (task && task.repeatable) return "repeat";
  return "tap";
}

function inferredKeyMode(action, eventName) {
  if (action.key_mode) return action.key_mode;
  const task = catalogTask(action.task);
  if (task && task.repeatable) return "repeat";
  if (action.type === "keys" && (action.keys || []).length === 1) {
    const named = catalogTask(action.keys[0]);
    if (named && named.repeatable) return "repeat";
  }
  if (eventName === "hold") return "repeat";
  return "tap";
}

function updateKeyModeRow(slot) {
  const row = slot.querySelector('[data-role="key-mode-row"]');
  if (!row) return;
  const type = slot.querySelector('[data-role="type"]').value;
  const taskId = (slot.querySelector('[data-role="task"]') || {}).value || "";
  const eventName = slotEventName(slot);
  const visible = eventName !== "release" && supportsKeyMode(type, taskId);
  row.style.display = visible ? "" : "none";
  const hint = slot.querySelector('[data-role="key-mode-hint"]');
  const mode = (slot.querySelector('[data-role="key-mode"]') || {}).value || "tap";
  if (hint) {
    hint.textContent = t(mode === "hold" ? "keyModeHintHold" : mode === "repeat" ? "keyModeHintRepeat" : "keyModeHintTap");
  }
}

function syncEventFields(card) {
  const type = card.querySelector('[data-role="type"]').value;
  const category = card.querySelector('[data-role="category"]').value;
  const taskSelect = card.querySelector('[data-role="task"]');
  const previousTask = taskSelect.value;
  const tasks = state.catalog.tasks.filter((item) => item.category === category);
  taskSelect.innerHTML = tasks
    .map((item) => `<option value="${item.id}">${item[state.lang] || item.en}</option>`)
    .join("");
  if ([...taskSelect.options].some((item) => item.value === previousTask)) {
    taskSelect.value = previousTask;
  }
  const show = {
    category: type === "task",
    task: type === "task",
    "device-row": type === "device",
    "keys-row": type === "keys",
    path: type === "app",
    code: type === "script",
  };
  Object.entries(show).forEach(([role, visible]) => {
    const el = card.querySelector(`[data-role="${role}"]`);
    if (el) el.style.display = visible ? "" : "none";
  });
  updateKeyModeRow(card);
}

function readAction(card) {
  const type = card.querySelector('[data-role="type"]').value;
  if (type === "none") return null;
  const eventName = slotEventName(card);
  const keyMode = (card.querySelector('[data-role="key-mode"]') || {}).value || "";
  const withMode = (payload) => {
    if (eventName !== "release" && supportsKeyMode(type, payload.task || "") && keyMode) {
      payload.key_mode = keyMode;
    }
    return payload;
  };
  if (type === "task") {
    return withMode({ type: "task", task: card.querySelector('[data-role="task"]').value });
  }
  if (type === "device") {
    return {
      type: "device",
      kind: card.querySelector('[data-role="kind"]').value || "output",
      device_id: card.querySelector('[data-role="device"]').value || "",
    };
  }
  if (type === "keys") {
    const keys = card
      .querySelector('[data-role="keys"]')
      .value.split("+")
      .map((part) => part.trim().toLowerCase())
      .filter(Boolean);
    return withMode({ type: "keys", keys });
  }
  if (type === "app") {
    return { type: "app", path: card.querySelector('[data-role="path"]').value, args: [], admin: false };
  }
  return { type: "script", code: card.querySelector('[data-role="code"]').value };
}

function openEditor(button) {
  const codes = buttonCodes(button);
  const bindings = buttonBindings(button);
  state.editing = {
    _existing: Boolean(button && codes[0] && state.snapshot.buttons.some((item) => buttonCodes(item)[0] === codes[0])),
    ir_code: codes[0] || "",
    ir_codes: bindings.length ? bindings : [{ code: state.snapshot.last_code || "", note: "" }],
    name: button?.name || "",
    description: button?.description || "",
    enabled: button?.enabled !== false,
    on_press: asActions(button?.on_press),
    on_hold: asActions(button?.on_hold),
    on_release: asActions(button?.on_release),
  };
  $("editorOverlay").classList.remove("hidden");
  renderEditor();
}

function closeEditor() {
  $("editorOverlay").classList.add("hidden");
  state.editing = null;
  state.capturingCodeInput = null;
  stopRecording();
}

function keyName(event) {
  const map = {
    Control: "ctrl",
    Shift: "shift",
    Alt: "alt",
    Meta: "win",
    " ": "space",
    Escape: "esc",
    ArrowUp: "up",
    ArrowDown: "down",
    ArrowLeft: "left",
    ArrowRight: "right",
    Backspace: "backspace",
    Delete: "delete",
    Enter: "enter",
    Tab: "tab",
  };
  if (map[event.key]) return map[event.key];
  if (/^f\d+$/i.test(event.key)) return event.key.toLowerCase();
  if (event.key.length === 1) return event.key.toLowerCase();
  return event.code.replace("Key", "").toLowerCase();
}

function stopRecording() {
  state.recordingSlot = null;
  state.recordedKeys = [];
}

async function connectToggle() {
  if (state.snapshot.connected) {
    setSnapshot(await api("/api/disconnect", { method: "POST" }));
    return;
  }
  const port = $("portSelect").value;
  if (!port) return;
  setSnapshot(await api("/api/connect", { method: "POST", body: JSON.stringify({ port }) }));
}

function connectSocket() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onmessage = (event) => {
    const payload = JSON.parse(event.data);
    if (payload.type === "state") {
      const { type, ...rest } = payload;
      setSnapshot(rest);
    } else if (payload.type === "log") {
      logLine(payload.message, payload.level);
    } else if (payload.type === "ir") {
      state.snapshot.last_code = payload.code;
      $("lastCode").textContent = payload.code;
      flashCode(payload.code);
      if (state.editing && payload.event === "learn") {
        applyLearnedCode(payload.code);
      }
    } else if (payload.type === "learned") {
      flashCode(payload.code);
    } else if (payload.type === "volume") {
      renderVolume(payload);
    } else if (payload.type === "audio") {
      state.snapshot.audio = payload.audio;
      renderAudio(payload.audio);
    } else if (payload.type === "fired") {
      flashCode(payload.code);
    } else if (payload.type === "confirm_shutdown") {
      state.pendingShutdown = payload;
      $("confirmOverlay").classList.remove("hidden");
    }
  };
  ws.onclose = () => setTimeout(connectSocket, 1200);
}

async function boot() {
  applyI18n();
  logLine(t("welcome"), "ok");
  const [snap, cat, apps] = await Promise.all([
    api("/api/state"),
    api("/api/catalog"),
    api("/api/apps"),
  ]);
  state.catalog = cat;
  state.apps = apps.apps || [];
  $("appList").innerHTML = state.apps
    .map((app) => `<option value="${escapeHtml(app.path)}">${escapeHtml(app.name)}</option>`)
    .join("");
  state.lang = snap.settings.language || "tr";
  setSnapshot(snap);
  if (snap.settings.auto_connect && snap.settings.last_port && !snap.connected) {
    try {
      setSnapshot(await api("/api/connect", {
        method: "POST",
        body: JSON.stringify({ port: snap.settings.last_port }),
      }));
    } catch (err) {
      logLine(err.message, "error");
    }
  }
  connectSocket();
}

$("connectBtn").addEventListener("click", () => connectToggle().catch((err) => logLine(err.message, "error")));
$("refreshPorts").addEventListener("click", async () => {
  setSnapshot(await api("/api/state"));
});
$("autoConnect").addEventListener("change", async (event) => {
  setSnapshot(await api("/api/settings", {
    method: "POST",
    body: JSON.stringify({ auto_connect: event.target.checked, last_port: $("portSelect").value }),
  }));
});
$("startWithWindows").addEventListener("change", async (event) => {
  try {
    setSnapshot(await api("/api/settings", {
      method: "POST",
      body: JSON.stringify({
        start_with_windows: event.target.checked,
        last_port: $("portSelect").value,
      }),
    }));
  } catch (err) {
    event.target.checked = !event.target.checked;
    logLine(err.message, "error");
  }
});
$("learnBtn").addEventListener("click", async () => {
  try {
    await api("/api/learn/start", { method: "POST" });
  } catch (err) {
    logLine(err.message, "error");
  }
});
$("cancelLearn").addEventListener("click", async () => {
  await api("/api/learn/stop", { method: "POST" });
});
$("addBtn").addEventListener("click", () => openEditor(null));
$("search").addEventListener("input", (event) => {
  state.query = event.target.value;
  renderKeys(state.snapshot.buttons || []);
});
$("clearLog").addEventListener("click", () => { $("feed").innerHTML = ""; });
$("closeEditor").addEventListener("click", closeEditor);
$("cancelEditor").addEventListener("click", closeEditor);
$("addCodeBtn").addEventListener("click", async () => {
  const count = $("codeList").querySelectorAll("[data-role='code-slot']").length;
  $("codeList").insertAdjacentHTML("beforeend", codeSlotHtml({ code: "", note: "" }, count));
  const slot = $("codeList").lastElementChild;
  await startCodeCapture(slot);
});
$("codeList").addEventListener("click", async (event) => {
  const capture = event.target.closest("[data-role='capture-code']");
  if (capture) {
    await startCodeCapture(capture.closest("[data-role='code-slot']"));
    return;
  }
  const remove = event.target.closest("[data-role='remove-code']");
  if (!remove) return;
  const slots = $("codeList").querySelectorAll("[data-role='code-slot']");
  const slot = remove.closest("[data-role='code-slot']");
  if (slots.length <= 1) {
    slot.dataset.code = "";
    slot.classList.add("empty");
    slot.classList.remove("listening");
    const label = slot.querySelector("[data-role='ir-code']");
    if (label) label.textContent = t("emptyCode");
    const note = slot.querySelector("[data-role='code-note']");
    if (note) note.value = "";
    return;
  }
  slot.remove();
  reindexCodeSlots();
});
$("deleteBtn").addEventListener("click", async () => {
  if (!state.editing?._existing) return;
  await api(`/api/buttons/${state.editing.ir_code}`, { method: "DELETE" });
  closeEditor();
});
$("editorForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const codes = readIrCodes();
  if (!codes.length) {
    logLine(t("captureHint"), "error");
    return;
  }
  const body = {
    ir_code: codes[0].code,
    ir_codes: codes,
    name: $("fieldName").value.trim(),
    description: $("fieldNotes").value.trim(),
    enabled: $("fieldEnabled").checked,
    on_press: null,
    on_hold: null,
    on_release: null,
  };
  $("eventEditors").querySelectorAll("[data-event]").forEach((card) => {
    const actions = [...card.querySelectorAll("[data-role='action-slot']")]
      .map(readAction)
      .filter(Boolean);
    body["on_" + card.dataset.event] = actions.length ? actions : null;
  });
  const existing = state.editing?._existing;
  const target = existing ? `/api/buttons/${state.editing.ir_code}` : "/api/buttons";
  try {
    setSnapshot(await api(target, {
      method: existing ? "PUT" : "POST",
      body: JSON.stringify(body),
    }));
    closeEditor();
  } catch (err) {
    logLine(err.message, "error");
  }
});
$("eventEditors").addEventListener("change", (event) => {
  const slot = event.target.closest("[data-role='action-slot']");
  if (!slot) return;
  const role = event.target.dataset.role;
  if (role === "type" || role === "category") {
    syncEventFields(slot);
    const type = slot.querySelector('[data-role="type"]').value;
    const taskId = (slot.querySelector('[data-role="task"]') || {}).value || "";
    const modeSelect = slot.querySelector('[data-role="key-mode"]');
    if (modeSelect) modeSelect.value = suggestedKeyMode(type, taskId, slotEventName(slot));
    updateKeyModeRow(slot);
  }
  if (role === "task") {
    const type = slot.querySelector('[data-role="type"]').value;
    const modeSelect = slot.querySelector('[data-role="key-mode"]');
    if (modeSelect) modeSelect.value = suggestedKeyMode(type, event.target.value, slotEventName(slot));
    updateKeyModeRow(slot);
  }
  if (role === "key-mode") {
    updateKeyModeRow(slot);
  }
  if (role === "kind") {
    const kind = event.target.value;
    slot.querySelector('[data-role="device"]').innerHTML = deviceOptions(kind, "");
  }
});
$("eventEditors").addEventListener("click", (event) => {
  const add = event.target.closest("[data-role='add-action']");
  if (add) {
    const card = add.closest("[data-event]");
    const list = card.querySelector("[data-role='action-list']");
    list.insertAdjacentHTML("beforeend", actionSlotHtml(emptyAction()));
    fillActionSlot(list.lastElementChild, emptyAction());
    return;
  }
  const remove = event.target.closest("[data-role='remove-action']");
  if (remove) {
    const card = remove.closest("[data-event]");
    const slot = remove.closest("[data-role='action-slot']");
    const slots = card.querySelectorAll("[data-role='action-slot']");
    if (slots.length <= 1) {
      fillActionSlot(slot, emptyAction());
      return;
    }
    slot.remove();
    return;
  }
  const record = event.target.closest("[data-role='record']");
  if (!record) return;
  const slot = record.closest("[data-role='action-slot']");
  state.recordingSlot = slot;
  state.recordedKeys = [];
  slot.querySelector('[data-role="keys"]').value = t("waiting");
});
$("keyGrid").addEventListener("click", async (event) => {
  const test = event.target.closest("[data-test]");
  if (test) {
    event.stopPropagation();
    await api(`/api/buttons/${test.dataset.test}/test`, {
      method: "POST",
      body: JSON.stringify({ event: "press" }),
    });
    return;
  }
  const tile = event.target.closest(".key");
  if (!tile) return;
  const button = state.snapshot.buttons.find((item) => buttonCodes(item).includes(tile.dataset.code));
  openEditor(button);
});
document.querySelector(".lang-switch").addEventListener("click", async (event) => {
  const lang = event.target.dataset.lang;
  if (!lang) return;
  state.lang = lang;
  setSnapshot(await api("/api/settings", { method: "POST", body: JSON.stringify({ language: lang }) }));
});
$("cancelShutdown").addEventListener("click", () => {
  $("confirmOverlay").classList.add("hidden");
  state.pendingShutdown = null;
});
$("confirmShutdown").addEventListener("click", async () => {
  if (!state.pendingShutdown) return;
  await api(`/api/buttons/${state.pendingShutdown.code}/test`, {
    method: "POST",
    body: JSON.stringify({ event: "press", confirm_shutdown: true }),
  });
  $("confirmOverlay").classList.add("hidden");
});
window.addEventListener("keydown", (event) => {
  if (!state.recordingSlot) return;
  event.preventDefault();
  const name = keyName(event);
  if (!state.recordedKeys.includes(name)) state.recordedKeys.push(name);
  state.recordingSlot.querySelector('[data-role="keys"]').value = state.recordedKeys.join("+");
});
window.addEventListener("keyup", () => {
  if (state.recordingSlot) stopRecording();
});

boot().catch((err) => logLine(err.message, "error"));
