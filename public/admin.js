(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const root = document.documentElement;

  const STATUS_LABELS = {
    new: "Новая",
    in_progress: "В работе",
    linked: "Связана с дублем",
    resolved: "Решена",
    archived: "В архиве",
  };

  const STANDARD_TOPICS = [
    "Уличное освещение",
    "Дороги и тротуары",
    "Управляющие компании и ЖКХ (№ 1526)",
    "Благоустройство и комфортная среда",
    "Земельные отношения",
    "Образование",
    "Социальная защита",
    "Культура и туризм",
    "Архитектура, строительство и газификация",
    "Архивный отдел",
    "Отдел ЗАГС",
    "Уточнить в приёмной администрации",
  ];

  const TOPIC_SLUG_LABELS = {
    light: "Уличное освещение",
    road: "Дороги и тротуары",
    uk: "Управляющие компании и ЖКХ (№ 1526)",
    land: "Земельные отношения",
    edu: "Образование",
    other: "Уточнить в приёмной администрации",
  };

  const ENTITY_LABELS = {
    ticket: "Заявка",
    tickets: "Заявка",
    publication: "Публикация",
    publications: "Публикация",
    document: "Постановление",
    documents: "Постановление",
    department: "Отдел",
    departments: "Отдел",
    guide: "Гид по муниципальному округу",
    guides: "Гид по муниципальному округу",
    broadcast: "Эфир / ВКС",
    broadcast_question: "Вопрос к эфиру",
    auth: "Вход",
    session: "Сессия",
    admin: "Кабинет",
  };

  const RU_MONTHS_GEN = [
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
  ];

  const state = {
    token: "",
    authenticated: false,
    defaultAdminPass: true,
    sttAvailable: false,
    sttEngine: "",
    activeTab: "tickets",
    tickets: [],
    allTickets: [],
    counts: { new: 0, in_progress: 0, linked: 0, resolved: 0, archived: 0, active: 0, total: 0 },
    selectedTicketId: null,
    selectedTicketSnapshot: null,
    ticketDirty: false,
    lastRenderedTicketSig: "",
    lastRenderedAttSig: "",
    filters: { status: "active", department_id: "", q: "", sort: "newest" },
    autoRefresh: true,
    initializedPoll: false,
    knownTicketIds: new Set(),
    lastRefreshedAt: "",
    publications: [],
    documents: [],
    departments: [],
    guides: [],
    broadcast: null,
    broadcastQuestions: [],
    broadcastComments: [],
    lastCommentsSig: "",
    auditLog: [],
    editingPubId: null,
    editingGuideId: null,
    guideFilterLocality: "",
    ticketPage: 1,
    auditPage: 1,
    lastFilterSig: "",
  };

  const TICKETS_PAGE_SIZE = 10;
  const AUDIT_PAGE_SIZE = 15;

  const GUIDE_LOCALITIES = [
    "Весь округ",
    "Нестеров",
    "Краснолесье",
    "Ясная Поляна",
    "Токаревка",
    "Чистые Пруды",
    "Бабушкино",
    "Боровиково",
    "Ватутино",
    "Ветряк",
    "Вознесенское",
    "Воскресенское",
    "Выселки",
    "Высокое",
    "Детское",
    "Дивное",
    "Дмитриевка",
    "Докучаево",
    "Дубовая Роща",
    "Заводское",
    "Зелёное",
    "Знаменка",
    "Ильинское",
    "Илюшино",
    "Калинино",
    "Калиново",
    "Карпинское",
    "Лесистое",
    "Луговое",
    "Мичуринское",
    "Невское",
    "Нежинское",
    "Некрасово",
    "Озерки",
    "Первомайское",
    "Петровское",
    "Покрышкино",
    "Пригородное",
    "Пугачёво",
    "Пушкино",
    "Раздольное",
    "Садовое",
    "Свободное",
    "Совхозное",
    "Сосновка",
    "Уварово",
    "Фурмановка",
    "Хуторское",
    "Чапаево",
    "Чернышевское",
    "Черняхово",
    "Чкалово",
    "Шолохово",
    "Ягодное",
  ];

  const GUIDE_PHOTOS = [
    ["", "Без фото"],
    ["assets/tokarevka.jpg", "Токаревский мост"],
    ["assets/photo-heritage.jpg", "Историческая застройка Нестерова"],
    ["assets/krasnolesye.jpg", "Краснолесье — река Красная и лес"],
    ["assets/yasnaya-polyana.jpg", "Ясная Поляна — парк и памятник"],
    ["assets/chistye-prudy.jpg", "Чистые Пруды — пасторский дом музея"],
    ["assets/photo-platforma.jpg", "Школа креативных индустрий"],
    ["assets/photo-firehouse.jpg", "Пожарное депо с башней-каланчой"],
    ["assets/photo-monument.jpg", "Сквер и памятник С. К. Нестерову"],
    ["assets/photo-street.jpg", "Улица Нестерова"],
    ["assets/photo-alley.jpg", "Аллея в Нестерове"],
    ["assets/nesterov-panorama.jpg", "Панорама Нестерова"],
  ];

  function normalizeGuide(raw) {
    const id = Number(raw.id);
    return {
      id,
      idStr: String(raw.id ?? ""),
      locality: String(raw.locality ?? "Весь округ"),
      title: String(raw.title ?? ""),
      spot: String(raw.spot ?? ""),
      summary: String(raw.summary ?? ""),
      note: String(raw.note ?? ""),
      heroHint: String(raw.heroHint ?? raw.hero_hint ?? ""),
      photo: String(raw.photo ?? ""),
      photoAlt: String(raw.photoAlt ?? raw.photo_alt ?? ""),
      isPrimary: Boolean(raw.isPrimary ?? raw.is_primary),
      published: Boolean(raw.published ?? true),
      sortOrder: Number(raw.sortOrder ?? raw.sort_order ?? 10),
      updatedAt: String(raw.updatedAt ?? raw.updated_at ?? ""),
    };
  }

  let searchTimer = null;
  let pollTimer = null;
  let pollInFlight = false;
  let commentsPollTimer = null;
  let commentsPollInFlight = false;
  let ticketReqSeq = 0;

  const studio = {
    active: false,
    sessionId: "",
    maxViewers: 15,
    iceServers: [],
    stream: null,
    screenTrack: null,
    micMuted: false,
    camMuted: false,
    peers: new Map(),
    pollTimer: null,
    pollBusy: false,
    viewerCount: 0,
  };

  class AuthError extends Error {
    constructor(message) {
      super(message);
      this.name = "AuthError";
    }
  }

  /* ---------- Утилиты безопасности и форматирования ---------- */

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function safeUrl(value) {
    const raw = String(value ?? "").trim();
    if (!raw || raw.startsWith("//")) return "";
    if (/^(https?:\/\/|\/)/i.test(raw)) return raw;
    return "";
  }

  function csvEscapeCell(value) {
    let str = String(value ?? "");
    if (/^[=+\-@\t\r]/.test(str)) {
      str = "'" + str;
    }
    if (/[;"\r\n]/.test(str)) {
      return '"' + str.replaceAll('"', '""') + '"';
    }
    return str;
  }

  function downloadCsv(filename, headers, rows) {
    const lines = [headers.map(csvEscapeCell).join(";")];
    rows.forEach((row) => {
      lines.push(row.map(csvEscapeCell).join(";"));
    });
    const content = "\uFEFF" + lines.join("\r\n") + "\r\n";
    const blob = new Blob([content], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.rel = "noopener";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function fmtTel(num) {
    const digits = String(num ?? "").replace(/\D/g, "");
    if (digits.length === 5) {
      return (
        "+7 (40144) " +
        digits[0] +
        "-" +
        digits.slice(1, 3) +
        "-" +
        digits.slice(3)
      );
    }
    return String(num ?? "");
  }

  function getTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return y + "-" + m + "-" + d;
  }

  function getTodayRuLabel() {
    const now = new Date();
    return (
      now.getDate() +
      " " +
      RU_MONTHS_GEN[now.getMonth()] +
      " " +
      now.getFullYear()
    );
  }

  function formatDateTime(value) {
    const raw = String(value ?? "").trim();
    if (!raw) return "—";
    if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
      const [y, m, d] = raw.split("-");
      return d + "." + m + "." + y;
    }
    const isoCandidate = /^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}/.test(raw)
      ? raw.replace(" ", "T")
      : "";
    if (isoCandidate) {
      const dt = new Date(isoCandidate);
      if (!Number.isNaN(dt.getTime())) {
        const dd = String(dt.getDate()).padStart(2, "0");
        const mm = String(dt.getMonth() + 1).padStart(2, "0");
        const yyyy = dt.getFullYear();
        const hh = String(dt.getHours()).padStart(2, "0");
        const mi = String(dt.getMinutes()).padStart(2, "0");
        return dd + "." + mm + "." + yyyy + ", " + hh + ":" + mi;
      }
    }
    return raw;
  }

  function pluralize(n, one, few, many) {
    const abs = Math.abs(Number(n) || 0) % 100;
    const mod10 = abs % 10;
    if (abs >= 11 && abs <= 19) return many;
    if (mod10 === 1) return one;
    if (mod10 >= 2 && mod10 <= 4) return few;
    return many;
  }

  function parseBool(value, fallback = true) {
    if (value === undefined || value === null) return fallback;
    if (typeof value === "boolean") return value;
    if (typeof value === "number") return value !== 0;
    const str = String(value).trim().toLowerCase();
    if (str === "0" || str === "false" || str === "no" || str === "") {
      return false;
    }
    return true;
  }

  function statusLabel(code) {
    return STATUS_LABELS[code] || String(code || "Новая");
  }

  function badgeStatusClass(code) {
    if (
      code === "new" ||
      code === "in_progress" ||
      code === "linked" ||
      code === "resolved" ||
      code === "archived"
    ) {
      return "adm-badge-" + code;
    }
    return "adm-badge-new";
  }

  function setStatusMessage(el, text, isError = false) {
    if (!el) return;
    el.textContent = text || "";
    el.classList.toggle("is-error", Boolean(isError && text));
  }

  function setGlobalStatus(text, type = "") {
    const el = $("globalStatus");
    if (!el) return;
    el.textContent = text || "";
    el.classList.remove("is-ok", "is-error");
    if (text && type === "ok") el.classList.add("is-ok");
    if (text && type === "error") el.classList.add("is-error");
  }

  /* ---------- Нормализация ответов API (camelCase + snake_case) ---------- */

  function normalizeHistoryItem(raw) {
    if (!raw || typeof raw !== "object") {
      return {
        actor: "Система",
        action: String(raw || ""),
        details: "",
        createdAt: "",
      };
    }
    return {
      actor: String(raw.actor ?? raw.user ?? "Система"),
      action: String(raw.action ?? ""),
      details: String(raw.details ?? raw.note ?? ""),
      createdAt: String(raw.createdAt ?? raw.created_at ?? ""),
    };
  }

  function normalizeTicket(raw) {
    const deptId =
      raw.departmentId !== undefined
        ? raw.departmentId
        : raw.department_id !== undefined
          ? raw.department_id
          : null;
    const linked =
      raw.linkedToId !== undefined
        ? raw.linkedToId
        : raw.linked_to_id !== undefined
          ? raw.linked_to_id
          : null;
    const dupCandidate =
      raw.duplicateCandidateId ?? raw.duplicate_candidate_id ?? null;
    return {
      id: raw.id,
      idStr: String(raw.id ?? ""),
      text: String(raw.text ?? raw.message ?? ""),
      location: raw.location,
      locality: String(raw.locality ?? raw.place ?? ""),
      status: String(raw.status ?? "new"),
      topic: String(raw.topic ?? ""),
      departmentId: deptId,
      departmentName: String(raw.departmentName ?? raw.department_name ?? ""),
      routingReason: String(raw.routingReason ?? raw.routing_reason ?? ""),
      linkedToId: linked === "" ? null : linked,
      duplicateIds: Array.isArray(raw.duplicateIds)
        ? raw.duplicateIds.map((x) => String(x))
        : [],
      duplicateCount: Number(
        raw.duplicateCount ?? (Array.isArray(raw.duplicateIds) ? raw.duplicateIds.length : 0),
      ),
      duplicateCandidateId: dupCandidate === "" ? null : dupCandidate,
      staffNote: String(raw.staffNote ?? raw.staff_note ?? ""),
      publicReply: String(raw.publicReply ?? raw.public_reply ?? ""),
      authStub: String(raw.authStub ?? raw.auth_stub ?? ""),
      authStubLabel: String(raw.authStubLabel ?? raw.auth_stub_label ?? ""),
      attachments: Array.isArray(raw.attachments) ? raw.attachments : [],
      createdAt: String(raw.createdAt ?? raw.created_at ?? ""),
      updatedAt: String(raw.updatedAt ?? raw.updated_at ?? ""),
      history: Array.isArray(raw.history)
        ? raw.history.map(normalizeHistoryItem)
        : [],
    };
  }

  function normalizePublication(raw) {
    const validUntil = String(raw.validUntil ?? raw.valid_until ?? "").slice(0, 10);
    return {
      id: raw.id,
      idStr: String(raw.id ?? ""),
      postId: String(raw.postId ?? raw.post_id ?? ""),
      pubDate: String(raw.pubDate ?? raw.pub_date ?? raw.date ?? ""),
      category: String(raw.category ?? ""),
      title: String(raw.title ?? ""),
      summary: String(raw.summary ?? ""),
      keywords: String(raw.keywords ?? ""),
      validUntil,
      expired: Boolean(raw.expired) || Boolean(validUntil && validUntil < getTodayIso()),
      published: parseBool(raw.published, true),
      sourceUrl: String(raw.sourceUrl ?? raw.source_url ?? ""),
    };
  }

  function normalizeDocument(raw) {
    const num = String(
      raw.num ?? raw.number ?? raw.docNumber ?? raw.doc_number ?? raw.id ?? "",
    );
    return {
      num,
      title: String(raw.title ?? ""),
      docDate: String(raw.docDate ?? raw.doc_date ?? raw.date ?? ""),
      summary: String(raw.summary ?? ""),
      verifiedPages: String(
        raw.verifiedPages ?? raw.verified_pages ?? raw.pages ?? "",
      ),
      limitNote: String(raw.limitNote ?? raw.limit_note ?? raw.limit ?? ""),
      sourceUrl: String(raw.sourceUrl ?? raw.source_url ?? raw.url ?? ""),
    };
  }

  function normalizeDepartment(raw) {
    return {
      id: raw.id,
      idStr: String(raw.id ?? ""),
      name: String(raw.name ?? ""),
      phone: String(raw.phone ?? "").replace(/\D/g, "") || String(raw.phone ?? ""),
      meta: String(raw.meta ?? ""),
      keywords: String(raw.keywords ?? ""),
    };
  }

  function normalizeAuditItem(raw) {
    return {
      id: raw.id ?? "",
      createdAt: String(raw.createdAt ?? raw.created_at ?? ""),
      actor: String(raw.actor ?? "staff"),
      entityType: String(raw.entityType ?? raw.entity_type ?? ""),
      entityId: String(raw.entityId ?? raw.entity_id ?? ""),
      action: String(raw.action ?? ""),
      details: String(raw.details ?? ""),
    };
  }

  /* ---------- Доступность (синхронизировано с shared.css и app.js) ---------- */

  function loadAccessFlags() {
    try {
      for (const key of ["big", "xl", "maxText", "contrast", "dark", "noimg", "spaced"]) {
        root.classList.toggle(key, localStorage["nest" + key] === "1");
      }
      if (root.classList.contains("maxText")) root.classList.add("xl", "big");
      if (root.classList.contains("xl")) root.classList.add("big");
      if (root.classList.contains("dark")) root.classList.remove("contrast");
    } catch {}
  }

  function saveAccessFlags() {
    try {
      for (const key of ["big", "xl", "maxText", "contrast", "dark", "noimg", "spaced"]) {
        localStorage["nest" + key] = root.classList.contains(key) ? "1" : "0";
      }
    } catch {}
  }

  function toggleAccessFlag(key) {
    if (key === "xl") {
      const next = !root.classList.contains("xl");
      root.classList.toggle("xl", next);
      root.classList.toggle("big", next);
      if (!next) root.classList.remove("maxText");
    } else if (key === "big") {
      const next = !root.classList.contains("big");
      root.classList.toggle("big", next);
      if (!next) root.classList.remove("xl", "maxText");
    } else if (key === "contrast") {
      const next = !root.classList.contains("contrast");
      root.classList.toggle("contrast", next);
      if (next) root.classList.remove("dark");
    } else if (key === "dark") {
      const next = !root.classList.contains("dark");
      root.classList.toggle("dark", next);
      if (next) root.classList.remove("contrast");
    } else if (key === "resetAccess") {
      for (const k of ["big", "xl", "maxText", "contrast", "dark", "noimg", "spaced"]) {
        root.classList.remove(k);
      }
    }
    saveAccessFlags();
    renderAccessDialog();
    const dlg = $("panel");
    const target = dlg.querySelector(
      '[data-access="' + (key === "resetAccess" ? "big" : key) + '"]',
    );
    if (target) target.focus();
  }

  function renderAccessDialog() {
    const controls = [
      ["big", "Крупный текст (+35%)", "Удобный одноколоночный режим"],
      ["xl", "Очень крупный текст (+65%)", "Максимальный размер шрифта"],
      ["contrast", "Высокий контраст (белый фон)", "Чёрный текст на белом"],
      ["dark", "Высокий контраст (тёмный фон)", "Белый текст на чёрном"],
    ];
    $("dialogContent").innerHTML =
      '<div class="adm-access-grid">' +
      controls
        .map(([k, title, sub]) => {
          const on = root.classList.contains(k);
          return (
            '<button type="button" class="row" aria-pressed="' +
            String(on) +
            '" data-access="' +
            k +
            '"><span><b>' +
            title +
            "</b><small>" +
            sub +
            "</small></span><span>" +
            (on ? "Вкл." : "Выкл.") +
            "</span></button>"
          );
        })
        .join("") +
      "</div>" +
      '<p class="sub">Настройки сохраняются в этом браузере и действуют на портале и в кабинете сотрудника.</p>' +
      '<div class="adm-access-actions"><button type="button" class="secondary" data-access="resetAccess">Сбросить настройки</button>' +
      '<button type="button" class="primary" data-access="close">Готово</button></div>';
  }

  function openAccessDialog() {
    renderAccessDialog();
    const dlg = $("panel");
    if (!dlg.open) {
      const probe = document.querySelector("header") || document.body;
      const wBefore = probe.getBoundingClientRect().width;
      const sbwBefore = Math.max(0, window.innerWidth - root.clientWidth);
      dlg.showModal();
      const wAfter = probe.getBoundingClientRect().width;
      const sbwAfter = Math.max(0, window.innerWidth - root.clientWidth);
      const delta = Math.max(wAfter - wBefore, sbwBefore - sbwAfter);
      document.body.style.paddingRight =
        delta > 0.5 ? Math.round(delta * 100) / 100 + "px" : "";
    }
    dlg.scrollTop = 0;
    const bodyEl = dlg.querySelector(".body");
    if (bodyEl) bodyEl.scrollTop = 0;
    $("title").focus({ preventScroll: true });
  }

  let confirmResolver = null;
  let confirmReturnFocus = null;

  function closeConfirmDialog(resultValue = "cancel") {
    const dlg = $("confirmDialog");
    if (dlg && dlg.open) {
      dlg.close(resultValue);
    } else if (confirmResolver) {
      const resolve = confirmResolver;
      confirmResolver = null;
      confirmReturnFocus = null;
      resolve(resultValue === "confirm");
    }
  }

  function askConfirm({
    title = "Подтвердите действие",
    message = "",
    detail = "",
    confirmLabel = "Удалить",
    cancelLabel = "Отмена",
    danger = true,
  }) {
    const dlg = $("confirmDialog");
    if (!dlg || typeof dlg.showModal !== "function") {
      return Promise.resolve(
        window.confirm([title, message, detail].filter(Boolean).join(" ")),
      );
    }
    if (confirmResolver) {
      return Promise.resolve(false);
    }
    confirmReturnFocus =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null;
    $("confirmDialogTitle").textContent = title;
    $("confirmDialogText").textContent = message;
    const noteEl = $("confirmDialogNote");
    if (detail) {
      noteEl.textContent = detail;
      noteEl.classList.toggle("is-neutral", !danger);
      noteEl.hidden = false;
      dlg.setAttribute("aria-describedby", "confirmDialogText confirmDialogNote");
    } else {
      noteEl.textContent = "";
      noteEl.hidden = true;
      dlg.setAttribute("aria-describedby", "confirmDialogText");
    }
    $("confirmCancelBtn").textContent = cancelLabel;
    const okBtn = $("confirmOkBtn");
    okBtn.textContent = confirmLabel;
    okBtn.className = danger
      ? "adm-btn-danger adm-btn-danger-solid"
      : "adm-btn-primary";

    return new Promise((resolve) => {
      confirmResolver = resolve;
      dlg.returnValue = "cancel";
      const probe = document.querySelector("header") || document.body;
      const wBefore = probe.getBoundingClientRect().width;
      const sbwBefore = Math.max(0, window.innerWidth - root.clientWidth);
      dlg.showModal();
      if (!document.body.style.paddingRight) {
        const wAfter = probe.getBoundingClientRect().width;
        const sbwAfter = Math.max(0, window.innerWidth - root.clientWidth);
        const delta = Math.max(wAfter - wBefore, sbwBefore - sbwAfter);
        if (delta > 0.5) {
          document.body.style.paddingRight = Math.round(delta * 100) / 100 + "px";
        }
      }
      // Фокус ставим на безопасную кнопку «Отмена», чтобы случайный Enter не удалил запись
      $("confirmCancelBtn").focus({ preventScroll: true });
    });
  }

  /* ---------- Переключение экранов ---------- */

  function showScreen(name) {
    if (name !== "workspace") {
      closeConfirmDialog("cancel");
      stopCommentsPolling();
    }
    $("loadingView").hidden = name !== "loading";
    $("offlineView").hidden = name !== "offline";
    $("loginView").hidden = name !== "login";
    $("workspaceView").hidden = name !== "workspace";
    $("logoutBtn").hidden = name !== "workspace";
  }

  function fmtFileSize(bytes) {
    const n = Number(bytes) || 0;
    if (n >= 1024 * 1024) return (n / (1024 * 1024)).toFixed(1) + " МБ";
    return Math.max(1, Math.round(n / 1024)) + " КБ";
  }

  function fmtDuration(sec) {
    const total = Math.max(0, Math.round(Number(sec) || 0));
    const m = Math.floor(total / 60);
    const s = String(total % 60).padStart(2, "0");
    return m + ":" + s;
  }

  function formatNowTime() {
    const d = new Date();
    return (
      String(d.getHours()).padStart(2, "0") +
      ":" +
      String(d.getMinutes()).padStart(2, "0") +
      ":" +
      String(d.getSeconds()).padStart(2, "0")
    );
  }

  function stopTicketPolling() {
    if (pollTimer !== null) {
      window.clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  function updateAutoRefreshBtn() {
    const btn = $("autoRefreshBtn");
    if (!btn) return;
    btn.setAttribute("aria-pressed", String(state.autoRefresh));
    btn.textContent = state.autoRefresh
      ? "Автообновление: вкл."
      : "Автообновление: выкл.";
  }

  function startTicketPolling() {
    stopTicketPolling();
    if (!state.authenticated || !state.autoRefresh) return;
    pollTimer = window.setInterval(() => {
      if (!state.authenticated || !state.autoRefresh || document.hidden || pollInFlight) {
        return;
      }
      pollInFlight = true;
      loadTickets({ silent: true, fromPoll: true })
        .catch(() => {})
        .finally(() => {
          pollInFlight = false;
        });
    }, 5000);
  }

  function showOfflineScreen(reasonText) {
    state.authenticated = false;
    stopTicketPolling();
    showScreen("offline");
    $("offlineReason").textContent = reasonText || "";
    setStatusMessage($("offlineStatus"), "");
  }

  function showLoginScreen(message = "", isError = false) {
    state.authenticated = false;
    state.token = "";
    ticketReqSeq += 1;
    stopTicketPolling();
    const isDefaultPass = state.defaultAdminPass !== false;
    if ($("fillDemoPwBtn")) $("fillDemoPwBtn").hidden = !isDefaultPass;
    if ($("demoPwHint")) $("demoPwHint").hidden = !isDefaultPass;
    showScreen("login");
    setStatusMessage($("loginStatus"), message, isError);
    if ($("loginPassword")) {
      $("loginPassword").focus();
    }
  }

  /* ---------- Сетевой клиент ---------- */

  async function apiRequest(path, options = {}) {
    const {
      method = "GET",
      body,
      handleAuth = true,
      skipToken = false,
    } = options;

    const headers = { Accept: "application/json" };
    if (!skipToken && state.token) {
      headers["X-Admin-Token"] = state.token;
    }
    const init = {
      method,
      credentials: "same-origin",
      headers,
    };
    if (body !== undefined) {
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }

    let response;
    try {
      response = await fetch(path, init);
    } catch {
      throw new Error("Нет ответа от сервера. Проверьте подключение.");
    }

    const rawText = await response.text();
    let data = null;
    if (rawText) {
      try {
        data = JSON.parse(rawText);
      } catch {
        data = null;
      }
    }

    if (handleAuth && (response.status === 401 || response.status === 403)) {
      const msg =
        (data && (data.error || data.message)) ||
        "Сессия завершена. Войдите в кабинет снова.";
      showLoginScreen(msg, true);
      throw new AuthError(msg);
    }

    if (!response.ok) {
      const msg =
        (data && (data.error || data.message || data.detail)) ||
        "Ошибка запроса (" + response.status + ")";
      throw new Error(msg);
    }

    if (rawText && data === null) {
      throw new Error("Некорректный ответ сервера.");
    }

    return data || {};
  }

  async function checkHealth() {
    if (window.location.protocol === "file:") {
      return {
        ok: false,
        reason:
          "Кабинет сотрудника недоступен при открытии файла напрямую. Откройте сайт по рабочему адресу.",
      };
    }

    let response;
    try {
      response = await fetch("/api/health", {
        method: "GET",
        credentials: "same-origin",
        headers: { Accept: "application/json" },
      });
    } catch {
      return {
        ok: false,
        reason:
          "Не удалось подключиться к серверу (" +
          window.location.origin +
          ").",
      };
    }

    const text = await response.text();
    let data = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch {
      data = null;
    }

    if (!response.ok || !data || data.ok !== true) {
      return {
        ok: false,
        reason:
          "Сервер кабинета сотрудника не отвечает (код " +
          response.status +
          ").",
      };
    }

    return {
      ok: true,
      data,
      defaultAdminPass: data.defaultAdminPass !== false,
      sttAvailable: Boolean(data.stt && data.stt.available),
      sttEngine:
        data.stt && typeof data.stt.engine === "string" ? data.stt.engine : "",
    };
  }

  /* ---------- Загрузка данных ---------- */

  function computeFallbackCounts(list) {
    const counts = {
      new: 0,
      in_progress: 0,
      linked: 0,
      resolved: 0,
      archived: 0,
      active: 0,
      total: list.length,
    };
    list.forEach((t) => {
      if (t.status in counts) counts[t.status] += 1;
    });
    counts.active = list.length - counts.archived;
    return counts;
  }

  function mergeIntoAllTickets(
    tickets,
    hadFilters = Boolean(
      state.filters.status || state.filters.department_id || state.filters.q,
    ),
  ) {
    if (!hadFilters) {
      state.allTickets = tickets.slice();
      return;
    }
    const byId = new Map(state.allTickets.map((t) => [t.idStr, t]));
    tickets.forEach((t) => byId.set(t.idStr, t));
    state.allTickets = Array.from(byId.values());
  }

  function upsertAllTicket(ticket) {
    if (!ticket) return;
    const idx = state.allTickets.findIndex((t) => t.idStr === ticket.idStr);
    if (idx >= 0) {
      state.allTickets[idx] = ticket;
    } else {
      state.allTickets.unshift(ticket);
    }
  }

  function buildTicketSig(ticket) {
    if (!ticket) return "";
    const atts = Array.isArray(ticket.attachments) ? ticket.attachments : [];
    const attIds = atts
      .map((a) => String(a && a.id !== undefined ? a.id : ""))
      .join(",");
    const histLen = Array.isArray(ticket.history) ? ticket.history.length : 0;
    return [
      ticket.idStr,
      ticket.updatedAt,
      ticket.status,
      ticket.topic,
      ticket.departmentId ?? "",
      ticket.linkedToId ?? "",
      (Array.isArray(ticket.duplicateIds) ? ticket.duplicateIds : []).join(","),
      ticket.duplicateCandidateId ?? "",
      ticket.publicReply,
      ticket.staffNote,
      attIds,
      histLen,
    ].join("\u001f");
  }

  function buildAttSig(ticket) {
    if (!ticket) return "";
    const atts = Array.isArray(ticket.attachments) ? ticket.attachments : [];
    return (
      ticket.idStr +
      ":" +
      atts
        .map(
          (a) =>
            String(a && a.id !== undefined ? a.id : "") +
            ":" +
            String(a && a.transcript ? a.transcript.length : 0),
        )
        .join(",")
    );
  }

  function getSelectedTicket() {
    return (
      state.tickets.find((t) => t.idStr === state.selectedTicketId) ||
      (state.selectedTicketSnapshot &&
      state.selectedTicketSnapshot.idStr === state.selectedTicketId
        ? state.selectedTicketSnapshot
        : null)
    );
  }

  async function loadAllTicketsForLinking() {
    try {
      const data = await apiRequest("/api/admin/tickets?status=&department_id=&q=");
      if (!state.authenticated) return;
      const list = Array.isArray(data.tickets)
        ? data.tickets.map(normalizeTicket)
        : [];
      state.allTickets = list;
    } catch (err) {
      if (err instanceof AuthError) throw err;
    }
  }

  async function loadTickets({ silent = false, fromPoll = false } = {}) {
    const seq = ++ticketReqSeq;
    const hadFilters = Boolean(
      state.filters.status || state.filters.department_id || state.filters.q,
    );
    const params = new URLSearchParams({
      status: state.filters.status,
      department_id: state.filters.department_id,
      q: state.filters.q,
      sort: state.filters.sort || "newest",
    });
    if (!silent) {
      $("ticketListMeta").textContent = "Загрузка заявок…";
    }
    const data = await apiRequest("/api/admin/tickets?" + params.toString());
    if (seq !== ticketReqSeq || !state.authenticated) return;

    const list = Array.isArray(data.tickets)
      ? data.tickets.map(normalizeTicket)
      : [];

    const newlyArrived = [];
    if (state.initializedPoll) {
      list.forEach((t) => {
        if (t.status === "new" && !state.knownTicketIds.has(t.idStr)) {
          newlyArrived.push(t.idStr);
        }
      });
    }
    list.forEach((t) => state.knownTicketIds.add(t.idStr));
    if (
      !state.initializedPoll &&
      (!hadFilters ||
        (state.filters.status === "active" &&
          !state.filters.department_id &&
          !state.filters.q))
    ) {
      state.initializedPoll = true;
    }

    state.tickets = list;
    state.lastRefreshedAt = formatNowTime();
    const filterSig = [
      state.filters.status,
      state.filters.department_id,
      state.filters.q,
      state.filters.sort || "newest",
    ].join("\x1f");
    if (filterSig !== state.lastFilterSig) {
      state.ticketPage = 1;
      state.lastFilterSig = filterSig;
    }
    mergeIntoAllTickets(list, hadFilters);

    const rawCounts = data.counts && typeof data.counts === "object"
      ? data.counts
      : computeFallbackCounts(list);
    const archivedCount = Number(rawCounts.archived ?? 0);
    const totalCount = Number(rawCounts.total ?? list.length);
    state.counts = {
      new: Number(rawCounts.new ?? 0),
      in_progress: Number(rawCounts.in_progress ?? 0),
      linked: Number(rawCounts.linked ?? 0),
      resolved: Number(rawCounts.resolved ?? 0),
      archived: archivedCount,
      active: Number(rawCounts.active ?? Math.max(0, totalCount - archivedCount)),
      total: totalCount,
    };

    const formEl = $("ticketEditForm");
    const editingNow =
      fromPoll &&
      (state.ticketDirty ||
        (formEl &&
          document.activeElement &&
          formEl.contains(document.activeElement)));

    if (state.selectedTicketId !== null) {
      const freshMatch =
        list.find((t) => t.idStr === state.selectedTicketId) ||
        state.allTickets.find((t) => t.idStr === state.selectedTicketId);
      if (freshMatch && !editingNow) {
        state.selectedTicketSnapshot = freshMatch;
      }
    } else if (list.length > 0) {
      state.selectedTicketId = list[0].idStr;
      state.selectedTicketSnapshot = list[0];
    }

    renderTicketCounters();
    renderTicketList({ fromPoll });
    const nextSig = buildTicketSig(getSelectedTicket());
    if (!editingNow && (!fromPoll || nextSig !== state.lastRenderedTicketSig)) {
      renderTicketDetail();
    }

    if (fromPoll && newlyArrived.length > 0) {
      setGlobalStatus(
        newlyArrived.length === 1
          ? "Поступила новая заявка: #" + newlyArrived[0]
          : "Поступили новые заявки (+" + newlyArrived.length + ")",
        "ok",
      );
    }
  }

  async function loadContent({ silent = false } = {}) {
    if (!silent) {
      $("pubListMeta").textContent = "Загрузка публикаций…";
      $("auditMeta").textContent = "Загрузка журнала…";
    }
    const data = await apiRequest("/api/admin/content");
    if (!state.authenticated) return;
    state.publications = Array.isArray(data.publications)
      ? data.publications.map(normalizePublication)
      : [];
    state.documents = Array.isArray(data.documents)
      ? data.documents.map(normalizeDocument)
      : [];
    state.departments = Array.isArray(data.departments)
      ? data.departments.map(normalizeDepartment)
      : [];
    state.guides = Array.isArray(data.guides)
      ? data.guides.map(normalizeGuide)
      : [];
    state.broadcast =
      data.broadcast && typeof data.broadcast === "object" ? data.broadcast : null;
    state.broadcastQuestions = Array.isArray(data.broadcastQuestions)
      ? data.broadcastQuestions
      : [];
    state.broadcastComments = Array.isArray(data.broadcastComments)
      ? data.broadcastComments
      : [];
    const rawAudit = Array.isArray(data.auditLog)
      ? data.auditLog
      : Array.isArray(data.audit_log)
        ? data.audit_log
        : [];
    state.auditLog = rawAudit.map(normalizeAuditItem);

    renderDepartmentSelects();
    renderPublications();
    renderGuides();
    renderBroadcast();
    renderDocuments();
    renderDepartments();
    renderAuditLog();
    renderTicketList();
    if (!state.ticketDirty) {
      renderTicketDetail();
    }
  }

  async function enterWorkspace() {
    state.authenticated = true;
    state.initializedPoll = false;
    state.knownTicketIds = new Set();
    state.ticketDirty = false;
    state.lastRenderedTicketSig = "";
    state.lastRenderedAttSig = "";
    if ($("filterStatus")) $("filterStatus").value = state.filters.status || "active";
    showScreen("workspace");
    updateAutoRefreshBtn();
    setGlobalStatus("");
    populateGuideSelects();
    resetPubForm(false);
    resetGuideForm(false);

    try {
      await Promise.all([loadContent(), loadTickets(), loadAllTicketsForLinking()]);
    } catch (err) {
      if (err instanceof AuthError) return;
      setGlobalStatus(err.message || "Не удалось загрузить данные кабинета.", "error");
    } finally {
      if (state.authenticated) {
        startTicketPolling();
        syncCommentsPolling();
      }
    }
  }

  /* ---------- Отрисовка CRM («Заявки») ---------- */

  function findDepartmentById(deptId) {
    if (deptId === null || deptId === undefined || deptId === "") return null;
    return (
      state.departments.find((d) => d.idStr === String(deptId)) || null
    );
  }

  function renderDepartmentSelects() {
    const filterSel = $("filterDept");
    const currentFilter = filterSel.value || state.filters.department_id;
    filterSel.innerHTML =
      '<option value="">Все отделы</option>' +
      state.departments
        .map(
          (d) =>
            '<option value="' +
            escapeHtml(d.idStr) +
            '">' +
            escapeHtml(d.name) +
            "</option>",
        )
        .join("");
    filterSel.value = currentFilter;

    const editSel = $("editTicketDept");
    const currentEdit = editSel.value;
    editSel.innerHTML =
      state.departments.length > 0
        ? state.departments
            .map(
              (d) =>
                '<option value="' +
                escapeHtml(d.idStr) +
                '">' +
                escapeHtml(d.name) +
                "</option>",
            )
            .join("")
        : '<option value="">Отделы не загружены</option>';
    if (currentEdit) editSel.value = currentEdit;
  }

  function renderTicketCounters() {
    $("cntTotal").textContent = String(state.counts.total);
    $("cntNew").textContent = String(state.counts.new);
    $("cntInProgress").textContent = String(state.counts.in_progress);
    $("cntLinked").textContent = String(state.counts.linked);
    $("cntResolved").textContent = String(state.counts.resolved);
    if ($("cntArchived")) $("cntArchived").textContent = String(state.counts.archived);
    $("tabTicketsCount").textContent = String(state.counts.active);

    document.querySelectorAll("[data-count-status]").forEach((btn) => {
      const targetStatus = btn.dataset.countStatus || "";
      btn.setAttribute(
        "aria-pressed",
        String(state.filters.status === targetStatus),
      );
    });
  }

  function renderPager(navEl, page, totalPages, prefix) {
    if (!navEl) return;
    if (totalPages <= 1) {
      navEl.hidden = true;
      if (navEl.dataset.pagerSig !== "") {
        navEl.innerHTML = "";
        navEl.dataset.pagerSig = "";
      }
      return;
    }
    const sig = page + ":" + totalPages;
    if (navEl.dataset.pagerSig === sig) {
      navEl.hidden = false;
      return;
    }
    navEl.dataset.pagerSig = sig;
    navEl.hidden = false;
    const nums = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i += 1) nums.push(i);
    } else {
      const keep = new Set([1, totalPages, page - 1, page, page + 1]);
      if (page <= 3) { keep.add(2); keep.add(3); keep.add(4); }
      if (page >= totalPages - 2) {
        keep.add(totalPages - 1);
        keep.add(totalPages - 2);
        keep.add(totalPages - 3);
      }
      let prev = 0;
      Array.from(keep)
        .filter((n) => n >= 1 && n <= totalPages)
        .sort((a, b) => a - b)
        .forEach((n) => {
          if (prev && n - prev > 1) nums.push("…");
          nums.push(n);
          prev = n;
        });
    }
    const parts = [
      '<button type="button" class="adm-page-btn adm-page-nav" data-page="' +
        (page - 1) +
        '" aria-label="' +
        escapeHtml(prefix) +
        ': предыдущая страница"' +
        (page <= 1 ? " disabled" : "") +
        ">← Назад</button>",
    ];
    nums.forEach((n) => {
      if (n === "…") {
        parts.push('<span class="adm-page-dots" aria-hidden="true">…</span>');
      } else {
        parts.push(
          '<button type="button" class="adm-page-btn" data-page="' +
            n +
            '" aria-label="' +
            escapeHtml(prefix) +
            ": страница " +
            n +
            ' из ' +
            totalPages +
            '"' +
            (n === page ? ' aria-current="page"' : "") +
            ">" +
            n +
            "</button>",
        );
      }
    });
    parts.push(
      '<button type="button" class="adm-page-btn adm-page-nav" data-page="' +
        (page + 1) +
        '" aria-label="' +
        escapeHtml(prefix) +
        ': следующая страница"' +
        (page >= totalPages ? " disabled" : "") +
        ">Вперёд →</button>",
    );
    navEl.innerHTML = parts.join("");
  }

  function renderTicketList({ fromPoll = false } = {}) {
    const listEl = $("ticketList");
    const pagerEl = $("ticketPager");
    let focusedTicketId = null;
    if (
      fromPoll &&
      document.activeElement &&
      listEl.contains(document.activeElement)
    ) {
      const focusedBtn = document.activeElement.closest("[data-ticket-id]");
      if (focusedBtn) {
        focusedTicketId = focusedBtn.dataset.ticketId || null;
      }
    }
    const count = state.tickets.length;
    const totalPages = Math.max(1, Math.ceil(count / TICKETS_PAGE_SIZE));
    if (state.ticketPage > totalPages) state.ticketPage = totalPages;
    if (state.ticketPage < 1) state.ticketPage = 1;
    const startIdx = (state.ticketPage - 1) * TICKETS_PAGE_SIZE;
    const pageItems = state.tickets.slice(startIdx, startIdx + TICKETS_PAGE_SIZE);
    const endIdx = startIdx + pageItems.length;
    const suffix = state.lastRefreshedAt
      ? " · обновлено " + state.lastRefreshedAt
      : "";
    $("ticketListMeta").textContent =
      (count === 0
        ? "Заявки по текущему фильтру не найдены"
        : totalPages > 1
          ? "Показано: " +
            (startIdx + 1) +
            "–" +
            endIdx +
            " из " +
            count +
            " · стр. " +
            state.ticketPage +
            "/" +
            totalPages
          : "Показано: " +
            count +
            " " +
            pluralize(count, "заявка", "заявки", "заявок")) + suffix;

    if (count === 0) {
      listEl.innerHTML =
        '<li class="adm-card adm-empty-box"><p>Нет заявок, соответствующих выбранным фильтрам.</p></li>';
      renderPager(pagerEl, 1, 1, "Заявки");
      return;
    }

    listEl.innerHTML = pageItems
      .map((t) => {
        const dept = findDepartmentById(t.departmentId);
        const deptLabel = t.departmentName || (dept ? dept.name : "Отдел не назначен");
        const isSelected = state.selectedTicketId === t.idStr;
        const metaParts = [
          displayLocality(t.locality),
          deptLabel,
          formatDateTime(t.createdAt),
        ].filter(Boolean);
        return (
          '<li><button type="button" class="adm-ticket-item" data-ticket-id="' +
          escapeHtml(t.idStr) +
          '" aria-current="' +
          String(isSelected) +
          '">' +
          '<span class="adm-ticket-top">' +
          '<span class="adm-ticket-id">#' +
          escapeHtml(t.idStr) +
          "</span>" +
          '<span class="adm-badge ' +
          badgeStatusClass(t.status) +
          '">' +
          escapeHtml(statusLabel(t.status)) +
          "</span></span>" +
          '<span class="adm-ticket-text">' +
          escapeHtml(t.text || "Без текста") +
          "</span>" +
          '<span class="adm-ticket-meta">' +
          escapeHtml(metaParts.join(" · ")) +
          "</span>" +
          (t.linkedToId !== null && t.linkedToId !== ""
            ? '<span class="adm-ticket-linked-tag">Связана с заявкой #' +
              escapeHtml(String(t.linkedToId)) +
              "</span>"
            : "") +
          (t.attachments.length > 0 || t.authStub || t.location || t.duplicateCount > 0
            ? '<span class="adm-ticket-tags">' +
              (t.duplicateCount > 0
                ? '<span class="adm-ticket-tag is-dup-root">Дублей: ' +
                  escapeHtml(String(t.duplicateCount)) +
                  "</span>"
                : "") +
              (t.attachments.length > 0
                ? '<span class="adm-ticket-tag">Файлы: ' +
                  escapeHtml(String(t.attachments.length)) +
                  "</span>"
                : "") +
              (t.attachments.some(
                (a) =>
                  a &&
                  a.kind === "video" &&
                  /^kvadratik(?:[-_.]|$)/i.test(String(a.filename || "")),
              )
                ? '<span class="adm-ticket-tag is-video">Видео 1:1</span>'
                : t.attachments.some((a) => a && a.kind === "video")
                  ? '<span class="adm-ticket-tag is-video">Видео</span>'
                  : "") +
              (t.attachments.some((a) => a && a.kind === "audio")
                ? '<span class="adm-ticket-tag">Аудио</span>'
                : "") +
              (t.location && Number.isFinite(t.location.lat) && Number.isFinite(t.location.lon)
                ? '<span class="adm-ticket-tag">Геометка</span>'
                : "") +
              (t.authStub
                ? '<span class="adm-ticket-tag">' +
                  escapeHtml(
                    t.authStubLabel ||
                      (t.authStub === "gosuslugi_stub"
                        ? "Госуслуги (заглушка)"
                        : "MAX (заглушка)"),
                  ) +
                  "</span>"
                : "") +
              "</span>"
            : "") +
          "</button></li>"
        );
      })
      .join("");

    renderPager(pagerEl, state.ticketPage, totalPages, "Заявки");

    if (focusedTicketId !== null) {
      const nextBtn = listEl.querySelector(
        '[data-ticket-id="' + CSS.escape(focusedTicketId) + '"]',
      );
      if (nextBtn) {
        nextBtn.focus({ preventScroll: true });
      }
    }
  }

  function updateDeptHint() {
    const dept = findDepartmentById($("editTicketDept").value);
    if (!dept) {
      $("editTicketDeptHint").textContent = "";
      return;
    }
    const parts = [fmtTel(dept.phone), dept.meta].filter(Boolean);
    $("editTicketDeptHint").textContent = parts.join(" · ");
  }

  function displayLocality(value) {
    return !value || value === "Весь округ" ? "Все населённые пункты" : value;
  }

  function renderTicketDetail() {
    const emptyEl = $("ticketEmptyState");
    const editorEl = $("ticketEditorWrap");

    const ticket = getSelectedTicket();

    if (!ticket) {
      emptyEl.hidden = false;
      editorEl.hidden = true;
      state.lastRenderedTicketSig = "";
      state.lastRenderedAttSig = "";
      if ($("detailAttachments")) $("detailAttachments").innerHTML = "";
      if ($("detailAttachmentsBox")) $("detailAttachmentsBox").hidden = true;
      return;
    }

    emptyEl.hidden = true;
    editorEl.hidden = false;

    $("detailId").textContent = "Заявка #" + ticket.idStr;
    document.querySelectorAll("[data-clear-field]").forEach(button => {
      button.hidden = !ticket[button.dataset.clearField];
    });
    const badgeEl = $("detailBadge");
    badgeEl.textContent = statusLabel(ticket.status);
    badgeEl.className = "adm-badge " + badgeStatusClass(ticket.status);

    const metaParts = [
      "Населённый пункт: " + displayLocality(ticket.locality),
      "Создана: " + formatDateTime(ticket.createdAt),
    ];
    if (ticket.updatedAt) {
      metaParts.push("Обновлена: " + formatDateTime(ticket.updatedAt));
    }
    if (ticket.authStub) {
      metaParts.push(
        "Вход: " + (ticket.authStubLabel || ticket.authStub),
      );
    }
    $("detailMeta").textContent = metaParts.join(" · ");
    $("detailText").textContent = ticket.text || "—";
    const point = $("detailPoint");
    const { lat, lon } = ticket.location || {};
    point.hidden = !Number.isFinite(lat) || !Number.isFinite(lon);
    point.removeAttribute("href");
    point.textContent = "";
    if (!point.hidden) {
      point.textContent = "Открыть место на Яндекс Картах · " + lat + ", " + lon + " ↗";
      point.href = "https://yandex.ru/maps/?pt=" + lon + "," + lat + ",pm2rdm&z=17";
    }

    const routingBox = $("detailRoutingBox");
    if (ticket.routingReason) {
      routingBox.hidden = false;
      $("detailRoutingReason").textContent = ticket.routingReason;
    } else {
      routingBox.hidden = true;
      $("detailRoutingReason").textContent = "";
    }

    // Подсказка возможного дубля
    const dupBox = $("detailDupBox");
    const dupText = $("detailDupText");
    const dupBtn = $("linkDupQuickBtn");
    const showDup = Boolean(
      ticket.duplicateCandidateId &&
        String(ticket.duplicateCandidateId) !== ticket.idStr &&
        !ticket.linkedToId &&
        (ticket.status === "new" || ticket.status === "in_progress"),
    );
    if (dupBox && dupText && dupBtn) {
      if (showDup) {
        const dupId = String(ticket.duplicateCandidateId);
        dupBox.hidden = false;
        dupText.textContent =
          "Найдена похожая заявка #" + dupId + ". Можно связать как дубль.";
        dupBtn.dataset.ticketId = ticket.idStr;
        dupBtn.dataset.dupId = dupId;
        dupBtn.disabled = false;
      } else {
        dupBox.hidden = true;
        dupText.textContent = "";
        delete dupBtn.dataset.ticketId;
        delete dupBtn.dataset.dupId;
      }
    }

    // Группа объединённых дублей (основная заявка и все связанные)
    const dupGroupEl = $("detailDupGroup");
    if (dupGroupEl) {
      const groupPool =
        state.allTickets.length > 0 ? state.allTickets : state.tickets;
      const rootId =
        ticket.linkedToId !== null && ticket.linkedToId !== ""
          ? String(ticket.linkedToId)
          : ticket.idStr;
      const rootTicket =
        rootId === ticket.idStr
          ? ticket
          : groupPool.find((item) => item.idStr === rootId) || null;
      const childSet = new Set();
      if (rootTicket && Array.isArray(rootTicket.duplicateIds)) {
        rootTicket.duplicateIds.forEach((cid) => childSet.add(String(cid)));
      }
      groupPool.forEach((item) => {
        if (item.linkedToId !== null && String(item.linkedToId) === rootId) {
          childSet.add(item.idStr);
        }
      });
      if (rootId !== ticket.idStr) childSet.add(ticket.idStr);
      childSet.delete(rootId);
      const childIds = Array.from(childSet);
      if (childIds.length > 0) {
        dupGroupEl.hidden = false;
        const totalInGroup = 1 + childIds.length;
        const heading =
          rootId === ticket.idStr
            ? "Группа дублей (" +
              totalInGroup +
              "): эта заявка — основная. Связанные дубли:"
            : "Группа дублей (" + totalInGroup + "): основная заявка и дубли:";
        const chips = [];
        if (rootId !== ticket.idStr) {
          chips.push(
            '<button type="button" class="adm-dup-chip is-root" data-open-ticket="' +
              escapeHtml(rootId) +
              '">Основная #' +
              escapeHtml(rootId) +
              "</button>",
          );
        }
        childIds
          .filter((cid) => cid !== ticket.idStr)
          .forEach((cid) => {
            chips.push(
              '<button type="button" class="adm-dup-chip" data-open-ticket="' +
                escapeHtml(cid) +
                '">#' +
                escapeHtml(cid) +
                "</button>",
            );
          });
        dupGroupEl.innerHTML =
          '<span class="adm-field-kicker">' +
          escapeHtml(heading) +
          '</span><div class="adm-dup-chips">' +
          chips.join("") +
          "</div>";
      } else {
        dupGroupEl.hidden = true;
        dupGroupEl.innerHTML = "";
      }
    }

    // Прикреплённые файлы
    const attBox = $("detailAttachmentsBox");
    const attGrid = $("detailAttachments");
    const atts = Array.isArray(ticket.attachments) ? ticket.attachments : [];
    const attSig = buildAttSig(ticket);
    let attachmentsDeferred = false;
    if (attBox && attGrid) {
      if (attSig !== state.lastRenderedAttSig) {
        const hasPlayingAudio = Array.from(attGrid.querySelectorAll("audio, video")).some(
          (a) => !a.paused && !a.ended,
        );
        const focusInsideAtts = Boolean(
          document.activeElement && attGrid.contains(document.activeElement),
        );
        if (hasPlayingAudio || focusInsideAtts) {
          attachmentsDeferred = true;
        } else if (atts.length === 0) {
          attBox.hidden = true;
          attGrid.innerHTML = "";
          state.lastRenderedAttSig = attSig;
        } else {
          attBox.hidden = false;
          attGrid.innerHTML = atts
            .map((a) => {
              const url = safeUrl(a.url);
              if (!url.startsWith("/api/admin/attachments/")) return "";
              const isSquareVideo =
                a.kind === "video" &&
                /^kvadratik(?:[-_.]|$)/i.test(String(a.filename || ""));
              const kindLabel =
                a.kind === "audio"
                  ? "Голосовое"
                  : isSquareVideo
                    ? "Видео · 1:1"
                    : a.kind === "video"
                      ? "Видео"
                      : a.kind === "video_frame"
                        ? "Кадр из видео"
                        : "Фото";
              const sizeInfo =
                a.originalSizeBytes && a.originalSizeBytes > a.sizeBytes
                  ? fmtFileSize(a.originalSizeBytes) + " → " + fmtFileSize(a.sizeBytes)
                  : fmtFileSize(a.sizeBytes);
              const extras = [kindLabel, sizeInfo];
              if (a.exifStripped && a.kind !== "video") extras.push("геометки удалены");
              if (
                (a.kind === "audio" || a.kind === "video") &&
                a.durationSec !== null &&
                a.durationSec !== undefined
              ) {
                extras.push(fmtDuration(a.durationSec));
              }
              const cardClass =
                a.kind === "audio"
                  ? "adm-att-card is-audio"
                  : isSquareVideo
                    ? "adm-att-card is-video is-square-video"
                    : a.kind === "video"
                      ? "adm-att-card is-video"
                      : "adm-att-card";
              const transcript = String(a.transcript || "").trim();
              const audioExtraHtml = transcript
                ? '<div class="adm-att-transcript"><strong>Расшифровка (проверьте по аудио):</strong><p>' +
                  escapeHtml(transcript) +
                  "</p></div>"
                : state.sttAvailable
                  ? '<div class="adm-att-stt-row"><button type="button" class="adm-btn-secondary adm-att-stt-btn" data-transcribe-att="' +
                    escapeHtml(String(a.id)) +
                    '">Расшифровать в текст</button><small class="adm-field-hint">Автоматическая расшифровка речи.</small></div>'
                  : '<small class="adm-field-hint">Распознавание речи сейчас недоступно. Запись можно прослушать или скачать.</small>';
              const mediaHtml =
                a.kind === "audio"
                  ? '<audio controls preload="metadata" src="' +
                    escapeHtml(url) +
                    '"></audio>' +
                    audioExtraHtml
                  : a.kind === "video"
                    ? (isSquareVideo
                        ? '<span class="adm-att-badge">Видео · 1:1</span>'
                        : "") +
                      '<div class="adm-video-wrap"><video class="adm-att-video" controls playsinline preload="metadata" aria-label="' +
                      escapeHtml(isSquareVideo ? "Видео обращения" : "Видео обращения") +
                      '" src="' +
                      escapeHtml(url) +
                      '"></video></div>'
                    : '<img src="' +
                      escapeHtml(url) +
                      '" alt="' +
                      escapeHtml(kindLabel + ": " + (a.filename || "")) +
                      '" loading="lazy" />';
              const openLinkHtml =
                a.kind === "video"
                  ? '<a class="adm-inline-link" href="' +
                    escapeHtml(url) +
                    '" target="_blank" rel="noopener noreferrer">Открыть в новой вкладке ↗</a>'
                  : "";
              return (
                '<div class="' +
                cardClass +
                '">' +
                mediaHtml +
                '<div class="adm-att-meta"><strong>' +
                escapeHtml(a.filename || kindLabel) +
                "</strong><small>" +
                escapeHtml(extras.join(" · ")) +
                '</small><div class="adm-att-links"><a class="adm-inline-link" href="' +
                escapeHtml(url) +
                '" download="' +
                escapeHtml(a.filename || "file") +
                '">Скачать файл</a>' +
                openLinkHtml +
                '<button type="button" class="adm-btn-danger" data-remove-file="' +
                escapeHtml(String(a.id)) + '">Удалить файл</button></div></div></div>'
              );
            })
            .join("");
          attGrid.querySelectorAll("video.adm-att-video").forEach((vid) => {
            vid.addEventListener("loadedmetadata", () => {
              const card = vid.closest(".adm-att-card");
              if (
                card &&
                !card.classList.contains("is-square-video") &&
                vid.videoWidth > 0 &&
                Math.abs(vid.videoWidth - vid.videoHeight) <= 4
              ) {
                card.classList.add("is-square-video");
              }
            });
            vid.addEventListener("error", () => {
              const card = vid.closest(".adm-att-card");
              if (!card || card.querySelector(".adm-video-err")) return;
              const note = document.createElement("small");
              note.className = "adm-field-hint adm-video-err";
              note.textContent =
                "Браузер не смог воспроизвести этот формат видео — откройте или скачайте файл.";
              vid.closest(".adm-video-wrap")?.after(note);
            });
          });
          state.lastRenderedAttSig = attSig;
        }
      }
    }

    // Статус
    const statusSel = $("editTicketStatus");
    if (
      !Array.from(statusSel.options).some((opt) => opt.value === ticket.status)
    ) {
      const opt = document.createElement("option");
      opt.value = ticket.status;
      opt.textContent = statusLabel(ticket.status);
      statusSel.appendChild(opt);
    }
    statusSel.value = ticket.status;
    const archBtn = $("toggleArchiveTicketBtn");
    if (archBtn) {
      archBtn.textContent =
        ticket.status === "archived" ? "Вернуть из архива" : "В архив";
      archBtn.dataset.nextStatus =
        ticket.status === "archived" ? "new" : "archived";
    }

    // Тема
    const topicSel = $("editTicketTopic");
    const topicOptions = [];
    const seenTopicValues = new Set();
    const currentTopic = ticket.topic || "";
    if (currentTopic && !STANDARD_TOPICS.includes(currentTopic)) {
      const label = TOPIC_SLUG_LABELS[currentTopic] || currentTopic;
      topicOptions.push([currentTopic, label]);
      seenTopicValues.add(currentTopic);
    }
    STANDARD_TOPICS.forEach((label) => {
      if (!seenTopicValues.has(label)) {
        topicOptions.push([label, label]);
        seenTopicValues.add(label);
      }
    });
    topicSel.innerHTML = topicOptions
      .map(
        ([val, lbl]) =>
          '<option value="' +
          escapeHtml(val) +
          '">' +
          escapeHtml(lbl) +
          "</option>",
      )
      .join("");
    topicSel.value = currentTopic || STANDARD_TOPICS[STANDARD_TOPICS.length - 1];

    // Отдел
    const deptSel = $("editTicketDept");
    const deptVal =
      ticket.departmentId !== null && ticket.departmentId !== undefined
        ? String(ticket.departmentId)
        : "";
    if (
      deptVal &&
      !Array.from(deptSel.options).some((opt) => opt.value === deptVal)
    ) {
      const opt = document.createElement("option");
      opt.value = deptVal;
      opt.textContent = ticket.departmentName || "Отдел #" + deptVal;
      deptSel.appendChild(opt);
    }
    if (deptVal) {
      deptSel.value = deptVal;
    } else if (deptSel.options.length > 0) {
      deptSel.selectedIndex = 0;
    }
    updateDeptHint();

    // Связывание с другой заявкой
    const linkSel = $("editTicketLinked");
    const pool =
      state.allTickets.length > 0 ? state.allTickets : state.tickets;
    const otherTickets = pool.filter((item) => item.idStr !== ticket.idStr);
    const linkedVal =
      ticket.linkedToId !== null && ticket.linkedToId !== undefined
        ? String(ticket.linkedToId)
        : "";
    const ownChildren = new Set(
      Array.isArray(ticket.duplicateIds) ? ticket.duplicateIds : [],
    );
    otherTickets.forEach((other) => {
      if (other.linkedToId !== null && String(other.linkedToId) === ticket.idStr) {
        ownChildren.add(other.idStr);
      }
    });
    let linkOptionsHtml = '<option value="">Отдельная заявка</option>';
    otherTickets.forEach((other) => {
      const snippet =
        other.text.length > 52 ? other.text.slice(0, 52) + "…" : other.text;
      const isOwnChild = ownChildren.has(other.idStr);
      const dupNote = isOwnChild
        ? " · уже дубль этой заявки"
        : other.linkedToId
          ? " · дубль #" + other.linkedToId
          : other.duplicateCount > 0
            ? " · основная (дублей: " + other.duplicateCount + ")"
            : "";
      const label =
        "#" +
        other.idStr +
        (other.locality ? " · " + displayLocality(other.locality) : "") +
        dupNote +
        " — " +
        snippet;
      linkOptionsHtml +=
        '<option value="' +
        escapeHtml(other.idStr) +
        '"' +
        (isOwnChild ? " disabled" : "") +
        ">" +
        escapeHtml(label) +
        "</option>";
    });
    if (
      linkedVal &&
      !otherTickets.some((item) => item.idStr === linkedVal)
    ) {
      linkOptionsHtml +=
        '<option value="' +
        escapeHtml(linkedVal) +
        '">Заявка #' +
        escapeHtml(linkedVal) +
        "</option>";
    }
    linkSel.innerHTML = linkOptionsHtml;
    linkSel.value = linkedVal;

    $("editTicketStaffNote").value = ticket.staffNote;
    $("editTicketPublicReply").value = ticket.publicReply;

    // Хронология
    const historyEl = $("detailHistory");
    if (!ticket.history || ticket.history.length === 0) {
      historyEl.innerHTML =
        '<li class="adm-history-item">Записей в истории пока нет.</li>';
    } else {
      historyEl.innerHTML = ticket.history
        .map(
          (h) =>
            '<li class="adm-history-item">' +
            '<div class="adm-history-head">' +
            '<span class="adm-history-actor">' +
            escapeHtml(h.actor || "Система") +
            (h.action ? " · " + escapeHtml(h.action) : "") +
            "</span>" +
            '<span class="adm-history-time">' +
            escapeHtml(formatDateTime(h.createdAt)) +
            "</span></div>" +
            (h.details
              ? '<p class="adm-history-details">' +
                escapeHtml(h.details) +
                "</p>"
              : "") +
            "</li>",
        )
        .join("");
    }

    if (!attachmentsDeferred) {
      state.lastRenderedTicketSig = buildTicketSig(ticket);
    }
  }

  function resolveTypedId(strVal, list) {
    if (!strVal) return null;
    const found = list.find((item) => String(item.id) === String(strVal));
    if (found) return found.id;
    return /^\d+$/.test(strVal) ? Number(strVal) : strVal;
  }

  async function removeTicketItem(button) {
    const ticket = getSelectedTicket();
    if (!ticket || button.disabled) return;
    const { clearField, removeFile } = button.dataset;
    const whole = !clearField && !removeFile;
    const type = clearField === "staffNote" ? "внутренний комментарий"
      : clearField === "publicReply" ? "публичный ответ"
      : removeFile ? "файл «" + (ticket.attachments.find(a => String(a.id) === removeFile)?.filename || removeFile) + "»"
      : "заявку со всеми файлами и историей";
    const warning = whole ? " Связанные заявки останутся самостоятельными." : "";
    const detail = (
      warning.trim() +
      (state.ticketDirty ? " Несохранённые изменения будут потеряны." : "") +
      " Отменить удаление нельзя."
    ).trim();
    const confirmed = await askConfirm({
      title: whole
        ? "Удалить заявку " + ticket.idStr + "?"
        : removeFile
          ? "Удалить вложение?"
          : clearField === "staffNote"
            ? "Удалить комментарий?"
            : "Удалить публичный ответ?",
      message: whole
        ? "Вы действительно хотите удалить заявку со всеми файлами и историей?"
        : "Заявка " + ticket.idStr + ". Удалить " + type + "?",
      detail,
      confirmLabel: whole ? "Удалить заявку" : removeFile ? "Удалить файл" : "Удалить",
      danger: true,
    });
    if (!confirmed) return;

    button.disabled = true;
    try {
      const path = removeFile ? "/api/admin/attachments/" + encodeURIComponent(removeFile)
        : "/api/admin/tickets/" + encodeURIComponent(ticket.idStr);
      await apiRequest(path, clearField ? { method: "PATCH", body: { [clearField]: "" } } : { method: "DELETE" });
      if (state.selectedTicketId === ticket.idStr) {
        state.ticketDirty = false;
        state.lastRenderedAttSig = "";
        state.lastRenderedTicketSig = "";
        if (whole) {
          state.selectedTicketId = null;
          state.selectedTicketSnapshot = null;
          renderTicketDetail();
        }
      }
      if (whole) state.allTickets = state.allTickets.filter(item => item.idStr !== ticket.idStr);
      await loadAllTicketsForLinking();
      await loadTickets({ silent: true });
      setGlobalStatus(whole ? "Заявка " + ticket.idStr + " удалена." : "Заявка " + ticket.idStr + " обновлена.", "ok");
    } catch (err) {
      if (!(err instanceof AuthError)) setGlobalStatus(err.message || "Не удалось выполнить удаление.", "error");
    } finally {
      button.disabled = false;
    }
  }

  async function handleSaveTicket(e) {
    e.preventDefault();
    const ticketId = state.selectedTicketId;
    if (!ticketId) return;

    const statusEl = $("ticketSaveStatus");
    const submitBtn = $("saveTicketBtn");
    submitBtn.disabled = true;
    setStatusMessage(statusEl, "Сохранение изменений…");

    const deptStr = $("editTicketDept").value;
    const linkStr = $("editTicketLinked").value;
    const payload = {
      status: $("editTicketStatus").value,
      topic: $("editTicketTopic").value,
      departmentId: resolveTypedId(deptStr, state.departments),
      linkedToId: linkStr ? String(linkStr) : null,
      staffNote: $("editTicketStaffNote").value.trim(),
      publicReply: $("editTicketPublicReply").value.trim(),
    };

    try {
      const resp = await apiRequest(
        "/api/admin/tickets/" + encodeURIComponent(ticketId),
        { method: "PATCH", body: payload },
      );

      const updatedRaw =
        resp && resp.ticket && typeof resp.ticket === "object"
          ? resp.ticket
          : resp && resp.id !== undefined
            ? resp
            : null;
      let savedLinkedTo = "";
      if (updatedRaw) {
        const normalized = normalizeTicket(updatedRaw);
        savedLinkedTo = normalized.linkedToId ? String(normalized.linkedToId) : "";
        upsertAllTicket(normalized);
        if (state.selectedTicketId === ticketId) {
          state.selectedTicketSnapshot = normalized;
          state.selectedTicketId = normalized.idStr;
        }
      }

      if (state.selectedTicketId === ticketId) {
        state.ticketDirty = false;
      }
      const hasFilters = Boolean(
        state.filters.status ||
          state.filters.department_id ||
          state.filters.q,
      );
      const refreshTasks = [loadTickets({ silent: true }), loadContent({ silent: true })];
      if (hasFilters) {
        refreshTasks.push(loadAllTicketsForLinking());
      }
      await Promise.all(refreshTasks);
      if (hasFilters && !state.ticketDirty) {
        renderTicketDetail();
      }

      const resolvedNote =
        payload.linkedToId && savedLinkedTo && savedLinkedTo !== payload.linkedToId
          ? " Связана с основной заявкой #" +
            savedLinkedTo +
            " (через дубль #" +
            payload.linkedToId +
            ")."
          : "";
      setStatusMessage(
        statusEl,
        "Изменения по заявке #" + ticketId + " сохранены." + resolvedNote,
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось сохранить заявку.",
        true,
      );
    } finally {
      submitBtn.disabled = false;
    }
  }

  async function handleToggleArchiveTicket() {
    const ticketId = state.selectedTicketId;
    const btn = $("toggleArchiveTicketBtn");
    if (!ticketId || !btn) return;
    const nextStatus = btn.dataset.nextStatus === "new" ? "new" : "archived";
    const statusEl = $("ticketSaveStatus");
    btn.disabled = true;
    setStatusMessage(
      statusEl,
      nextStatus === "archived" ? "Перенос в архив…" : "Возврат из архива…",
    );
    try {
      const resp = await apiRequest(
        "/api/admin/tickets/" + encodeURIComponent(ticketId),
        { method: "PATCH", body: { status: nextStatus } },
      );
      const updatedRaw =
        resp && resp.ticket && typeof resp.ticket === "object"
          ? resp.ticket
          : resp && resp.id !== undefined
            ? resp
            : null;
      if (updatedRaw) {
        const normalized = normalizeTicket(updatedRaw);
        upsertAllTicket(normalized);
        if (state.selectedTicketId === ticketId) {
          state.selectedTicketSnapshot = normalized;
          state.selectedTicketId = normalized.idStr;
          state.ticketDirty = false;
        }
      }
      const hasFilters = Boolean(
        state.filters.status ||
          state.filters.department_id ||
          state.filters.q,
      );
      const refreshTasks = [loadTickets({ silent: true }), loadContent({ silent: true })];
      if (hasFilters) refreshTasks.push(loadAllTicketsForLinking());
      await Promise.all(refreshTasks);
      if (hasFilters && !state.ticketDirty) renderTicketDetail();
      setStatusMessage(
        statusEl,
        nextStatus === "archived"
          ? "Заявка #" + ticketId + " перемещена в архив."
          : "Заявка #" + ticketId + " возвращена из архива.",
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось обновить статус.", true);
    } finally {
      btn.disabled = false;
    }
  }

  async function handleLinkDuplicateQuick() {
    const btn = $("linkDupQuickBtn");
    const ticketId = (btn && btn.dataset.ticketId) || state.selectedTicketId;
    const dupId = btn && btn.dataset.dupId ? String(btn.dataset.dupId) : "";
    if (!ticketId || !dupId || dupId === ticketId) return;

    const statusEl = $("ticketSaveStatus");
    if (btn) btn.disabled = true;
    setStatusMessage(statusEl, "Связывание с заявкой #" + dupId + "…");

    try {
      const resp = await apiRequest(
        "/api/admin/tickets/" + encodeURIComponent(ticketId),
        {
          method: "PATCH",
          body: { status: "linked", linkedToId: dupId },
        },
      );
      const updatedRaw =
        resp && resp.ticket && typeof resp.ticket === "object"
          ? resp.ticket
          : resp && resp.id !== undefined
            ? resp
            : null;
      let finalDupId = dupId;
      if (updatedRaw) {
        const normalized = normalizeTicket(updatedRaw);
        if (normalized.linkedToId) finalDupId = String(normalized.linkedToId);
        upsertAllTicket(normalized);
        if (state.selectedTicketId === ticketId) {
          state.selectedTicketSnapshot = normalized;
          state.selectedTicketId = normalized.idStr;
        }
      }
      if (state.selectedTicketId === ticketId) {
        state.ticketDirty = false;
      }

      const hasFilters = Boolean(
        state.filters.status ||
          state.filters.department_id ||
          state.filters.q,
      );
      const refreshTasks = [
        loadTickets({ silent: true }),
        loadContent({ silent: true }),
      ];
      if (hasFilters) {
        refreshTasks.push(loadAllTicketsForLinking());
      }
      await Promise.all(refreshTasks);
      if (hasFilters && !state.ticketDirty) {
        renderTicketDetail();
      }

      setStatusMessage(
        statusEl,
        finalDupId !== dupId
          ? "Заявка #" +
            ticketId +
            " связана с основной заявкой #" +
            finalDupId +
            " (через дубль #" +
            dupId +
            ")."
          : "Заявка #" + ticketId + " связана как дубль с #" + finalDupId + ".",
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось связать заявку как дубль.",
        true,
      );
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  function exportTicketsCsv() {
    if (state.tickets.length === 0) {
      setGlobalStatus("Нет заявок для экспорта по текущему фильтру.");
      return;
    }
    const headers = [
      "ID",
      "Статус",
      "Тема",
      "Отдел",
      "Посёлок",
      "Вход",
      "Вложений",
      "Связана с",
      "Текст",
      "Публичный ответ",
      "Внутренняя заметка (внутренний экспорт)",
      "Создана",
      "Обновлена",
    ];
    const rows = state.tickets.map((t) => {
      const dept = findDepartmentById(t.departmentId);
      const deptLabel = t.departmentName || (dept ? dept.name : "");
      const topicLabel = TOPIC_SLUG_LABELS[t.topic] || t.topic || "";
      const authLabel = t.authStub
        ? t.authStubLabel ||
          (t.authStub === "gosuslugi_stub"
            ? "Госуслуги (заглушка)"
            : t.authStub === "max_stub"
              ? "MAX (заглушка)"
              : t.authStub)
        : "Без входа";
      return [
        t.idStr,
        statusLabel(t.status),
        topicLabel,
        deptLabel,
        t.locality || "",
        authLabel,
        String(Array.isArray(t.attachments) ? t.attachments.length : 0),
        t.linkedToId !== null && t.linkedToId !== "" ? String(t.linkedToId) : "",
        t.text || "",
        t.publicReply || "",
        t.staffNote || "",
        t.createdAt ? formatDateTime(t.createdAt) : "",
        t.updatedAt ? formatDateTime(t.updatedAt) : "",
      ];
    });
    downloadCsv("nesterov-tickets-internal-" + getTodayIso() + ".csv", headers, rows);
    setGlobalStatus(
      "Экспортировано заявок: " + rows.length + " (внутренний экспорт, без кодов отслеживания).",
      "ok",
    );
  }

  function exportAuditCsv() {
    if (state.auditLog.length === 0) {
      setStatusMessage($("auditStatus"), "Журнал аудита пуст — экспортировать нечего.");
      return;
    }
    const headers = [
      "Время",
      "Исполнитель",
      "Сущность",
      "ID сущности",
      "Действие",
      "Подробности",
    ];
    const rows = state.auditLog.map((item) => {
      const entityLabel =
        ENTITY_LABELS[item.entityType.toLowerCase()] || item.entityType || "";
      return [
        item.createdAt ? formatDateTime(item.createdAt) : "",
        item.actor || "staff",
        entityLabel,
        item.entityId || "",
        item.action || "",
        item.details || "",
      ];
    });
    downloadCsv("nesterov-audit-internal-" + getTodayIso() + ".csv", headers, rows);
    setStatusMessage(
      $("auditStatus"),
      "Экспортировано записей журнала: " + rows.length + " (внутренний экспорт).",
    );
  }

  /* ---------- Отрисовка CMS («Новости и извещения») ---------- */

  function renderPublications() {
    const listEl = $("pubList");
    const count = state.publications.length;
    $("tabPubsCount").textContent = String(count);
    $("pubListMeta").textContent =
      count === 0
        ? "Публикаций пока нет"
        : "Всего в базе: " +
          count +
          " " +
          pluralize(count, "публикация", "публикации", "публикаций");

    if (count === 0) {
      listEl.innerHTML =
        '<div class="adm-card adm-empty-box"><p>Список публикаций пуст. Добавьте первую новость или извещение в форме справа.</p></div>';
      return;
    }

    const todayIso = getTodayIso();

    listEl.innerHTML = state.publications
      .map((p) => {
        const isExpired = Boolean(p.expired || (p.validUntil && p.validUntil < todayIso));
        const isEditing = state.editingPubId === p.idStr;
        const badges = [];
        badges.push(
          p.published
            ? '<span class="adm-badge adm-badge-published">Опубликовано</span>'
            : '<span class="adm-badge adm-badge-hidden">Скрыто</span>',
        );
        if (isExpired) {
          badges.push(
            '<span class="adm-badge adm-badge-expired">Срок истёк</span>',
          );
        } else if (p.validUntil) {
          badges.push(
            '<span class="adm-badge adm-badge-valid">До ' +
              escapeHtml(formatDateTime(p.validUntil)) +
              "</span>",
          );
        }
        if (p.category) {
          badges.push(
            '<span class="adm-badge adm-badge-cat">' +
              escapeHtml(p.category) +
              "</span>",
          );
        }

        return (
          '<article class="adm-pub-card' +
          (isEditing ? " is-editing" : "") +
          '">' +
          '<div class="adm-pub-badges">' +
          badges.join("") +
          '<span class="adm-pub-date">' +
          escapeHtml(p.pubDate || "Без даты") +
          "</span></div>" +
          "<h3>" +
          escapeHtml(p.title || "Без заголовка") +
          "</h3>" +
          '<p class="adm-pub-summary">' +
          escapeHtml(p.summary) +
          "</p>" +
          (p.keywords
            ? '<p class="adm-pub-kw">Ключевые слова: ' +
              escapeHtml(p.keywords) +
              "</p>"
            : "") +
          '<div class="adm-pub-actions">' +
          '<button type="button" class="adm-btn-secondary" data-pub-action="edit" data-pub-id="' +
          escapeHtml(p.idStr) +
          '">Редактировать</button>' +
          '<button type="button" class="adm-btn-secondary" data-pub-action="toggle" data-pub-id="' +
          escapeHtml(p.idStr) +
          '">' +
          (p.published ? "Скрыть" : "Опубликовать") +
          "</button>" +
          '<button type="button" class="adm-btn-danger" data-pub-action="delete" data-pub-id="' +
          escapeHtml(p.idStr) +
          '">Удалить</button>' +
          "</div></article>"
        );
      })
      .join("");
  }

  function resetPubForm(clearStatus = true) {
    state.editingPubId = null;
    $("pubEditId").value = "";
    $("pubFormTitle").textContent = "Новая публикация";
    $("pubSubmitBtn").textContent = "Добавить публикацию";
    $("pubCancelBtn").hidden = true;
    $("pubDate").value = getTodayRuLabel();
    $("pubCategory").value = "Извещение";
    $("pubTitle").value = "";
    $("pubSummary").value = "";
    $("pubKeywords").value = "";
    $("pubValidUntil").value = "";
    $("pubPublished").checked = true;
    if (clearStatus) setStatusMessage($("pubFormStatus"), "");
    renderPublications();
  }

  function startEditPublication(pubId) {
    const pub = state.publications.find((p) => p.idStr === String(pubId));
    if (!pub) return;
    state.editingPubId = pub.idStr;
    $("pubEditId").value = pub.idStr;
    $("pubFormTitle").textContent = "Редактирование публикации";
    $("pubSubmitBtn").textContent = "Сохранить публикацию";
    $("pubCancelBtn").hidden = false;
    $("pubDate").value = pub.pubDate;
    $("pubCategory").value = pub.category;
    $("pubTitle").value = pub.title;
    $("pubSummary").value = pub.summary;
    $("pubKeywords").value = pub.keywords;
    $("pubValidUntil").value = pub.validUntil || "";
    $("pubPublished").checked = Boolean(pub.published);
    setStatusMessage($("pubFormStatus"), "");
    renderPublications();
    const card = $("pubEditorCard");
    if (card) {
      const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      card.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "nearest" });
    }
    $("pubTitle").focus();
  }

  async function handlePubSubmit(e) {
    e.preventDefault();
    const statusEl = $("pubFormStatus");
    const submitBtn = $("pubSubmitBtn");

    const payload = {
      pubDate: $("pubDate").value.trim(),
      category: $("pubCategory").value.trim(),
      title: $("pubTitle").value.trim(),
      summary: $("pubSummary").value.trim(),
      keywords: $("pubKeywords").value.trim(),
      validUntil: $("pubValidUntil").value.trim(),
      published: Boolean($("pubPublished").checked),
    };

    if (!payload.pubDate || !payload.category || !payload.title || !payload.summary) {
      setStatusMessage(
        statusEl,
        "Заполните дату, рубрику, заголовок и краткий текст публикации.",
        true,
      );
      return;
    }
    if (payload.title.length < 3 || payload.summary.length < 3) {
      setStatusMessage(
        statusEl,
        "Заголовок и краткий текст должны содержать не менее 3 символов.",
        true,
      );
      return;
    }

    const editId = $("pubEditId").value.trim();
    submitBtn.disabled = true;
    setStatusMessage(statusEl, "Сохранение…");

    try {
      if (editId) {
        await apiRequest("/api/admin/publications/" + encodeURIComponent(editId), {
          method: "PATCH",
          body: payload,
        });
        await loadContent({ silent: true });
        resetPubForm(false);
        setStatusMessage(statusEl, "Публикация обновлена.");
      } else {
        await apiRequest("/api/admin/publications", {
          method: "POST",
          body: payload,
        });
        await loadContent({ silent: true });
        resetPubForm(false);
        setStatusMessage(statusEl, "Публикация добавлена.");
      }
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось сохранить публикацию.",
        true,
      );
    } finally {
      submitBtn.disabled = false;
    }
  }

  async function handleTogglePublication(pubId) {
    const pub = state.publications.find((p) => p.idStr === String(pubId));
    if (!pub) return;
    const statusEl = $("pubActionStatus");
    const nextPublished = !pub.published;
    setStatusMessage(statusEl, "Обновление статуса публикации…");
    try {
      await apiRequest("/api/admin/publications/" + encodeURIComponent(pub.idStr), {
        method: "PATCH",
        body: {
          pubDate: pub.pubDate,
          category: pub.category,
          title: pub.title,
          summary: pub.summary,
          keywords: pub.keywords,
          validUntil: pub.validUntil || "",
          published: nextPublished,
        },
      });
      await loadContent({ silent: true });
      setStatusMessage(
        statusEl,
        nextPublished
          ? "Публикация «" + pub.title + "» опубликована."
          : "Публикация «" + pub.title + "» скрыта.",
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось изменить статус публикации.",
        true,
      );
    }
  }

  async function handleDeletePublication(pubId) {
    const pub = state.publications.find((p) => p.idStr === String(pubId));
    if (!pub) return;
    const statusEl = $("pubActionStatus");
    const confirmed = await askConfirm({
      title: "Удалить публикацию?",
      message: "Удалить публикацию «" + pub.title + "»?",
      detail: "Отменить удаление нельзя.",
      confirmLabel: "Удалить",
      danger: true,
    });
    if (!confirmed) return;
    setStatusMessage(statusEl, "Удаление публикации…");
    try {
      await apiRequest("/api/admin/publications/" + encodeURIComponent(pub.idStr), {
        method: "DELETE",
      });
      if (state.editingPubId === pub.idStr) {
        resetPubForm(true);
      }
      await loadContent({ silent: true });
      setStatusMessage(statusEl, "Публикация «" + pub.title + "» удалена.");
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось удалить публикацию.",
        true,
      );
    }
  }

  /* ---------- Отрисовка CMS («Гид по муниципальному округу») ---------- */

  function populateGuideSelects() {
    const locSel = $("guideLocality");
    if (locSel && locSel.options.length === 0) {
      locSel.innerHTML = GUIDE_LOCALITIES.map(
        (name) =>
          '<option value="' + escapeHtml(name) + '">' + escapeHtml(name === "Весь округ" ? "Весь муниципальный округ" : name) + "</option>",
      ).join("");
    }
    const filterSel = $("guideFilterLocality");
    if (filterSel && filterSel.options.length <= 1) {
      const prev = filterSel.value;
      filterSel.innerHTML =
        '<option value="">Все населённые пункты</option>' +
        GUIDE_LOCALITIES.map(
          (name) =>
            '<option value="' + escapeHtml(name) + '">' + escapeHtml(name === "Весь округ" ? "Весь муниципальный округ" : name) + "</option>",
        ).join("");
      filterSel.value = prev;
    }
    const photoSel = $("guidePhoto");
    if (photoSel && photoSel.options.length === 0) {
      photoSel.innerHTML = GUIDE_PHOTOS.map(
        ([val, label]) =>
          '<option value="' + escapeHtml(val) + '">' + escapeHtml(label) + "</option>",
      ).join("");
    }
  }

  function renderGuides() {
    const listEl = $("guideList");
    if (!listEl) return;
    populateGuideSelects();
    const total = state.guides.length;
    if ($("tabGuidesCount")) $("tabGuidesCount").textContent = String(total);

    const filterLoc = state.guideFilterLocality || "";
    const items = filterLoc
      ? state.guides.filter((g) => g.locality === filterLoc)
      : state.guides;

    const metaEl = $("guideListMeta");
    if (metaEl) {
      metaEl.textContent =
        total === 0
          ? "Карточек гида пока нет"
          : filterLoc
            ? "Показано: " + items.length + " из " + total + " · " + filterLoc
            : "Всего в базе: " +
              total +
              " " +
              pluralize(total, "карточка", "карточки", "карточек");
    }

    if (items.length === 0) {
      listEl.innerHTML =
        '<div class="adm-card adm-empty-box"><p>' +
        (filterLoc
          ? "Для «" + escapeHtml(filterLoc) + "» карточек гида пока нет. Добавьте новую в форме справа."
          : "Список карточек гида пуст. Добавьте первую в форме справа.") +
        "</p></div>";
      return;
    }

    listEl.innerHTML = items
      .map((g) => {
        const isEditing = state.editingGuideId === g.idStr;
        const badges = [
          g.published
            ? '<span class="adm-badge adm-badge-published">Опубликовано</span>'
            : '<span class="adm-badge adm-badge-hidden">Скрыто</span>',
          '<span class="adm-badge adm-badge-cat">' +
            escapeHtml(displayLocality(g.locality)) +
            "</span>",
        ];
        if (g.isPrimary) {
          badges.push(
            '<span class="adm-badge adm-badge-valid">Основная на главной</span>',
          );
        }
        const safePhoto =
          g.photo && /^assets\/[A-Za-z0-9._-]+\.(?:jpg|jpeg|png|webp)$/.test(g.photo)
            ? g.photo
            : "";
        return (
          '<article class="adm-pub-card' +
          (isEditing ? " is-editing" : "") +
          '">' +
          '<div class="adm-pub-badges">' +
          badges.join("") +
          (g.spot
            ? '<span class="adm-pub-date">' + escapeHtml(g.spot) + "</span>"
            : "") +
          "</div>" +
          (safePhoto
            ? '<img class="adm-guide-thumb" src="' +
              escapeHtml(safePhoto) +
              '" alt="' +
              escapeHtml(g.photoAlt || g.title) +
              '" loading="lazy" />'
            : "") +
          "<h3>" +
          escapeHtml(g.title || "Без названия") +
          "</h3>" +
          '<p class="adm-pub-summary">' +
          escapeHtml(g.summary) +
          "</p>" +
          (g.note
            ? '<p class="adm-pub-kw">Памятка: ' + escapeHtml(g.note) + "</p>"
            : "") +
          '<div class="adm-pub-actions">' +
          '<button type="button" class="adm-btn-secondary" data-guide-action="edit" data-guide-id="' +
          escapeHtml(g.idStr) +
          '">Редактировать</button>' +
          '<button type="button" class="adm-btn-secondary" data-guide-action="toggle" data-guide-id="' +
          escapeHtml(g.idStr) +
          '">' +
          (g.published ? "Скрыть" : "Опубликовать") +
          "</button>" +
          '<button type="button" class="adm-btn-danger" data-guide-action="delete" data-guide-id="' +
          escapeHtml(g.idStr) +
          '">Удалить</button>' +
          "</div></article>"
        );
      })
      .join("");
  }

  function resetGuideForm(clearStatus = true) {
    populateGuideSelects();
    state.editingGuideId = null;
    if ($("guideEditId")) $("guideEditId").value = "";
    if ($("guideFormTitle")) $("guideFormTitle").textContent = "Новая карточка гида";
    if ($("guideSubmitBtn")) $("guideSubmitBtn").textContent = "Добавить карточку";
    if ($("guideCancelBtn")) $("guideCancelBtn").hidden = true;
    if ($("guideLocality")) {
      $("guideLocality").value = state.guideFilterLocality || "Нестеров";
    }
    if ($("guideTitle")) $("guideTitle").value = "";
    if ($("guideSpot")) $("guideSpot").value = "";
    if ($("guideSummary")) $("guideSummary").value = "";
    if ($("guideNote")) $("guideNote").value = "";
    if ($("guidePhoto")) $("guidePhoto").value = "";
    if ($("guidePhotoAlt")) $("guidePhotoAlt").value = "";
    if ($("guideIsPrimary")) $("guideIsPrimary").checked = false;
    if ($("guidePublished")) $("guidePublished").checked = true;
    if (clearStatus && $("guideFormStatus")) setStatusMessage($("guideFormStatus"), "");
    renderGuides();
  }

  function startEditGuide(guideId) {
    populateGuideSelects();
    const g = state.guides.find((item) => item.idStr === String(guideId));
    if (!g) return;
    state.editingGuideId = g.idStr;
    $("guideEditId").value = g.idStr;
    $("guideFormTitle").textContent = "Редактирование карточки гида";
    $("guideSubmitBtn").textContent = "Сохранить карточку";
    $("guideCancelBtn").hidden = false;
    const locSel = $("guideLocality");
    if (!Array.from(locSel.options).some((o) => o.value === g.locality)) {
      const opt = document.createElement("option");
      opt.value = g.locality;
      opt.textContent = g.locality;
      locSel.appendChild(opt);
    }
    locSel.value = g.locality;
    $("guideTitle").value = g.title;
    $("guideSpot").value = g.spot;
    $("guideSummary").value = g.summary;
    $("guideNote").value = g.note;
    $("guidePhoto").value = g.photo || "";
    $("guidePhotoAlt").value = g.photoAlt || "";
    $("guideIsPrimary").checked = Boolean(g.isPrimary);
    $("guidePublished").checked = Boolean(g.published);
    setStatusMessage($("guideFormStatus"), "");
    renderGuides();
    const card = $("guideEditorCard");
    if (card) {
      const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      card.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "nearest" });
    }
    $("guideTitle").focus();
  }

  async function handleGuideSubmit(e) {
    e.preventDefault();
    const statusEl = $("guideFormStatus");
    const submitBtn = $("guideSubmitBtn");
    const payload = {
      locality: $("guideLocality").value.trim(),
      title: $("guideTitle").value.trim(),
      spot: $("guideSpot").value.trim(),
      summary: $("guideSummary").value.trim(),
      note: $("guideNote").value.trim(),
      photo: $("guidePhoto").value.trim(),
      photoAlt: $("guidePhotoAlt").value.trim(),
      isPrimary: $("guideIsPrimary").checked,
      published: $("guidePublished").checked,
    };
    if (!payload.locality) {
      setStatusMessage(statusEl, "Выберите населённый пункт.", true);
      $("guideLocality").focus();
      return;
    }
    if (payload.title.length < 2) {
      setStatusMessage(statusEl, "Укажите название места (минимум 2 символа).", true);
      $("guideTitle").focus();
      return;
    }
    if (payload.summary.length < 3) {
      setStatusMessage(statusEl, "Добавьте описание (минимум 3 символа).", true);
      $("guideSummary").focus();
      return;
    }
    submitBtn.disabled = true;
    const isEdit = Boolean(state.editingGuideId);
    setStatusMessage(statusEl, isEdit ? "Сохранение карточки…" : "Добавление карточки…");
    try {
      if (isEdit) {
        await apiRequest(
          "/api/admin/guides/" + encodeURIComponent(state.editingGuideId),
          { method: "PATCH", body: payload },
        );
      } else {
        await apiRequest("/api/admin/guides", { method: "POST", body: payload });
      }
      await loadContent({ silent: true });
      resetGuideForm(false);
      setStatusMessage(
        statusEl,
        isEdit
          ? "Карточка гида «" + payload.title + "» сохранена."
          : "Карточка гида «" + payload.title + "» (" + payload.locality + ") добавлена.",
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось сохранить карточку гида.", true);
    } finally {
      submitBtn.disabled = false;
    }
  }

  async function handleToggleGuide(guideId) {
    const g = state.guides.find((item) => item.idStr === String(guideId));
    if (!g) return;
    const statusEl = $("guideActionStatus");
    setStatusMessage(statusEl, "Обновление статуса…");
    try {
      await apiRequest("/api/admin/guides/" + encodeURIComponent(g.idStr), {
        method: "PATCH",
        body: { published: !g.published },
      });
      await loadContent({ silent: true });
      setStatusMessage(
        statusEl,
        !g.published
          ? "Карточка «" + g.title + "» опубликована."
          : "Карточка «" + g.title + "» скрыта.",
      );
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось изменить статус.", true);
    }
  }

  async function handleDeleteGuide(guideId) {
    const g = state.guides.find((item) => item.idStr === String(guideId));
    if (!g) return;
    const statusEl = $("guideActionStatus");
    const confirmed = await askConfirm({
      title: "Удалить карточку гида?",
      message: "Удалить карточку «" + g.title + "»?",
      detail: "Отменить удаление нельзя.",
      confirmLabel: "Удалить",
      danger: true,
    });
    if (!confirmed) return;
    setStatusMessage(statusEl, "Удаление карточки…");
    try {
      await apiRequest("/api/admin/guides/" + encodeURIComponent(g.idStr), {
        method: "DELETE",
      });
      if (state.editingGuideId === g.idStr) {
        resetGuideForm(true);
      }
      await loadContent({ silent: true });
      setStatusMessage(statusEl, "Карточка гида «" + g.title + "» удалена.");
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось удалить карточку.", true);
    }
  }

  /* ---------- Студия прямого эфира (WebRTC 1-to-N из /admin) ---------- */

  function waitIceComplete(pc, timeoutMs = 2500) {
    if (pc.iceGatheringState === "complete") return Promise.resolve();
    return new Promise((resolve) => {
      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        pc.removeEventListener("icegatheringstatechange", onChange);
        resolve();
      };
      const onChange = () => {
        if (pc.iceGatheringState === "complete") finish();
      };
      pc.addEventListener("icegatheringstatechange", onChange);
      window.setTimeout(finish, timeoutMs);
    });
  }

  function updateStudioUi() {
    const badge = $("studioBadge");
    const startBtn = $("studioStartBtn");
    const stopBtn = $("studioStopBtn");
    const tools = $("studioLiveTools");
    const placeholder = $("studioPlaceholder");
    const meta = $("studioMeta");
    const muteBtn = $("studioMuteBtn");
    const camBtn = $("studioCamBtn");
    const screenBtn = $("studioScreenBtn");
    const video = $("studioPreview");
    if (!badge) return;

    if (studio.active) {
      badge.className = "adm-badge adm-badge-studio-live";
      badge.textContent = "В ЭФИРЕ · зрителей: " + studio.viewerCount;
      if (startBtn) startBtn.hidden = true;
      if (stopBtn) stopBtn.hidden = false;
      if (tools) tools.hidden = false;
      if (placeholder) placeholder.hidden = true;
      if (meta) {
        meta.textContent =
          "Трансляция открыта на главной странице. Подключено зрителей: " +
          studio.viewerCount +
          " из " +
          studio.maxViewers +
          ".";
      }
      if (muteBtn) {
        muteBtn.textContent = studio.micMuted ? "Вкл. микрофон" : "Выкл. микрофон";
        muteBtn.setAttribute("aria-pressed", String(studio.micMuted));
      }
      if (camBtn) {
        camBtn.textContent = studio.camMuted ? "Вкл. камеру" : "Выкл. камеру";
        camBtn.setAttribute("aria-pressed", String(studio.camMuted));
      }
      if (screenBtn) {
        screenBtn.textContent = studio.screenTrack ? "Вернуть камеру" : "Показать экран";
        screenBtn.setAttribute("aria-pressed", String(Boolean(studio.screenTrack)));
      }
      if (video) {
        video.classList.toggle("is-mirror", !studio.screenTrack);
      }
    } else {
      badge.className = "adm-badge adm-badge-hidden";
      badge.textContent = "Не в эфире";
      if (startBtn) {
        startBtn.hidden = false;
        startBtn.disabled = false;
      }
      if (stopBtn) stopBtn.hidden = true;
      if (tools) tools.hidden = true;
      if (placeholder) placeholder.hidden = false;
      if (meta) {
        meta.textContent =
          "При нажатии «Начать эфир с камеры» блок сразу появится на главной. После завершения или закрытия вкладки он скроется.";
      }
    }
  }

  function closeStudioPeer(viewerId) {
    const entry = studio.peers.get(viewerId);
    if (!entry) return;
    studio.peers.delete(viewerId);
    try {
      entry.pc.close();
    } catch {}
  }

  async function createStudioOfferForViewer(viewerId) {
    if (!studio.active || !studio.stream || studio.peers.has(viewerId)) return;
    if (typeof RTCPeerConnection === "undefined") return;
    const pc = new RTCPeerConnection({ iceServers: studio.iceServers });
    const entry = { pc, senders: [], answerSet: false };
    studio.peers.set(viewerId, entry);
    studio.stream.getTracks().forEach((track) => {
      const activeTrack =
        track.kind === "video" && studio.screenTrack ? studio.screenTrack : track;
      entry.senders.push(pc.addTrack(activeTrack, studio.stream));
    });
    pc.onconnectionstatechange = () => {
      if (pc.connectionState === "failed" || pc.connectionState === "closed") {
        closeStudioPeer(viewerId);
      }
    };
    try {
      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);
      await waitIceComplete(pc, 2500);
      if (!studio.active || !studio.peers.has(viewerId)) return;
      await apiRequest("/api/admin/broadcast/studio/offer", {
        method: "POST",
        body: {
          sessionId: studio.sessionId,
          viewerId,
          offer: {
            type: pc.localDescription.type,
            sdp: pc.localDescription.sdp,
          },
        },
      });
    } catch {
      closeStudioPeer(viewerId);
    }
  }

  async function pollStudioSignaling() {
    if (!studio.active || studio.pollBusy || !state.authenticated) return;
    studio.pollBusy = true;
    try {
      const res = await apiRequest("/api/admin/broadcast/studio/poll", {
        method: "POST",
        body: { sessionId: studio.sessionId },
      });
      if (!studio.active) return;
      if (!res || !res.active) {
        await stopStudioBroadcast({ notifyServer: false, reason: "Сессия эфира завершена сервером." });
        return;
      }
      const activeIds = new Set(Array.isArray(res.viewerIds) ? res.viewerIds : []);
      Array.from(studio.peers.keys()).forEach((vid) => {
        if (!activeIds.has(vid)) closeStudioPeer(vid);
      });
      studio.viewerCount = Number(res.viewerCount || 0);
      updateStudioUi();
      const pending = Array.isArray(res.pendingViewers) ? res.pendingViewers : [];
      pending.forEach((vid) => {
        createStudioOfferForViewer(vid);
      });
      const answers = res.answers && typeof res.answers === "object" ? res.answers : {};
      for (const [vid, ans] of Object.entries(answers)) {
        const entry = studio.peers.get(vid);
        if (!entry || entry.answerSet || !ans || !ans.sdp) continue;
        entry.answerSet = true;
        try {
          await entry.pc.setRemoteDescription(new RTCSessionDescription(ans));
        } catch {
          closeStudioPeer(vid);
        }
      }
    } catch (err) {
      if (err instanceof AuthError) {
        await stopStudioBroadcast({ notifyServer: false });
      }
    } finally {
      studio.pollBusy = false;
    }
  }

  async function startStudioBroadcast() {
    const statusEl = $("studioStatus");
    const startBtn = $("studioStartBtn");
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setStatusMessage(
        statusEl,
        "Браузер не поддерживает доступ к камере (нужен HTTPS или localhost).",
        true,
      );
      return;
    }
    if (typeof RTCPeerConnection === "undefined") {
      setStatusMessage(statusEl, "Браузер не поддерживает WebRTC.", true);
      return;
    }
    if (startBtn) startBtn.disabled = true;
    setStatusMessage(statusEl, "Запрос доступа к камере и микрофону…");

    let stream = null;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: "user" },
        audio: true,
      });
    } catch {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      } catch (err2) {
        if (startBtn) startBtn.disabled = false;
        setStatusMessage(
          statusEl,
          "Не удалось включить камеру. Проверьте разрешение в браузере (" +
            (err2 && err2.name ? err2.name : "ошибка доступа") +
            ").",
          true,
        );
        return;
      }
    }

    try {
      // Сохраним актуальный заголовок и описание из формы (не меняя внешнюю ссылку и статус архива)
      const titleVal = ($("bcTitle") && $("bcTitle").value.trim()) || "";
      if (titleVal.length >= 3) {
        await apiRequest("/api/admin/broadcast", {
          method: "PATCH",
          body: {
            title: titleVal,
            speaker: ($("bcSpeaker") && $("bcSpeaker").value.trim()) || "",
            scheduledAt: ($("bcScheduledAt") && $("bcScheduledAt").value.trim()) || "",
            summary: ($("bcSummary") && $("bcSummary").value.trim()) || "",
            questionsOpen: $("bcQuestionsOpen") ? $("bcQuestionsOpen").checked : true,
          },
        }).catch(() => {});
      }

      const started = await apiRequest("/api/admin/broadcast/studio/start", {
        method: "POST",
        body: {},
      });
      studio.active = true;
      studio.sessionId = started.sessionId || "";
      studio.maxViewers = Number(started.maxViewers || 15);
      studio.iceServers = Array.isArray(started.iceServers) ? started.iceServers : [];
      studio.stream = stream;
      studio.screenTrack = null;
      studio.micMuted = false;
      studio.camMuted = false;
      studio.viewerCount = 0;

      const video = $("studioPreview");
      if (video) {
        video.srcObject = stream;
        video.play().catch(() => {});
      }
      updateStudioUi();
      const hasAudio = stream.getAudioTracks().length > 0;
      setStatusMessage(
        statusEl,
        hasAudio
          ? "Эфир запущен! Блок трансляции появился на главной странице."
          : "Эфир запущен (без микрофона). Блок трансляции появился на главной.",
      );
      window.clearInterval(studio.pollTimer);
      studio.pollTimer = window.setInterval(pollStudioSignaling, 1200);
      pollStudioSignaling();
      updateAdminCommentsComposer();
      syncCommentsPolling();
    } catch (err) {
      stream.getTracks().forEach((t) => {
        try { t.stop(); } catch {}
      });
      if (startBtn) startBtn.disabled = false;
      if (!(err instanceof AuthError)) {
        setStatusMessage(statusEl, err.message || "Не удалось запустить эфир.", true);
      }
    }
  }

  async function stopStudioBroadcast({ notifyServer = true, keepalive = false, reason = "" } = {}) {
    const wasActive = studio.active;
    studio.active = false;
    studio.sessionId = "";
    studio.viewerCount = 0;
    window.clearInterval(studio.pollTimer);
    studio.pollTimer = null;
    Array.from(studio.peers.keys()).forEach(closeStudioPeer);
    if (studio.screenTrack) {
      try { studio.screenTrack.stop(); } catch {}
      studio.screenTrack = null;
    }
    if (studio.stream) {
      studio.stream.getTracks().forEach((t) => {
        try { t.stop(); } catch {}
      });
      studio.stream = null;
    }
    const video = $("studioPreview");
    if (video) video.srcObject = null;
    updateStudioUi();
    updateAdminCommentsComposer();
    syncCommentsPolling();
    if (wasActive && notifyServer) {
      try {
        if (keepalive && state.token) {
          fetch("/api/admin/broadcast/studio/stop", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-Admin-Token": state.token,
            },
            body: "{}",
            keepalive: true,
            credentials: "same-origin",
          }).catch(() => {});
        } else {
          await apiRequest("/api/admin/broadcast/studio/stop", {
            method: "POST",
            body: {},
            handleAuth: false,
          });
        }
      } catch {}
    }
    if (wasActive && $("studioStatus") && !keepalive) {
      setStatusMessage(
        $("studioStatus"),
        reason || "Эфир завершён. Блок на главной странице скрыт.",
      );
    }
  }

  async function toggleStudioScreen() {
    if (!studio.active || !studio.stream) return;
    const statusEl = $("studioStatus");
    if (studio.screenTrack) {
      const camTrack = studio.stream.getVideoTracks()[0];
      try { studio.screenTrack.stop(); } catch {}
      studio.screenTrack = null;
      if (camTrack) {
        studio.peers.forEach((entry) => {
          const vs = entry.senders.find((s) => s.track && s.track.kind === "video");
          if (vs) vs.replaceTrack(camTrack).catch(() => {});
        });
        const video = $("studioPreview");
        if (video) video.srcObject = studio.stream;
      }
      updateStudioUi();
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia) {
      setStatusMessage(statusEl, "Показ экрана не поддерживается в этом браузере.", true);
      return;
    }
    try {
      const disp = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false });
      const sTrack = disp.getVideoTracks()[0];
      if (!sTrack) return;
      studio.screenTrack = sTrack;
      sTrack.onended = () => {
        if (studio.screenTrack === sTrack) toggleStudioScreen();
      };
      studio.peers.forEach((entry) => {
        const vs = entry.senders.find((s) => s.track && s.track.kind === "video");
        if (vs) vs.replaceTrack(sTrack).catch(() => {});
      });
      const video = $("studioPreview");
      if (video) video.srcObject = new MediaStream([sTrack]);
      updateStudioUi();
    } catch {
      // Пользователь отменил выбор экрана
    }
  }

  /* ---------- Отрисовка CMS («Эфиры и ВКС») ---------- */

  function describeStreamUrl(raw) {
    const clean = String(raw || "").trim();
    if (!clean) {
      return "Без ссылки на главной отобразится карточка анонса без кнопки плеера.";
    }
    try {
      const u = new URL(clean);
      if (u.protocol !== "https:") return "Используйте ссылку, начинающуюся с https://.";
      const host = u.hostname.toLowerCase();
      if (
        ((host === "vk.com" || host === "vkvideo.ru" || host === "vk.ru") &&
          (/^\/video-?\d+_\d+/.test(u.pathname) ||
            (u.pathname === "/video_ext.php" && u.searchParams.get("oid") && u.searchParams.get("id")))) ||
        (host === "rutube.ru" &&
          /^\/(?:video|live\/video|play\/embed)\/[0-9a-f]{16,}/i.test(u.pathname)) ||
        ((host === "ok.ru" || host === "m.ok.ru") &&
          /^\/(?:video|live|videoembed)\/\d+/.test(u.pathname)) ||
        host === "youtu.be" ||
        ((host === "youtube.com" || host === "www.youtube.com" || host === "www.youtube-nocookie.com") &&
          (u.searchParams.get("v") || /^\/(?:embed|live)\/[\w-]{6,}/.test(u.pathname))) ||
        (host === "meet.jit.si" && u.pathname.length > 1)
      ) {
        return "Встраивается прямо на страницу — плеер загрузится только после клика жителя (без лишних запросов при открытии сайта).";
      }
      return "Откроется как кнопка перехода на внешнюю площадку («Подключиться» / «Смотреть»).";
    } catch {
      return "Проверьте формат ссылки (должна начинаться с https://).";
    }
  }

  function renderBroadcast() {
    const cfg = state.broadcast;
    if (cfg && $("bcStatus")) {
      const storedStatus =
        cfg.studioLive && cfg.status === "live" && !(cfg.streamUrl || "").trim()
          ? "archive"
          : cfg.status || "archive";
      $("bcStatus").value = storedStatus;
      $("bcTitle").value = cfg.title || "";
      $("bcSpeaker").value = cfg.speaker || "";
      $("bcScheduledAt").value = cfg.scheduledAt || "";
      $("bcSummary").value = cfg.summary || "";
      $("bcStreamUrl").value = cfg.streamUrl || "";
      $("bcPlatformLabel").value = cfg.platformLabel || "";
      $("bcQuestionsOpen").checked = storedStatus === "scheduled" && cfg.questionsOpen;
      updateScheduleFields();
      if ($("bcUrlHint")) $("bcUrlHint").textContent = describeStreamUrl(cfg.streamUrl);
    }

    const recordings = cfg?.recordings || [];
    $("recordingArchive").hidden = !recordings.length;
    $("recordingList").innerHTML = recordings.map(r =>
      '<div class="adm-recording"><strong>' + escapeHtml(r.title) + '</strong><small>' +
      escapeHtml((r.hidden ? "Скрыта" : "Опубликована") + (r.scheduledAt ? " · " + r.scheduledAt : "")) +
      '</small><button type="button" class="adm-btn-danger" data-remove-recording="' +
      escapeHtml(String(r.id)) + '">Удалить запись</button></div>'
    ).join("");
    $("bcDelete").hidden = !cfg || !(cfg.title || cfg.streamUrl);
    $("bcDelete").disabled = !!cfg?.studioLive || cfg?.status === "live";
    $("bcArchive").hidden = !cfg?.streamUrl || cfg.status !== "archive" || cfg.studioLive;
    updateAdminCommentsComposer();
    renderAdminComments();
    const listEl = $("bqList");
    if (!listEl) return;
    const items = state.broadcastQuestions;
    const newCount = items.filter((q) => q.status === "new").length;
    if ($("tabBroadcastCount")) $("tabBroadcastCount").textContent = String(newCount);
    if ($("bqListMeta")) {
      $("bqListMeta").textContent =
        items.length === 0
          ? "Вопросов к эфиру пока нет"
          : "Всего вопросов: " + items.length + " · новых: " + newCount;
    }
    if (items.length === 0) {
      listEl.innerHTML =
        '<div class="adm-card adm-empty-box"><p>Входящих вопросов пока нет. Когда жители отправят вопрос из блока эфира на главной, он появится здесь.</p></div>';
      return;
    }

    listEl.innerHTML = items
      .map((q) => {
        const badge =
          q.status === "answered"
            ? '<span class="adm-badge adm-badge-published">Отвечен</span>'
            : q.status === "hidden"
              ? '<span class="adm-badge adm-badge-hidden">Скрыт</span>'
              : '<span class="adm-badge adm-badge-valid">Новый</span>';
        const author = q.authorName ? " · " + escapeHtml(q.authorName) : "";
        return (
          '<article class="adm-pub-card">' +
          '<div class="adm-pub-badges">' +
          badge +
          '<span class="adm-badge adm-badge-cat">' +
          escapeHtml(displayLocality(q.locality)) +
          "</span>" +
          '<span class="adm-pub-date">#' +
          escapeHtml(String(q.id)) +
          author +
          (q.createdAt ? " · " + escapeHtml(formatDateTime(q.createdAt)) : "") +
          "</span></div>" +
          '<p class="adm-pub-summary">' +
          escapeHtml(q.question) +
          "</p>" +
          '<div class="adm-pub-actions">' +
          (q.status !== "answered"
            ? '<button type="button" class="adm-btn-secondary" data-bq-action="answered" data-bq-id="' +
              escapeHtml(String(q.id)) +
              '">Отвечен</button>'
            : '<button type="button" class="adm-btn-secondary" data-bq-action="new" data-bq-id="' +
              escapeHtml(String(q.id)) +
              '">В новые</button>') +
          (q.status !== "hidden"
            ? '<button type="button" class="adm-btn-secondary" data-bq-action="hidden" data-bq-id="' +
              escapeHtml(String(q.id)) +
              '">Скрыть</button>'
            : '<button type="button" class="adm-btn-secondary" data-bq-action="new" data-bq-id="' +
              escapeHtml(String(q.id)) +
              '">Вернуть</button>') +
          '<button type="button" class="adm-btn-danger" data-bq-action="delete" data-bq-id="' +
          escapeHtml(String(q.id)) +
          '">Удалить</button>' +
          "</div></article>"
        );
      })
      .join("");
  }

  function updateScheduleFields() {
    const scheduled = $("bcStatus").value === "scheduled";
    $("bcScheduledAt").required = scheduled;
    $("bcQuestionsOpen").disabled = !scheduled;
    $("bcSubmitBtn").textContent = scheduled ? "Опубликовать анонс" : "Сохранить настройки";
    $("bcScheduleHint").textContent = scheduled
      ? "Анонс появится на главной странице. Ссылку для подключения можно добавить позже. Приём вопросов завершится в указанное время."
      : "Чтобы начать приём вопросов, выберите статус «Анонс видеоконференции на главной».";
  }

  async function handleBroadcastSubmit(e) {
    e.preventDefault();
    const statusEl = $("bcFormStatus");
    const submitBtn = $("bcSubmitBtn");
    const payload = {
      status: $("bcStatus").value,
      title: $("bcTitle").value.trim(),
      speaker: $("bcSpeaker").value.trim(),
      scheduledAt: $("bcScheduledAt").value.trim(),
      summary: $("bcSummary").value.trim(),
      streamUrl: $("bcStreamUrl").value.trim(),
      platformLabel: $("bcPlatformLabel").value.trim(),
      questionsOpen: $("bcStatus").value === "scheduled" && $("bcQuestionsOpen").checked,
    };
    if (payload.status === "scheduled" && (!payload.scheduledAt ||
      !(Date.parse(payload.scheduledAt + ":00+02:00") > Date.now()))) {
      setStatusMessage(statusEl, "Выберите будущую дату и время по Калининграду.", true);
      $("bcScheduledAt").focus();
      return;
    }
    if (payload.title.length < 3) {
      setStatusMessage(statusEl, "Укажите заголовок эфира (минимум 3 символа).", true);
      $("bcTitle").focus();
      return;
    }
    submitBtn.disabled = true;
    setStatusMessage(statusEl, "Сохранение настроек…");
    try {
      const resp = await apiRequest("/api/admin/broadcast", {
        method: "PATCH",
        body: payload,
      });
      if (resp && resp.broadcast) state.broadcast = resp.broadcast;
      await loadContent({ silent: true });
      setStatusMessage(statusEl, "Настройки трансляции сохранены и обновлены на главной.");
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось сохранить настройки.", true);
    } finally {
      submitBtn.disabled = false;
    }
  }

  async function changeRecording(button) {
    const cfg = state.broadcast;
    if (!cfg || button.disabled) return;
    const id = button.dataset.removeRecording;
    const item = id ? cfg.recordings.find(r => String(r.id) === id) : cfg;
    if (!item) return;
    const archive = button.id === "bcArchive";
    const prompt = archive ? "Перенести запись в публичный архив и закрыть приём вопросов?"
      : "Удалить запись с портала? Отменить это действие нельзя.";
    const confirmed = await askConfirm({
      title: archive ? "Перенести запись в архив?" : "Удалить запись?",
      message: "«" + (item.title || "Эфир") + "». " + prompt,
      detail: "Вопросы жителей сохранятся.",
      confirmLabel: archive ? "Перенести в архив" : "Удалить",
      danger: !archive,
    });
    if (!confirmed) return;
    button.disabled = true;
    const path = id ? "/api/admin/recordings/" + encodeURIComponent(id)
      : archive ? "/api/admin/broadcast/archive" : "/api/admin/broadcast";
    try {
      await apiRequest(path, { method: archive ? "POST" : "DELETE" });
      await loadContent({ silent: true });
      setStatusMessage($("bcFormStatus"), archive ? "Запись в архиве." : "Запись удалена с портала.");
    } catch (err) {
      if (!(err instanceof AuthError)) setStatusMessage($("bcFormStatus"), err.message || "Не удалось изменить запись.", true);
    } finally {
      button.disabled = false;
    }
  }

  async function handleBroadcastQuestionAction(qid, action) {
    if (action === "delete") {
      const confirmed = await askConfirm({
        title: "Удалить вопрос № " + qid + "?",
        message: "Удалить вопрос без возможности восстановления?",
        detail: "Отменить удаление нельзя.",
        confirmLabel: "Удалить",
        danger: true,
      });
      if (!confirmed) return;
    }
    const statusEl = $("bqActionStatus");
    setStatusMessage(statusEl, "Обновление вопроса…");
    try {
      if (action === "delete") {
        await apiRequest("/api/admin/broadcast/questions/" + encodeURIComponent(qid), {
          method: "DELETE",
        });
        await loadContent({ silent: true });
        setStatusMessage(statusEl, "Вопрос #" + qid + " удалён.");
      } else {
        await apiRequest("/api/admin/broadcast/questions/" + encodeURIComponent(qid), {
          method: "PATCH",
          body: { status: action },
        });
        await loadContent({ silent: true });
        setStatusMessage(statusEl, "Статус вопроса #" + qid + " обновлён.");
      }
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(statusEl, err.message || "Не удалось обновить вопрос.", true);
    }
  }

  /* ---------- Комментарии в прямом эфире (модерация и ответы) ---------- */

  function isAdminBroadcastLive() {
    if (studio.active) return true;
    const cfg = state.broadcast;
    if (!cfg) return false;
    if (cfg.studioLive) return true;
    return cfg.status === "live" && Boolean((cfg.streamUrl || "").trim());
  }

  function updateAdminCommentsComposer() {
    const input = $("admLcText");
    const btn = $("admLcSendBtn");
    const hint = $("admLcHint");
    const live = isAdminBroadcastLive();
    if (input) input.disabled = !live;
    if (btn) btn.disabled = !live;
    if (hint) {
      hint.textContent = live
        ? "Эфир активен — ответы появляются у всех зрителей с меткой «Ведущий». Зрители видят опубликованные комментарии."
        : "Эфир сейчас не запущен. Чат закрыт для зрителей и откроется автоматически при запуске студии или статуса «В эфире».";
    }
  }

  function renderAdminComments({ force = false } = {}) {
    const listEl = $("admLcList");
    if (!listEl) return;
    const items = Array.isArray(state.broadcastComments) ? state.broadcastComments : [];
    const visibleCount = items.filter((c) => c.status === "visible").length;
    if ($("admLcMeta")) {
      $("admLcMeta").textContent =
        items.length === 0
          ? "Комментариев пока нет"
          : "Всего: " + items.length + " · видны зрителям: " + visibleCount;
    }
    if ($("admLcClearBtn")) {
      $("admLcClearBtn").hidden = items.length === 0;
    }
    const sig = items
      .map((c) => `${c.id}|${c.status}|${c.isStaff ? 1 : 0}|${c.authorName}|${c.body}`)
      .join("\n");
    if (!force && sig === state.lastCommentsSig && listEl.children.length > 0) return;
    state.lastCommentsSig = sig;
    if (items.length === 0) {
      listEl.innerHTML =
        '<p class="adm-field-hint adm-lc-empty">Когда во время прямого эфира зрители напишут комментарии, они появятся здесь для чтения и модерации.</p>';
      return;
    }
    listEl.innerHTML = items
      .map((c) => {
        const staff = Boolean(c.isStaff);
        const hidden = c.status === "hidden";
        const author = staff
          ? c.authorName || "Администрация"
          : c.authorName || "Житель";
        return (
          '<article class="adm-lc-item' +
          (staff ? " is-staff" : "") +
          (hidden ? " is-hidden" : "") +
          '">' +
          '<div class="adm-lc-item-main">' +
          '<div class="adm-pub-badges">' +
          (staff
            ? '<span class="adm-badge adm-badge-valid">Ведущий</span>'
            : "") +
          '<span class="adm-badge ' +
          (hidden ? "adm-badge-hidden" : "adm-badge-published") +
          '">' +
          (hidden ? "Скрыт" : "Виден") +
          "</span>" +
          '<span class="adm-pub-date"><strong>' +
          escapeHtml(author) +
          "</strong>" +
          (!staff && c.locality && c.locality !== "Весь округ"
            ? " · " + escapeHtml(displayLocality(c.locality))
            : "") +
          (c.createdAt ? " · " + escapeHtml(formatDateTime(c.createdAt)) : "") +
          "</span></div>" +
          '<p class="adm-lc-body">' +
          escapeHtml(c.body || "") +
          "</p></div>" +
          '<div class="adm-lc-actions">' +
          '<button type="button" class="adm-btn-secondary" data-lc-action="' +
          (hidden ? "visible" : "hidden") +
          '" data-lc-id="' +
          escapeHtml(String(c.id)) +
          '">' +
          (hidden ? "Показать" : "Скрыть") +
          "</button>" +
          '<button type="button" class="adm-btn-danger" data-lc-action="delete" data-lc-id="' +
          escapeHtml(String(c.id)) +
          '">Удалить</button>' +
          "</div></article>"
        );
      })
      .join("");
  }

  function stopCommentsPolling() {
    if (commentsPollTimer !== null) {
      window.clearInterval(commentsPollTimer);
      commentsPollTimer = null;
    }
    commentsPollInFlight = false;
  }

  function syncCommentsPolling() {
    const shouldPoll =
      state.authenticated && (state.activeTab === "broadcast" || studio.active);
    if (!shouldPoll) {
      stopCommentsPolling();
      return;
    }
    if (commentsPollTimer === null) {
      commentsPollTimer = window.setInterval(() => {
        if (document.hidden || !state.authenticated || commentsPollInFlight) return;
        if (state.activeTab !== "broadcast" && !studio.active) return;
        loadAdminComments({ silent: true });
      }, 4000);
    }
  }

  async function loadAdminComments({ silent = false } = {}) {
    if (!state.authenticated || commentsPollInFlight) return;
    commentsPollInFlight = true;
    const statusEl = $("admLcStatus");
    if (!silent) setStatusMessage(statusEl, "Обновление чата…");
    try {
      const data = await apiRequest("/api/admin/broadcast/comments");
      if (!state.authenticated) return;
      state.broadcastComments = Array.isArray(data.comments) ? data.comments : [];
      if (state.broadcast && typeof data.live === "boolean" && !studio.active) {
        const hasExtLive =
          state.broadcast.status === "live" && Boolean((state.broadcast.streamUrl || "").trim());
        state.broadcast.studioLive = data.live && !hasExtLive;
      }
      updateAdminCommentsComposer();
      renderAdminComments({ force: !silent });
      if (!silent) setStatusMessage(statusEl, "Чат обновлён.");
    } catch (err) {
      if (!silent && !(err instanceof AuthError)) {
        setStatusMessage(statusEl, err.message || "Не удалось загрузить чат.", true);
      }
    } finally {
      commentsPollInFlight = false;
    }
  }

  async function handleAdminCommentSubmit(e) {
    e.preventDefault();
    const input = $("admLcText");
    const btn = $("admLcSendBtn");
    const statusEl = $("admLcStatus");
    if (!input || !btn || btn.disabled) return;
    const text = (input.value || "").trim();
    if (text.length < 2) {
      setStatusMessage(statusEl, "Введите сообщение (минимум 2 символа).", true);
      input.focus();
      return;
    }
    btn.disabled = true;
    setStatusMessage(statusEl, "Отправка…");
    try {
      await apiRequest("/api/admin/broadcast/comments", {
        method: "POST",
        body: { body: text, authorName: "Администрация" },
      });
      input.value = "";
      state.lastCommentsSig = "";
      await loadAdminComments({ silent: true });
      setStatusMessage(statusEl, "Ответ отправлен в чат эфира.");
    } catch (err) {
      if (!(err instanceof AuthError)) {
        setStatusMessage(statusEl, err.message || "Не удалось отправить ответ.", true);
      }
    } finally {
      updateAdminCommentsComposer();
    }
  }

  async function handleAdminCommentAction(cid, action) {
    if (action === "delete") {
      const confirmed = await askConfirm({
        title: "Удалить комментарий?",
        message: "Комментарий будет удалён из чата без возможности восстановления.",
        confirmLabel: "Удалить",
        danger: true,
      });
      if (!confirmed) return;
    }
    const statusEl = $("admLcStatus");
    setStatusMessage(statusEl, "Обновление комментария…");
    try {
      if (action === "delete") {
        await apiRequest("/api/admin/broadcast/comments/" + encodeURIComponent(cid), {
          method: "DELETE",
        });
        state.lastCommentsSig = "";
        await loadAdminComments({ silent: true });
        setStatusMessage(statusEl, "Комментарий удалён.");
      } else {
        await apiRequest("/api/admin/broadcast/comments/" + encodeURIComponent(cid), {
          method: "PATCH",
          body: { status: action },
        });
        state.lastCommentsSig = "";
        await loadAdminComments({ silent: true });
        setStatusMessage(
          statusEl,
          action === "hidden" ? "Комментарий скрыт от зрителей." : "Комментарий снова виден зрителям.",
        );
      }
    } catch (err) {
      if (!(err instanceof AuthError)) {
        setStatusMessage(statusEl, err.message || "Не удалось обновить комментарий.", true);
      }
    }
  }

  async function handleAdminCommentsClear() {
    const confirmed = await askConfirm({
      title: "Очистить весь чат эфира?",
      message: "Все комментарии прямого эфира будут удалены без возможности восстановления.",
      detail: "Вопросы, заданные до начала эфира, останутся.",
      confirmLabel: "Очистить чат",
      danger: true,
    });
    if (!confirmed) return;
    const statusEl = $("admLcStatus");
    setStatusMessage(statusEl, "Очистка чата…");
    try {
      const res = await apiRequest("/api/admin/broadcast/comments", { method: "DELETE" });
      state.broadcastComments = [];
      state.lastCommentsSig = "";
      renderAdminComments({ force: true });
      setStatusMessage(
        statusEl,
        "Чат очищен (удалено: " + Number(res.deleted || 0) + ").",
      );
    } catch (err) {
      if (!(err instanceof AuthError)) {
        setStatusMessage(statusEl, err.message || "Не удалось очистить чат.", true);
      }
    }
  }

  /* ---------- Отрисовка CMS («Документы и отделы») ---------- */

  function renderDocuments() {
    const listEl = $("docsList");
    const count = state.documents.length;
    $("docsCountMeta").textContent =
      count + " " + pluralize(count, "постановление", "постановления", "постановлений");

    if (count === 0) {
      listEl.innerHTML =
        '<div class="adm-card adm-empty-box"><p>Постановления не загружены.</p></div>';
      return;
    }

    listEl.innerHTML = state.documents
      .map((doc) => {
        const key = escapeHtml(doc.num);
        const safeLink = safeUrl(doc.sourceUrl);
        return (
          '<article class="adm-entity-card">' +
          '<div class="adm-entity-head">' +
          "<h4>Постановление № " +
          key +
          "</h4>" +
          '<span class="adm-entity-meta">' +
          escapeHtml(doc.docDate || "") +
          "</span></div>" +
          '<form class="adm-form" data-doc-form="' +
          key +
          '" novalidate>' +
          '<div class="adm-field">' +
          '<label for="doc-title-' +
          key +
          '">Название постановления</label>' +
          '<input id="doc-title-' +
          key +
          '" name="title" type="text" required value="' +
          escapeHtml(doc.title) +
          '" /></div>' +
          '<div class="adm-field">' +
          '<label for="doc-summary-' +
          key +
          '">Краткое содержание</label>' +
          '<textarea id="doc-summary-' +
          key +
          '" name="summary" rows="3" required>' +
          escapeHtml(doc.summary) +
          "</textarea></div>" +
          '<div class="adm-field">' +
          '<label for="doc-pages-' +
          key +
          '">Проверенные страницы PDF</label>' +
          '<input id="doc-pages-' +
          key +
          '" name="verifiedPages" type="text" value="' +
          escapeHtml(doc.verifiedPages) +
          '" placeholder="Например, стр. 2 PDF" /></div>' +
          '<div class="adm-field">' +
          '<label for="doc-limit-' +
          key +
          '">Границы применимости / примечание</label>' +
          '<textarea id="doc-limit-' +
          key +
          '" name="limitNote" rows="2">' +
          escapeHtml(doc.limitNote) +
          "</textarea></div>" +
          '<div class="adm-field">' +
          '<label for="doc-url-' +
          key +
          '">Ссылка на официальный источник</label>' +
          '<input id="doc-url-' +
          key +
          '" name="sourceUrl" type="url" required value="' +
          escapeHtml(doc.sourceUrl) +
          '" placeholder="https://..." /></div>' +
          '<div class="adm-btn-row">' +
          '<button type="submit" class="adm-btn-primary">Сохранить постановление</button>' +
          "</div>" +
          '<p class="adm-status" data-doc-status="' +
          key +
          '" role="status" aria-live="polite"></p>' +
          "</form></article>"
        );
      })
      .join("");
  }

  function renderDepartments() {
    const listEl = $("deptsList");
    const count = state.departments.length;
    $("deptsCountMeta").textContent =
      count + " " + pluralize(count, "отдел", "отдела", "отделов");

    if (count === 0) {
      listEl.innerHTML =
        '<div class="adm-card adm-empty-box"><p>Список отделов не загружен.</p></div>';
      return;
    }

    listEl.innerHTML = state.departments
      .map((dept) => {
        const key = escapeHtml(dept.idStr);
        return (
          '<article class="adm-entity-card">' +
          '<div class="adm-entity-head">' +
          "<h4>" +
          escapeHtml(dept.name) +
          "</h4>" +
          '<span class="adm-entity-meta" data-dept-tel-preview="' +
          key +
          '">' +
          escapeHtml(fmtTel(dept.phone)) +
          "</span></div>" +
          '<form class="adm-form" data-dept-form="' +
          key +
          '" novalidate>' +
          '<div class="adm-field">' +
          '<label for="dept-name-' +
          key +
          '">Название подразделения</label>' +
          '<input id="dept-name-' +
          key +
          '" name="name" type="text" required value="' +
          escapeHtml(dept.name) +
          '" /></div>' +
          '<div class="adm-field">' +
          '<label for="dept-phone-' +
          key +
          '">Местный телефон (5 цифр, код 40144)</label>' +
          '<input id="dept-phone-' +
          key +
          '" name="phone" type="text" inputmode="numeric" pattern="[0-9]{5}" maxlength="5" required value="' +
          escapeHtml(dept.phone) +
          '" data-dept-phone-input="' +
          key +
          '" /></div>' +
          '<div class="adm-field">' +
          '<label for="dept-meta-' +
          key +
          '">Адрес, кабинет, часы работы</label>' +
          '<textarea id="dept-meta-' +
          key +
          '" name="meta" rows="2">' +
          escapeHtml(dept.meta) +
          "</textarea></div>" +
          '<div class="adm-btn-row">' +
          '<button type="submit" class="adm-btn-primary">Сохранить отдел</button>' +
          "</div>" +
          '<p class="adm-status" data-dept-status="' +
          key +
          '" role="status" aria-live="polite"></p>' +
          "</form></article>"
        );
      })
      .join("");
  }

  async function handleSaveDocument(form) {
    const num = form.dataset.docForm;
    const statusEl = form.querySelector("[data-doc-status]");
    const submitBtn = form.querySelector('button[type="submit"]');
    const payload = {
      title: form.elements.title.value.trim(),
      summary: form.elements.summary.value.trim(),
      verifiedPages: form.elements.verifiedPages.value.trim(),
      limitNote: form.elements.limitNote.value.trim(),
      sourceUrl: form.elements.sourceUrl.value.trim(),
    };
    if (payload.title.length < 3 || payload.summary.length < 3) {
      setStatusMessage(
        statusEl,
        "Укажите название и краткое содержание постановления (не менее 3 символов).",
        true,
      );
      return;
    }
    if (!payload.sourceUrl || !/^https?:\/\/\S+$/.test(payload.sourceUrl)) {
      setStatusMessage(
        statusEl,
        "Ссылка на источник должна начинаться с http:// или https://.",
        true,
      );
      form.elements.sourceUrl.focus();
      return;
    }

    submitBtn.disabled = true;
    setStatusMessage(statusEl, "Сохранение…");

    try {
      await apiRequest("/api/admin/documents/" + encodeURIComponent(num), {
        method: "PATCH",
        body: payload,
      });
      await loadContent({ silent: true });
      const freshStatus = document.querySelector(
        '[data-doc-status="' + CSS.escape(num) + '"]',
      );
      setStatusMessage(freshStatus, "Постановление № " + num + " сохранено.");
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось сохранить постановление.",
        true,
      );
      submitBtn.disabled = false;
    }
  }

  async function handleSaveDepartment(form) {
    const deptId = form.dataset.deptForm;
    const statusEl = form.querySelector("[data-dept-status]");
    const submitBtn = form.querySelector('button[type="submit"]');
    const name = form.elements.name.value.trim();
    const phone = form.elements.phone.value.replace(/\D/g, "");
    const meta = form.elements.meta.value.trim();

    if (!name) {
      setStatusMessage(statusEl, "Укажите название отдела.", true);
      return;
    }
    if (!/^\d{5}$/.test(phone)) {
      setStatusMessage(
        statusEl,
        "Введите ровно 5 цифр местного телефона (например, 21122).",
        true,
      );
      form.elements.phone.focus();
      return;
    }

    submitBtn.disabled = true;
    setStatusMessage(statusEl, "Сохранение…");

    try {
      await apiRequest("/api/admin/departments/" + encodeURIComponent(deptId), {
        method: "PATCH",
        body: { name, phone, meta },
      });
      await loadContent({ silent: true });
      const freshStatus = document.querySelector(
        '[data-dept-status="' + CSS.escape(deptId) + '"]',
      );
      setStatusMessage(freshStatus, "Контакты отдела сохранены.");
    } catch (err) {
      if (err instanceof AuthError) return;
      setStatusMessage(
        statusEl,
        err.message || "Не удалось сохранить отдел.",
        true,
      );
      submitBtn.disabled = false;
    }
  }

  /* ---------- Отрисовка «Журнал аудита» ---------- */

  function renderAuditLog() {
    const tbody = $("auditTableBody");
    const pagerEl = $("auditPager");
    const count = state.auditLog.length;
    const totalPages = Math.max(1, Math.ceil(count / AUDIT_PAGE_SIZE));
    if (state.auditPage > totalPages) state.auditPage = totalPages;
    if (state.auditPage < 1) state.auditPage = 1;
    const startIdx = (state.auditPage - 1) * AUDIT_PAGE_SIZE;
    const pageItems = state.auditLog.slice(startIdx, startIdx + AUDIT_PAGE_SIZE);
    const endIdx = startIdx + pageItems.length;
    $("auditMeta").textContent =
      count === 0
        ? "Записей в журнале аудита пока нет"
        : totalPages > 1
          ? "Показано записей: " +
            (startIdx + 1) +
            "–" +
            endIdx +
            " из " +
            count +
            " · стр. " +
            state.auditPage +
            "/" +
            totalPages
          : "Показано записей: " + count;

    if (count === 0) {
      tbody.innerHTML =
        '<tr><td colspan="5" data-label="Статус">Журнал действий пуст.</td></tr>';
      renderPager(pagerEl, 1, 1, "Журнал аудита");
      return;
    }

    tbody.innerHTML = pageItems
      .map((item) => {
        const entityLabel =
          ENTITY_LABELS[item.entityType.toLowerCase()] || item.entityType || "—";
        const entityFull = item.entityId
          ? entityLabel + " #" + item.entityId
          : entityLabel;
        return (
          "<tr>" +
          '<td class="adm-audit-time" data-label="Время">' +
          escapeHtml(formatDateTime(item.createdAt)) +
          "</td>" +
          '<td data-label="Исполнитель">' +
          escapeHtml(item.actor || "staff") +
          "</td>" +
          '<td class="adm-audit-entity" data-label="Сущность">' +
          escapeHtml(entityFull) +
          "</td>" +
          '<td data-label="Действие">' +
          escapeHtml(item.action || "—") +
          "</td>" +
          '<td data-label="Подробности">' +
          escapeHtml(item.details || "—") +
          "</td>" +
          "</tr>"
        );
      })
      .join("");
    renderPager(pagerEl, state.auditPage, totalPages, "Журнал аудита");
  }

  /* ---------- Вкладки ---------- */

  function activateTab(tabKey, focusTab = false) {
    state.activeTab = tabKey;
    const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
    tabs.forEach((tab) => {
      const active = tab.dataset.tab === tabKey;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      const panelId = tab.getAttribute("aria-controls");
      const panel = panelId ? $(panelId) : null;
      if (panel) panel.hidden = !active;
      if (active && focusTab) tab.focus();
    });
    if (tabKey === "audit" && state.authenticated) {
      loadContent({ silent: true }).catch(() => {});
    }
    if (tabKey === "broadcast" && state.authenticated) {
      loadAdminComments({ silent: true }).catch(() => {});
    }
    syncCommentsPolling();
  }

  /* ---------- События интерфейса ---------- */

  function bindEvents() {
    // Доступность
    $("accessBtn").addEventListener("click", openAccessDialog);
    $("closeDialogBtn").addEventListener("click", () => $("panel").close());
    $("dialogContent").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-access]");
      if (!btn) return;
      const action = btn.dataset.access;
      if (action === "close") {
        $("panel").close();
      } else {
        toggleAccessFlag(action);
      }
    });
    $("panel").addEventListener("close", () => {
      if (!$("confirmDialog")?.open) document.body.style.paddingRight = "";
    });
    const confirmDlg = $("confirmDialog");
    if (confirmDlg) {
      $("confirmCancelBtn").addEventListener("click", () => closeConfirmDialog("cancel"));
      $("confirmCloseBtn").addEventListener("click", () => closeConfirmDialog("cancel"));
      $("confirmOkBtn").addEventListener("click", () => closeConfirmDialog("confirm"));
      confirmDlg.addEventListener("cancel", (e) => {
        e.preventDefault();
        closeConfirmDialog("cancel");
      });
      confirmDlg.addEventListener("click", (e) => {
        if (e.target !== confirmDlg) return;
        const rect = confirmDlg.getBoundingClientRect();
        if (
          e.clientX < rect.left ||
          e.clientX > rect.right ||
          e.clientY < rect.top ||
          e.clientY > rect.bottom
        ) {
          closeConfirmDialog("cancel");
        }
      });
      confirmDlg.addEventListener("close", () => {
        if (!$("panel")?.open) document.body.style.paddingRight = "";
        const ok = confirmDlg.returnValue === "confirm";
        const resolve = confirmResolver;
        const target = confirmReturnFocus;
        confirmResolver = null;
        confirmReturnFocus = null;
        if (!ok && target && target.isConnected && typeof target.focus === "function") {
          target.focus({ preventScroll: true });
        }
        if (resolve) resolve(ok);
      });
    }
    $("panel").addEventListener("click", (e) => {
      const dlg = $("panel");
      if (e.target !== dlg) return;
      const rect = dlg.getBoundingClientRect();
      if (
        e.clientX < rect.left ||
        e.clientX > rect.right ||
        e.clientY < rect.top ||
        e.clientY > rect.bottom
      ) {
        dlg.close();
      }
    });

    // Офлайн-экран
    $("retryHealthBtn").addEventListener("click", async () => {
      setStatusMessage($("offlineStatus"), "Проверка подключения…");
      await bootstrap();
    });

    // Вход и выход
    $("togglePwBtn").addEventListener("click", () => {
      const input = $("loginPassword");
      const nextText = input.type === "password";
      input.type = nextText ? "text" : "password";
      $("togglePwBtn").setAttribute("aria-pressed", String(nextText));
      $("togglePwBtn").textContent = nextText ? "Скрыть" : "Показать";
    });

    $("fillDemoPwBtn").addEventListener("click", () => {
      if (state.defaultAdminPass === false) return;
      $("loginPassword").value = "nesterov2026";
      setStatusMessage(
        $("loginStatus"),
        "Учебный пароль подставлен. Нажмите «Войти в кабинет».",
      );
      $("loginSubmitBtn").focus();
    });

    $("loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const password = $("loginPassword").value;
      const statusEl = $("loginStatus");
      const submitBtn = $("loginSubmitBtn");

      if (!password.trim()) {
        setStatusMessage(statusEl, "Введите пароль сотрудника.", true);
        $("loginPassword").focus();
        return;
      }

      submitBtn.disabled = true;
      setStatusMessage(statusEl, "Проверка пароля…");
      try {
        const data = await apiRequest("/api/admin/login", {
          method: "POST",
          body: { password },
          handleAuth: false,
          skipToken: true,
        });
        if (!data || data.ok !== true) {
          throw new Error(
            (data && (data.error || data.message)) || "Неверный пароль.",
          );
        }
        state.token = String(data.token || "");
        $("loginPassword").value = "";
        setStatusMessage(statusEl, "");
        await enterWorkspace();
      } catch (err) {
        setStatusMessage(
          statusEl,
          err.message ||
            (state.defaultAdminPass === false
              ? "Неверный пароль."
              : "Неверный пароль. Учебный пароль по умолчанию: nesterov2026."),
          true,
        );
        $("loginPassword").focus();
      } finally {
        submitBtn.disabled = false;
      }
    });

    $("logoutBtn").addEventListener("click", async () => {
      const btn = $("logoutBtn");
      btn.disabled = true;
      try {
        await apiRequest("/api/admin/logout", {
          method: "POST",
          handleAuth: false,
        });
      } catch {}
      btn.disabled = false;
      window.clearTimeout(searchTimer);
      await stopStudioBroadcast({ notifyServer: true });
      state.tickets = [];
      state.allTickets = [];
      state.publications = [];
      state.documents = [];
      state.departments = [];
      state.guides = [];
      state.broadcast = null;
      state.broadcastQuestions = [];
      state.auditLog = [];
      state.editingGuideId = null;
      state.guideFilterLocality = "";
      state.selectedTicketId = null;
      state.selectedTicketSnapshot = null;
      state.ticketPage = 1;
      state.auditPage = 1;
      state.lastFilterSig = "";
      state.filters = { status: "active", department_id: "", q: "", sort: "newest" };
      state.ticketDirty = false;
      state.lastRenderedTicketSig = "";
      state.lastRenderedAttSig = "";
      state.filters = { status: "", department_id: "", q: "", sort: "newest" };
      if ($("filterStatus")) $("filterStatus").value = "";
      if ($("filterDept")) $("filterDept").value = "";
      if ($("filterSort")) $("filterSort").value = "newest";
      if ($("filterQuery")) $("filterQuery").value = "";
      const attGrid = $("detailAttachments");
      if (attGrid) {
        attGrid.querySelectorAll("audio, video").forEach((a) => a.pause());
        attGrid.innerHTML = "";
      }
      if ($("detailAttachmentsBox")) $("detailAttachmentsBox").hidden = true;
      showLoginScreen("Вы вышли из кабинета сотрудника.");
    });

    // Вкладки и клавиатурная навигация
    const tablist = document.querySelector('[role="tablist"]');
    tablist.addEventListener("click", (e) => {
      const tab = e.target.closest('[role="tab"]');
      if (!tab) return;
      activateTab(tab.dataset.tab, false);
    });
    tablist.addEventListener("keydown", (e) => {
      const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
      const idx = tabs.indexOf(document.activeElement);
      if (idx < 0) return;
      let nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
      else if (e.key === "ArrowLeft")
        nextIdx = (idx - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = tabs.length - 1;
      if (nextIdx >= 0) {
        e.preventDefault();
        activateTab(tabs[nextIdx].dataset.tab, true);
      }
    });

    // CRM: счётчики статусов
    $("ticketCounters").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-count-status]");
      if (!btn) return;
      const status = btn.dataset.countStatus || "";
      state.filters.status = status;
      $("filterStatus").value = status;
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) {
          setGlobalStatus(err.message, "error");
        }
      });
    });

    // CRM: фильтры
    $("filterStatus").addEventListener("change", () => {
      state.filters.status = $("filterStatus").value;
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      });
    });

    $("filterDept").addEventListener("change", () => {
      state.filters.department_id = $("filterDept").value;
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      });
    });

    $("filterSort").addEventListener("change", () => {
      state.filters.sort = $("filterSort").value || "newest";
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      });
    });

    $("filterQuery").addEventListener("input", () => {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(() => {
        state.filters.q = $("filterQuery").value.trim();
        loadTickets().catch((err) => {
          if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
        });
      }, 240);
    });

    $("ticketFiltersForm").addEventListener("submit", (e) => {
      e.preventDefault();
      window.clearTimeout(searchTimer);
      state.filters.status = $("filterStatus").value;
      state.filters.department_id = $("filterDept").value;
      state.filters.sort = $("filterSort").value || "newest";
      state.filters.q = $("filterQuery").value.trim();
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      });
    });

    $("resetFiltersBtn").addEventListener("click", () => {
      window.clearTimeout(searchTimer);
      state.filters = { status: "active", department_id: "", q: "", sort: "newest" };
      $("filterStatus").value = "active";
      $("filterDept").value = "";
      $("filterSort").value = "newest";
      $("filterQuery").value = "";
      loadTickets().catch((err) => {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      });
    });

    $("autoRefreshBtn").addEventListener("click", () => {
      state.autoRefresh = !state.autoRefresh;
      updateAutoRefreshBtn();
      if (state.autoRefresh) {
        startTicketPolling();
        setGlobalStatus("Автообновление заявок включено (каждые 5 сек).", "ok");
      } else {
        stopTicketPolling();
        setGlobalStatus("Автообновление заявок отключено.");
      }
    });

    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && state.authenticated && state.autoRefresh && !pollInFlight) {
        pollInFlight = true;
        loadTickets({ silent: true, fromPoll: true })
          .catch(() => {})
          .finally(() => {
            pollInFlight = false;
          });
      }
    });

    $("refreshTicketsBtn").addEventListener("click", async () => {
      setGlobalStatus("");
      try {
        await loadTickets();
        setGlobalStatus("Список заявок обновлён.", "ok");
      } catch (err) {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      }
    });

    $("exportTicketsCsvBtn").addEventListener("click", exportTicketsCsv);

    const bindPager = (navId, onSelect, scrollTargetId) => {
      const nav = $(navId);
      if (!nav) return;
      nav.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-page]");
        if (!btn || btn.disabled) return;
        const next = Number(btn.dataset.page);
        if (!Number.isFinite(next)) return;
        const wasNav = btn.classList.contains("adm-page-nav");
        const isPrev = wasNav && btn.textContent.includes("←");
        onSelect(next);
        const anchor = $(scrollTargetId);
        if (anchor) {
          const r = anchor.getBoundingClientRect();
          if (r.top < 0) anchor.scrollIntoView({ block: "nearest" });
        }
        const focusTarget =
          nav.querySelector('button[data-page="' + next + '"]:not(:disabled)') ||
          (wasNav
            ? nav.querySelectorAll(".adm-page-nav")[isPrev ? 0 : 1]
            : null);
        if (focusTarget && !focusTarget.disabled) {
          focusTarget.focus({ preventScroll: true });
        }
      });
    };
    bindPager(
      "ticketPager",
      (next) => {
        state.ticketPage = next;
        renderTicketList();
      },
      "ticketListMeta",
    );
    bindPager(
      "auditPager",
      (next) => {
        state.auditPage = next;
        renderAuditLog();
      },
      "auditMeta",
    );

    // CRM: выбор заявки и сохранение
    $("ticketList").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ticket-id]");
      if (!btn) return;
      const idStr = btn.dataset.ticketId;
      const found = state.tickets.find((t) => t.idStr === idStr);
      if (!found) return;
      if (state.selectedTicketId !== found.idStr) {
        const attGrid = $("detailAttachments");
        if (attGrid) {
          attGrid.querySelectorAll("audio, video").forEach((a) => a.pause());
          if (
            document.activeElement &&
            attGrid.contains(document.activeElement) &&
            typeof document.activeElement.blur === "function"
          ) {
            document.activeElement.blur();
          }
        }
      }
      state.selectedTicketId = found.idStr;
      state.selectedTicketSnapshot = found;
      state.ticketDirty = false;
      setStatusMessage($("ticketSaveStatus"), "");
      renderTicketList();
      renderTicketDetail();
      if (window.innerWidth <= 1024) {
        const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        $("ticketDetail").scrollIntoView({
          behavior: reduced ? "auto" : "smooth",
          block: "start",
        });
      }
    });

    $("linkDupQuickBtn").addEventListener("click", handleLinkDuplicateQuick);
    const dupGroupNav = $("detailDupGroup");
    if (dupGroupNav) {
      dupGroupNav.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-open-ticket]");
        if (!btn) return;
        const targetId = btn.dataset.openTicket;
        if (!targetId) return;
        const found =
          state.tickets.find((t) => t.idStr === targetId) ||
          state.allTickets.find((t) => t.idStr === targetId);
        if (!found) return;
        const idxInList = state.tickets.findIndex((t) => t.idStr === targetId);
        if (idxInList >= 0) {
          state.ticketPage = Math.floor(idxInList / TICKETS_PAGE_SIZE) + 1;
        }
        state.selectedTicketId = found.idStr;
        state.selectedTicketSnapshot = found;
        state.ticketDirty = false;
        setStatusMessage($("ticketSaveStatus"), "");
        renderTicketList();
        renderTicketDetail();
        if (window.innerWidth <= 1024) {
          const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          $("ticketDetail").scrollIntoView({
            behavior: reduced ? "auto" : "smooth",
            block: "start",
          });
        }
      });
    }
    $("detailAttachments").addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-transcribe-att]");
      if (!btn || btn.disabled) return;
      const attId = btn.dataset.transcribeAtt;
      if (!attId) return;
      const prevLabel = btn.textContent;
      btn.disabled = true;
      btn.textContent = "Расшифровываем…";
      setStatusMessage(
        $("ticketSaveStatus"),
        "Расшифровываем аудиозапись…",
      );
      try {
        const resp = await apiRequest(
          "/api/admin/attachments/" + encodeURIComponent(attId) + "/transcribe",
          { method: "POST", body: {} },
        );
        const text = String((resp && resp.text) || "").trim();
        const sec = resp && resp.elapsedMs ? (Number(resp.elapsedMs) / 1000).toFixed(1) + " с" : "";
        if (!text) {
          setStatusMessage(
            $("ticketSaveStatus"),
            "Речь в аудиозаписи не распознана" + (sec ? " (" + sec + ")" : "") + ".",
          );
          btn.disabled = false;
          btn.textContent = prevLabel;
          return;
        }
        state.lastRenderedAttSig = "";
        state.lastRenderedTicketSig = "";
        await loadTickets({ silent: true });
        setStatusMessage(
          $("ticketSaveStatus"),
          "Аудиозапись расшифрована" + (sec ? " за " + sec : "") + " и сохранена.",
        );
      } catch (err) {
        if (err instanceof AuthError) return;
        setStatusMessage(
          $("ticketSaveStatus"),
          err.message || "Не удалось расшифровать аудиозапись.",
          true,
        );
        btn.disabled = false;
        btn.textContent = prevLabel;
      }
    });

    $("editTicketDept").addEventListener("change", updateDeptHint);
    $("ticketEditForm").addEventListener("input", () => {
      state.ticketDirty = true;
    });
    $("ticketEditForm").addEventListener("change", () => {
      state.ticketDirty = true;
    });
    $("ticketEditForm").addEventListener("submit", handleSaveTicket);
    $("ticketEditorWrap").addEventListener("click", e => {
      const btn = e.target.closest("#deleteTicketBtn, [data-clear-field], [data-remove-file]");
      if (btn) removeTicketItem(btn);
    });
    if ($("toggleArchiveTicketBtn")) {
      $("toggleArchiveTicketBtn").addEventListener("click", handleToggleArchiveTicket);
    }

    // CMS: Новости и извещения
    $("newPubBtn").addEventListener("click", () => {
      resetPubForm(true);
      const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      $("pubEditorCard").scrollIntoView({
        behavior: reduced ? "auto" : "smooth",
        block: "nearest",
      });
      $("pubTitle").focus();
    });

    $("pubCancelBtn").addEventListener("click", () => resetPubForm(true));

    $("refreshPubsBtn").addEventListener("click", async () => {
      setStatusMessage($("pubActionStatus"), "Обновление списка…");
      try {
        await loadContent({ silent: true });
        setStatusMessage($("pubActionStatus"), "Список публикаций обновлён.");
      } catch (err) {
        if (!(err instanceof AuthError)) {
          setStatusMessage($("pubActionStatus"), err.message, true);
        }
      }
    });

    $("pubForm").addEventListener("submit", handlePubSubmit);

    $("pubList").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-pub-action]");
      if (!btn) return;
      const action = btn.dataset.pubAction;
      const pubId = btn.dataset.pubId;
      if (action === "edit") startEditPublication(pubId);
      else if (action === "toggle") handleTogglePublication(pubId);
      else if (action === "delete") handleDeletePublication(pubId);
    });

    // CMS: Гид по муниципальному округу
    if ($("newGuideBtn")) {
      $("newGuideBtn").addEventListener("click", () => {
        resetGuideForm(true);
        const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        $("guideEditorCard").scrollIntoView({
          behavior: reduced ? "auto" : "smooth",
          block: "nearest",
        });
        $("guideTitle").focus();
      });
    }
    if ($("guideCancelBtn")) {
      $("guideCancelBtn").addEventListener("click", () => resetGuideForm(true));
    }
    if ($("refreshGuidesBtn")) {
      $("refreshGuidesBtn").addEventListener("click", async () => {
        setStatusMessage($("guideActionStatus"), "");
        try {
          await loadContent();
          setStatusMessage($("guideActionStatus"), "Карточки гида обновлены.");
        } catch (err) {
          if (!(err instanceof AuthError)) {
            setStatusMessage($("guideActionStatus"), err.message, true);
          }
        }
      });
    }
    if ($("guideFilterLocality")) {
      $("guideFilterLocality").addEventListener("change", (e) => {
        state.guideFilterLocality = e.target.value;
        renderGuides();
      });
    }
    if ($("guideForm")) {
      $("guideForm").addEventListener("submit", handleGuideSubmit);
    }
    if ($("guideList")) {
      $("guideList").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-guide-action]");
        if (!btn) return;
        const action = btn.dataset.guideAction;
        const guideId = btn.dataset.guideId;
        if (action === "edit") startEditGuide(guideId);
        else if (action === "toggle") handleToggleGuide(guideId);
        else if (action === "delete") handleDeleteGuide(guideId);
      });
    }

    // CMS: Прямые эфиры и видеоконференции
    if ($("studioStartBtn")) {
      $("studioStartBtn").addEventListener("click", startStudioBroadcast);
    }
    if ($("studioStopBtn")) {
      $("studioStopBtn").addEventListener("click", () =>
        stopStudioBroadcast({ notifyServer: true }),
      );
    }
    if ($("studioMuteBtn")) {
      $("studioMuteBtn").addEventListener("click", () => {
        if (!studio.stream) return;
        studio.micMuted = !studio.micMuted;
        studio.stream.getAudioTracks().forEach((t) => {
          t.enabled = !studio.micMuted;
        });
        updateStudioUi();
      });
    }
    if ($("studioCamBtn")) {
      $("studioCamBtn").addEventListener("click", () => {
        if (!studio.stream) return;
        studio.camMuted = !studio.camMuted;
        studio.stream.getVideoTracks().forEach((t) => {
          t.enabled = !studio.camMuted;
        });
        updateStudioUi();
      });
    }
    if ($("studioScreenBtn")) {
      $("studioScreenBtn").addEventListener("click", toggleStudioScreen);
    }
    window.addEventListener("pagehide", () => {
      if (studio.active) stopStudioBroadcast({ notifyServer: true, keepalive: true });
    });
    if ($("bcStreamUrl")) {
      $("bcStreamUrl").addEventListener("input", (e) => {
        if ($("bcUrlHint")) $("bcUrlHint").textContent = describeStreamUrl(e.target.value);
      });
    }
    for (const id of ["bcDelete", "bcArchive"]) {
      $(id).addEventListener("click", e => changeRecording(e.currentTarget));
    }
    $("recordingList").addEventListener("click", e => {
      const button = e.target.closest("[data-remove-recording]");
      if (button) changeRecording(button);
    });
    if ($("broadcastForm")) {
      $("bcStatus").addEventListener("change", () => {
        $("bcQuestionsOpen").checked = $("bcStatus").value === "scheduled";
        updateScheduleFields();
      });
      $("broadcastForm").addEventListener("submit", handleBroadcastSubmit);
    }
    if ($("refreshBroadcastBtn")) {
      $("refreshBroadcastBtn").addEventListener("click", async () => {
        setStatusMessage($("bqActionStatus"), "");
        try {
          await loadContent();
          setStatusMessage($("bqActionStatus"), "Данные эфира и вопросы обновлены.");
        } catch (err) {
          if (!(err instanceof AuthError)) {
            setStatusMessage($("bqActionStatus"), err.message, true);
          }
        }
      });
    }
    if ($("bqList")) {
      $("bqList").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-bq-action]");
        if (!btn) return;
        handleBroadcastQuestionAction(btn.dataset.bqId, btn.dataset.bqAction);
      });
    }
    if ($("admLcForm")) {
      $("admLcForm").addEventListener("submit", handleAdminCommentSubmit);
    }
    if ($("admLcRefreshBtn")) {
      $("admLcRefreshBtn").addEventListener("click", () => loadAdminComments({ silent: false }));
    }
    if ($("admLcClearBtn")) {
      $("admLcClearBtn").addEventListener("click", handleAdminCommentsClear);
    }
    if ($("admLcList")) {
      $("admLcList").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-lc-action]");
        if (!btn) return;
        handleAdminCommentAction(btn.dataset.lcId, btn.dataset.lcAction);
      });
    }

    // CMS: Документы и отделы
    $("refreshDirectoryBtn").addEventListener("click", async () => {
      setGlobalStatus("");
      try {
        await loadContent();
        setGlobalStatus("Документы и контакты отделов обновлены.", "ok");
      } catch (err) {
        if (!(err instanceof AuthError)) setGlobalStatus(err.message, "error");
      }
    });

    $("docsList").addEventListener("submit", (e) => {
      const form = e.target.closest("[data-doc-form]");
      if (!form) return;
      e.preventDefault();
      handleSaveDocument(form);
    });

    $("deptsList").addEventListener("submit", (e) => {
      const form = e.target.closest("[data-dept-form]");
      if (!form) return;
      e.preventDefault();
      handleSaveDepartment(form);
    });

    $("deptsList").addEventListener("input", (e) => {
      const input = e.target.closest("[data-dept-phone-input]");
      if (!input) return;
      const key = input.dataset.deptPhoneInput;
      const preview = document.querySelector(
        '[data-dept-tel-preview="' + CSS.escape(key) + '"]',
      );
      if (preview) {
        const digits = input.value.replace(/\D/g, "");
        preview.textContent =
          digits.length === 5 ? fmtTel(digits) : "Введите 5 цифр";
      }
    });

    // Журнал аудита
    $("refreshAuditBtn").addEventListener("click", async () => {
      setStatusMessage($("auditStatus"), "Обновление журнала…");
      try {
        await loadContent({ silent: true });
        setStatusMessage($("auditStatus"), "Журнал аудита обновлён.");
      } catch (err) {
        if (!(err instanceof AuthError)) {
          setStatusMessage($("auditStatus"), err.message, true);
        }
      }
    });

    $("exportAuditCsvBtn").addEventListener("click", exportAuditCsv);

    // Статус сети браузера
    const syncNetworkBanner = () => {
      const banner = $("netBanner");
      if (!banner) return;
      if (navigator.onLine) {
        banner.hidden = true;
        banner.textContent = "";
      } else {
        banner.hidden = false;
        banner.textContent =
          "Нет подключения к сети. Работа с сервером временно недоступна.";
      }
    };
    window.addEventListener("offline", syncNetworkBanner);
    window.addEventListener("online", syncNetworkBanner);
    syncNetworkBanner();
  }

  /* ---------- Запуск ---------- */

  async function bootstrap() {
    showScreen("loading");
    const health = await checkHealth();
    if (!health.ok) {
      showOfflineScreen(health.reason);
      return;
    }
    state.defaultAdminPass = health.defaultAdminPass !== false;
    state.sttAvailable = Boolean(health.sttAvailable);
    state.sttEngine = health.sttEngine || "";

    try {
      const session = await apiRequest("/api/admin/session", {
        handleAuth: false,
      });
      if (session && session.authenticated === true) {
        await enterWorkspace();
      } else {
        showLoginScreen();
      }
    } catch {
      showOfflineScreen(
        "Не удалось проверить сессию. Попробуйте обновить страницу.",
      );
    }
  }

  loadAccessFlags();
  bindEvents();
  bootstrap();
})();
