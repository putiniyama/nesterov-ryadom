const $ = (id) => document.getElementById(id);

const paths = {
  search: "M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0M16 16l6 6",
  right: "M9 5l7 7-7 7",
  close: "M5 5l14 14M19 5L5 19",
  pin: "M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  menu: "M3 6h18M3 12h18M3 18h18",
  down: "M5 9l7 7 7-7",
  doc: "M5 2h9l5 5v13q0 2-2 2H6q-2 0-2-2V4q0-2 1-2M13 2v6h6M8 12h7M8 16h6",
  phone:
    "M6 3H4Q2 3 2 6q2 13 15 16 4 0 4-2v-3q0-1-2-2l-3-1q-1 0-3 2-4-2-5-5l2-3-2-4q0-1-2-1Z",
  write:
    "M13 4H5Q3 4 3 6v13q0 2 2 2h13q2 0 2-2v-6M9 15l1-4 9-9 3 3-9 9zM17 4l3 3",
  arrow: "M3 12h17M14 6l6 6-6 6",
  out: "M6 18 18 6M6 6h12v12",
  radio:
    "M14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0M8 7q-5 5 0 10M16 7q5 5 0 10M5 4q-8 8 0 16M19 4q8 8 0 16",
  map: "M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17m6-14v17",
  check: "M3 13l6 6L21 5",
  user: "M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8",
  mic: "M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3ZM19 10v2a7 7 0 0 1-14 0v-2M12 19v3M8 22h8",
  camera:
    "M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2ZM12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8",
  video:
    "M23 7l-7 5 7 5V7ZM14 5H3a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2Z",
  squareVideo:
    "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM10 9l5 3-5 3V9Z",
  upload:
    "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12",
  text:
    "M4 6h16M4 12h16M4 18h10",
};

function svg(k) {
  const dPath = Object.hasOwn(paths, k) ? paths[k] : "";
  return (
    '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true"><path d="' +
    dPath +
    '"/></svg>'
  );
}

document.querySelectorAll("[data-icon]").forEach((x) => {
  x.innerHTML = svg(x.dataset.icon);
  if (x.tagName === "I") x.style.display = "inline-flex";
});

if ($("wave")) {
  $("wave").innerHTML = [
    8, 18, 28, 12, 25, 55, 34, 19, 49, 71, 39, 22, 44, 57, 32,
  ]
    .map((h) => '<i style="height:' + h + '%"></i>')
    .join("");
}

const places = [
  "Весь округ",
  "Нестеров",
  "Краснолесье",
  "Ясная Поляна",
  "Токаревка",
  "Чистые Пруды",
];

const placeGuides = [
  {
    title: "Железнодорожный мост у посёлка Токаревка",
    text: "Арочный мост начала XX века через реку Красную. Действующий ж/д путь; подход и доступность маршрута не проверялись.",
    spot: "Гид по муниципальному округу · Токаревка",
    heroHint:
      "Документы и контакты отделов доступны без регистрации.",
    photo: "assets/tokarevka.jpg",
    photoAlt: "Токаревский мост в осеннем лесу, вид сверху",
  },
  {
    title: "Исторический центр Нестерова",
    text: "Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и Школы креативных индустрий.",
    spot: "г. Нестеров · центр муниципального округа",
    heroHint:
      "Приёмная на ул. Черняховского, 20 · +7 (40144) 2-22-35. Постановление № 1526 по домам и ЖКХ.",
    photo: "assets/photo-heritage.jpg",
    photoAlt: "Историческое здание в центре Нестерова",
  },
  {
    title: "Краснолесье и Роминтская пуща",
    photo: "assets/krasnolesye.jpg",
    photoAlt: "Река Красная и хвойно-лиственный лес у посёлка Краснолесье",
    text: "Для прогулки по лесу заранее уточните открытые маршруты и правила посещения национального парка «Виштынецкий».",
    spot: "п. Краснолесье · река Красная",
    heroHint:
      "Вопросы по дорогам и уличному освещению: отдел ЖКХ +7 (40144) 2-11-22.",
  },
  {
    title: "Ясная Поляна",
    photo: "assets/yasnaya-polyana.jpg",
    photoAlt: "Парк в посёлке Ясная Поляна и памятник тракененскому жеребцу Темпельхютеру",
    text: "Для прогулки по посёлку уточните расположение и доступность местных природных и исторических памятников.",
    spot: "п. Ясная Поляна · юг муниципального округа",
    heroHint:
      "Земельные вопросы — +7 (40144) 2-28-98. Благоустройство — постановление № 1495.",
  },
  {
    title: "Железнодорожный мост у посёлка Токаревка",
    photo: "assets/tokarevka.jpg",
    photoAlt:
      "Арочный мост через Красную среди осеннего леса у Токаревки, вид сверху",
    text: "Арочный мост начала XX века через реку Красную. Действующий ж/д путь; подход и доступность маршрута не проверялись.",
    spot: "п. Токаревка · река Красная",
    heroHint:
      "Управление по культуре и туризму: +7 (40144) 2-26-86. Условия подхода и доступность уточняйте заранее.",
  },
  {
    title: "Литературный музей в посёлке Чистые Пруды",
    photo: "assets/chistye-prudy.jpg",
    photoAlt: "Пасторский дом Литературного музея в посёлке Чистые Пруды",
    text: "Филиал КОИХМ в здании бывшей лютеранской кирхи и пасторском доме (ранее — музей К. Донелайтиса). Перед поездкой уточняйте режим работы и условия доступности.",
    spot: "п. Чистые Пруды · Нестеровский муниципальный округ",
    heroHint:
      "Музей: +7 (40144) 9-32-27 · Культура и туризм: +7 (40144) 2-26-86.",
  },
];

const territorialDivisions = [
  [
    "Пригородный территориальный отдел",
    "12916",
    "пос. Пригородное, ул. Пригородная, д. 7",
    "+74014494506",
    "+7 (40144) 9-45-06",
    "yaprigorod@yandex.ru",
    "Сидельцева Антонина Викторовна",
  ],
  [
    "Илюшинский территориальный отдел",
    "12918",
    "пос. Илюшино, ул. Полковника Нестерова, д. 9А",
    "+74014494361",
    "+7 (40144) 9-43-61",
    "nester.ilushino@yandex.ru",
    "Белинский Владимир Алексеевич",
  ],
  [
    "Чистопрудненский территориальный отдел",
    "12920",
    "пос. Чистые Пруды, ул. Центральная, д. 33",
    "+74014493260",
    "+7 (40144) 9-32-60",
    "admchistyeprudy@yandex.ru",
    "Конашенкова Ирина Анатольевна",
  ],
];

// Дополнительные контакты руководства и подразделений (сверено по официальному справочнику от 15.12.2026)
const extraDirectoryRows = [
  [
    "Глава муниципального образования",
    "Судиян Владимир Владимирович",
    [["+74014422145", "+7 (40144) 2-21-45"]],
  ],
  [
    "Заместитель главы администрации, начальник отдела по социальной и экономической работе",
    "Клочко Анатолий Викентьевич",
    [["+74014422750", "+7 (40144) 2-27-50"]],
  ],
  [
    "Заместитель главы администрации, начальник отдела сельского хозяйства",
    "Ивакина Елена Анатольевна",
    [
      ["+74014422333", "+7 (40144) 2-23-33"],
      ["+79097755787", "+7 (909) 775-57-87"],
    ],
  ],
  [
    "Общий отдел (руководитель аппарата — управляющий делами)",
    "Малкова Марина Дмитриевна",
    [["+74014421334", "+7 (40144) 2-13-34"]],
  ],
  [
    "Запись на личный приём главы администрации",
    "Федянина В. А. · специалист-консультант общего отдела",
    [["+74014421235", "+7 (40144) 2-12-35"]],
  ],
  [
    "Отдел бухгалтерского учёта и отчётности",
    "Порошина Елена Петровна",
    [
      ["+74014422321", "+7 (40144) 2-23-21"],
      ["+74012375132", "+7 (4012) 37-51-32"],
    ],
  ],
  [
    "Юридический отдел",
    "Логинов Александр Алексеевич",
    [["+74014422851", "+7 (40144) 2-28-51"]],
  ],
  [
    "Управление по бюджету и финансам",
    "Сакович Галина Александровна",
    [["+74014422691", "+7 (40144) 2-26-91"]],
  ],
  [
    "МАУ «Нестеровский РМЦК»",
    "Волкова Галина Александровна · директор",
    [["+74014422686", "+7 (40144) 2-26-86"]],
  ],
];

// Полный проверенный перечень посёлков по admnesterov.ru/?page_id=27577 (помимо 5 основных в places)
const extraSettlements = [
  ["Бабушкино", 0],
  ["Вознесенское", 0],
  ["Воскресенское", 0],
  ["Выселки", 0],
  ["Детское", 0],
  ["Луговое", 0],
  ["Невское", 0],
  ["Некрасово", 0],
  ["Первомайское", 0],
  ["Петровское", 0],
  ["Покрышкино", 0],
  ["Пригородное", 0],
  ["Пушкино", 0],
  ["Раздольное", 0],
  ["Свободное", 0],
  ["Чапаево", 0],
  ["Чернышевское", 0],
  ["Черняхово", 0],
  ["Ягодное", 0],
  ["Ватутино", 1],
  ["Высокое", 1],
  ["Дивное", 1],
  ["Заводское", 1],
  ["Зелёное", 1],
  ["Илюшино", 1],
  ["Калиново", 1],
  ["Нежинское", 1],
  ["Садовое", 1],
  ["Совхозное", 1],
  ["Сосновка", 1],
  ["Фурмановка", 1],
  ["Хуторское", 1],
  ["Чкалово", 1],
  ["Шолохово", 1],
  ["Боровиково", 2],
  ["Ветряк", 2],
  ["Дмитриевка", 2],
  ["Докучаево", 2],
  ["Дубовая Роща", 2],
  ["Знаменка", 2],
  ["Ильинское", 2],
  ["Калинино", 2],
  ["Карпинское", 2],
  ["Лесистое", 2],
  ["Мичуринское", 2],
  ["Озерки", 2],
  ["Пугачёво", 2],
  ["Уварово", 2],
];

const d = $("panel"),
  box = $("content"),
  root = document.documentElement;

let loc = 0,
  customPlace = null,
  draft = "",
  url = "",
  lastSearchQuery = "",
  apiReady = false,
  catalogGuides = null,
  broadcastConfig = {
    status: "hidden",
    title: "",
    streamUrl: "",
    recordings: [],
    questionsOpen: false,
    studioLive: false,
    studioViewers: 0,
    studioSessionId: "",
  },
  broadcastPollTimer = null,
  liveCommentsTimer = null,
  liveCommentsInFlight = false,
  lastLiveCommentsSig = "",
  liveCommentAuthor = "",
  studioViewer = {
    active: false,
    viewerId: "",
    viewerToken: "",
    sessionId: "",
    pc: null,
    pollTimer: null,
    connectTimer: null,
  },
  sttReady = false,
  sttEngine = "",
  isTranscribing = false,
  voiceAutoStt = true,
  lastTicket = null,
  lastSubmitSig = "",
  lastSubmitKey = "",
  isSubmittingReport = false,
  demoAuth = null,
  sessionTickets = [],
  reportPoint = null,
  pendingMedia = { video: null, photo: null, video_frame: null, audio: null },
  voiceRecorder = null,
  voiceStream = null,
  voiceTimerId = null,
  voiceSeconds = 0,
  voiceRequestId = 0,
  voiceStarting = false,
  squareRecorder = null,
  squareCamStream = null,
  squareOutStream = null,
  squareRafId = null,
  squareTimerId = null,
  squareSeconds = 0,
  squareRequestId = 0,
  squareStarting = false,
  squareFacing = "user",
  lastDialogTrigger = null,
  draftHintTimer = null,
  lastRouteHintSig = "",
  lastRouteAnnounceSig = "";

const AUTH_PROVIDERS = {
  gosuslugi_stub: {
    provider: "gosuslugi_stub",
    label: "Госуслуги (демо-заглушка)",
    shortLabel: "ГУ · заглушка",
    mono: "ГУ",
    monoClass: "auth-mono-gu",
    title: "Госуслуги (ЕСИА)",
    desc: "Учебный экран входа без подключения к ЕСИА.",
  },
  max_stub: {
    provider: "max_stub",
    label: "MAX (демо-заглушка)",
    shortLabel: "MAX · заглушка",
    mono: "MAX",
    monoClass: "auth-mono-max",
    title: "Мессенджер MAX",
    desc: "Учебный экран входа без подключения к MAX.",
  },
};

function loadDemoSession() {
  try {
    const rawAuth = sessionStorage.getItem("nestDemoAuth");
    if (rawAuth && Object.hasOwn(AUTH_PROVIDERS, rawAuth)) {
      demoAuth = AUTH_PROVIDERS[rawAuth];
    }
    const rawTickets = sessionStorage.getItem("nestSessionTickets");
    if (rawTickets) {
      const parsed = JSON.parse(rawTickets);
      if (Array.isArray(parsed)) {
        sessionTickets = parsed
          .filter(
            (t) =>
              t &&
              typeof t === "object" &&
              typeof t.id === "string" &&
              typeof t.trackToken === "string",
          )
          .slice(0, 20);
      }
    }
  } catch {}
}

function saveDemoSession() {
  try {
    if (demoAuth) sessionStorage.setItem("nestDemoAuth", demoAuth.provider);
    else sessionStorage.removeItem("nestDemoAuth");
    sessionStorage.setItem(
      "nestSessionTickets",
      JSON.stringify(sessionTickets.slice(0, 20)),
    );
  } catch {}
}

function syncAuthUi() {
  const lbl = $("authTopLabel");
  const btns = document.querySelectorAll('.p-auth-btn');
  if (lbl) lbl.textContent = demoAuth ? demoAuth.shortLabel : "Войти";
  btns.forEach((btn) => {
    btn.classList.toggle("is-signed-in", Boolean(demoAuth));
    btn.setAttribute(
      "aria-label",
      demoAuth
        ? "Личный кабинет: " + demoAuth.label
        : "Вход в личный кабинет (учебный)",
    );
  });
}

function rememberSessionTicket(item) {
  if (!item || !item.id || !item.trackToken) return;
  sessionTickets = [
    item,
    ...sessionTickets.filter((t) => t.id !== item.id),
  ].slice(0, 20);
  saveDemoSession();
}

function removeSessionTickets(stale) {
  const removed = new Set(stale);
  const matches = item => stale.some(t => t.id === item?.id && t.trackToken === item.trackToken);
  sessionTickets = sessionTickets.filter(item => !removed.has(item));
  if (matches(lastTicket)) lastTicket = null;
  if (stale.some(item => item.id === lastAcceptedReport?.id)) lastAcceptedReport = null;
  if (matches({ id: $("trackId")?.value, trackToken: $("trackToken")?.value })) {
    $("trackId").value = "";
    $("trackToken").value = "";
    if ($("trackResult")) $("trackResult").textContent = "Заявка больше недоступна.";
  }
  saveDemoSession();
  const list = $("sessionTicketsList");
  if (!list) return;
  for (const row of list.querySelectorAll("[data-track-id]")) {
    if (stale.some(item => item.id === row.dataset.trackId)) row.remove();
  }
  if (!list.children.length) list.textContent = "В этой вкладке обращений пока нет.";
}

let historyBusy = false;
async function refreshSessionTickets() {
  if (historyBusy || !apiReady || !sessionTickets.length || document.hidden) return;
  historyBusy = true;
  const saved = sessionTickets.slice();
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);
  try {
    const response = await fetch("/api/reports/check-history", {
      method: "POST", headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      body: JSON.stringify({entries: saved.map(({id, trackToken}) => ({id, trackToken}))}),
    });
    if (!response.ok) return;
    const {valid} = await response.json();
    if (!Array.isArray(valid) || valid.length !== saved.length ||
        !valid.every(value => typeof value === "boolean")) return;
    const stale = saved.filter((item, i) => !valid[i] && sessionTickets.includes(item));
    if (stale.length) removeSessionTickets(stale);
  } catch {
    // Keep the history on network errors and incomplete responses.
  } finally {
    clearTimeout(timeout);
    historyBusy = false;
  }
}

function refreshOpenHistory() {
  if (d?.open && $("sessionTicketsList")) refreshSessionTickets();
}
document.addEventListener("visibilitychange", refreshOpenHistory);
window.addEventListener("pageshow", refreshOpenHistory);
window.setInterval(refreshOpenHistory, 15000);

function openAuthDialog(previewKey = "") {
  const warning =
    '<div class="auth-banner"><strong>Учебный вход</strong>Это заглушка: реального подключения к Госуслугам и MAX нет. Пароли, телефоны, СНИЛС и коды из СМС не запрашиваются.</div>';

  if (previewKey && Object.hasOwn(AUTH_PROVIDERS, previewKey)) {
    const p = AUTH_PROVIDERS[previewKey];
    const confirmGo =
      previewKey === "gosuslugi_stub" ? "authConfirmGu" : "authConfirmMax";
    show(
      "Вход: " + p.title,
      warning +
        '<div class="auth-profile-card">' +
        '<p><span class="auth-mono ' +
        p.monoClass +
        '">' +
        escapeHtml(p.mono) +
        "</span> <b>" +
        escapeHtml(p.title) +
        " — учебный вход</b></p>" +
        "<p>" +
        escapeHtml(p.desc) +
        "</p>" +
        '<p class="sub">Полей для логина и пароля нет. Профиль действует только до закрытия вкладки.</p>' +
        "</div>" +
        '<button type="button" class="primary" data-go="' +
        confirmGo +
        '">Войти в учебный профиль</button>' +
        '<button type="button" class="secondary" data-go="auth">Назад</button>',
    );
    return;
  }

  if (demoAuth) {
    const listHtml = sessionTickets.length
      ? '<div id="sessionTicketsList" aria-live="polite">' +
        sessionTickets
          .map(
            t =>
              '<button type="button" class="row" data-track-id="' +
              escapeHtml(t.id) +
              '"><span><b>' +
              escapeHtml(t.id) +
              " · " +
              escapeHtml(t.topic || "Заявка") +
              "</b><small>" +
              escapeHtml(localityLabel(t.locality || places[0])) +
              " · Код: " +
              escapeHtml(t.trackToken) +
              "</small></span>" +
              svg("right") +
              "</button>",
          )
          .join("") +
        "</div>"
      : '<p class="sub">' +
        (apiReady
          ? "В этой вкладке обращений пока нет."
          : "В этом режиме заявки не отправляются.") +
        "</p>";
    show(
      "Личный кабинет",
      warning +
        '<div class="auth-profile-card">' +
        '<p><span class="auth-mono ' +
        demoAuth.monoClass +
        '">' +
        escapeHtml(demoAuth.mono) +
        "</span> <b>Житель муниципального округа</b></p>" +
        "<p>Способ входа: <b>" +
        escapeHtml(demoAuth.label) +
        "</b><br>Населённый пункт: <b>" +
        escapeHtml(currentPlaceName()) +
        "</b></p>" +
        '<p class="sub">Не является идентификацией по 59-ФЗ. Хранится только до закрытия вкладки.</p>' +
        "</div>" +
        "<h3>Обращения в этой вкладке</h3>" +
        listHtml +
        row("report", "Подготовить обращение") +
        '<button type="button" class="secondary" data-go="authLogout">Выйти</button>',
    );
    const listEl = $("sessionTicketsList");
    if (listEl) {
      refreshSessionTickets();
      listEl.onclick = (e) => {
        const btn = e.target.closest("[data-track-id]");
        if (!btn) return;
        const t = sessionTickets.find(item => item.id === btn.dataset.trackId);
        if (!t) return;
        lastTicket = { id: t.id, trackToken: t.trackToken };
        reportForm();
        const det = box.querySelector("details.source-check");
        if (det) det.open = true;
        if (apiReady) checkTicketStatus();
      };
    }
    return;
  }

  show(
    "Вход в личный кабинет",
    warning +
      "<p>Для поиска документов, контактов и черновика вход не нужен.</p>" +
      '<div class="auth-stub-grid">' +
      '<button type="button" class="auth-stub-btn" data-go="authPreviewGu">' +
      '<span class="auth-mono auth-mono-gu">ГУ</span>' +
      '<span class="auth-stub-copy"><b>Госуслуги</b><small>Учебный вход без ввода данных</small></span>' +
      svg("right") +
      "</button>" +
      '<button type="button" class="auth-stub-btn" data-go="authPreviewMax">' +
      '<span class="auth-mono auth-mono-max">MAX</span>' +
      '<span class="auth-stub-copy"><b>MAX</b><small>Учебный вход без ввода данных</small></span>' +
      svg("right") +
      "</button>" +
      "</div>" +
      '<button type="button" class="secondary" data-go="close">Продолжить без входа</button>',
  );
}

function fmtBytes(bytes) {
  const n = Number(bytes) || 0;
  if (n >= 1024 * 1024) return (n / (1024 * 1024)).toFixed(1) + " МБ";
  return Math.max(1, Math.round(n / 1024)) + " КБ";
}

function fmtSec(sec) {
  const total = Math.max(0, Math.round(Number(sec) || 0));
  return (
    String(Math.floor(total / 60)).padStart(2, "0") +
    ":" +
    String(total % 60).padStart(2, "0")
  );
}

function dataUrlByteSize(dataUrl) {
  const idx = dataUrl.indexOf(",");
  if (idx < 0) return 0;
  const b64 = dataUrl.slice(idx + 1);
  const pad = b64.endsWith("==") ? 2 : b64.endsWith("=") ? 1 : 0;
  return Math.max(0, Math.floor((b64.length * 3) / 4) - pad);
}

function blobToDataUrl(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(new Error("Не удалось прочитать файл."));
    reader.readAsDataURL(blob);
  });
}

const audioMimeAliases = {
  "audio/x-m4a": "audio/mp4",
  "audio/m4a": "audio/mp4",
  "audio/mp3": "audio/mpeg",
  "audio/wave": "audio/wav",
  "audio/x-wav": "audio/wav",
};

const audioExtMime = {
  ".webm": "audio/webm",
  ".ogg": "audio/ogg",
  ".m4a": "audio/mp4",
  ".mp3": "audio/mpeg",
  ".wav": "audio/wav",
};

const allowedAudioMimes = new Set([
  "audio/webm",
  "audio/ogg",
  "audio/mp4",
  "audio/mpeg",
  "audio/wav",
]);

function resolveAudioMime(fileType, filename = "") {
  const raw = String(fileType || "")
    .split(";")[0]
    .trim()
    .toLowerCase();
  if (raw) {
    return Object.hasOwn(audioMimeAliases, raw) ? audioMimeAliases[raw] : raw;
  }
  const match = String(filename || "")
    .toLowerCase()
    .match(/(\.[a-z0-9]+)$/);
  return match && Object.hasOwn(audioExtMime, match[1])
    ? audioExtMime[match[1]]
    : "";
}

function encodeSourceToJpeg(source, srcW, srcH, maxSide = 1280, maxBytes = 380 * 1024) {
  if (!(srcW > 0 && srcH > 0)) {
    throw new Error("Некорректные размеры изображения.");
  }
  const sides = [maxSide, 880, 640];
  let dataUrl = "";
  let sizeBytes = 0;
  let outW = 0;
  let outH = 0;
  for (const side of sides) {
    const scale = Math.min(1, side / Math.max(srcW, srcH));
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(srcW * scale));
    canvas.height = Math.max(1, Math.round(srcH * scale));
    outW = canvas.width;
    outH = canvas.height;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas 2D недоступен.");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
    for (const q of [0.82, 0.68, 0.54, 0.42]) {
      dataUrl = canvas.toDataURL("image/jpeg", q);
      if (!dataUrl.startsWith("data:image/jpeg;")) {
        throw new Error("Браузер не поддержал кодирование JPEG.");
      }
      sizeBytes = dataUrlByteSize(dataUrl);
      if (sizeBytes <= maxBytes) {
        return { dataUrl, sizeBytes, width: outW, height: outH };
      }
    }
  }
  return { dataUrl, sizeBytes, width: outW, height: outH };
}

function encodeImageFileToJpeg(file) {
  return new Promise((resolve, reject) => {
    const objUrl = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      try {
        const res = encodeSourceToJpeg(img, img.naturalWidth, img.naturalHeight);
        URL.revokeObjectURL(objUrl);
        resolve(res);
      } catch (err) {
        URL.revokeObjectURL(objUrl);
        reject(err);
      }
    };
    img.onerror = () => {
      URL.revokeObjectURL(objUrl);
      reject(new Error("Не удалось открыть изображение."));
    };
    img.src = objUrl;
  });
}

function stopVoiceRecording(discard = false) {
  if (discard) {
    voiceRequestId += 1;
    voiceStarting = false;
  }
  const rec = voiceRecorder;
  const timer = voiceTimerId;
  const stream = voiceStream;
  voiceRecorder = null;
  voiceTimerId = null;
  voiceStream = null;
  if (timer !== null) {
    clearInterval(timer);
  }
  if (rec && rec.state !== "inactive") {
    if (discard) rec._discard = true;
    try {
      rec.stop();
    } catch {
      if (stream) stream.getTracks().forEach((tr) => tr.stop());
    }
    if (discard && stream) {
      stream.getTracks().forEach((tr) => tr.stop());
    }
  } else if (stream) {
    stream.getTracks().forEach((tr) => tr.stop());
  }
  updateVoiceUi(false);
}

function updateVoiceUi(recording) {
  const btn = $("voiceBtn");
  const timer = $("voiceTimer");
  if (btn) {
    btn.classList.toggle("is-recording", recording);
    btn.setAttribute("aria-pressed", String(recording));
    btn.innerHTML =
      svg("mic") +
      "<span>" +
      (recording ? "Остановить запись" : "Записать голосовое") +
      "</span>";
  }
  if (timer) {
    timer.textContent = recording ? fmtSec(voiceSeconds) + " / 01:00" : "";
  }
}

async function toggleVoiceRecording() {
  const status = $("voiceStatus");
  if (voiceRecorder && voiceRecorder.state === "recording") {
    stopVoiceRecording(false);
    return;
  }
  if (voiceStarting) return;
  stopSquareRecording(true);
  if (
    !navigator.mediaDevices ||
    !navigator.mediaDevices.getUserMedia ||
    typeof MediaRecorder === "undefined"
  ) {
    if (status) {
      status.textContent =
        "Запись с микрофона не поддерживается в этом браузере. Прикрепите готовый аудиофайл ниже.";
    }
    return;
  }
  const reqId = ++voiceRequestId;
  voiceStarting = true;
  let stream = null;
  try {
    if (status) status.textContent = "Запрашиваем доступ к микрофону…";
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    if (reqId !== voiceRequestId || !$("voiceBtn")) {
      stream.getTracks().forEach((tr) => tr.stop());
      return;
    }
    const candidates = [
      "audio/webm;codecs=opus",
      "audio/webm",
      "audio/mp4",
      "audio/ogg;codecs=opus",
    ];
    let mime = "";
    for (const c of candidates) {
      if (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(c)) {
        mime = c;
        break;
      }
    }
    const optAttempts = mime
      ? [{ mimeType: mime, audioBitsPerSecond: 32000 }, { mimeType: mime }, {}]
      : [{}];
    let rec = null;
    let lastErr = null;
    for (const opts of optAttempts) {
      try {
        rec = new MediaRecorder(stream, opts);
        break;
      } catch (err) {
        lastErr = err;
      }
    }
    if (!rec) throw lastErr || new Error("MediaRecorder недоступен.");

    const localStream = stream;
    const chunks = [];
    let localSeconds = 0;
    let timerId = null;
    voiceSeconds = 0;
    voiceStream = localStream;
    voiceRecorder = rec;
    voiceStarting = false;

    const cleanupLocal = () => {
      const activeTimer = timerId;
      timerId = null;
      if (activeTimer !== null) {
        clearInterval(activeTimer);
        if (voiceTimerId === activeTimer) voiceTimerId = null;
      }
      localStream.getTracks().forEach((tr) => tr.stop());
      if (voiceStream === localStream) voiceStream = null;
      if (voiceRecorder === rec) voiceRecorder = null;
      if (reqId === voiceRequestId) updateVoiceUi(false);
    };

    rec.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) chunks.push(ev.data);
    };
    rec.onerror = () => {
      rec._discard = true;
      cleanupLocal();
      if (reqId === voiceRequestId && $("voiceStatus")) {
        $("voiceStatus").textContent =
          "Ошибка записи с микрофона. Попробуйте ещё раз или выберите аудиофайл ниже.";
      }
    };
    rec.onstop = async () => {
      const discarded = Boolean(rec._discard) || reqId !== voiceRequestId;
      const captured = chunks.slice();
      chunks.length = 0;
      const dur = Math.max(1, localSeconds);
      cleanupLocal();
      if (discarded) return;
      if (!captured.length) {
        if ($("voiceStatus")) {
          $("voiceStatus").textContent =
            "Запись слишком короткая, попробуйте ещё раз.";
        }
        return;
      }
      const outMime =
        resolveAudioMime(rec.mimeType || mime || "audio/webm") || "audio/webm";
      const blob = new Blob(captured, { type: outMime });
      if (blob.size > 750 * 1024) {
        if ($("voiceStatus")) {
          $("voiceStatus").textContent =
            "Запись слишком большая (" +
            fmtBytes(blob.size) +
            "). Сделайте сообщение короче (до 750 КБ).";
        }
        return;
      }
      const extName =
        outMime === "audio/mp4"
          ? "m4a"
          : outMime === "audio/ogg"
            ? "ogg"
            : "webm";
      try {
        const dataUrl = await blobToDataUrl(blob);
        if (reqId !== voiceRequestId) return;
        pendingMedia.audio = {
          kind: "audio",
          filename: "golosovoe." + extName,
          mimeType: outMime,
          dataUrl,
          sizeBytes: blob.size,
          originalSizeBytes: blob.size,
          exifStripped: false,
          durationSec: dur,
          transcript: "",
          transcriptMeta: "",
        };
        if ($("voiceStatus")) {
          $("voiceStatus").textContent =
            "Голосовое записано (" +
            fmtSec(dur) +
            ", " +
            fmtBytes(blob.size) +
            ").";
        }
        renderMediaQueue();
        if (sttReady && voiceAutoStt) {
          transcribePendingAudio();
        }
      } catch {
        if ($("voiceStatus")) {
          $("voiceStatus").textContent =
            "Не удалось сохранить запись. Попробуйте ещё раз или выберите аудиофайл ниже.";
        }
      }
    };
    rec.start(500);
    updateVoiceUi(true);
    if ($("voiceStatus")) {
      $("voiceStatus").textContent = "Идёт запись (лимит 60 сек)…";
    }
    timerId = setInterval(() => {
      localSeconds += 1;
      voiceSeconds = localSeconds;
      updateVoiceUi(true);
      if (localSeconds >= 60) stopVoiceRecording(false);
    }, 1000);
    voiceTimerId = timerId;
  } catch {
    if (stream) stream.getTracks().forEach((tr) => tr.stop());
    if (reqId === voiceRequestId) {
      stopVoiceRecording(true);
      if ($("voiceStatus")) {
        $("voiceStatus").textContent =
          "Нет доступа к микрофону. Вы можете продолжить текстом или выбрать аудиофайл ниже.";
      }
    }
  } finally {
    if (reqId === voiceRequestId) voiceStarting = false;
  }
}

const allowedVideoMimes = new Set(["video/mp4", "video/quicktime", "video/webm"]);
const SQUARE_VIDEO_SIZE = 480;
const SQUARE_VIDEO_MAX_SEC = 45;
const SQUARE_VIDEO_AUTOSTOP_BYTES = Math.floor(8.5 * 1024 * 1024);

function resolveVideoMime(rawType, filename = "") {
  const clean = String(rawType || "").split(";")[0].trim().toLowerCase();
  if (allowedVideoMimes.has(clean)) return clean;
  const ext = String(filename || "").split(".").pop().toLowerCase();
  return ({ mov: "video/quicktime", mp4: "video/mp4", webm: "video/webm" })[ext] || "";
}

function isSquareVideoName(name) {
  return /^kvadratik(?:[-_.]|$)/i.test(String(name || "").trim());
}

function clearSquareStage() {
  const stage = $("squareStage");
  if (!stage) return;
  stage.querySelectorAll("video").forEach((v) => {
    try {
      v.pause();
      v.srcObject = null;
    } catch {}
  });
  stage.innerHTML = "";
}

function updateSquareUi(recording) {
  const btn = $("squareBtn");
  const flipBtn = $("squareFlipBtn");
  const flipLbl = $("squareFlipLbl");
  const timer = $("squareTimer");
  if (btn) {
    btn.classList.toggle("is-recording", recording);
    btn.setAttribute("aria-pressed", String(recording));
    btn.innerHTML =
      svg("squareVideo") +
      "<span>" +
      (recording ? "Остановить запись" : "Записать видео") +
      "</span>";
  }
  if (flipBtn) flipBtn.disabled = recording || squareStarting;
  if (flipLbl) {
    flipLbl.textContent =
      squareFacing === "environment" ? "Камера: основная" : "Камера: передняя";
  }
  if (timer) {
    timer.textContent = recording
      ? fmtSec(squareSeconds) + " / " + fmtSec(SQUARE_VIDEO_MAX_SEC)
      : "";
  }
}

function stopSquareRecording(discard = false) {
  if (discard) {
    squareRequestId += 1;
    squareStarting = false;
  }
  const rec = squareRecorder;
  const timer = squareTimerId;
  const raf = squareRafId;
  const cam = squareCamStream;
  const out = squareOutStream;
  squareRecorder = null;
  squareTimerId = null;
  squareRafId = null;
  squareCamStream = null;
  squareOutStream = null;
  if (timer !== null) clearInterval(timer);
  if (raf !== null) cancelAnimationFrame(raf);
  const stopTracks = (s) => {
    if (s) s.getTracks().forEach((tr) => tr.stop());
  };
  if (rec && rec.state !== "inactive") {
    if (discard) rec._discard = true;
    try {
      rec.stop();
    } catch {
      stopTracks(out);
      stopTracks(cam);
    }
    if (discard) {
      stopTracks(out);
      stopTracks(cam);
    }
  } else {
    stopTracks(out);
    stopTracks(cam);
  }
  clearSquareStage();
  updateSquareUi(false);
}

function attachPendingVideo(file, opts = {}) {
  const resEl = $("resultFile");
  if (resEl) resEl.textContent = "";
  if (!file) {
    syncAllFileDrops();
    return false;
  }
  const mimeType = resolveVideoMime(file.type, file.name);
  if (!mimeType || !file.size || file.size > 10 * 1024 * 1024) {
    if (resEl) {
      resEl.textContent = "Видео не добавлено. Выберите MP4, MOV или WebM до 10 МБ.";
    }
    if ($("file")) $("file").value = "";
    syncAllFileDrops();
    return false;
  }
  const isSquare = Boolean(opts.isSquare || isSquareVideoName(file.name));
  const fallbackName = isSquare
    ? mimeType === "video/mp4"
      ? "kvadratik-1x1.mp4"
      : "kvadratik-1x1.webm"
    : "video." + (mimeType === "video/quicktime" ? "mov" : mimeType === "video/mp4" ? "mp4" : "webm");
  const filename = String(file.name || fallbackName).slice(0, 80) || fallbackName;
  clearVideoUrl();
  url = URL.createObjectURL(file);
  const currentUrl = url;
  const item = {
    kind: "video",
    filename,
    file,
    mimeType,
    sizeBytes: file.size,
    originalSizeBytes: file.size,
    exifStripped: isSquare,
    durationSec:
      opts.durationSec !== undefined && opts.durationSec !== null ? opts.durationSec : null,
    isSquare,
    posterDataUrl: opts.posterDataUrl || "",
    dataUrl: currentUrl,
  };
  pendingMedia.video = item;
  renderMediaQueue();
  if (resEl && apiReady) {
    resEl.textContent = isSquare
      ? "Видео добавлено во вложения."
      : "Видео добавлено во вложения.";
  }
  const prev = $("preview");
  if (prev) {
    prev.innerHTML =
      '<video controls playsinline preload="auto"' +
      (isSquare
        ? ' class="is-square" aria-label="Предпросмотр видео"'
        : ' aria-label="Предпросмотр видео"') +
      '></video><div class="preview-actions"><button class="primary" data-go="save">Сохранить кадр в JPG</button><button data-go="del">Убрать видео</button></div>';
    const video = prev.firstChild;
    video.onloadedmetadata = () => {
      if (!video.isConnected || pendingMedia.video !== item) return;
      let changed = false;
      if (item.durationSec === null && Number.isFinite(video.duration) && video.duration > 0) {
        item.durationSec = Math.max(1, Math.min(300, Math.round(video.duration)));
        changed = true;
      }
      if (!item.isSquare && video.videoWidth > 0 && Math.abs(video.videoWidth - video.videoHeight) <= 4) {
        video.classList.add("is-square");
      }
      if (changed) renderMediaQueue();
    };
    video.onerror = () => {
      if (!video.isConnected) return;
      const saveBtn = prev.querySelector('[data-go="save"]');
      if (saveBtn) saveBtn.disabled = true;
      if ($("resultFile")) {
        $("resultFile").textContent =
          "Не удалось прочитать видео для предпросмотра. Проверьте файл перед отправкой.";
      }
    };
    video.src = currentUrl;
  }
  return true;
}

function flipSquareCamera() {
  if (squareStarting || (squareRecorder && squareRecorder.state === "recording")) return;
  squareFacing = squareFacing === "user" ? "environment" : "user";
  updateSquareUi(false);
}

async function toggleSquareRecording() {
  const status = $("squareStatus");
  if (squareRecorder && squareRecorder.state === "recording") {
    stopSquareRecording(false);
    return;
  }
  if (squareStarting) return;
  if (
    !navigator.mediaDevices ||
    !navigator.mediaDevices.getUserMedia ||
    typeof MediaRecorder === "undefined"
  ) {
    if (status) {
      status.textContent =
        "Запись видео не поддерживается в этом браузере. Выберите готовое видео ниже.";
    }
    return;
  }
  stopVoiceRecording(true);
  const reqId = ++squareRequestId;
  squareStarting = true;
  updateSquareUi(false);
  let camStream = null;
  let outStream = null;
  let mutedFallback = false;
  try {
    if (status) status.textContent = "Запрашиваем доступ к камере и микрофону…";
    try {
      camStream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: squareFacing },
          width: { ideal: 640 },
          height: { ideal: 640 },
        },
        audio: true,
      });
    } catch (err) {
      const name = err && err.name ? String(err.name) : "";
      if (name === "NotAllowedError" || name === "SecurityError") throw err;
      camStream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: squareFacing } },
        audio: false,
      });
      mutedFallback = true;
    }
    if (reqId !== squareRequestId || !$("squareBtn")) {
      camStream.getTracks().forEach((tr) => tr.stop());
      return;
    }

    const stage = $("squareStage");
    let liveVideo = document.createElement("video");
    liveVideo.className = "square-live" + (squareFacing === "user" ? " is-mirrored" : "");
    liveVideo.autoplay = true;
    liveVideo.muted = true;
    liveVideo.playsInline = true;
    liveVideo.setAttribute("aria-label", "Идёт запись видео");
    liveVideo.srcObject = camStream;
    if (stage) {
      clearSquareStage();
      const frameBox = document.createElement("div");
      frameBox.className = "square-frame is-live";
      const badge = document.createElement("span");
      badge.className = "square-badge";
      badge.setAttribute("aria-hidden", "true");
      badge.textContent = "REC · 1:1";
      frameBox.appendChild(liveVideo);
      frameBox.appendChild(badge);
      stage.appendChild(frameBox);
    }
    try {
      const playRes = liveVideo.play();
      if (playRes && typeof playRes.catch === "function") playRes.catch(() => {});
    } catch {}
    await new Promise((resolve) => {
      if (liveVideo.readyState >= 2 && liveVideo.videoWidth > 0) return resolve();
      const done = () => {
        clearTimeout(t);
        liveVideo.onloadeddata = null;
        resolve();
      };
      const t = setTimeout(done, 1500);
      liveVideo.onloadeddata = done;
    });
    if (reqId !== squareRequestId || !$("squareBtn")) {
      camStream.getTracks().forEach((tr) => tr.stop());
      clearSquareStage();
      return;
    }

    let posterDataUrl = "";
    let localRaf = null;
    const canvas = document.createElement("canvas");
    canvas.width = SQUARE_VIDEO_SIZE;
    canvas.height = SQUARE_VIDEO_SIZE;
    const ctx = canvas.getContext("2d");
    const drawSquare = () => {
      if (!ctx || !liveVideo.videoWidth || !liveVideo.videoHeight) return false;
      const vw = liveVideo.videoWidth;
      const vh = liveVideo.videoHeight;
      const side = Math.min(vw, vh);
      const sx = Math.floor((vw - side) / 2);
      const sy = Math.floor((vh - side) / 2);
      ctx.drawImage(liveVideo, sx, sy, side, side, 0, 0, SQUARE_VIDEO_SIZE, SQUARE_VIDEO_SIZE);
      return true;
    };
    const capturePoster = () => {
      try {
        if (drawSquare()) {
          const shot = canvas.toDataURL("image/jpeg", 0.72);
          if (shot.startsWith("data:image/jpeg;")) posterDataUrl = shot;
        }
      } catch {}
    };

    if (ctx && typeof canvas.captureStream === "function") {
      capturePoster();
      outStream = canvas.captureStream(24);
      camStream.getAudioTracks().forEach((tr) => outStream.addTrack(tr));
    } else {
      outStream = camStream;
    }

    const candidates = [
      "video/webm;codecs=vp8,opus",
      "video/webm;codecs=vp9,opus",
      "video/webm",
      "video/mp4;codecs=avc1.42E01E,mp4a.40.2",
      "video/mp4",
    ];
    let mime = "";
    for (const c of candidates) {
      if (MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(c)) {
        mime = c;
        break;
      }
    }
    const optAttempts = mime
      ? [
          { mimeType: mime, videoBitsPerSecond: 650000, audioBitsPerSecond: 48000 },
          { mimeType: mime },
          {},
        ]
      : [{}];
    let rec = null;
    let lastErr = null;
    for (const opts of optAttempts) {
      try {
        rec = new MediaRecorder(outStream, opts);
        break;
      } catch (err) {
        lastErr = err;
      }
    }
    if (!rec) throw lastErr || new Error("MediaRecorder недоступен.");

    const localCam = camStream;
    const localOut = outStream;
    const chunks = [];
    let totalBytes = 0;
    let autoStoppedBySize = false;
    let localSeconds = 0;
    let timerId = null;
    squareSeconds = 0;
    squareCamStream = localCam;
    squareOutStream = localOut;
    squareRecorder = rec;
    squareStarting = false;

    const cleanupLocal = () => {
      if (timerId !== null) {
        clearInterval(timerId);
        if (squareTimerId === timerId) squareTimerId = null;
        timerId = null;
      }
      if (localRaf !== null) {
        cancelAnimationFrame(localRaf);
        if (squareRafId === localRaf) squareRafId = null;
        localRaf = null;
      }
      if (localOut && localOut !== localCam) {
        localOut.getTracks().forEach((tr) => tr.stop());
      }
      localCam.getTracks().forEach((tr) => tr.stop());
      if (squareOutStream === localOut) squareOutStream = null;
      if (squareCamStream === localCam) squareCamStream = null;
      if (squareRecorder === rec) squareRecorder = null;
      if (reqId === squareRequestId) {
        clearSquareStage();
        updateSquareUi(false);
      }
    };

    const tick = () => {
      if (squareRecorder !== rec) return;
      drawSquare();
      localRaf = requestAnimationFrame(tick);
      squareRafId = localRaf;
    };
    if (localOut !== localCam) {
      localRaf = requestAnimationFrame(tick);
      squareRafId = localRaf;
    }

    rec.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) {
        chunks.push(ev.data);
        totalBytes += ev.data.size;
        if (totalBytes >= SQUARE_VIDEO_AUTOSTOP_BYTES && rec.state === "recording") {
          autoStoppedBySize = true;
          stopSquareRecording(false);
        }
      }
    };
    rec.onerror = () => {
      rec._discard = true;
      cleanupLocal();
      if (reqId === squareRequestId && $("squareStatus")) {
        $("squareStatus").textContent =
          "Ошибка записи видео. Попробуйте ещё раз или выберите файл ниже.";
      }
    };
    rec.onstop = () => {
      const discarded = Boolean(rec._discard) || reqId !== squareRequestId;
      if (!discarded && !posterDataUrl) capturePoster();
      const captured = chunks.slice();
      chunks.length = 0;
      const dur = Math.max(1, localSeconds);
      cleanupLocal();
      if (discarded) return;
      if (!captured.length) {
        if ($("squareStatus")) {
          $("squareStatus").textContent = "Запись слишком короткая, попробуйте ещё раз.";
        }
        return;
      }
      const outMime =
        resolveVideoMime(rec.mimeType || mime || "video/webm") || "video/webm";
      const blob = new Blob(captured, { type: outMime });
      if (blob.size > 10 * 1024 * 1024) {
        if ($("squareStatus")) {
          $("squareStatus").textContent =
            "Видео получилось слишком большим (" +
            fmtBytes(blob.size) +
            "). Запишите короче (до 10 МБ).";
        }
        return;
      }
      const extName = outMime === "video/mp4" ? "mp4" : "webm";
      const filename = "kvadratik-1x1." + extName;
      const file =
        typeof File !== "undefined"
          ? new File([blob], filename, { type: outMime })
          : Object.assign(blob, { name: filename });
      if ($("file")) $("file").value = "";
      attachPendingVideo(file, { isSquare: true, durationSec: dur, posterDataUrl });
      if ($("squareStatus")) {
        $("squareStatus").textContent =
          "Видео записано (" +
          fmtSec(dur) +
          ", " +
          fmtBytes(blob.size) +
          (autoStoppedBySize ? ", остановлено по пределу размера" : "") +
          (mutedFallback ? ", без звука" : "") +
          ").";
      }
    };

    rec.start(500);
    updateSquareUi(true);
    if ($("squareStatus")) {
      $("squareStatus").textContent =
        "Идёт запись видео 1:1 (до " +
        SQUARE_VIDEO_MAX_SEC +
        " сек" +
        (mutedFallback ? ", без звука" : "") +
        ")…";
    }
    timerId = setInterval(() => {
      localSeconds += 1;
      squareSeconds = localSeconds;
      updateSquareUi(true);
      if (localSeconds >= SQUARE_VIDEO_MAX_SEC) stopSquareRecording(false);
    }, 1000);
    squareTimerId = timerId;
  } catch {
    if (outStream && outStream !== camStream) {
      outStream.getTracks().forEach((tr) => tr.stop());
    }
    if (camStream) camStream.getTracks().forEach((tr) => tr.stop());
    if (reqId === squareRequestId) {
      stopSquareRecording(true);
      if ($("squareStatus")) {
        $("squareStatus").textContent =
          "Нет доступа к камере. Можно выбрать готовое видео ниже или отправить фото.";
      }
    }
  } finally {
    if (reqId === squareRequestId) {
      squareStarting = false;
      updateSquareUi(Boolean(squareRecorder && squareRecorder.state === "recording"));
    }
  }
}

function setFileDropState(dropId, labelId, ctaId, fileName, defaultLabel) {
  const drop = $(dropId);
  const lbl = $(labelId);
  const cta = $(ctaId);
  const has = Boolean(fileName);
  if (drop) drop.classList.toggle("has-file", has);
  if (lbl) lbl.textContent = has ? fileName : defaultLabel;
  if (cta) cta.textContent = has ? "Заменить" : "Обзор";
}

function syncAllFileDrops() {
  setFileDropState(
    "photoDrop",
    "photoFileLabel",
    "photoFileCta",
    pendingMedia.photo ? pendingMedia.photo.filename : "",
    "Выбрать фото или перетащить сюда",
  );
  setFileDropState(
    "audioDrop",
    "audioFileLabel",
    "audioFileCta",
    pendingMedia.audio ? pendingMedia.audio.filename : "",
    "Выбрать аудиофайл с устройства",
  );
  const vName = pendingMedia.video && !pendingMedia.video.isSquare
    ? pendingMedia.video.filename
    : "";
  setFileDropState(
    "videoDrop",
    "videoFileLabel",
    "videoFileCta",
    vName,
    pendingMedia.video && pendingMedia.video.isSquare
      ? "Выбрать видеофайл с устройства (заменит запись)"
      : "Выбрать видеофайл или перетащить сюда",
  );
}

function bindFileDropZone(dropId, onFile) {
  const drop = $(dropId);
  if (!drop) return;
  let depth = 0;
  drop.addEventListener("dragenter", (e) => {
    e.preventDefault();
    depth += 1;
    drop.classList.add("is-dragover");
  });
  drop.addEventListener("dragover", (e) => {
    e.preventDefault();
    if (e.dataTransfer) e.dataTransfer.dropEffect = "copy";
    drop.classList.add("is-dragover");
  });
  drop.addEventListener("dragleave", (e) => {
    e.preventDefault();
    depth = Math.max(0, depth - 1);
    if (depth === 0) drop.classList.remove("is-dragover");
  });
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    depth = 0;
    drop.classList.remove("is-dragover");
    const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    if (file) onFile(file);
  });
}

async function transcribePendingAudio() {
  const audio = pendingMedia.audio;
  const st = $("voiceStatus");
  if (!audio) return;
  if (!sttReady) {
    if (st) st.textContent = "Расшифровка речи сейчас недоступна.";
    return;
  }
  if (isTranscribing) return;
  isTranscribing = true;
  renderMediaQueue();
  if (st) {
    st.textContent = "Расшифровываем запись…";
  }
  try {
    const res = await fetch("/api/stt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        mimeType: audio.mimeType,
        dataBase64: audio.dataUrl,
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (st) st.textContent = data.error || "Не удалось расшифровать аудиозапись.";
      return;
    }
    const recognized = String(data.text || "").trim();
    const secLabel = data.elapsedMs
      ? (Number(data.elapsedMs) / 1000).toFixed(1) + " с"
      : "";
    const meta = secLabel;
    if (!recognized) {
      if (pendingMedia.audio === audio) {
        audio.transcript = "";
        audio.transcriptMeta = meta;
      }
      if (st) {
        st.textContent =
          "Речь не распознана. Запишите громче или введите текст вручную.";
      }
      return;
    }
    if (pendingMedia.audio === audio) {
      audio.transcript = recognized;
      audio.transcriptMeta = meta;
    }
    if (!draft.trim()) {
      draft = recognized;
    } else if (!normalizeText(draft).includes(normalizeText(recognized))) {
      draft = draft.replace(/\s+$/, "") + "\n\n" + recognized;
    }
    if ($("draft")) $("draft").value = draft;
    updateDraftRouteHint();
    if (st) {
      st.textContent =
        "Запись расшифрована. Проверьте и при необходимости отредактируйте текст.";
    }
  } catch {
    if (st) st.textContent = "Не удалось расшифровать запись.";
  } finally {
    isTranscribing = false;
    renderMediaQueue();
  }
}

function renderMediaQueue() {
  const wrap = $("mediaQueue");
  syncAllFileDrops();
  if (!wrap) return;
  const slots = [
    ["photo", "Фото", "rmMediaPhoto", "dlMediaPhoto"],
    ["video", "Видео", "del", "dlMediaVideo"],
    ["video_frame", "Кадр из видео", "rmMediaFrame", "dlMediaFrame"],
    ["audio", "Голосовое", "rmMediaAudio", "dlMediaAudio"],
  ];
  const items = slots.filter(([k]) => Boolean(pendingMedia[k]));
  if (!items.length) {
    wrap.innerHTML = "";
    return;
  }
  wrap.innerHTML =
    '<p class="sub"><b>Вложения (' +
    items.length +
    "/3):</b>" +
    (apiReady
      ? " прикрепятся к учебной заявке."
      : " сохранены на устройстве — скачайте их для отправки в приёмную.") +
    "</p>" +
    items
      .map(([k, label, rmGo, dlGo]) => {
        const m = pendingMedia[k];
        const sizeText =
          m.originalSizeBytes && m.originalSizeBytes > m.sizeBytes
            ? fmtBytes(m.originalSizeBytes) + " → " + fmtBytes(m.sizeBytes)
            : fmtBytes(m.sizeBytes);
        const displayLabel =
          k === "video" && m.isSquare ? "Видео 1:1" : label;
        const parts = [displayLabel];
        parts.push(sizeText);
        if (m.exifStripped && k !== "video") parts.push("EXIF удалён");
        if ((k === "audio" || k === "video") && m.durationSec) {
          parts.push(fmtSec(m.durationSec));
        }
        const preview =
          k === "video"
            ? m.posterDataUrl
              ? '<img class="media-thumb' +
                (m.isSquare ? " is-square" : "") +
                '" src="' +
                escapeHtml(m.posterDataUrl) +
                '" alt="' +
                escapeHtml(displayLabel) +
                '">'
              : '<span class="media-ic-box' +
                (m.isSquare ? " is-square" : "") +
                '" aria-hidden="true">' +
                svg(m.isSquare ? "squareVideo" : "video") +
                "</span>"
            : k === "audio"
              ? '<audio controls src="' + escapeHtml(m.dataUrl) + '"></audio>'
              : '<img class="media-thumb" src="' +
                escapeHtml(m.dataUrl) +
                '" alt="' +
                escapeHtml(displayLabel) +
                '">';
        const transcriptHtml =
          k === "audio" && m.transcript
            ? '<div class="media-transcript"><strong>Расшифровка:</strong><p>' +
              escapeHtml(m.transcript) +
              "</p></div>"
            : "";
        const sttBtnHtml =
          k === "audio" && sttReady
            ? '<button type="button" class="media-stt-btn" data-go="transcribeAudio"' +
              (isTranscribing ? " disabled" : "") +
              ">" +
              svg("text") +
              "<span>" +
              (isTranscribing
                ? "Расшифровываем…"
                : m.transcript
                  ? "Расшифровать снова"
                  : "Расшифровать в текст") +
              "</span></button>"
            : "";
        return (
          '<div class="media-item">' +
          preview +
          '<div class="media-meta"><strong>' +
          escapeHtml(m.filename) +
          "</strong><small>" +
          escapeHtml(parts.join(" · ")) +
          "</small></div>" +
          transcriptHtml +
          '<div class="media-actions">' +
          sttBtnHtml +
          '<button type="button" data-go="' +
          dlGo +
          '">Скачать</button>' +
          '<button type="button" data-go="' +
          rmGo +
          '">Убрать</button>' +
          "</div></div>"
        );
      })
      .join("");
}

function downloadPendingMedia(slot) {
  const m = pendingMedia[slot];
  if (!m) return;
  const link = document.createElement("a");
  link.href = slot === "video" ? url : m.dataUrl;
  link.download = m.filename;
  link.click();
}

function removePendingMedia(slot) {
  pendingMedia[slot] = null;
  if (slot === "photo" && $("photoFile")) $("photoFile").value = "";
  if (slot === "audio" && $("audioFile")) $("audioFile").value = "";
  renderMediaQueue();
}

loadDemoSession();
syncAuthUi();

// Standardize legacy editorial text on display, preserving the original records and PDFs.
function municipalText(text) {
  return String(text || "")
    .replaceAll("Нестеровский округ", "Нестеровский муниципальный округ")
    .replaceAll("Нестеровского округа", "Нестеровского муниципального округа")
    .replaceAll("Гид по округу", "Гид по муниципальному округу")
    .replace(/(центр|юг|администрация|бюджета|парковок) округа/gi, "$1 муниципального округа")
    .replaceAll("в округе на 14 октября", "в муниципальном округе на 14 октября");
}

function localityLabel(name) {
  return name === places[0] ? "Все населённые пункты" : name;
}

function currentPlaceName() {
  return customPlace !== null ? extraSettlements[customPlace][0] : places[loc];
}

function allSettlementNames() {
  const extras = extraSettlements
    .map((item) => item[0])
    .sort((a, b) => a.localeCompare(b, "ru"));
  return places.concat(extras);
}

function renderTerritorialCard(divIdx) {
  const div = territorialDivisions[divIdx];
  if (!div) return "";
  const [divName, , address, phoneRaw, phoneDisp, email, headName] = div;
  return (
    '<section class="dept"><h3>' +
    escapeHtml(divName) +
    "</h3>" +
    '<p class="note">' +
    escapeHtml(address) +
    (headName ? "<br>Начальник — " + escapeHtml(headName) : "") +
    (email ? '<br>Эл. почта: <a href="mailto:' + escapeHtml(email) + '">' + escapeHtml(email) + "</a>" : "") +
    "</p>" +
    (phoneRaw
      ? '<a href="tel:' +
        escapeHtml(phoneRaw) +
        '" aria-label="Позвонить. ' +
        escapeHtml(divName) +
        ", " +
        escapeHtml(phoneDisp) +
        '">' +
        svg("phone") +
        escapeHtml(phoneDisp) +
        "</a>"
      : "") +
    "</section>"
  );
}

function currentGuide() {
  const placeName = currentPlaceName();
  let fallback;
  if (customPlace === null) {
    fallback = placeGuides[loc];
  } else {
    const [name, divIdx] = extraSettlements[customPlace];
    const [divName, divPage] = territorialDivisions[divIdx];
    const storyId =
      name === "Уварово" ? "56185" : name === "Вознесенское" ? "56157" : null;
    fallback = {
      title: "п. " + name,
      text:
        "Входит в " +
        divName +
        " Нестеровского муниципального округа.",
      spot: "п. " + name + " · " + divName,
      heroHint:
        divName + " · ЖКХ и дороги: +7 (40144) 2-11-22 · Приёмная: +7 (40144) 2-22-35.",
      divIdx,
      divName,
      divPage,
      storyId,
    };
  }
  if (Array.isArray(catalogGuides)) {
    const normPlace = normalizeText(placeName);
    const primary = catalogGuides.find(
      (g) =>
        g &&
        g.published !== false &&
        g.isPrimary &&
        normalizeText(g.locality) === normPlace,
    );
    if (primary) {
      return {
        ...fallback,
        title: primary.title || fallback.title,
        text: primary.summary || fallback.text,
        spot: municipalText(primary.spot || fallback.spot),
        heroHint: primary.heroHint || fallback.heroHint,
        photo: primary.photo || fallback.photo || "",
        photoAlt: primary.photoAlt || fallback.photoAlt || primary.title || "",
        note: primary.note || "",
      };
    }
  }
  return fallback;
}

function resolveBroadcastEmbed(rawUrl) {
  const clean = safeLink(rawUrl);
  if (!clean || clean === "#" || !clean.startsWith("https://")) return null;
  try {
    const u = new URL(clean);
    const host = u.hostname.toLowerCase();
    if (host === "vk.com" || host === "vkvideo.ru" || host === "vk.ru") {
      const m = u.pathname.match(/^\/video(-?\d+)_(\d+)/);
      if (m) {
        return {
          embedUrl: "https://vk.com/video_ext.php?oid=" + m[1] + "&id=" + m[2] + "&hd=2",
          platform: "VK Видео",
          isVks: false,
        };
      }
      if (u.pathname === "/video_ext.php") {
        const oid = u.searchParams.get("oid");
        const id = u.searchParams.get("id");
        if (oid && id && /^-?\d+$/.test(oid) && /^\d+$/.test(id)) {
          return {
            embedUrl: "https://vk.com/video_ext.php?oid=" + oid + "&id=" + id + "&hd=2",
            platform: "VK Видео",
            isVks: false,
          };
        }
      }
    }
    if (host === "rutube.ru") {
      const m = u.pathname.match(/^\/(?:video|live\/video|play\/embed)\/([0-9a-f]{16,})/i);
      if (m) {
        return {
          embedUrl: "https://rutube.ru/play/embed/" + m[1] + "/",
          platform: "Rutube",
          isVks: false,
        };
      }
    }
    if (host === "ok.ru" || host === "m.ok.ru") {
      const m = u.pathname.match(/^\/(?:video|live|videoembed)\/(\d+)/);
      if (m) {
        return {
          embedUrl: "https://ok.ru/videoembed/" + m[1],
          platform: "Одноклассники",
          isVks: false,
        };
      }
    }
    if (host === "youtu.be") {
      const vid = u.pathname.slice(1).split("/")[0];
      if (/^[\w-]{6,20}$/.test(vid)) {
        return {
          embedUrl: "https://www.youtube-nocookie.com/embed/" + vid,
          platform: "YouTube",
          isVks: false,
        };
      }
    }
    if (host === "youtube.com" || host === "www.youtube.com" || host === "www.youtube-nocookie.com") {
      let vid = u.searchParams.get("v") || "";
      if (!vid) {
        const m = u.pathname.match(/^\/(?:embed|live)\/([\w-]{6,20})/);
        if (m) vid = m[1];
      }
      if (/^[\w-]{6,20}$/.test(vid)) {
        return {
          embedUrl: "https://www.youtube-nocookie.com/embed/" + vid,
          platform: "YouTube",
          isVks: false,
        };
      }
    }
    if (host === "meet.jit.si") {
      const room = u.pathname.replace(/^\/+/, "").split("/")[0];
      if (room && /^[A-Za-z0-9._-]{3,100}$/.test(room)) {
        return {
          embedUrl: "https://meet.jit.si/" + room + "#config.prejoinPageEnabled=true",
          platform: "Jitsi Meet",
          isVks: true,
        };
      }
    }
  } catch {}
  return null;
}

function broadcastStatusLabel(status) {
  if (status === "live") return "В эфире";
  if (status === "scheduled") return "Запланирован";
  return "Запись эфира";
}

function mountBroadcastIframe(stageEl, embed, title) {
  if (!stageEl || !embed) return;
  const iframe = document.createElement("iframe");
  iframe.className = "live-iframe";
  iframe.src = embed.embedUrl;
  iframe.title = title || "Трансляция";
  iframe.loading = "eager";
  iframe.referrerPolicy = "strict-origin-when-cross-origin";
  iframe.allowFullscreen = true;
  iframe.setAttribute(
    "allow",
    embed.isVks
      ? "camera; microphone; fullscreen; display-capture; autoplay"
      : "autoplay; fullscreen; picture-in-picture; encrypted-media",
  );
  iframe.setAttribute(
    "sandbox",
    "allow-scripts allow-same-origin allow-presentation allow-popups allow-forms",
  );
  stageEl.innerHTML = "";
  stageEl.classList.add("is-loaded");
  stageEl.appendChild(iframe);
}

function disconnectStudioViewer(notify = true) {
  window.clearInterval(studioViewer.pollTimer);
  window.clearTimeout(studioViewer.connectTimer);
  studioViewer.pollTimer = null;
  studioViewer.connectTimer = null;
  const { viewerId, viewerToken, active } = studioViewer;
  studioViewer.active = false;
  studioViewer.viewerId = "";
  studioViewer.viewerToken = "";
  studioViewer.sessionId = "";
  if (studioViewer.pc) {
    try { studioViewer.pc.close(); } catch {}
    studioViewer.pc = null;
  }
  if (active && notify && viewerId && viewerToken) {
    fetch("/api/broadcast/viewers/leave", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ viewerId, viewerToken }),
      keepalive: true,
    }).catch(() => {});
  }
}

function waitViewerIceComplete(pc, timeoutMs = 2500) {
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
    setTimeout(finish, timeoutMs);
  });
}

async function connectStudioViewer(stageEl, title, fallbackUrl) {
  if (!stageEl) return;
  disconnectStudioViewer(true);
  const showState = (msg, canRetry = false) => {
    stageEl.classList.remove("is-loaded");
    const safeFb = safeLink(fallbackUrl);
    const fbHtml =
      safeFb && safeFb !== "#" && safeFb.startsWith("https://")
        ? '<a class="p-live-stage-label" href="' +
          escapeHtml(safeFb) +
          '" target="_blank" rel="noopener noreferrer" style="text-decoration:underline">Открыть запасную ссылку ↗</a>'
        : "";
    stageEl.innerHTML =
      '<div class="p-live-poster"><span class="p-live-stage-label">' +
      escapeHtml(msg) +
      "</span>" +
      (canRetry
        ? '<button type="button" class="p-live-play-btn" data-retry-studio="1">Повторить подключение</button>'
        : "") +
      fbHtml +
      "</div>";
    const retryBtn = stageEl.querySelector("[data-retry-studio]");
    if (retryBtn) {
      retryBtn.onclick = () => connectStudioViewer(stageEl, title, fallbackUrl);
    }
  };

  if (typeof RTCPeerConnection === "undefined") {
    showState("Браузер не поддерживает прямой просмотр WebRTC.");
    return;
  }
  showState("Подключение к прямому эфиру…");
  try {
    const res = await fetch("/api/broadcast/viewers", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      showState(data.error || "Эфир сейчас недоступен.", true);
      return;
    }
    const pc = new RTCPeerConnection({
      iceServers: Array.isArray(data.iceServers) ? data.iceServers : [],
    });
    studioViewer.active = true;
    studioViewer.viewerId = data.viewerId;
    studioViewer.viewerToken = data.viewerToken;
    studioViewer.sessionId = data.sessionId || "";
    studioViewer.pc = pc;
    let offerHandled = false;
    let gotTrack = false;

    const remoteStream = new MediaStream();
    pc.ontrack = (ev) => {
      if (ev.streams && ev.streams[0]) {
        ev.streams[0].getTracks().forEach((t) => remoteStream.addTrack(t));
      } else if (ev.track) {
        remoteStream.addTrack(ev.track);
      }
      if (!gotTrack) {
        gotTrack = true;
        window.clearTimeout(studioViewer.connectTimer);
        const video = document.createElement("video");
        video.className = "live-iframe";
        video.autoplay = true;
        video.playsInline = true;
        video.controls = true;
        video.setAttribute("aria-label", title || "Прямой эфир");
        video.srcObject = remoteStream;
        stageEl.innerHTML = "";
        stageEl.classList.add("is-loaded");
        stageEl.appendChild(video);
        video.play().catch(() => {
          video.muted = true;
          video.play().catch(() => {});
        });
      }
    };
    pc.onconnectionstatechange = () => {
      if (!studioViewer.active || studioViewer.pc !== pc) return;
      if (pc.connectionState === "failed") {
        disconnectStudioViewer(true);
        showState(
          "Не удалось установить прямое видеосоединение (ограничение сети/NAT). Попробуйте в другой сети или через внешнюю площадку.",
          true,
        );
      }
    };

    studioViewer.connectTimer = window.setTimeout(() => {
      if (studioViewer.active && !gotTrack) {
        disconnectStudioViewer(true);
        showState(
          "Нет ответа от студии (возможно, ограничение сети/NAT без TURN-сервера).",
          true,
        );
      }
    }, 12000);

    const poll = async () => {
      if (!studioViewer.active) return;
      try {
        const pr = await fetch("/api/broadcast/viewers/poll", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            viewerId: studioViewer.viewerId,
            viewerToken: studioViewer.viewerToken,
          }),
        });
        const pd = await pr.json().catch(() => ({}));
        if (!studioViewer.active) return;
        if (!pd.active) {
          disconnectStudioViewer(false);
          showState("Прямой эфир завершён.");
          pollBroadcastStatus();
          return;
        }
        if (pd.offer && !offerHandled) {
          offerHandled = true;
          await pc.setRemoteDescription(new RTCSessionDescription(pd.offer));
          const answer = await pc.createAnswer();
          await pc.setLocalDescription(answer);
          await waitViewerIceComplete(pc, 2500);
          if (!studioViewer.active) return;
          await fetch("/api/broadcast/viewers/answer", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              viewerId: studioViewer.viewerId,
              viewerToken: studioViewer.viewerToken,
              answer: {
                type: pc.localDescription.type,
                sdp: pc.localDescription.sdp,
              },
            }),
          });
        }
      } catch {}
    };
    studioViewer.pollTimer = window.setInterval(poll, 1200);
    poll();
  } catch {
    showState("Ошибка связи с сервером трансляции.", true);
  }
}

function renderBroadcastDetails(container) {
  const cfg = broadcastConfig;
  const isStudio = Boolean(cfg && cfg.studioLive);
  const status = isStudio ? "live" : cfg.status;
  const visible = isStudio || (status !== "hidden" && (status !== "scheduled" || hasAnnouncement(cfg)) && Boolean(cfg.title || cfg.streamUrl));
  const streamUrl = visible ? safeLink(cfg.streamUrl) : "";
  const hasUrl = streamUrl && streamUrl !== "#" && streamUrl.startsWith("https://");
  const embed = !isStudio && hasUrl ? resolveBroadcastEmbed(streamUrl) : null;
  const platform = isStudio ? "Студия портала" : cfg.platformLabel || (embed ? embed.platform : "");
  const archive = (cfg.recordings || [])
    .filter(item => !item.hidden && item.streamUrl !== streamUrl)
    .map(item => ext(item.streamUrl, item.title + (item.scheduledAt ? " · " + item.scheduledAt : "")))
    .join("");

  const stageHtml =
    isStudio || embed
      ? '<div class="live-dialog-stage" id="dialogLiveStage">' +
        '<span class="p-live-stage-label">' +
        escapeHtml(
          isStudio
            ? "Прямая трансляция из студии · WebRTC"
            : (platform || "Плеер") + " · загружается по нажатию",
        ) +
        "</span>" +
        '<button type="button" class="p-live-play-btn" id="dialogLivePlayBtn"><span class="p-live-play-ic" aria-hidden="true">▶</span> ' +
        escapeHtml(
          isStudio
            ? "Подключиться к эфиру"
            : embed.isVks
              ? "Войти в конференцию"
              : "Включить плеер",
        ) +
        "</button></div>"
      : "";

  container.innerHTML =
    (visible ? '<span class="live-pill' +
      (status === "live" ? " is-live" : status === "scheduled" ? " is-scheduled" : "") +
      '">' +
      escapeHtml(broadcastStatusLabel(status)) +
      "</span>" +
      (cfg.scheduledAt ? '<p class="sub">' + escapeHtml(meetingDate(cfg.scheduledAt)) + "</p>" : "") +
      "<h3>" +
      escapeHtml(cfg.title || "Прямая линия с Алексеем Родиным") +
      "</h3>" +
      (cfg.speaker ? '<p class="note"><b>' + escapeHtml(cfg.speaker) + "</b></p>" : "") +
      (cfg.summary ? "<p>" + escapeHtml(cfg.summary) + "</p>" : "") +
      stageHtml +
      (hasUrl
        ? ext(
            streamUrl,
            status === "live" ? "Подключиться к эфиру" : status === "scheduled" ? "Открыть страницу эфира" : "Смотреть запись",
          )
        : "") : '<p class="note">Сейчас нет запланированных эфиров. Задать вопрос можно будет после публикации анонса.</p>') +
      (archive ? "<h3>Записи эфиров</h3>" + archive : "");
  if ((isStudio || embed) && $("dialogLivePlayBtn")) {
    $("dialogLivePlayBtn").onclick = () => {
      if (isStudio) {
        connectStudioViewer($("dialogLiveStage"), cfg.title, hasUrl ? streamUrl : "");
      } else {
        mountBroadcastIframe($("dialogLiveStage"), embed, cfg.title);
      }
    };
  }
}

function isBroadcastLive(cfg) {
  if (!cfg) return false;
  if (cfg.studioLive) return true;
  if (cfg.status !== "live") return false;
  const u = safeLink(cfg.streamUrl);
  return Boolean(u && u !== "#" && u.startsWith("https://"));
}

function formatChatTime(iso) {
  const ts = Date.parse(iso || "");
  if (!Number.isFinite(ts)) return "";
  try {
    return new Date(ts).toLocaleTimeString("ru-RU", {
      timeZone: "Europe/Kaliningrad",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return "";
  }
}

function stopLiveCommentsPoll() {
  if (liveCommentsTimer !== null) {
    clearInterval(liveCommentsTimer);
    liveCommentsTimer = null;
  }
  liveCommentsInFlight = false;
  lastLiveCommentsSig = "";
}

function renderLiveComments(items) {
  const listEl = $("lcList");
  if (!listEl) return;
  const arr = Array.isArray(items) ? items : [];
  if ($("lcCount")) $("lcCount").textContent = String(arr.length);
  const sig = arr
    .map((c) => `${c.id}|${c.status}|${c.isStaff ? 1 : 0}|${c.authorName}|${c.body}`)
    .join("\n");
  if (sig === lastLiveCommentsSig && listEl.children.length > 0) return;
  const wasNearBottom =
    lastLiveCommentsSig === "" ||
    listEl.scrollHeight - listEl.scrollTop - listEl.clientHeight < 64;
  lastLiveCommentsSig = sig;
  if (arr.length === 0) {
    listEl.innerHTML =
      '<p class="note live-chat-empty">Комментариев пока нет. Напишите первый отклик или вопрос по теме эфира.</p>';
    return;
  }
  listEl.innerHTML = arr
    .map((c) => {
      const staff = Boolean(c.isStaff);
      const author = staff
        ? c.authorName || "Администрация"
        : c.authorName || "Житель";
      const locText =
        !staff && c.locality && c.locality !== places[0] && c.locality !== "Весь округ"
          ? '<span class="live-chat-loc">' + escapeHtml(localityLabel(c.locality)) + "</span>"
          : "";
      const timeText = formatChatTime(c.createdAt);
      return (
        '<article class="live-chat-msg' +
        (staff ? " is-staff" : "") +
        '">' +
        '<header class="live-chat-meta">' +
        '<strong class="live-chat-author">' +
        escapeHtml(author) +
        "</strong>" +
        (staff ? '<span class="live-chat-badge">Ведущий</span>' : "") +
        locText +
        (timeText ? '<time class="live-chat-time">' + escapeHtml(timeText) + "</time>" : "") +
        "</header>" +
        '<p class="live-chat-body">' +
        escapeHtml(c.body || "") +
        "</p></article>"
      );
    })
    .join("");
  if (wasNearBottom) {
    listEl.scrollTop = listEl.scrollHeight;
  }
}

async function fetchLiveComments() {
  if (!apiReady || liveCommentsInFlight || !d?.open || !$("lcList")) return;
  liveCommentsInFlight = true;
  try {
    const res = await fetch("/api/broadcast/comments", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json().catch(() => null);
    if (!data || !$("lcList")) return;
    if (data.live === false) {
      stopLiveCommentsPoll();
      const statusEl = $("lcStatus");
      if (statusEl) {
        statusEl.innerHTML = '<p class="note">Прямой эфир завершён. Отправка комментариев закрыта.</p>';
      }
      if ($("lcSubmitBtn")) $("lcSubmitBtn").disabled = true;
      return;
    }
    renderLiveComments(data.comments);
  } catch {
  } finally {
    liveCommentsInFlight = false;
  }
}

function startLiveCommentsPoll() {
  stopLiveCommentsPoll();
  if (!apiReady || !d?.open || !$("lcList")) return;
  fetchLiveComments();
  liveCommentsTimer = window.setInterval(() => {
    if (document.hidden || !d?.open || !$("lcList")) return;
    fetchLiveComments();
  }, 4000);
}

async function pollBroadcastStatus() {
  if (!apiReady || document.hidden) return;
  try {
    const res = await fetch("/api/broadcast/status", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json().catch(() => null);
    if (data && data.broadcast && typeof data.broadcast === "object") {
      const previous = broadcastConfig;
      broadcastConfig = { ...previous, ...data.broadcast };
      renderHomepageBroadcast();
      const liveNow = isBroadcastLive(broadcastConfig);
      if (!liveNow && liveCommentsTimer !== null) {
        stopLiveCommentsPoll();
      }
      if (d?.open && box.querySelector(".broadcast-details") && !studioViewer.active &&
          (["status", "studioLive", "title", "scheduledAt", "questionsOpen", "summary", "streamUrl", "speaker", "platformLabel"]
            .some(key => previous[key] !== broadcastConfig[key]) ||
           Boolean($("bqText")) !== Boolean(hasAnnouncement(broadcastConfig) && broadcastConfig.questionsOpen) ||
           Boolean($("lcList")) !== Boolean(apiReady && liveNow))) {
        const sameForm = $("bqText") && previous.scheduledAt === broadcastConfig.scheduledAt &&
          hasAnnouncement(broadcastConfig) && broadcastConfig.questionsOpen;
        const sameChat = $("lcList") && apiReady && liveNow;
        if (sameForm || sameChat) {
          // Update only the broadcast header/details. Keep active inputs, caret, and live chat intact.
          const field = document.activeElement;
          const scroller = getComputedStyle(box).overflowY === "visible" ? d : box;
          const keepPosition = field?.closest("#questionForm, #lcForm");
          const top = keepPosition && field.getBoundingClientRect().top;
          renderBroadcastDetails(box.querySelector(".broadcast-details"));
          if (keepPosition) scroller.scrollTop += field.getBoundingClientRect().top - top;
        } else {
          go("live");
        }
      }
    }
  } catch {}
}

window.addEventListener("pagehide", () => {
  if (studioViewer.active) disconnectStudioViewer(true);
});

function hasAnnouncement(cfg) {
  return cfg.status === "scheduled" && !cfg.studioLive && Boolean(cfg.title) &&
    Date.parse(cfg.scheduledAt + ":00+02:00") > Date.now();
}

function meetingDate(value) {
  if (!/^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(value)) return value;
  return new Date(value + ":00+02:00").toLocaleString("ru-RU", {
    timeZone: "Europe/Kaliningrad", day: "numeric", month: "long", year: "numeric",
    hour: "2-digit", minute: "2-digit",
  }) + " по Калининграду";
}

function renderHomepageBroadcast() {
  const band = $("liveBand");
  const card = $("liveCard");
  if (!band || !card) return;
  const cfg = broadcastConfig;
  const isStudio = Boolean(cfg && cfg.studioLive);
  const status = isStudio ? "live" : cfg && cfg.status ? cfg.status : "archive";
  const announced = hasAnnouncement(cfg);
  if ($("announcement")) {
    $("announcement").hidden = !announced;
    if (announced) {
      $("eventTime").dateTime = cfg.scheduledAt + ":00+02:00";
      $("eventTime").textContent = meetingDate(cfg.scheduledAt);
      $("eventTitle").textContent = cfg.title;
      $("eventAction").textContent = cfg.questionsOpen ? "Подробнее и задать вопрос →" : "Подробнее →";
    }
  }
  const chiefBtn = $("chiefLiveBtn");
  if (chiefBtn) chiefBtn.classList.toggle("is-live", status === "live");
  // Показываем блок на главной ТОЛЬКО когда прямо сейчас идёт эфир
  if (status !== "live") {
    band.hidden = true;
    if (studioViewer.active) disconnectStudioViewer(false);
    const prevStage = $("liveStage");
    if (prevStage && prevStage.classList.contains("is-loaded")) {
      prevStage.classList.remove("is-loaded");
    }
    return;
  }
  band.hidden = false;
  card.setAttribute("data-live-status", "live");
  if ($("liveStatusText")) {
    $("liveStatusText").textContent =
      isStudio && cfg.studioViewers > 0
        ? "В эфире · " + cfg.studioViewers
        : "В эфире";
  }
  if ($("liveScheduledText")) {
    $("liveScheduledText").textContent = isStudio
      ? "Прямая трансляция из студии администрации"
      : cfg.scheduledAt || "";
  }
  if ($("liveBandTitle")) $("liveBandTitle").textContent = cfg.title || "Прямой эфир";
  const spEl = $("liveSpeakerText");
  if (spEl) {
    spEl.textContent = cfg.speaker || "";
    spEl.hidden = !cfg.speaker;
  }
  const sumEl = $("liveSummaryText");
  if (sumEl) {
    sumEl.textContent = cfg.summary || "";
    sumEl.hidden = !cfg.summary;
  }

  const streamUrl = safeLink(cfg.streamUrl);
  const hasUrl = streamUrl && streamUrl !== "#" && streamUrl.startsWith("https://");
  const embed = !isStudio && hasUrl ? resolveBroadcastEmbed(streamUrl) : null;
  const platform = isStudio ? "Студия портала" : cfg.platformLabel || (embed ? embed.platform : "");
  const primaryLabel = isStudio
    ? "Смотреть эфир здесь"
    : embed
      ? embed.isVks
        ? "Подключиться в плеере"
        : "Смотреть эфир здесь"
      : "Подключиться к эфиру" + (platform ? " · " + platform : "");

  const actionsEl = $("liveActions");
  if (actionsEl) {
    const primaryHtml =
      isStudio || embed
        ? '<button type="button" class="p-live-btn-primary" id="livePlayBtn">' +
          escapeHtml(primaryLabel) +
          "</button>"
        : hasUrl
          ? '<a class="p-live-btn-primary" href="' +
            escapeHtml(streamUrl) +
            '" target="_blank" rel="noopener noreferrer">' +
            escapeHtml(primaryLabel) +
            '<span class="sr-only"> (откроется в новой вкладке)</span></a>'
          : "";
    actionsEl.innerHTML =
      primaryHtml +
      '<button type="button" class="p-live-btn-secondary" data-go="live">' +
      (apiReady ? "Эфир и комментарии" : "Подробнее об эфире") +
      "</button>";
  }

  const stageEl = $("liveStage");
  if (stageEl && !stageEl.classList.contains("is-loaded")) {
    const stageCaption = "Прямой эфир" + (platform ? " · " + platform : "");
    const triggerHtml =
      isStudio || embed
        ? '<button type="button" class="p-live-play-btn" id="liveStagePlayBtn"><span class="p-live-play-ic" aria-hidden="true">▶</span> ' +
          escapeHtml(isStudio ? "Подключиться к эфиру" : embed.isVks ? "Войти в конференцию" : "Загрузить плеер") +
          "</button>"
        : hasUrl
          ? '<a class="p-live-play-btn" href="' +
            escapeHtml(streamUrl) +
            '" target="_blank" rel="noopener noreferrer"><span class="p-live-play-ic" aria-hidden="true">▶</span> Подключиться<span class="sr-only"> (откроется в новой вкладке)</span></a>'
          : '<button type="button" class="p-live-play-btn" data-go="live">Подробнее</button>';
    stageEl.innerHTML =
      '<div class="p-live-poster">' +
      '<img class="p-live-avatar" src="assets/rodin.jpg" alt="" width="58" height="58">' +
      '<span class="p-live-stage-label">' +
      escapeHtml(stageCaption) +
      "</span>" +
      triggerHtml +
      "</div>";
  }

  const onPlay = () => {
    if (isStudio) {
      connectStudioViewer($("liveStage"), cfg.title, hasUrl ? streamUrl : "");
    } else if (embed) {
      mountBroadcastIframe($("liveStage"), embed, cfg.title);
    }
  };
  if ($("livePlayBtn")) $("livePlayBtn").onclick = onPlay;
  if ($("liveStagePlayBtn")) $("liveStagePlayBtn").onclick = onPlay;
}

function extraGuidesForPlace(placeName) {
  if (!Array.isArray(catalogGuides)) return [];
  const normPlace = normalizeText(placeName);
  return catalogGuides.filter((g) => {
    if (!g || g.published === false || g.isPrimary) return false;
    const gNorm = normalizeText(g.locality);
    if (normPlace === normalizeText(places[0])) return true;
    return gNorm === normPlace;
  });
}

function normalizeText(s) {
  return String(s || "")
    .toLowerCase()
    .replaceAll("ё", "е")
    .trim();
}

function tokenize(s) {
  return normalizeText(s)
    .split(/[^а-яa-z0-9]+/)
    .filter(Boolean);
}

function escapeHtml(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function safeLink(u) {
  const raw = String(u ?? "").trim();
  if (!raw) return "#";
  if (/[\s"'<>`\\\u0000-\u001f\u007f]/.test(raw)) return "#";
  if (/javascript:/i.test(raw)) return "#";
  if (raw === "admin.html" || raw === "variants.html") return raw;
  if (
    raw.startsWith("files/") &&
    raw.length > 6 &&
    !raw.includes("//") &&
    !raw.includes("..")
  ) {
    return raw;
  }
  if (/^tel:\+?[0-9()\-.,;]+$/i.test(raw)) return raw;
  if (/^https?:\/\/[^/]/i.test(raw)) {
    try {
      const parsed = new URL(raw);
      if (
        (parsed.protocol === "http:" || parsed.protocol === "https:") &&
        parsed.hostname
      ) {
        return raw;
      }
    } catch {
      return "#";
    }
  }
  return "#";
}

function safeAssetSrc(u) {
  const raw = String(u ?? "").trim();
  if (
    raw.startsWith("assets/") &&
    raw.length > 7 &&
    !raw.includes("//") &&
    !raw.includes("..") &&
    !/[\s"'<>`\\\u0000-\u001f\u007f]/.test(raw)
  ) {
    return raw;
  }
  return safeLink(raw);
}

function pluralRu(n, one, few, many) {
  const abs = Math.abs(Number(n) || 0);
  const mod10 = abs % 10;
  const mod100 = abs % 100;
  if (mod10 === 1 && mod100 !== 11) return one;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
  return many;
}

function hasAnyStem(words, stems) {
  return words.some((w) => stems.some((k) => w.startsWith(k)));
}

function hasAnyExact(words, exacts) {
  return words.some((w) => exacts.includes(w));
}

const accessFlags = ["big", "xl", "maxText", "contrast", "dark", "noimg", "spaced"];
try {
  const savedPlace = localStorage.nestPlace || "";
  const baseIdx = places.indexOf(savedPlace);
  if (baseIdx >= 0) {
    loc = baseIdx;
    customPlace = null;
  } else {
    const extIdx = extraSettlements.findIndex((item) => item[0] === savedPlace);
    if (extIdx >= 0) {
      loc = 0;
      customPlace = extIdx;
    } else {
      loc = 0;
      customPlace = null;
    }
  }
  for (const key of accessFlags) {
    root.classList.toggle(key, localStorage["nest" + key] === "1");
  }
  if (root.classList.contains("maxText")) root.classList.add("xl");
  if (root.classList.contains("xl")) root.classList.add("big");
  if (root.classList.contains("dark")) root.classList.remove("contrast");
} catch {}

const base = "https://admnesterov.ru/";

function ext(link, label) {
  return (
    '<a href="' +
    escapeHtml(safeLink(link)) +
    '" rel="noopener noreferrer" target="_blank"><span>' +
    escapeHtml(label) +
    '<span class="sr-only"> (откроется в новой вкладке)</span></span>' +
    svg("out") +
    "</a>"
  );
}

function row(k, t, s = "", c = "right", docNum = "") {
  const iconKey = Object.hasOwn(paths, c) ? c : "right";
  const docAttr = docNum
    ? ' data-doc-num="' + escapeHtml(String(docNum)) + '"'
    : "";
  return (
    '<button type="button" class="row" data-go="' +
    escapeHtml(k) +
    '"' +
    docAttr +
    "><span><b>" +
    escapeHtml(t) +
    "</b>" +
    (s ? "<small>" + escapeHtml(s) + "</small>" : "") +
    "</span>" +
    svg(iconKey) +
    "</button>"
  );
}

const docs = [
  [
    "1526",
    "Управляющие организации для многоквартирных домов",
    "1 декабря 2026",
    "На странице 2 перечислены ООО «Коммунальное хозяйство» и ООО «УК Темп». В постановлении нет распределения домов по адресам. Уточнить, кто обслуживает ваш дом, можно в отделе ЖКХ.",
    base + "?p=55975",
    "управляющ жкх многоквартирн собственник ук дом жильц темп коммунальн хозяйств",
  ],
  [
    "1495",
    "Изменения в программе «Формирование комфортной городской среды»",
    "27 ноября 2026",
    "Администрация обновила перечень дворов и общественных территорий в программе на 2025–2028 годы. На странице 3 начинается таблица с адресами, годами и стоимостью работ. В ней указан парк отдыха «Молодёжный» в Нестерове.",
    base + "?p=55947",
    "сред благоустрой комфортн городск парк молодежн двор",
  ],
  [
    "1441",
    "Безопасность на водных объектах зимой",
    "18 ноября 2026",
    "На первой странице указаны ограничения на выход и выезд на лёд зимой 2026–2027 годов. Полный текст и приложения доступны в файле постановления.",
    base + "?p=55961",
    "зим лед водн водоем",
  ],
  [
    "1493",
    "Программа «Эффективные финансы» на 2027–2029 годы",
    "26 ноября 2026",
    "Постановление утверждает муниципальную программу управления финансами округа на 2027–2029 годы. Текст программы приведён в приложении.",
    "https://admnesterov.ru/?p=55956",
    "финанс",
  ],
  [
    "1408",
    "Капитальный ремонт многоквартирных домов",
    "16 ноября 2026",
    "В приложении перечислены дома, где общее имущество будут ремонтировать по решению администрации. Список относится к домам, где собственники сами не приняли решение о ремонте.",
    "https://admnesterov.ru/?p=55927",
    "капремонт капремонтн",
  ],
  [
    "1407",
    "Меры поддержки волонтёров",
    "13 ноября 2026",
    "В приложении перечислены меры поддержки, которые администрация муниципального округа предоставляет участникам добровольческой деятельности.",
    "https://admnesterov.ru/?p=55920",
    "волонтер доброволь",
  ],
  [
    "1224",
    "Начало отопительного сезона 2026–2027 годов",
    "13 октября 2026",
    "Администрация установила дату начала отопительного сезона в муниципальном округе на 14 октября 2026 года. В постановлении указана дата перехода на круглосуточное отопление.",
    "https://admnesterov.ru/?p=55377",
    "отоплен отопительн теплоснабж батаре",
  ],
  [
    "1003",
    "Норматив на горячее питание в детских садах",
    "28 августа 2026",
    "Документ устанавливает норматив на организацию горячего питания в муниципальных дошкольных учреждениях с 1 октября 2026 года.",
    "https://admnesterov.ru/?p=54841",
    "питани детсад дошкольн",
  ],
  [
    "170",
    "Квоты на отдых для детей с инвалидностью и ОВЗ",
    "2 марта 2026",
    "В приложении указаны квоты на 2026 год для детей с инвалидностью и ограниченными возможностями здоровья в муниципальных организациях отдыха и оздоровления.",
    "https://admnesterov.ru/?p=53206",
    "квот овз инвалидност оздоровлен лагерь лагеря",
  ],
];

const UNSAFE_OBJ_KEYS = new Set(["__proto__", "constructor", "prototype"]);

function findDocIndexByNum(num) {
  const target = String(num ?? "").trim();
  if (!target) return -1;
  return docs.findIndex((dRow) => String(dRow[0] ?? "") === target);
}

function docGoKeyByNum(num) {
  const idx = findDocIndexByNum(num);
  return idx >= 0 ? "doc" + idx : "doc:" + String(num ?? "").trim();
}

function resolveDocByTarget(rawKey, docNum = "") {
  const explicit = String(docNum ?? "").trim();
  if (explicit) return findDocIndexByNum(explicit);
  if (rawKey.startsWith(":")) return findDocIndexByNum(rawKey.slice(1));
  if (/^\d+$/.test(rawKey)) {
    const idx = Number(rawKey);
    return docs[idx] ? idx : -1;
  }
  return -1;
}

function docCatalogEntry(i) {
  const [n, t, s] = docs[i];
  return ["doc" + i, t, "№ " + n + " · " + s, "right", n];
}

const people = [
    "people",
    "Контакты отделов",
    "Телефоны, адрес и график приёма",
  ],
  report = ["report", "Подать обращение", "Текст, вложения и способ подачи"],
  live = [
    "live",
    "Прямая линия с главой администрации",
    "Эфиры, видеоконференции и вопросы",
  ],
  visit = ["visit", "Гид по муниципальному округу", "Места для прогулок и поездок"];

const departments = [
  [
    "Приёмная администрации",
    "22235",
    "приёмная глава родин администрация",
    "ул. Черняховского, 20 · запись на личный приём главы: +7 (40144) 2-12-35",
  ],
  [
    "Отдел ЖКХ, капитального ремонта и дорожного хозяйства",
    "21122",
    "дорог ям фонар освещ жкх управляющ коммунальн ремонт",
    "ул. Черняховского, 20",
  ],
  [
    "Отдел земельных отношений и муниципального земельного контроля",
    "22898",
    "земел участок участк",
    "ул. Черняховского, 20, каб. 3 · приём заявлений: пн–пт 8:00–17:00 (обед 13:00–14:00)",
  ],
  [
    "Управление по культуре, молодёжной политике и туризму",
    "22686",
    "туризм культур молодёж",
    "ул. Черняховского, 8 (ГДК, 2-й этаж)",
  ],
  [
    "Управление социальной защиты населения",
    "21258",
    "соцзащит социальн льгот пособ",
    "ул. Черняховского, 11 · пн–пт 8:00–17:00, приём граждан 8:00–16:00 (обед 13:00–14:00)",
  ],
  [
    "Управление образования",
    "22856",
    "образован школ детсад",
    "ул. Черняховского, 14",
  ],
  [
    "Отдел архитектуры, строительства и газификации",
    "22891",
    "архитектур строит газификац",
    "ул. Черняховского, 20",
  ],
  [
    "Архивный отдел",
    "22094",
    "архив",
    "ул. Черняховского, 20",
  ],
  [
    "Отдел ЗАГС",
    "22560",
    "загс брак",
    "ул. Октябрьская, 7 · вт–сб 9:00–18:00 (обед 13:00–14:00), приём: вт–ср 9:00–17:30, пт 9:00–13:00",
  ],
];

function fmtTel(num) {
  const s = String(num ?? "");
  return "+7 (40144) " + (s[0] || "") + "-" + s.slice(1, 3) + "-" + s.slice(3);
}

function deptTelHref(num) {
  const s = String(num ?? "").trim();
  if (!/^[\d\s()-]+$/.test(s)) return "#";
  const digits = s.replace(/\D/g, "");
  if (!digits) return "#";
  if (digits.length === 11 && (digits.startsWith("7") || digits.startsWith("8"))) {
    return safeLink("tel:+7" + digits.slice(1));
  }
  return safeLink("tel:+740144" + digits);
}

function contact(dept) {
  if (!dept) return "";
  const [name, num, , meta] = dept;
  const tel = fmtTel(num);
  const href = deptTelHref(num);
  return (
    '<section class="dept"><h3>' +
    escapeHtml(name) +
    "</h3>" +
    (meta ? '<p class="dept-meta">' + escapeHtml(meta) + "</p>" : "") +
    '<a href="' +
    escapeHtml(href) +
    '" aria-label="Позвонить. ' +
    escapeHtml(name) +
    ", " +
    escapeHtml(tel) +
    '">' +
    svg("phone") +
    escapeHtml(tel) +
    "</a></section>"
  );
}

const docDeptByNum = {
  1526: 1,
  1493: 0,
  1408: 1,
  1407: 3,
  1224: 1,
  1003: 5,
  170: 5,
};

function getDocDept(num) {
  const key = String(num ?? "").trim();
  if (!key || !Object.hasOwn(docDeptByNum, key)) return null;
  return departments[docDeptByNum[key]] || null;
}

const roadLightStems = [
  "дорожн",
  "асфальт",
  "выбоин",
  "тротуар",
  "обочин",
  "фонар",
  "освещ",
];

const roadNounForms = /^дорог(а|и|е|у|ам|ами|ах|ою)$/;
const roadContextStems = [
  "ремонт",
  "уборк",
  "чистк",
  "состоян",
  "качеств",
  "содержан",
  "обслуживан",
  "яма",
  "ямы",
  "яму",
  "яме",
  "ямой",
  "ямах",
  "ямк",
  "освещ",
  "фонар",
  "отдел",
  "жкх",
  "посып",
  "грейдер",
  "асфальт",
  "тротуар",
  "выбоин",
  "снег",
  "гололед",
  "разбит",
  "проех",
  "улиц",
];

const utilityIssueStems = [
  "крыш",
  "кровл",
  "отоплен",
  "теплосет",
  "водоснабж",
  "канализац",
  "подъезд",
  "мусор",
  "снег",
  "гололед",
];

function hasRoadMention(norm, words) {
  if (words.some((w) => roadNounForms.test(w) || w.startsWith("дорожн"))) {
    return true;
  }
  if (
    hasAnyExact(words, ["дорог"]) &&
    (hasAnyStem(words, roadContextStems) ||
      /(?:ремонт|уборк|состоян|качеств|содержан|обслуживан|освещ|ямы|ям|посып|чистк|отдел)[а-я]*\s+дорог(?=$|[^а-яa-z0-9])/.test(
        norm,
      ))
  ) {
    return true;
  }
  if (
    hasAnyExact(words, ["дорогой"]) &&
    (/(?:^|[^а-яa-z0-9])(?:с|над|под|за|перед|между)\s+дорогой(?=$|[^а-яa-z0-9])/.test(
      norm,
    ) ||
      hasAnyStem(words, [
        "ремонт",
        "асфальт",
        "выбоин",
        "тротуар",
        "фонар",
        "освещ",
      ]))
  ) {
    return true;
  }
  return false;
}

function isRoadOrLightQuery(norm, words) {
  return (
    hasRoadMention(norm, words) ||
    hasAnyStem(words, roadLightStems) ||
    words.some((w) => /^ям(а|ы|у|е|ой|ою|ам|ами|ах|к[а-я]*)?$/.test(w))
  );
}

const landmarkMod =
  "(?:(?!(?:нас|меня|вас|них|в|во|на|по|о|об|не|нет|есть|жильц[а-я]*|собственник[а-я]*)(?:$|[^а-яa-z0-9]))[а-я0-9-]+\\s+)";
const landmarkObject =
  "(?:многоквартирн[а-я]*\\s+дом(?:а|ов|у|ом|ам|ами|ах)?|детск[а-я]*\\s+сад(?:а|у|ом|ов)?|дом(?:а|у|ом)?\\s+культур[а-я]*|школ(?:ы|ой|ою|у|е|ам|ами|ах)?|детсад(?:а|у|ом|е|ов)?|музе(?:я|ю|ем|е|ев)?|библиотек(?:и|ой|ою|у|е)?|загс(?:а|у|ом|е)?|архив(?:а|у|ом|е)?|парк(?:а|у|ом|е|ов)?|стройк(?:и|ой|ою|у|е)?|подъезд(?:а|ом|ов|ами)?|дом(?:а|ом|ов))";

const landmarkPrepRe = new RegExp(
  "(?:^|\\s)(?:возле|около|напротив|вблизи|недалеко\\s+от|рядом\\s+со?|перед|между|у)\\s+" +
    landmarkMod +
    "{0,2}" +
    landmarkObject +
    "(?:\\s*№?\\s*\\d+)?(?=$|\\s|[^а-яa-z0-9])",
  "g",
);

const landmarkBehindRe = new RegExp(
  "(?:^|\\s)за\\s+" +
    landmarkMod +
    "{0,2}(?:многоквартирн[а-я]*\\s+домом|детск[а-я]*\\s+садом|домом\\s+культур[а-я]*|школой|детсадом|музеем|библиотекой|загсом|архивом|парком|стройкой|подъездом|домом)(?:\\s*№?\\s*\\d+)?(?=$|\\s|[^а-яa-z0-9])",
  "g",
);

const roadLandmarkRe = new RegExp(
  "(?:^|\\s)(?:к|до|от|после|вдоль)\\s+" +
    landmarkMod +
    "{0,2}" +
    landmarkObject +
    "(?:\\s*№?\\s*\\d+)?(?=$|\\s|[^а-яa-z0-9])",
  "g",
);

function parseQuery(q) {
  const rawNorm = normalizeText(q);
  const rawWords = tokenize(rawNorm);
  const roadOrLight = isRoadOrLightQuery(rawNorm, rawWords);
  const removedLandmarks = [];
  const stripHit = (match) => {
    const cleaned = match.trim();
    if (cleaned) removedLandmarks.push(cleaned);
    return " ";
  };
  let topicNorm = rawNorm
    .replace(landmarkPrepRe, stripHit)
    .replace(landmarkBehindRe, stripHit);
  if (roadOrLight) {
    topicNorm = topicNorm.replace(roadLandmarkRe, stripHit);
  }
  topicNorm = topicNorm.replace(/\s+/g, " ").trim();
  const topicWords = tokenize(topicNorm);
  return {
    rawNorm,
    rawWords,
    topicNorm,
    topicWords,
    roadOrLight,
    removedLandmarks,
  };
}

const docRulesByNum = {
  // Постановление № 1526 — управляющие организации для многоквартирных домов
  1526: ({ topicNorm, topicWords, roadOrLight }) => {
    const strong =
      hasAnyExact(topicWords, ["1526", "ук", "тсж"]) ||
      topicWords.some((w) => /^темп(а|у|ом|е)?$/.test(w)) ||
      hasAnyStem(topicWords, ["управляющ"]) ||
      /коммунальн[а-я]*\s+хозяйств/.test(topicNorm) ||
      /способ[а-я]*\s+управлен/.test(topicNorm) ||
      /(управлен[а-я]*|управля[а-я]*|обслужива[а-я]*)\s+(наш[а-я]*\s+|эт[а-я]*\s+|мо[а-я]*\s+|многоквартирн[а-я]*\s+)?дом/.test(
        topicNorm,
      );
    if (strong) return true;
    return (
      (hasAnyExact(topicWords, ["жкх"]) ||
        hasAnyStem(topicWords, ["многоквартирн", "жилфонд"])) &&
      !roadOrLight &&
      !hasAnyStem(topicWords, utilityIssueStems)
    );
  },
  // Постановление № 1495 — формирование комфортной городской среды
  1495: ({ topicNorm, topicWords }) =>
    hasAnyExact(topicWords, ["1495"]) ||
    hasAnyStem(topicWords, ["благоустрой", "комфортн", "молодежн"]) ||
    /городск[а-я]*\s+сред/.test(topicNorm) ||
    /общественн[а-я]*\s+территор/.test(topicNorm) ||
    topicWords.some((w) => /^парк(а|у|ом|е|и|ов|ам|ами|ах)?$/.test(w)) ||
    (/программ[а-я]*/.test(topicNorm) &&
      topicWords.some((w) => /^двор(а|у|ом|е|ы|ов|ам|ами|ах)?$/.test(w))),
  // Постановление № 1441 — безопасность на водных объектах зимой
  1441: ({ topicNorm, topicWords }) =>
    hasAnyExact(topicWords, ["1441"]) ||
    hasAnyStem(topicWords, ["ледов", "водн", "водоем", "проруб"]) ||
    topicWords.some((w) => /^(лед|льда|льду|льдом|льде)$/.test(w)) ||
    /безопасност[а-я]*\s+на\s+вод/.test(topicNorm),
};

// Search in the browser. Keep the page number and the original text for verification.
let pageCorpus;
let cachedPhrase = "";
let cachedMatches = new Map();
function pageMatches(q) {
  if (!window.portalPages) return new Map();
  const phrase = normalizeText(q).replace(/\s+/g, " ").replace(/^[«"]|[»"]$/g, "");
  if (phrase === cachedPhrase) return cachedMatches;
  cachedMatches = new Map();
  cachedPhrase = phrase;
  // A decree number is more useful as an identifier than as a stray number in a table.
  if (phrase.length < 3 || phrase.length > 160 || /^(?:№\s*)?\d+$/.test(phrase)) return cachedMatches;
  if (!pageCorpus) {
    pageCorpus = Object.entries(window.portalPages).map(([path, pages]) => ({
      path, pages: pages.map(text => ({ text, normalized: normalizeText(text) })),
    }));
  }
  // Keep the original offsets for highlighting, even when spaces differ in an address or price.
  const amount = /^(\d[\d ]*)[,.](\d{2})$/.exec(phrase);
  const exactWord = /^[а-яa-z]{3,4}$/.test(phrase);
  let pattern = phrase.replace(/[.*+?^$()|[\]\\]/g, "\\$&");
  if (amount) {
    pattern = "(?<!\\d)" + amount[1].replaceAll(" ", "").split("").join("\\s*") +
      "\\s*[,.]\\s*" + amount[2] + "(?!\\d)";
  } else if (exactWord) {
    pattern = "(?<![а-яa-z0-9])" + pattern + "(?![а-яa-z0-9])";
  } else {
    pattern = pattern.replace(/(д\\\.) *(?=\d)/g, "$1\\s*");
    if (/д\. *\d+$/.test(phrase)) pattern += "(?!\\d)";
  }
  const matcher = new RegExp(pattern);
  for (const {path, pages} of pageCorpus) {
    for (const [index, page] of pages.entries()) {
      const match = matcher.exec(page.normalized);
      if (!match) continue;
      const pos = match.index;
      cachedMatches.set(path, {page: index + 1, text: page.text, pos, end: pos + match[0].length});
      break;
    }
  }
  return cachedMatches;
}

// Only the orientation of sideways scans differs in these reading copies.
const readingCopies = new Map([
  ["files/1408.pdf", "files/1408-reading.pdf"],
  ["files/1495.pdf", "files/1495-reading.pdf"],
]);

function pageExcerpt(path, q) {
  const hit = pageMatches(q).get(path);
  if (!hit) return "";
  const {text, pos, end, page} = hit;
  const start = Math.max(0, pos - 42);
  return '<div class="pdf-match">' + (start ? "…" : "") +
    escapeHtml(text.slice(start, pos)) + "<mark>" + escapeHtml(text.slice(pos, end)) +
    "</mark>" + escapeHtml(text.slice(end, end + 64)) + (end + 64 < text.length ? "…" : "") +
    '<a target="_blank" rel="noopener noreferrer" href="' + escapeHtml(safeLink(readingCopies.get(path) || path)) + '#page=' + page +
    '">Открыть PDF · стр. ' + page + svg("out") + "</a></div>";
}

function matchDocs(q, { partial = false } = {}) {
  const parsed = parseQuery(q);
  if (!parsed.rawNorm) return partial ? docs.map((_, i) => i) : [];
  const res = [];
  docs.forEach((doc, i) => {
    const num = String(doc[0] ?? "");
    const rule = Object.hasOwn(docRulesByNum, num) ? docRulesByNum[num] : null;
    const stems = String(doc[5] ?? "").split(/\s+/).filter(Boolean);
    const strictHit = rule
      ? rule(parsed)
      : hasAnyExact(parsed.topicWords, [num]) ||
        hasAnyStem(parsed.topicWords, stems) ||
        (num === "1408" && /капитальн[а-я]* ремонт/.test(parsed.topicNorm));
    const digits = parsed.rawNorm.replace(/\D/g, "");
    const partialHit =
      partial &&
      parsed.rawNorm.length >= 2 &&
      ((digits && num.includes(digits)) ||
        normalizeText(doc[1]).includes(parsed.rawNorm));
    const path = documentsByNumber[num]?.[0];
    if (strictHit || partialHit || pageMatches(q).has(path) ||
        (parsed.rawNorm.length >= 4 && normalizeText(doc[1] + " " + doc[3]).includes(parsed.rawNorm))) res.push(i);
  });
  return res;
}

const referenceDocs = [
  {
    id: "charter",
    title: "Устав Нестеровского муниципального округа",
    subtitle: "Редакция от 29 мая 2025 · решение № 31",
    date: "29 мая 2025",
    summary: "Редакция от 29 мая 2025 года, решение № 31.",
    limit:
      "В файле представлена редакция от 29 мая 2025 года (решение № 31). Актуальность уточняйте на сайте администрации.",
    pdfPath: "files/charter.pdf",
    downloadName: "ustav-nesterov.pdf",
    size: "1,0 МБ",
    pages: "70 страниц",
    sourceUrl:
      "https://admnesterov.ru/wp-content/uploads/2016/10/%D0%A3%D1%81%D1%82%D0%B0%D0%B2-%D0%B2-%D1%80%D0%B5%D0%B4%D0%B0%D0%BA%D1%86%D0%B8%D0%B8-%D1%80%D0%B5%D1%88%D0%B5%D0%BD%D0%B8%D1%8F-%D0%BE%D1%82-29.05.2025-%E2%84%96-31.pdf",
    keywords: "устав уставн муниципальн округ решение 31 charter",
    match: ({ topicNorm, topicWords }) =>
      hasAnyStem(topicWords, ["устав"]) ||
      /решени[а-я]*\s*№?\s*31(?=$|[^а-яa-z0-9])/.test(topicNorm),
  },
  {
    id: "budget",
    title: "Бюджет для граждан на 2026 год",
    subtitle: "2026 год и плановый период 2027–2028 годов",
    date: "На 2026 год",
    summary:
      "Бюджет на 2026 год и плановый период 2027 и 2028 годов. Доходы бюджета — на с. 10, муниципальные программы — на с. 16–19.",
    limit:
      "Справочное издание к бюджету на 2026 год и плановый период 2027–2028 годов.",
    pdfPath: "files/budget.pdf",
    downloadName: "byudzhet-dlya-grazhdan-2026.pdf",
    size: "1,4 МБ",
    pages: "21 страница",
    sourceUrl:
      "https://admnesterov.ru/wp-content/uploads/2025/12/%D0%91%D1%8E%D0%B4%D0%B6%D0%B5%D1%82-2026.pdf",
    keywords: "бюджет граждан доход расход программ 2026 2027 2028 budget",
    match: ({ topicWords }) => hasAnyStem(topicWords, ["бюджет"]),
  },
  {
    id: "form",
    title: "Заявление о намерении участвовать в земельном аукционе",
    subtitle: "Бланк к извещению № 56157 · 9 декабря 2026",
    date: "9 декабря 2026",
    summary:
      "Бланк к извещению № 56157 от 9 декабря 2026 года. Заполняется вне портала.",
    limit:
      "Бланк заполняется вне портала. Срок и порядок подачи уточняйте в отделе земельных отношений.",
    pdfPath: "files/form.pdf",
    downloadName: "zayavlenie-aukcion.pdf",
    size: "218 КБ",
    pages: "1 страница",
    sourceUrl:
      "https://admnesterov.ru/wp-content/uploads/2026/12/%D0%97%D0%B0%D1%8F%D0%B2%D0%BB%D0%B5%D0%BD%D0%B8%D0%B5-%D0%BE-%D0%BD%D0%B0%D0%BC%D0%B5%D1%80%D0%B5%D0%BD%D0%B8%D0%B8-%D1%83%D1%87%D0%B0%D1%81%D1%82%D0%B2%D0%BE%D0%B2%D0%B0%D1%82%D1%8C-%D0%B2-%D0%B0%D1%83%D0%BA%D1%86%D0%B8%D0%BE%D0%BD%D0%B5.pdf",
    keywords: "бланк заявлен намерен участв аукцион торг 56157 земел form",
    relatedPostId: "56157",
    departmentId: 2,
    match: ({ topicNorm, topicWords }) =>
      hasAnyExact(topicWords, ["56157"]) ||
      hasAnyStem(topicWords, ["бланк", "аукцион"]) ||
      /намерен[а-я]*\s+участв/.test(topicNorm),
  },
];

function matchReferenceDocs(q, { partial = false } = {}) {
  const parsed = parseQuery(q);
  if (!parsed.rawNorm) return partial ? referenceDocs.map((_, i) => i) : [];
  const res = [];
  referenceDocs.forEach((item, i) => {
    const strictHit = item.match(parsed);
    const partialHit =
      partial &&
      parsed.rawNorm.length >= 2 &&
      (normalizeText(item.title + " " + item.subtitle + " " + item.keywords).includes(
        parsed.rawNorm,
      ) ||
        (parsed.rawWords.length === 1 &&
          tokenize(item.keywords).some((k) => k.startsWith(parsed.rawNorm))));
    if (strictHit || partialHit || pageMatches(q).has(item.pdfPath)) res.push(i);
  });
  return res;
}

function refDocRow(i, q = "") {
  const item = referenceDocs[i];
  return row("ref" + i, item.title, item.subtitle + " · PDF, " + item.size) + pageExcerpt(item.pdfPath, q);
}

function renderPdfLink(src, size, pages, downloadName) {
  const safeSrc = safeLink(src);
  const openFile = location.protocol === "file:" && safeSrc.startsWith("files/");
  const attrs = openFile
    ? 'target="_blank" rel="noopener noreferrer"'
    : 'download="' + escapeHtml(downloadName) + '"';
  return (
    '<a class="doc-download" ' +
    attrs +
    ' href="' +
    escapeHtml(safeSrc) +
    '">' +
    svg("doc") +
    "<span>" +
    (openFile ? "Открыть" : "Скачать") +
    " PDF · " +
    escapeHtml(size) +
    " · " +
    escapeHtml(pages) +
    "</span></a>" +
    (readingCopies.has(src)
      ? '<a class="reading-copy" target="_blank" rel="noopener noreferrer" href="' +
        readingCopies.get(src) + '">' + svg("out") + "<span>Открыть PDF с повёрнутыми таблицами</span></a>"
      : "")
  );
}

const docDraftTemplates = {
  1526:
    "Прошу разъяснить, какая организация управляет нашим домом и применяется ли к нему постановление № 1526 от 1 декабря 2026 года.",
  1495:
    "Прошу уточнить сведения о включении территории в программу благоустройства по постановлению № 1495 от 27 ноября 2026 года.",
  1441:
    "Прошу уточнить действующие ограничения на выход на лёд по постановлению № 1441 от 18 ноября 2026 года.",
};

const demoQueries = [
  [
    "У нас в доме не выбрали управляющую компанию. Где посмотреть список организаций?",
    "Управляющие компании и постановление № 1526",
  ],
  [
    "Яма на дороге возле многоквартирного дома",
    "Дороги и дворы",
  ],
  [
    "Ремонт дороги у школы",
    "Ремонт дорог",
  ],
  [
    "Мне дорого ездить на автобусе",
    "Общий вопрос",
  ],
];

function demoQueriesBlock() {
  return (
    '<section class="search-block"><h3 class="search-label">Примеры запросов</h3>' +
    demoQueries
      .map(
        ([qText, hint]) =>
          '<button type="button" class="row" data-qfill="' +
          escapeHtml(qText) +
          '"><span><b>' +
          escapeHtml(qText) +
          "</b><small>" +
          escapeHtml(hint) +
          "</small></span>" +
          svg("search") +
          "</button>",
      )
      .join("") +
    "</section>"
  );
}

const docEvidence = {
  1526: {
    pages: "стр. 2 PDF",
    limit:
      "Постановление № 1526 не распределяет конкретные дома по адресам — уточняйте обслуживание вашего дома в отделе ЖКХ.",
  },
  1495: {
    pages: "стр. 3–5 PDF",
    limit:
      "В таблице указаны планы программы на 2025–2028 годы, а не фактический статус выполнения работ.",
  },
  1441: {
    pages: "стр. 1 PDF",
    limit:
      "Документ устанавливает зимние ограничения, но не отражает текущую толщину льда на конкретном водоёме.",
  },
};

function searchDocCard(i, q) {
  const [num, title, date, txt, link] = docs[i];
  const [, size, pages, pubDate] = Object.hasOwn(documentsByNumber, num)
    ? documentsByNumber[num]
    : ["", "", "", ""];
  const ev = Object.hasOwn(docEvidence, num) ? docEvidence[num] : null;
  return (
    '<article class="search-doc">' +
    row("doc" + i, title, "Постановление № " + num + " · от " + date, "right", num) +
    pageExcerpt(documentsByNumber[num]?.[0], q) +
    '<p class="search-doc-txt">' +
    escapeHtml(txt) +
    "</p>" +
    '<div class="search-doc-src">' +
    '<span class="search-doc-meta">PDF · ' +
    escapeHtml(size) +
    " · " +
    escapeHtml(pages) +
    " · опубл. " +
    escapeHtml(pubDate) +
    "</span></div></article>"
  );
}

const deptRules = [
  // 0: Приёмная администрации (22235)
  ({ topicNorm, topicWords }) =>
    hasAnyStem(topicWords, ["приемн"]) ||
    /телефон[а-я]*\s+администрац/.test(topicNorm) ||
    /адрес[а-я]*\s+администрац/.test(topicNorm),
  // 1: Отдел ЖКХ, капитального ремонта и дорожного хозяйства (21122)
  ({ rawNorm, topicNorm, topicWords, roadOrLight }) =>
    roadOrLight ||
    hasAnyExact(topicWords, ["жкх", "ук", "тсж"]) ||
    hasAnyStem(topicWords, [
      "управляющ",
      "многоквартирн",
      "коммунальн",
      "капремонт",
      "жилфонд",
      "подъезд",
      "крыш",
      "кровл",
      "отоплен",
      "теплосет",
      "водоснабж",
      "канализац",
    ]) ||
    /капитальн[а-я]*\s+ремонт/.test(topicNorm) ||
    /ремонт[а-я]*\s+(?:дорог(?:и|а|у|е|ой|ою|ам|ами|ах)?|крыш|кровл|подъезд|дом|фасад|тротуар|двор)/.test(
      topicNorm,
    ) ||
    /не\s+горит\s+(фонар|свет|ламп)/.test(rawNorm) ||
    /нет\s+света\s+(на\s+улиц|у\s+останов|во\s+двор)/.test(rawNorm) ||
    /(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))[а-я]*.*темн[а-я]*/.test(
      rawNorm,
    ) ||
    /темн[а-я]*.*(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))/.test(
      rawNorm,
    ) ||
    /(управлен[а-я]*|управля[а-я]*|обслужива[а-я]*)\s+(наш[а-я]*\s+|эт[а-я]*\s+|мо[а-я]*\s+|многоквартирн[а-я]*\s+)?дом/.test(
      topicNorm,
    ),
  // 2: Отдел земельных отношений и муниципального земельного контроля (22898)
  ({ topicNorm, topicWords }) =>
    hasAnyStem(topicWords, ["земел", "межев", "кадастр"]) ||
    topicWords.some((w) => /^земл(я|и|ю|е|ей|ёй)$/.test(w)) ||
    /(земельн[а-я]*|границ[а-я]*|аренд[а-я]*)\s+участ/.test(topicNorm) ||
    /участ[а-я]*\s+земл/.test(topicNorm),
  // 3: Управление по культуре, молодёжной политике и туризму (22686)
  ({ topicWords }) =>
    hasAnyStem(topicWords, [
      "туризм",
      "турист",
      "культур",
      "молодеж",
      "музе",
      "библиотек",
      "экскурс",
    ]),
  // 4: Управление социальной защиты населения (21258)
  ({ topicWords }) =>
    hasAnyStem(topicWords, [
      "соцзащит",
      "социальн",
      "льгот",
      "пособ",
      "субсид",
      "малоимущ",
      "инвалид",
    ]),
  // 5: Управление образования (22856)
  ({ topicNorm, topicWords, roadOrLight }) => {
    if (
      hasAnyStem(topicWords, ["школ", "детсад", "дошкольн"]) ||
      /детск[а-я]*\s+сад/.test(topicNorm)
    ) {
      return true;
    }
    const nonEduFormation =
      /образован[а-я]*\s+(?:налед|ям|луж|трещин|свалк|мусор|льд|плесен|сосул)/.test(
        topicNorm,
      ) ||
      (roadOrLight &&
        !hasAnyStem(topicWords, [
          "учеб",
          "ученик",
          "учител",
          "управлен",
          "отдел",
        ]));
    return hasAnyStem(topicWords, ["образован"]) && !nonEduFormation;
  },
  // 6: Отдел архитектуры, строительства и газификации (22891)
  ({ topicWords }) =>
    hasAnyStem(topicWords, [
      "архитектур",
      "строитель",
      "стройк",
      "застрой",
      "газификац",
      "градостроит",
      "перепланиров",
    ]),
  // 7: Архивный отдел (22094)
  ({ topicWords }) => hasAnyStem(topicWords, ["архив"]),
  // 8: Отдел ЗАГС (22560)
  ({ topicNorm, topicWords, roadOrLight }) =>
    hasAnyStem(topicWords, ["загс", "развод"]) ||
    /свидетельств[а-я]*\s+о\s+(брак|рожден|смерт|развод)/.test(topicNorm) ||
    /(?:регистрац|заключен|расторжен|вступ)[а-я]*\s+(?:в\s+)?брак/.test(
      topicNorm,
    ) ||
    (topicWords.length <= 2 &&
      topicWords.some((w) => /^брак(а|у|е|ом)?$/.test(w)) &&
      !roadOrLight),
];

function matchDept(q, { partial = false } = {}) {
  const parsed = parseQuery(q);
  const norm = parsed.rawNorm;
  if (!norm) return partial ? departments : [];
  const digits = norm.replace(/\D/g, "");
  return departments.filter(([name, num, keys], idx) => {
    const numStr = String(num ?? "");
    if (
      digits.length >= (partial ? 2 : 4) &&
      (numStr.includes(digits) || ("740144" + numStr).includes(digits))
    ) {
      return true;
    }
    if (deptRules[idx] && deptRules[idx](parsed)) return true;
    if (partial || (!parsed.roadOrLight && norm.length >= 4)) {
      const nameNorm = normalizeText(name);
      if (nameNorm.includes(norm)) return true;
      if (
        parsed.rawWords.length === 1 &&
        norm.length >= 2 &&
        normalizeText(keys)
          .split(" ")
          .some((k) => k.startsWith(norm))
      ) {
        return true;
      }
    }
    return false;
  });
}

function sync() {
  const customized = accessFlags.some((key) => root.classList.contains(key));
  document.querySelectorAll('[data-go="access"], [data-jump="access"]').forEach((el) => {
    el.setAttribute("aria-haspopup", "dialog");
    el.toggleAttribute("data-customized", customized);
    const base = el.dataset.jump ? "Настроить чтение" :
      el.classList.contains("p-foot-access") ? "Аа. Версия для слабовидящих" :
      "Аа. Доступность и версия для слабовидящих";
    el.setAttribute("aria-label", base + (customized ? ". Настройки изменены" : ""));
  });
  const placeName = currentPlaceName();
  const isSpecific = customPlace !== null || loc > 0;
  document.querySelectorAll("#locality, [data-locality]").forEach((el) => {
    el.textContent = localityLabel(placeName);
    const trigger = el.closest("button");
    if (trigger)
      trigger.setAttribute(
        "aria-label",
        "Выбрать населённый пункт. Сейчас выбран вариант «" + localityLabel(placeName) + "»",
      );
  });
  if ($("near")) {
    $("near").textContent = isSpecific ? placeName + " и муниципальный округ" : "Жизнь муниципального округа";
  }
  const guide = currentGuide();
  if ($("tour")) {
    $("tour").textContent = isSpecific
      ? "Гид по муниципальному округу · " + placeName
      : "Открыть гид по муниципальному округу";
  }
  if ($("placeGuideTitle")) $("placeGuideTitle").textContent = guide.title;
  if ($("placeGuideText")) $("placeGuideText").textContent = guide.text;
  if ($("placeGuideSpot")) $("placeGuideSpot").textContent = guide.spot;
  const placeImage = $("placeGuidePhoto");
  if (placeImage) {
    const fallback = placeGuides[1];
    const src = guide.photo || fallback.photo;
    if (placeImage.getAttribute("src") !== src) placeImage.src = src;
    placeImage.alt = guide.photo ? guide.photoAlt : fallback.photoAlt;
    if ($("guideCaption")) {
      $("guideCaption").hidden = Boolean(guide.photo);
      $("guideCaption").textContent = guide.photo ? "" : "На фото — центр Нестерова";
    }
  }
  const actions = $("localActions");
  if (actions) {
    actions.hidden = !isSpecific;
    actions.replaceChildren();
    if (isSpecific) {
      const story = findPublicationIndexById(guide.storyId);
      const action = document.createElement("button");
      action.dataset.go = "report";
      action.textContent = "Обращение · " + placeName;
      actions.append(action);
      if (guide.divIdx !== undefined || loc === 5) {
        const division = territorialDivisions[guide.divIdx ?? 2];
        const tel = document.createElement("a");
        tel.href = "tel:" + division[3];
        tel.textContent = division[0] + " · " + division[4];
        actions.append(tel);
      }
      if (story >= 0) {
        const news = document.createElement("button");
        news.dataset.go = "story" + story;
        news.textContent = publications[story][3];
        actions.append(news);
      }
    }
  }
  if ($("heroPlaceTitle"))
    $("heroPlaceTitle").textContent = isSpecific
      ? placeName + " · " + guide.spot.split("·").pop().trim()
      : "Нестеровский муниципальный округ";
  if ($("heroPlaceNote")) $("heroPlaceNote").textContent = guide.heroHint;
  if ($("heroPlaceCta"))
    $("heroPlaceCta").textContent = isSpecific
      ? "Обращение · " + placeName
      : "Подготовить обращение";

  document.querySelectorAll("[data-place-chip]").forEach((btn) => {
    const idx = Number(btn.dataset.placeChip);
    btn.setAttribute("aria-pressed", String(customPlace === null && idx === loc));
  });

  if ($("query")) {
    $("query").placeholder = root.classList.contains("big") ? "Поиск" : "Поиск по сайту, № 1526";
  }
}

/* Variant B: Interactive A–Я / По темам directory index */
const directoryIndex = [
  {
    letter: "А",
    topic: "Земля, стройка и архив",
    title: "Архивный отдел — справки и запросы",
    meta: "+7 (40144) 2-20-94",
    action: "Позвонить",
    href: "tel:+74014422094",
  },
  {
    letter: "А",
    topic: "Земля, стройка и архив",
    title: "Архитектура, строительство и газификация",
    meta: "+7 (40144) 2-28-91",
    action: "Позвонить",
    href: "tel:+74014422891",
  },
  {
    letter: "Б",
    topic: "Документы и безопасность",
    title: "Безопасность на водных объектах зимой (№ 1441)",
    meta: "Постановление от 18 ноября 2026",
    action: "Открыть",
    go: "doc2",
  },
  {
    letter: "Б",
    topic: "Документы и безопасность",
    title: "Благоустройство и комфортная городская среда (№ 1495)",
    meta: "Постановление от 27 ноября 2026",
    action: "Открыть",
    go: "doc1",
  },
  {
    letter: "Г",
    topic: "Культура, туризм и эфиры",
    title: "Гид по муниципальному округу: Нестеров, Краснолесье, Токаревка",
    meta: "Места и маршруты",
    action: "Выбрать",
    go: "visit",
  },
  {
    letter: "Г",
    topic: "Обращения и приём",
    title: "График личного приёма граждан",
    meta: "1-й и 3-й вторник с 14:00",
    action: "Открыть",
    go: "reception",
  },
  {
    letter: "Д",
    topic: "Дороги и ЖКХ",
    title: "Дороги, освещение, ЖКХ и капремонт",
    meta: "Отдел ЖКХ · +7 (40144) 2-11-22",
    action: "Позвонить",
    href: "tel:+74014421122",
  },
  {
    letter: "Д",
    topic: "Документы и безопасность",
    title: "Документы и постановления администрации",
    meta: "Поиск по номеру и теме",
    action: "Открыть",
    go: "docs",
  },
  {
    letter: "Ж",
    topic: "Дороги и ЖКХ",
    title: "Жильё и управляющие компании (№ 1526)",
    meta: "Постановление от 1 декабря 2026",
    action: "Открыть",
    go: "doc0",
  },
  {
    letter: "З",
    topic: "Образование и соцзащита",
    title: "ЗАГС Нестеровского муниципального округа",
    meta: "+7 (40144) 2-25-60",
    action: "Позвонить",
    href: "tel:+74014422560",
  },
  {
    letter: "З",
    topic: "Земля, стройка и архив",
    title: "Земельные отношения и муниципальный контроль",
    meta: "+7 (40144) 2-28-98",
    action: "Позвонить",
    href: "tel:+74014422898",
  },
  {
    letter: "К",
    topic: "Культура, туризм и эфиры",
    title: "Культура, молодёжная политика и туризм",
    meta: "+7 (40144) 2-26-86",
    action: "Позвонить",
    href: "tel:+74014422686",
  },
  {
    letter: "О",
    topic: "Образование и соцзащита",
    title: "Образование: школы и детские сады",
    meta: "+7 (40144) 2-28-56",
    action: "Позвонить",
    href: "tel:+74014422856",
  },
  {
    letter: "О",
    topic: "Обращения и приём",
    title: "Обращение в администрацию — черновик и кадр из видео",
    meta: "Черновик обращения и вложения",
    action: "Подготовить",
    go: "report",
  },
  {
    letter: "П",
    topic: "Обращения и приём",
    title: "Приёмная администрации муниципального округа",
    meta: "ул. Черняховского, 20 · +7 (40144) 2-22-35",
    action: "Позвонить",
    href: "tel:+74014422235",
  },
  {
    letter: "П",
    topic: "Документы и безопасность",
    title: "Постановление № 1526 — управляющие организации",
    meta: "1 декабря 2026 · Администрация муниципального округа",
    action: "Открыть",
    go: "doc0",
  },
  {
    letter: "С",
    topic: "Образование и соцзащита",
    title: "Социальная защита населения, льготы и пособия",
    meta: "+7 (40144) 2-12-58",
    action: "Позвонить",
    href: "tel:+74014421258",
  },
  {
    letter: "Т",
    topic: "Обращения и приём",
    title: "Телефонный справочник всех отделов",
    meta: "9 подразделений · поиск по теме",
    action: "Открыть",
    go: "people",
  },
  {
    letter: "У",
    topic: "Дороги и ЖКХ",
    title: "Управляющие компании многоквартирных домов (№ 1526)",
    meta: "Перечень и телефон отдела ЖКХ",
    action: "Открыть",
    go: "doc0",
  },
  {
    letter: "Э",
    topic: "Культура, туризм и эфиры",
    title: "Эфиры с главой администрации",
    meta: "Расписание и вопросы к эфиру",
    action: "Смотреть",
    go: "live",
  },
];

function initVariantBIndex() {
  const rootEl = $("indexRoot");
  if (!rootEl) return;

  const mq = window.matchMedia("(max-width: 720px)");
  let mode = mq.matches ? "topics" : "alpha";
  let userPickedMode = false;
  let activeLetter = "Все";

  const letters = ["Все", ...new Set(directoryIndex.map((x) => x.letter))];
  const topics = [...new Set(directoryIndex.map((x) => x.topic))];

  const modeAlphaBtn = $("modeAlpha");
  const modeTopicsBtn = $("modeTopics");
  const letterBar = $("letterBar");
  const indexHeading = $("indexHeading");
  const indexSub = $("indexSub");
  const indexList = $("indexList");

  function renderItem(item) {
    let ctl = "";
    if (item.go) {
      ctl =
        '<button class="idx-act" data-go="' +
        escapeHtml(item.go) +
        '">' +
        escapeHtml(item.action) +
        svg("right") +
        "</button>";
    } else if (item.href) {
      ctl =
        '<a class="idx-act" href="' +
        escapeHtml(safeLink(item.href)) +
        '">' +
        escapeHtml(item.action) +
        svg("phone") +
        "</a>";
    } else if (item.ext) {
      ctl =
        '<a class="idx-act" href="' +
        escapeHtml(safeLink(item.ext)) +
        '" target="_blank" rel="noopener noreferrer">' +
        escapeHtml(item.action) +
        svg("out") +
        "</a>";
    }
    return (
      '<li class="idx-row"><div class="idx-main"><span class="idx-title">' +
      escapeHtml(item.title) +
      '</span><span class="idx-meta">' +
      escapeHtml(item.meta) +
      "</span></div>" +
      ctl +
      "</li>"
    );
  }

  function render() {
    modeAlphaBtn.setAttribute("aria-pressed", String(mode === "alpha"));
    modeTopicsBtn.setAttribute("aria-pressed", String(mode === "topics"));
    letterBar.hidden = mode !== "alpha";

    if (mode === "alpha") {
      letterBar.innerHTML = letters
        .map(
          (l) =>
            '<button class="alpha-btn" data-letter="' +
            l +
            '" aria-pressed="' +
            String(l === activeLetter) +
            '">' +
            l +
            "</button>",
        )
        .join("");
      const filtered =
        activeLetter === "Все"
          ? directoryIndex
          : directoryIndex.filter((x) => x.letter === activeLetter);
      indexHeading.textContent = activeLetter === "Все" ? "А–Я" : activeLetter;
      indexSub.textContent =
        activeLetter === "Все"
          ? "Все 20 позиций справочника"
          : "Разделы на букву «" + activeLetter + "»";

      if (activeLetter === "Все") {
        const grouped = letters
          .slice(1)
          .map((l) => {
            const rows = filtered.filter((x) => x.letter === l);
            return (
              '<div class="idx-group"><h3 class="idx-group-cap" aria-label="Буква ' +
              l +
              '">' +
              l +
              '</h3><ul class="idx-ul">' +
              rows.map(renderItem).join("") +
              "</ul></div>"
            );
          })
          .join("");
        indexList.innerHTML = grouped;
      } else {
        indexList.innerHTML =
          '<ul class="idx-ul">' + filtered.map(renderItem).join("") + "</ul>";
      }
    } else {
      indexHeading.textContent = "Темы";
      indexSub.textContent = "Жизненные разделы муниципального округа";
      indexList.innerHTML = topics
        .map((t) => {
          const rows = directoryIndex.filter((x) => x.topic === t);
          return (
            '<div class="idx-group"><h3 class="idx-group-cap topic">' +
            t +
            '</h3><ul class="idx-ul">' +
            rows.map(renderItem).join("") +
            "</ul></div>"
          );
        })
        .join("");
    }
  }

  modeAlphaBtn.onclick = () => {
    userPickedMode = true;
    mode = "alpha";
    render();
  };
  modeTopicsBtn.onclick = () => {
    userPickedMode = true;
    mode = "topics";
    render();
  };
  if (mq.addEventListener) {
    mq.addEventListener("change", (ev) => {
      if (!userPickedMode) {
        mode = ev.matches ? "topics" : "alpha";
        render();
      }
    });
  }
  letterBar.onclick = (e) => {
    const btn = e.target.closest("[data-letter]");
    if (!btn) return;
    activeLetter = btn.dataset.letter;
    render();
    letterBar.querySelector('[aria-pressed="true"]').focus();
  };

  render();
}

function showDepartment(index) {
  if (!/^\d+$/.test(index) || !departments[index]) return;
  const dept = departments[index];
  const linked = docs.flatMap((doc, i) => getDocDept(doc[0]) === dept ? [docCatalogEntry(i)] : []);
  show("Контакты отдела", '<div id="phones">' + contact(dept) + '</div>' +
    (linked.length ? "<h3>Документы по теме</h3>" + cards(linked) : "") +
    cards([report, ["people", "Все отделы"]]));
}

function directory(initialQuery = "") {
  const extraDirHtml =
    '<div class="dir-details-body">' +
    '<p class="note">Общие реквизиты: 238010, Калининградская область, г. Нестеров, ул. Черняховского, д. 20 · факс +7 (40144) 2-22-55 · <a href="mailto:admnesterov@gov39.ru">admnesterov@gov39.ru</a></p>' +
    extraDirectoryRows
      .map(
        ([role, person, phones]) =>
          '<section class="dept"><h3>' +
          escapeHtml(role) +
          '</h3><p class="note">' +
          escapeHtml(person) +
          "</p>" +
          phones
            .map(
              ([raw, disp]) =>
                '<a href="tel:' +
                escapeHtml(raw) +
                '" aria-label="Позвонить. ' +
                escapeHtml(role) +
                ", " +
                escapeHtml(disp) +
                '">' +
                svg("phone") +
                escapeHtml(disp) +
                "</a> ",
            )
            .join("") +
          "</section>",
      )
      .join("") +
    "</div>";
  const terrHtml =
    '<div class="dir-details-body">' +
    territorialDivisions.map((_, i) => renderTerritorialCard(i)).join("") +
    "</div>";

  show(
    "Контакты отделов",
    '<label for="dept">Отдел или тема</label><input id="dept" type="search" placeholder="Например, дороги"><p id="deptStatus" class="sub" role="status"></p><div id="phones">' +
      departments.map(contact).join("") +
      "</div>" +
      row("reception", "График личного приёма", "1-й и 3-й вторник с 14:00 · запись 2-12-35") +
      '<details class="source-check"><summary>Руководство и остальные отделы</summary>' +
      extraDirHtml +
      "</details>" +
      '<details class="source-check"><summary>Территориальные отделы (3)</summary>' +
      terrHtml +
      "</details>" +
      row("report", "Подготовить обращение"),
  );
  const renderDepts = (val) => {
    const trimmed = val.trim();
    const matched = matchDept(trimmed, { partial: true });
    $("phones").innerHTML =
      matched.map(contact).join("") || contact(departments[0]);
    $("deptStatus").textContent = !trimmed
      ? ""
      : matched.length
        ? "Найдено отделов: " + matched.length
        : "Такой отдел не найден. Показан телефон приёмной администрации.";
  };
  $("dept").oninput = (e) => renderDepts(e.target.value);
  if (initialQuery) {
    $("dept").value = initialQuery;
    renderDepts(initialQuery);
  }
}

function renderModelWhyDetails(auto) {
  if (!auto || auto.source !== "model") return "";
  const example = typeof auto.example === "string" ? auto.example.trim() : "";
  if (!example) return "";
  return (
    '<details class="route-why"><summary>Почему этот отдел?</summary><div class="route-why-body">' +
    '<p class="route-why-example">Похожее обращение: «' +
    escapeHtml(example) +
    "».</p><p>Это предварительная подсказка — отдел может уточнить сотрудник.</p></div></details>"
  );
}

function updateDraftRouteHint() {
  const hint = $("draftRouteHint");
  const announce = $("draftRouteAnnounce");
  if (!hint) return;
  const text = (draft || "").trim();
  if (text.length < 5) {
    if (lastRouteHintSig !== "" || hint.innerHTML !== "") {
      hint.innerHTML = "";
      hint.classList.remove("is-model");
      lastRouteHintSig = "";
    }
    if (lastRouteAnnounceSig !== "") {
      lastRouteAnnounceSig = "";
      if (announce) announce.textContent = "";
    }
    return;
  }
  const auto = classifyForStaff(text);
  const topic = getStaffTopic(auto.topicId);
  const dept = departments[auto.departmentId] || departments[topic[2]] || departments[0];
  const deptName = dept ? dept[0] : "";
  const deptTel = dept ? fmtTel(dept[1]) : "";
  const telHref = dept ? deptTelHref(dept[1]) : "#";
  const topicLabel = auto.topicLabel || topic[1];
  const sig = [
    auto.source,
    auto.topicId,
    auto.departmentId,
    topicLabel,
    auto.reason,
    auto.example,
    deptName,
    deptTel,
  ].join("\u001f");
  if (sig === lastRouteHintSig) return;
  lastRouteHintSig = sig;

  hint.classList.toggle("is-model", auto.source === "model");
  const explain = auto.source === "model"
    ? renderModelWhyDetails(auto)
    : auto.source === "fallback"
      ? "<small>Опишите проблему подробнее или позвоните в приёмную.</small>"
      : "";
  const telHtml =
    deptTel && telHref !== "#"
      ? '<span class="route-hint-contact"><a class="route-hint-tel" href="' +
        escapeHtml(telHref) +
        '" aria-label="Позвонить. ' +
        escapeHtml(deptName) +
        ", " +
        escapeHtml(deptTel) +
        '">' +
        svg("phone") +
        "<span>" +
        escapeHtml(deptTel) +
        "</span></a></span>"
      : "";
  hint.innerHTML =
    '<span class="route-hint-head"><b>' +
    escapeHtml(auto.source === "fallback" ? "Нужно уточнить тему" : topicLabel) +
    "</b>" +
    (deptName ? "<span>" + escapeHtml(deptName) + "</span>" : "") +
    "</span>" +
    telHtml +
    explain;

  const announceSig = [auto.source, auto.departmentId, topicLabel].join("\u001f");
  if (announceSig !== lastRouteAnnounceSig) {
    lastRouteAnnounceSig = announceSig;
    if (announce) {
      announce.textContent =
        "Предварительный отдел: " +
        topicLabel +
        (deptName ? ", " + deptName : "") +
        ".";
    }
  }
}

function clearTransferNotice() {
  if (!$("transferNotice")) return;
  $("transferNotice").remove();
  $("title").removeAttribute("aria-describedby");
}

function reportForm(prefillQuery = "") {
  const incoming = String(prefillQuery || "")
    .replace(/\s+/g, " ")
    .trim();
  let transferNotice = "";
  if (incoming) {
    if (!draft.trim()) {
      draft = incoming;
      transferNotice = "Запрос перенесён в черновик.";
    } else if (normalizeText(draft).includes(normalizeText(incoming))) {
      transferNotice =
        "Этот запрос уже есть в черновике. Ваш текст сохранён.";
    } else {
      draft = draft.replace(/\s+$/, "") + "\n\n" + incoming;
      transferNotice =
        "Запрос добавлен в конец черновика. Ваш текст сохранён.";
    }
  }
  const authBarHtml =
    '<div class="auth-bar"><span>' +
    (demoAuth
      ? "Вход: <b>" + escapeHtml(demoAuth.label) + "</b>"
      : "Вход не требуется") +
    '</span><button type="button" data-go="auth">' +
    (demoAuth ? "Кабинет" : "Учебный вход") +
    "</button></div>";

  const selectedPlace = currentPlaceName();
  const localityOptionsHtml = allSettlementNames()
    .map(
      (name) =>
        '<option value="' +
        escapeHtml(name) +
        '"' +
        (name === selectedPlace ? " selected" : "") +
        ">" +
        escapeHtml(localityLabel(name)) +
        "</option>",
    )
    .join("");

  show(
    "Подать обращение",
    (transferNotice ? '<p id="transferNotice" role="status">' + escapeHtml(transferNotice) + '</p>' : "") +
      (!apiReady
        ? '<p class="note">Черновик хранится только до обновления страницы и никуда не отправляется.</p>'
        : "") +
      '<div class="report-layout"><div class="report-main">' +
      '<label for="reportLocality">Населённый пункт</label><select id="reportLocality">' +
      localityOptionsHtml +
      "</select>" +
      '<label for="draft">Что произошло и где?</label><textarea rows="4" id="draft" placeholder="Укажите улицу, дом или ориентир"></textarea>' +
      '<div id="draftRouteHint" class="draft-route-hint"></div>' +
      '<p id="draftRouteAnnounce" class="sr-only" aria-live="polite" aria-atomic="true"></p>' +
      '<div id="draftActions"><button data-go="sample"><u>Добавить пример</u></button><button data-go="clear"><u>Очистить текст</u></button></div>' +
      '<button class="primary" data-go="copy">Скопировать текст</button><div id="notice" role="status"></div>' +
      (apiReady ? '<section class="media-section"><h4>Место происшествия</h4>' +
        '<p class="note">Если вы на месте, добавьте геопозицию. Координаты получит сотрудник при отправке заявки. Можно просто указать адрес в тексте.</p>' +
        '<div class="report-btn-row"><button type="button" class="secondary" id="locateReport">Добавить мою геопозицию</button>' +
        '<button type="button" class="secondary" id="openReportMap">Выбрать на карте</button></div>' +
        '<p class="note">При открытии карты OpenStreetMap получит запросы для показанной области.</p>' +
        '<p id="pointStatus" class="sub" role="status"></p>' +
        '<a id="pointMap" target="_blank" rel="noopener noreferrer" hidden>Проверить на Яндекс Картах ↗</a> ' +
        '<button type="button" id="pointRemove" hidden>Убрать метку</button></section>' : "") +
      '<div id="mediaQueue" class="media-queue"></div>' +
      '<h3>Вложения по желанию</h3>' +
      '<div class="report-media-grid">' +
      '<div class="media-section">' +
      "<h4>Фотография</h4>" +
      '<p class="note" id="photohint">Снимок сжимается, геолокация удаляется. Не добавляйте фото с чужими лицами и номерами машин.</p>' +
      '<div class="file-picker">' +
      '<input id="photoFile" class="file-input-native" type="file" accept="image/*" aria-describedby="photohint">' +
      '<label for="photoFile" id="photoDrop" class="file-drop">' +
      '<span class="file-drop-ic" aria-hidden="true">' +
      svg("camera") +
      "</span>" +
      '<span class="file-drop-copy"><strong id="photoFileLabel">Выбрать фото или перетащить сюда</strong><small>JPEG, PNG, WebP · до 20 МБ</small></span>' +
      '<span class="file-drop-cta" id="photoFileCta" aria-hidden="true">Обзор</span>' +
      "</label></div>" +
      '<div id="photoStatus" role="status" class="sub"></div>' +
      "</div>" +
      '<div class="media-section">' +
      "<h4>Голосовое сообщение (до 60 сек)</h4>" +
      '<p class="note" id="voicehint">' +
      (sttReady
        ? "Запись можно перевести в текст и отредактировать перед отправкой."
        : "Запишите сообщение с микрофона или прикрепите аудиофайл до 750 КБ.") +
      "</p>" +
      '<div class="voice-row"><button type="button" class="secondary" id="voiceBtn" data-go="toggleVoice">' +
      svg("mic") +
      '<span>Записать голосовое</span></button><span id="voiceTimer" class="sub voice-timer"></span></div>' +
      (sttReady
        ? '<label class="voice-auto-chk"><input type="checkbox" id="voiceAutoStt"' +
          (voiceAutoStt ? " checked" : "") +
          "><span>Расшифровывать сразу после записи</span></label>"
        : "") +
      '<div class="file-picker">' +
      '<input id="audioFile" class="file-input-native" type="file" accept="audio/webm,audio/ogg,audio/mp4,audio/mpeg,audio/wav,.webm,.ogg,.m4a,.mp3,.wav" aria-describedby="voicehint">' +
      '<label for="audioFile" id="audioDrop" class="file-drop file-drop-compact">' +
      '<span class="file-drop-ic" aria-hidden="true">' +
      svg("upload") +
      "</span>" +
      '<span class="file-drop-copy"><strong id="audioFileLabel">Выбрать аудиофайл с устройства</strong><small>WebM, OGG, M4A, MP3, WAV · до 750 КБ</small></span>' +
      '<span class="file-drop-cta" id="audioFileCta" aria-hidden="true">Обзор</span>' +
      "</label></div>" +
      '<div id="voiceStatus" role="status" class="sub"></div>' +
      "</div>" +
      '<div class="media-section">' +
      "<h4>Видео</h4>" +
      '<p class="note" id="filehint">' +
      (apiReady
        ? "Запишите видео в формате 1:1 (до 45 сек) с камеры или выберите готовый ролик MP4, WebM, MOV до 10 МБ. К заявке можно прикрепить один ролик."
        : "Видео остаётся на устройстве. Можно скачать файл или сохранить кадр в JPG.") +
      "</p>" +
      '<div class="voice-row square-row"><button type="button" class="secondary" id="squareBtn" data-go="toggleSquare">' +
      svg("squareVideo") +
      '<span>Записать видео</span></button><button type="button" class="secondary square-flip-btn" id="squareFlipBtn" data-go="flipSquareCam">' +
      svg("camera") +
      '<span id="squareFlipLbl">' +
      (squareFacing === "environment" ? "Камера: основная" : "Камера: передняя") +
      '</span></button><span id="squareTimer" class="sub voice-timer"></span></div>' +
      '<div id="squareStage" class="square-stage"></div>' +
      '<div id="squareStatus" role="status" class="sub"></div>' +
      '<div class="file-picker">' +
      '<input id="file" class="file-input-native" type="file" accept="video/mp4,video/quicktime,video/webm,.mov,.mp4,.webm" aria-describedby="filehint">' +
      '<label for="file" id="videoDrop" class="file-drop file-drop-compact">' +
      '<span class="file-drop-ic" aria-hidden="true">' +
      svg("upload") +
      "</span>" +
      '<span class="file-drop-copy"><strong id="videoFileLabel">Выбрать видеофайл или перетащить сюда</strong><small>MP4, WebM, MOV · до 10 МБ</small></span>' +
      '<span class="file-drop-cta" id="videoFileCta" aria-hidden="true">Обзор</span>' +
      "</label></div>" +
      '<div id="preview"></div><div id="resultFile" role="status"></div>' +
      "</div></div></div>" +
      '<aside class="report-side">' +
      authBarHtml +
      (apiReady
        ? '<section class="search-block search-appeal">' +
          '<h3 class="search-label">Отправка обращения</h3>' +
          '<button type="button" class="primary" data-go="submitDemoReport"' +
          (isSubmittingReport ? " disabled" : "") +
          ">Отправить пробную заявку</button>" +
          '<p class="note">Демо-режим: заявка сохраняется на сервере прототипа и не передаётся в официальную канцелярию. Не указывайте реальные персональные данные.</p>' +
          '<div id="crmResult" role="status"></div>' +
          '<details class="source-check"><summary>Проверить статус заявки</summary>' +
          '<div class="report-track-body">' +
          '<label for="trackId">Номер заявки</label><input id="trackId" type="text" placeholder="Например, УЧ-2026-0003" value="' +
          escapeHtml(lastTicket ? lastTicket.id : "") +
          '">' +
          '<label for="trackToken">Код проверки</label><input id="trackToken" type="text" placeholder="Код, выданный при создании" value="' +
          escapeHtml(lastTicket ? lastTicket.trackToken : "") +
          '">' +
          '<button type="button" class="secondary" data-go="checkTicketStatus">Проверить статус</button>' +
          '<div id="trackResult" role="status"></div>' +
          "</div></details></section>"
        : "") +
      row("reception", "График личного приёма", "1-й и 3-й вторник с 14:00") +
      row("people", "Связаться по телефону") +
      "</aside></div>",
  );
  if ($("reportLocality")) {
    $("reportLocality").onchange = (e) => {
      const picked = e.target.value;
      const baseIdx = places.indexOf(picked);
      if (baseIdx >= 0) {
        selectPlace(baseIdx, false);
      } else {
        const extIdx = extraSettlements.findIndex((item) => item[0] === picked);
        if (extIdx >= 0) selectExtraPlace(extIdx, false);
      }
    };
  }
  if ($("locateReport")) {
    renderReportPoint();
    const choosePoint = () => window.openReportMap(reportPoint, (point) => {
      reportPoint = point;
      renderReportPoint();
    });
    $("locateReport").onclick = () => reportPoint ? choosePoint() : locateReport();
    $("openReportMap").onclick = choosePoint;
    $("pointRemove").onclick = () => {
      reportPoint = null;
      renderReportPoint();
      $("locateReport").focus();
    };
  }
  $("draft").value = draft;
  $("draft").oninput = (e) => {
    draft = e.target.value;
    clearTransferNotice();
    $("notice").textContent = "";
    if (draftHintTimer !== null) clearTimeout(draftHintTimer);
    draftHintTimer = setTimeout(() => {
      draftHintTimer = null;
      updateDraftRouteHint();
    }, 300);
  };
  if (draft.trim().length >= 5) updateDraftRouteHint();
  renderMediaQueue();
  if ($("voiceAutoStt")) {
    $("voiceAutoStt").onchange = (e) => {
      voiceAutoStt = Boolean(e.target.checked);
    };
  }
  const processPhotoFile = async (file) => {
    const st = $("photoStatus");
    if (st) st.textContent = "";
    if (!file) {
      syncAllFileDrops();
      return;
    }
    const rawType = String(file.type || "")
      .split(";")[0]
      .trim()
      .toLowerCase();
    const isSvg = rawType === "image/svg+xml" || /\.svgz?$/i.test(file.name || "");
    if (file.size === 0) {
      if (st) st.textContent = "Файл пустой. Выберите другое изображение.";
      if ($("photoFile")) $("photoFile").value = "";
      syncAllFileDrops();
      return;
    }
    if (isSvg || !rawType.startsWith("image/") || file.size > 20 * 1024 * 1024) {
      if (st) {
        st.textContent = isSvg
          ? "Формат SVG не поддерживается. Выберите фото до 20 МБ."
          : "Выберите изображение до 20 МБ.";
      }
      if ($("photoFile")) $("photoFile").value = "";
      syncAllFileDrops();
      return;
    }
    try {
      if (st) st.textContent = "Обрабатываем фото…";
      const encoded = await encodeImageFileToJpeg(file);
      if (encoded.sizeBytes > 750 * 1024) {
        if (st) st.textContent = "Даже после сжатия файл больше 750 КБ. Выберите другое фото.";
        if ($("photoFile")) $("photoFile").value = "";
        syncAllFileDrops();
        return;
      }
      const baseName = (file.name || "foto").replace(/\.[^.]+$/, "").slice(0, 40) || "foto";
      pendingMedia.photo = {
        kind: "photo",
        filename: baseName + ".jpg",
        mimeType: "image/jpeg",
        dataUrl: encoded.dataUrl,
        sizeBytes: encoded.sizeBytes,
        originalSizeBytes: file.size,
        exifStripped: true,
        durationSec: null,
      };
      if (st) {
        st.textContent =
          "Готово: " +
          fmtBytes(file.size) +
          " → " +
          fmtBytes(encoded.sizeBytes) +
          " (EXIF удалён).";
      }
      renderMediaQueue();
    } catch {
      if (st) st.textContent = "Не удалось обработать фото. Попробуйте другой файл.";
      if ($("photoFile")) $("photoFile").value = "";
      syncAllFileDrops();
    }
  };
  $("photoFile").onchange = (e) => processPhotoFile(e.target.files[0]);
  bindFileDropZone("photoDrop", processPhotoFile);

  const processAudioFile = async (file) => {
    const st = $("voiceStatus");
    if (st) st.textContent = "";
    if (!file) {
      syncAllFileDrops();
      return;
    }
    if (file.size === 0) {
      if (st) st.textContent = "Файл пустой. Выберите другой аудиофайл.";
      if ($("audioFile")) $("audioFile").value = "";
      syncAllFileDrops();
      return;
    }
    const normMime = resolveAudioMime(file.type, file.name);
    if (!allowedAudioMimes.has(normMime) || file.size > 750 * 1024) {
      if (st) st.textContent = "Выберите аудиофайл (WebM, OGG, M4A, MP3 или WAV) до 750 КБ.";
      if ($("audioFile")) $("audioFile").value = "";
      syncAllFileDrops();
      return;
    }
    try {
      const normalizedBlob =
        file.type === normMime ? file : file.slice(0, file.size, normMime);
      const dataUrl = await blobToDataUrl(normalizedBlob);
      pendingMedia.audio = {
        kind: "audio",
        filename: (file.name || "audio").slice(0, 60),
        mimeType: normMime,
        dataUrl,
        sizeBytes: file.size,
        originalSizeBytes: file.size,
        exifStripped: false,
        durationSec: null,
        transcript: "",
        transcriptMeta: "",
      };
      if (st) {
        st.textContent =
          "Аудиофайл добавлен (" +
          fmtBytes(file.size) +
          ")." +
          (sttReady ? " Нажмите «Расшифровать в текст» выше, чтобы перевести в текст." : "");
      }
      renderMediaQueue();
    } catch {
      if (st) st.textContent = "Не удалось прочитать аудиофайл.";
      if ($("audioFile")) $("audioFile").value = "";
      syncAllFileDrops();
    }
  };
  $("audioFile").onchange = (e) => processAudioFile(e.target.files[0]);
  bindFileDropZone("audioDrop", processAudioFile);

  const processVideoFile = (file) => {
    if ($("squareStatus") && file) $("squareStatus").textContent = "";
    attachPendingVideo(file);
  };
  $("file").onchange = (e) => processVideoFile(e.target.files[0]);
  bindFileDropZone("videoDrop", processVideoFile);
  if (pendingMedia.video && pendingMedia.video.file) {
    attachPendingVideo(pendingMedia.video.file, {
      isSquare: pendingMedia.video.isSquare,
      durationSec: pendingMedia.video.durationSec,
      posterDataUrl: pendingMedia.video.posterDataUrl,
    });
  }
}

function frame() {
  const video = $("preview").querySelector("video");
  if (video && video.error) return;
  if (!video || video.readyState < 2 || !video.videoWidth) {
    $("resultFile").textContent =
      "Запустите видео и остановите его на нужном кадре.";
    return;
  }
  try {
    video.pause();
    const encoded = encodeSourceToJpeg(video, video.videoWidth, video.videoHeight, 1280, 380 * 1024);
    const link = document.createElement("a");
    link.href = encoded.dataUrl;
    link.download = "nesterov-kadr.jpg";
    link.click();
    if (encoded.sizeBytes > 750 * 1024) {
      $("resultFile").textContent =
        "Кадр сохранён в загрузки (" +
        fmtBytes(encoded.sizeBytes) +
        "), но больше 750 КБ и не прикреплён к заявке.";
      return;
    }
    pendingMedia.video_frame = {
      kind: "video_frame",
      filename: "nesterov-kadr.jpg",
      mimeType: "image/jpeg",
      dataUrl: encoded.dataUrl,
      sizeBytes: encoded.sizeBytes,
      originalSizeBytes: null,
      exifStripped: true,
      durationSec: null,
    };
    renderMediaQueue();
    $("resultFile").textContent = apiReady
      ? "Кадр сохранён (" +
        fmtBytes(encoded.sizeBytes) +
        ") и добавлен во вложения вместе с видео."
      : "Кадр сохранён в загрузки браузера.";
  } catch {
    $("resultFile").textContent =
      "Не удалось сохранить кадр в этом браузере. Продолжите без кадра или сделайте снимок экрана.";
  }
}

async function copyText() {
  if (!draft.trim()) {
    $("notice").textContent = "Сначала опишите ситуацию.";
    $("draft").focus();
    return;
  }
  const note = $("notice");
  try {
    await navigator.clipboard.writeText(draft);
    note.textContent = "Текст скопирован.";
  } catch {
    if ($("draft")) $("draft").select();
    note.textContent = "Текст выделен. Выберите «Копировать» на устройстве.";
  }
}

function offline() {
  const markup = navigator.onLine
    ? ""
    : 'Нет сети. Черновик доступен. Телефон приёмной <a href="tel:+74014422235">+7 (40144) 2-22-35</a>';
  document.querySelectorAll(".net").forEach((el) => {
    el.hidden = !markup;
    el.innerHTML = markup;
  });
}
window.addEventListener("offline", offline);
window.addEventListener("online", offline);
offline();

const cards = (a) => a.map((v) => row(...v)).join("");

function list(q) {
  const docMatches = matchDocs(q, { partial: true }).sort((a, b) => Number(docs[b][0]) - Number(docs[a][0]));
  const refMatches = matchReferenceDocs(q, { partial: true });
  let html = "";
  if (docMatches.length) {
    html +=
      "<h3>Постановления</h3>" + docMatches.map(i =>
        row(...docCatalogEntry(i)) + pageExcerpt(documentsByNumber[docs[i][0]]?.[0], q)).join("");
  }
  if (refMatches.length) {
    html +=
      "<h3>Устав, бюджет и бланки</h3>" + refMatches.map(i => refDocRow(i, q)).join("");
  }
  return html;
}

function clearVideoUrl() {
  if (url) URL.revokeObjectURL(url);
  url = "";
}

let savedScroll = null;
function resizePanel() {
  if (!d?.open) return;
  const viewport = window.visualViewport;
  const normal = viewport && viewport.scale === 1;
  d.style.setProperty("--visible-height", (normal ? viewport.height : innerHeight) + "px");
  d.style.setProperty("--visible-top", (normal ? viewport.offsetTop : 0) + "px");
}
window.addEventListener("resize", resizePanel);
window.visualViewport?.addEventListener("resize", resizePanel);
window.visualViewport?.addEventListener("scroll", resizePanel);

function revealResults(el) {
  if (!el || typeof el.animate !== "function" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  el.getAnimations().forEach(animation => animation.cancel());
  el.animate([{ opacity: 0.55, transform: "translateY(5px)" },
              { opacity: 1, transform: "translateY(0)" }],
             { duration: 165, easing: "ease-out" });
}

if (d) {
  // Do not pass gestures on the backdrop through to the root scroller on iOS.
  d.addEventListener("touchmove", event => {
    if (event.target === d && event.touches.length === 1 && event.cancelable &&
        d.scrollHeight <= d.clientHeight) event.preventDefault();
  }, { passive: false });
  d.addEventListener("keydown", event => {
    if (event.key === "Escape" && !event.isComposing && event.target.id === "filter") {
      event.preventDefault();
      d.close();
    }
  });
  d.onclose = () => {
    if (!d.open) {
      const current = new URL(location.href);
      if (current.searchParams.has("section") || current.searchParams.has("document") || current.searchParams.has("department")) {
        current.searchParams.delete("department");
        current.searchParams.delete("section");
        current.searchParams.delete("document");
        history.replaceState(history.state, "", current.href);
      }
      if (savedScroll) {
        const { x, y, anchor, top } = savedScroll;
        savedScroll = null;
        root.classList.remove("panel-open");
        const delta = anchor?.isConnected ? anchor.getBoundingClientRect().top + window.scrollY - y - top : 0;
        if (scrollX !== x || Math.abs(scrollY - y - delta) > 0.5)
          window.scrollTo({ left: x, top: y + delta, behavior: "instant" });
      }
      clearVideoUrl();
      stopVoiceRecording(true);
      stopSquareRecording(true);
      stopLiveCommentsPoll();
      if (draftHintTimer !== null) {
        clearTimeout(draftHintTimer);
        draftHintTimer = null;
      }
      lastRouteHintSig = "";
      lastRouteAnnounceSig = "";
      box.replaceChildren();
      const trigger = lastDialogTrigger;
      lastDialogTrigger = null;
      // The close event can run after the user has already moved to another field.
      const active = document.activeElement;
      if (trigger?.isConnected && (!active || active === document.body || active === trigger)) {
        if (active !== trigger) trigger.focus({ preventScroll: true });
        if (trigger === $("query") && trigger.matches(":focus-visible"))
          trigger.scrollIntoView({ block: "nearest", behavior: "instant" });
      }
    }
  };
}

function show(t, content, isStory = false) {
  if (!d) return;
  if (!d.open) {
    const active = document.activeElement;
    // WebKit does not always focus a button when it is clicked. Set the native
    // dialog return target before opening it, including for keyboard shortcuts.
    if (!lastDialogTrigger?.isConnected)
      lastDialogTrigger = active && active !== document.body && active !== root ? active : null;
    if (lastDialogTrigger && active !== lastDialogTrigger)
      lastDialogTrigger.focus({ preventScroll: true });
  }
  clearVideoUrl();
  stopVoiceRecording(true);
  stopSquareRecording(true);
  stopLiveCommentsPoll();
  if (draftHintTimer !== null) {
    clearTimeout(draftHintTimer);
    draftHintTimer = null;
  }
  lastRouteHintSig = "";
  lastRouteAnnounceSig = "";
  d.classList.toggle("story-panel", isStory);
  $("title").textContent = t;
  box.innerHTML = content;
  // Give text-only scroll areas a keyboard stop. Interactive panels use their controls.
  if (box.querySelector("button, a[href], input, select, textarea, summary"))
    box.removeAttribute("tabindex");
  else box.tabIndex = 0;
  const intro = box.querySelector("#transferNotice, #term");
  if (intro) $("title").setAttribute("aria-describedby", intro.id);
  else $("title").removeAttribute("aria-describedby");
  if (!d.open) {
    const anchor = lastDialogTrigger?.closest("[data-go=place]");
    if (!savedScroll) {
      savedScroll = { x: scrollX, y: scrollY, anchor, top: anchor?.getBoundingClientRect().top };
      root.classList.add("panel-open");
    }
    d.showModal();
  }
  d.classList.toggle("search-panel", !!box.querySelector("#filter, #term, #dept, #placeFilter"));
  d.classList.toggle("live-panel", !!box.querySelector(".live-layout"));
  d.classList.toggle("has-chat", !!box.querySelector("#liveComments"));
  d.classList.toggle("report-panel", !!box.querySelector(".report-layout"));
  d.classList.toggle(
    "panel-wide",
    !!box.querySelector(".live-layout, .report-layout, .guide-layout, #filter, #term, #dept, #placeFilter"),
  );
  resizePanel();
  box.getAnimations().forEach(animation => animation.cancel());
  revealResults($("docsList") || $("phones") || box);
  d.scrollTop = 0;
  if (box) box.scrollTop = 0;
  $("title").focus({ preventScroll: true });
}

function selectPlace(i, closeModal = true) {
  loc = i;
  customPlace = null;
  try {
    localStorage.nestPlace = places[loc];
  } catch {}
  sync();
  if (closeModal && d && d.open) d.close();
}

function selectExtraPlace(i, closeModal = true) {
  if (!extraSettlements[i]) return;
  loc = 0;
  customPlace = i;
  try {
    localStorage.nestPlace = extraSettlements[i][0];
  } catch {}
  sync();
  if (closeModal && d && d.open) d.close();
}

function saveAccessFlags() {
  try {
    for (const key of accessFlags) {
      localStorage["nest" + key] = root.classList.contains(key) ? "1" : "0";
    }
    return true;
  } catch {
    return false;
  }
}

function access() {
  const active = (key) => root.classList.contains(key);
  const size = ["maxText", "xl", "big"].find(active) || "standard";
  const theme = ["dark", "contrast"].find(active) || "normal";
  const options = (name, current, list) =>
    list.map(([key, label]) =>
      '<label class="reading-choice"><input type="radio" name="' + name +
      '" value="' + key + '" data-go="' + key + '"' +
      (key === current ? " checked" : "") + '><span>' + label + "</span></label>"
    ).join("");
  const check = (key, label) =>
    '<label class="reading-check"><input type="checkbox" name="' + key +
    '" data-go="' + key + '"' + (active(key) ? " checked" : "") +
    '><span>' + label + "</span></label>";

  show(
    "Доступность",
    '<form id="reading" class="reading-settings">' +
      '<fieldset><legend>Размер текста</legend><div class="reading-sizes">' +
      options("scale", size, [["standard", "100%"], ["big", "135%"], ["xl", "165%"], ["maxText", "200%"]]) +
      '</div></fieldset><fieldset><legend>Цвета</legend><div class="reading-themes">' +
      options("theme", theme, [["normal", "Как на сайте"], ["contrast", "Чёрный на белом"], ["dark", "Белый на чёрном"]]) +
      "</div></fieldset>" +
      check("spaced", "Увеличить интервалы") +
      check("noimg", "Скрыть фотографии") +
      '<p class="note" id="readingStatus" role="status">Изменения сразу видны на экране и сохраняются в этом браузере.</p>' +
      '<div class="reading-actions"><button type="button" class="primary" data-go="close">Готово</button>' +
      '<button type="button" class="secondary" data-go="resetAccess">Сбросить настройки</button></div></form>',
  );
  const form = $("reading");
  form.onchange = () => {
    const values = new FormData(form);
    const scale = values.get("scale");
    root.classList.toggle("big", scale !== "standard");
    root.classList.toggle("xl", scale === "xl" || scale === "maxText");
    root.classList.toggle("maxText", scale === "maxText");
    for (const key of ["dark", "contrast"]) root.classList.toggle(key, values.get("theme") === key);
    for (const key of ["noimg", "spaced"]) root.classList.toggle(key, values.has(key));
    updateReading(false);
  };
}

function updateReading(reset) {
  const form = $("reading");
  if (!form) return;
  if (reset) {
    root.classList.remove(...accessFlags);
    form.elements.scale.value = "standard";
    form.elements.theme.value = "normal";
    form.elements.noimg.checked = form.elements.spaced.checked = false;
  }
  const saved = saveAccessFlags();
  $("readingStatus").textContent = (reset ? "Настройки сброшены. " : "") +
    (saved ? "Изменения сразу видны на экране и сохраняются в этом браузере." :
      "Хранилище отключено. Настройки действуют до обновления страницы.");
  sync();
  const target = reset ? form.querySelector('[value="standard"]') : document.activeElement;
  if (reset) target.focus({ preventScroll: true });
  if (form.contains(target)) (target.closest("label") || target).scrollIntoView({ block: "nearest" });
}

const staffTopics = [
  ["light", "Уличное освещение", 1],
  ["road", "Дороги и тротуары", 1],
  ["uk", "Управляющие компании и ЖКХ (№ 1526)", 1],
  ["gkh", "ЖКХ и содержание жилья", 1],
  ["land", "Земельные отношения", 2],
  ["edu", "Образование", 5],
  ["social", "Социальная защита и льготы", 4],
  ["arch", "Архитектура, строительство и газификация", 6],
  ["culture", "Культура, молодёжная политика и туризм", 3],
  ["archive", "Архивные справки", 7],
  ["zags", "ЗАГС", 8],
  ["other", "Уточнить в приёмной администрации", 0],
];

const deptDefaultTopicId = {
  0: "other",
  1: "gkh",
  2: "land",
  3: "culture",
  4: "social",
  5: "edu",
  6: "arch",
  7: "archive",
  8: "zags",
};

function getStaffTopic(topicId) {
  return (
    staffTopics.find((t) => t[0] === topicId) ||
    staffTopics[staffTopics.length - 1]
  );
}

const staffState = {
  sourcePhrase: "",
  topicId: null,
  mergeStatus: "pending",
  history: [],
};

function isLightingQuery(parsed) {
  const { rawNorm, rawWords } = parsed;
  return (
    hasAnyStem(rawWords, ["фонар", "освещ"]) ||
    /не\s+горит\s+(фонар|свет|ламп)/.test(rawNorm) ||
    /нет\s+света\s+(на\s+улиц|у\s+останов|во\s+двор)/.test(rawNorm) ||
    /(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))[а-я]*.*темн[а-я]*/.test(
      rawNorm,
    ) ||
    /темн[а-я]*.*(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))/.test(
      rawNorm,
    )
  );
}

function predictWithLocalRouter(text) {
  if (typeof window === "undefined") return null;
  let pred = null;
  try {
    pred = window.NesterovRouter?.predict?.(String(text ?? "")) ?? null;
  } catch {
    return null;
  }
  if (!pred || typeof pred !== "object") return null;
  const { departmentId, score } = pred;
  if (
    !Number.isInteger(departmentId) ||
    departmentId < 1 ||
    departmentId > 8 ||
    !departments[departmentId]
  ) {
    return null;
  }
  if (
    typeof score !== "number" ||
    !Number.isFinite(score) ||
    score < 0 ||
    score > 1
  ) {
    return null;
  }
  const fallbackTopic = getStaffTopic(
    deptDefaultTopicId[departmentId] || "other",
  )[1];
  const topic =
    typeof pred.topic === "string" && pred.topic.trim()
      ? pred.topic.trim()
      : fallbackTopic;
  const reason =
    typeof pred.reason === "string" && pred.reason.trim()
      ? pred.reason.trim()
      : "Подобрано по похожему обращению. Отдел может уточнить сотрудник.";
  const example = typeof pred.example === "string" ? pred.example.trim() : "";
  return { departmentId, topic, reason, example };
}

function classifyForStaff(text) {
  const parsed = parseQuery(text);
  const removed = parsed.removedLandmarks;
  const landmarkNote =
    removed.length > 0
      ? " Отделён ориентир: «" + removed.join("», «") + "»."
      : "";

  const makeRuleResult = (topicId, reason) => {
    const topic = getStaffTopic(topicId);
    return {
      topicId: topic[0],
      departmentId: topic[2],
      topicLabel: topic[1],
      reason: reason + landmarkNote,
      example: "",
      source: "rule",
      removedLandmarks: removed,
    };
  };

  if (parsed.rawNorm) {
    if (docRulesByNum[1526] && docRulesByNum[1526](parsed)) {
      return makeRuleResult(
        "uk",
        "Тема УК и многоквартирных домов (постановление № 1526).",
      );
    }
    if (isLightingQuery(parsed)) {
      return makeRuleResult(
        "light",
        "Тема уличного освещения — отдел ЖКХ.",
      );
    }
    if (parsed.roadOrLight) {
      return makeRuleResult(
        "road",
        "Дорожная тема — отдел ЖКХ и дорожного хозяйства.",
      );
    }
    if (deptRules[2] && deptRules[2](parsed)) {
      return makeRuleResult(
        "land",
        "Земельные вопросы — отдел земельных отношений (каб. 3).",
      );
    }
    if (deptRules[5] && deptRules[5](parsed)) {
      return makeRuleResult(
        "edu",
        "Вопросы образования — управление образования.",
      );
    }
    if (deptRules[4] && deptRules[4](parsed)) {
      return makeRuleResult(
        "social",
        "Социальная поддержка — управление соцзащиты.",
      );
    }
    if (deptRules[6] && deptRules[6](parsed)) {
      return makeRuleResult(
        "arch",
        "Строительство и газификация — отдел архитектуры и газификации.",
      );
    }
    if (deptRules[3] && deptRules[3](parsed)) {
      return makeRuleResult(
        "culture",
        "Культура и туризм — управление по культуре и туризму.",
      );
    }
    if (deptRules[7] && deptRules[7](parsed)) {
      return makeRuleResult(
        "archive",
        "Архивные запросы — архивный отдел.",
      );
    }
    if (deptRules[8] && deptRules[8](parsed)) {
      return makeRuleResult(
        "zags",
        "Регистрация актов гражданского состояния — отдел ЗАГС.",
      );
    }
    if (deptRules[1] && deptRules[1](parsed)) {
      return makeRuleResult(
        "gkh",
        "Вопросы ЖКХ и ремонта — отдел ЖКХ.",
      );
    }

    const pred = predictWithLocalRouter(text);
    if (pred) {
      const matchedTopic = staffTopics.find(
        (t) =>
          t[2] === pred.departmentId &&
          t[1].toLowerCase() === pred.topic.toLowerCase(),
      );
      const topicId = matchedTopic
        ? matchedTopic[0]
        : deptDefaultTopicId[pred.departmentId] || "other";
      return {
        topicId,
        departmentId: pred.departmentId,
        topicLabel: pred.topic,
        reason: pred.reason + landmarkNote,
        example: pred.example,
        source: "model",
        removedLandmarks: removed,
      };
    }
  }

  const other = getStaffTopic("other");
  return {
    topicId: other[0],
    departmentId: other[2],
    topicLabel: other[1],
    reason:
      "Точного совпадения нет — потребуется проверка в приёмной." +
      landmarkNote,
    example: "",
    source: "fallback",
    removedLandmarks: removed,
  };
}

function staffDemo(statusMsg = "") {
  const fromDraft = Boolean(draft.trim());
  const phrase = fromDraft
    ? draft.trim()
    : "В Краснолесье у остановки третий вечер темно";
  const auto = classifyForStaff(phrase);
  const sourceKey = [
    phrase,
    auto.source,
    auto.departmentId,
    auto.topicId,
    auto.topicLabel,
  ].join("\u001f");
  if (staffState.sourcePhrase !== sourceKey) {
    staffState.sourcePhrase = sourceKey;
    staffState.topicId = auto.topicId;
    staffState.mergeStatus = "pending";
    const autoTopic = getStaffTopic(auto.topicId);
    const suggestedLabel = auto.topicLabel || autoTopic[1];
    staffState.history = [
      "Карточка подготовлена (" +
        (fromDraft ? "из черновика" : "пример") +
        "). Предложена тема «" +
        suggestedLabel +
        "»" +
        (auto.source === "model" ? " (подсказка)" : "") +
        ".",
    ];
  }
  const activeTopic = getStaffTopic(staffState.topicId);
  const dept = departments[activeTopic[2]] || departments[0];
  const basisTitle =
    auto.source === "model"
      ? "Предложенный отдел (подсказка)"
      : "Предложенный отдел";
  const modelTopicNote =
    auto.source === "model" &&
    auto.topicLabel &&
    auto.topicLabel.toLowerCase() !== activeTopic[1].toLowerCase()
      ? '<br><span class="route-model-topic">Тема: «' +
        escapeHtml(auto.topicLabel) +
        "».</span>"
      : "";
  const placeLabel = fromDraft
    ? customPlace !== null
      ? "п. " + currentPlaceName()
      : loc
        ? places[loc]
        : "Населённый пункт не указан"
    : "п. Краснолесье (учебный пример)";
  const mergeText =
    staffState.mergeStatus === "linked"
      ? "Связано с учебной заявкой #УЧ-14 (общая выездная работа)."
      : staffState.mergeStatus === "separate"
        ? "Оставлено отдельной заявкой для самостоятельной отработки."
        : "Ожидает решения сотрудника: связать с похожей заявкой или вести отдельно.";

  show(
    "Карточка для сотрудника",
    '<div class="info"><b>Учебный пример</b><br>Проверьте предложенный отдел и при необходимости измените тему. Данные не отправляются и не сохраняются после обновления страницы.</div>' +
      "<h3>Входящее сообщение</h3>" +
      "<p><b>Текст:</b> «" +
      escapeHtml(phrase) +
      "»</p>" +
      '<p class="note">Населённый пункт: ' +
      escapeHtml(placeLabel) +
      " · Видео можно приложить к учебной заявке. Содержание автоматически не анализируется.</p>" +
      '<div class="info' +
      (auto.source === "model" ? " is-model" : "") +
      '"><b>' +
      basisTitle +
      "</b><br>" +
      escapeHtml(auto.reason) +
      modelTopicNote +
      renderModelWhyDetails(auto) +
      "</div>" +
      '<label for="staffTopic">Тема обращения</label>' +
      '<div class="staff-picker"><select id="staffTopic">' +
      staffTopics
        .map(
          ([id, label]) =>
            '<option value="' +
            escapeHtml(id) +
            '"' +
            (id === activeTopic[0] ? " selected" : "") +
            ">" +
            escapeHtml(label) +
            "</option>",
        )
        .join("") +
      "</select>" +
      '<span aria-hidden="true">' + escapeHtml(activeTopic[1]) + "</span></div>" +
      contact(dept) +
      "<h3>Похожая заявка</h3>" +
      '<p class="note">Заявка #УЧ-14 · п. Краснолесье · Нет освещения у остановки (14 декабря). ' +
      escapeHtml(mergeText) +
      "</p>" +
      '<div class="staff-actions">' +
      '<button type="button" data-go="staffLink" aria-pressed="' +
      String(staffState.mergeStatus === "linked") +
      '">Связать с #УЧ-14</button>' +
      '<button type="button" data-go="staffSplit" aria-pressed="' +
      String(staffState.mergeStatus === "separate") +
      '">Оставить раздельной</button>' +
      "</div>" +
      '<p id="staffStatus" class="sub" role="status"></p>' +
      "<h3>История изменений</h3>" +
      '<ul class="staff-log">' +
      staffState.history
        .map((item) => "<li>" + escapeHtml(item) + "</li>")
        .join("") +
      "</ul>" +
      cards([
        ["report", "Вернуться к обращению"],
        ["about", "О прототипе"],
      ]) +
      '<button type="button" class="secondary" data-go="close">Закрыть</button>',
  );
  if (statusMsg) $("staffStatus").textContent = statusMsg;
  $("staffTopic").onchange = (e) => {
    const nextTopic = getStaffTopic(e.target.value);
    staffState.topicId = nextTopic[0];
    staffState.history.push(
      "Сотрудник изменил тему на «" +
        nextTopic[1] +
        "» → " +
        (departments[nextTopic[2]] ? departments[nextTopic[2]][0] : "") +
        ".",
    );
    staffDemo("Тема обновлена: «" + nextTopic[1] + "».");
    if ($("staffTopic")) $("staffTopic").focus();
  };
}

const publications = [
  [
    "56185",
    "11 декабря 2026",
    "Извещение",
    "Аренда участка на Шоссейной улице в Уварове",
    "Администрация сообщила о предстоящей передаче в аренду участка для личного подсобного хозяйства. Площадь — 3 011 м², кадастровый номер 39:08:290001:176. Срок и порядок подачи заявлений указаны в извещении.",
    "аренд уваров земел заявлен участ",
  ],
  [
    "56175",
    "10 декабря 2026",
    "Леса",
    "В области усилили охрану хвойных деревьев перед праздниками",
    "Лесничества проводят рейды перед Новым годом и во время январских каникул. Администрация напоминает о запрете самовольной рубки хвойных деревьев.",
    "лес елк ель хвойн сосн дерев рубк новогод",
  ],
  [
    "56162",
    "9 декабря 2026",
    "Росреестр",
    "Как проверить границы земельного участка",
    "Областное управление Росреестра объясняет, какие сведения о границах участка хранятся в ЕГРН и что проверить перед оформлением документов.",
    "росреестр участ границ земел егрн межев",
  ],
  [
    "56032",
    "4 декабря 2026",
    "Кадастр",
    "Обновлена кадастровая стоимость земельных участков",
    "Правительство области утвердило результаты кадастровой оценки земли. В публикации указано, куда направить заявление, если в расчёте обнаружилась ошибка.",
    "кадастр оценк стоимост земел участ ошибк",
  ],
  [
    "55975",
    "2 декабря 2026",
    "ЖКХ",
    "Какие организации могут управлять многоквартирными домами",
    "Администрация опубликовала постановление № 1526 от 1 декабря. В приложении приведены две организации и их реквизиты.",
    "1526 жкх многоквартирн",
  ],
  [
    "55940",
    "30 ноября 2026",
    "Транспорт",
    "Реестр общедоступных парковок муниципального округа",
    "На сайте администрации опубликован реестр парковок общего пользования за 2026 год. Таблицу можно скачать на странице публикации.",
    "парков стоянк транспорт",
  ],
  [
    "56157",
    "9 декабря 2026",
    "Извещение",
    "Участки в Нестерове и Вознесенском",
    "На Северной улице в Нестерове предусмотрен участок под строительство дома, в Молодёжном переулке посёлка Вознесенское — участки для личного подсобного хозяйства. Срок подачи уточняйте в отделе земельных отношений.",
    "56157 северн вознесенск молодежн лпх ижс аукцион извещен заявлен участк",
  ],
  [
    "56119",
    "7 декабря 2026",
    "Торги",
    "Аукцион по аренде участка на Январской улице",
    "На 14 января 2027 года назначены электронные торги за право аренды участка площадью 1 200 м² в Нестерове. Кадастровый номер 39:08:010003:247. Срок аренды — 20 лет.",
    "56119 торг аукцион аренд январск нестеров 39:08:010003:247",
  ],
  [
    "55947",
    "27 ноября 2026",
    "Благоустройство",
    "Изменения в программе благоустройства на 2025–2028 годы",
    "Администрация утвердила изменения в программе формирования комфортной городской среды на 2025–2028 годы. В перечне общественных территорий есть парк «Молодёжный».",
    "55947 благоустрой программ сред парк молодежн 1495",
  ],
  [
    "55956",
    "27 ноября 2026",
    "Финансы",
    "Утверждена программа «Эффективные финансы» на 2027–2029 годы",
    "Постановление администрации № 1493 принято 26 ноября 2026 года.",
    "55956 финанс эффективн программ 1493 2027 2029",
  ],
  [
    "55840",
    "23 ноября 2026",
    "Общественные слушания",
    "Проект бюджета муниципального округа на 2027 год",
    "Администрация опубликовала оповещение о публичных слушаниях по проекту бюджета на 2027 год и плановый период 2028 и 2029 годов.",
    "55840 бюджет слушан публичн проект 2027 2028 2029 оповещен",
  ],
];
const CANONICAL_PUBLICATION_IDS = publications.map((p) => String(p[0]));
const ruMonthsGenitive = {
  января: 1,
  февраля: 2,
  марта: 3,
  апреля: 4,
  мая: 5,
  июня: 6,
  июля: 7,
  августа: 8,
  сентября: 9,
  октября: 10,
  ноября: 11,
  декабря: 12,
};
function parseDisplayDateMs(raw) {
  const s = String(raw ?? "").trim().toLowerCase();
  if (/^\d{4}-\d{2}-\d{2}$/.test(s)) return Date.parse(s + "T00:00:00Z") || 0;
  const m = s.match(/^(\d{1,2})\s+([а-яё]+)\s+(\d{4})$/);
  if (!m) return 0;
  const mo = ruMonthsGenitive[m[2]];
  return mo ? Date.UTC(Number(m[3]), mo - 1, Number(m[1])) : 0;
}
function sortedPublicationIndices() {
  return publications
    .map((item, idx) =>
      item
        ? {
            idx,
            ts: parseDisplayDateMs(item[1]),
            idNum: /^\d+$/.test(String(item[0] ?? "")) ? Number(item[0]) : 0,
          }
        : null,
    )
    .filter(Boolean)
    .sort((a, b) => b.ts - a.ts || b.idNum - a.idNum || a.idx - b.idx)
    .map((x) => x.idx);
}
function findPublicationIndexById(postId) {
  if (postId === null || postId === undefined || postId === "") return -1;
  const target = String(postId);
  return publications.findIndex((p) => p && String(p[0]) === target);
}
const publicationDeadlines = {
  56185: {
    until: "2027-01-12",
    label: "Приём заявлений: 14 декабря 2026 — 12 января 2027",
  },
};

function publicationValidityNote(postId) {
  const key = String(postId ?? "");
  const info = Object.hasOwn(publicationDeadlines, key)
    ? publicationDeadlines[key]
    : null;
  if (!info) return "";
  const nowIso = new Date().toISOString().slice(0, 10);
  const expired = nowIso > info.until;
  return (
    '<div class="info"><b>' +
    (expired ? "Срок приёма истёк" : "Срок приёма") +
    "</b><br>" +
    escapeHtml(info.label) +
    "." +
    "</div>"
  );
}

const documentsByNumber = {
  1493: ["files/1493.pdf", "5,1 МБ", "12 страниц", "27 ноября 2026"],
  1408: ["files/1408.pdf", "873 КБ", "2 страницы", "17 ноября 2026"],
  1407: ["files/1407.pdf", "3,4 МБ", "9 страниц", "14 ноября 2026"],
  1224: ["files/1224.pdf", "559 КБ", "1 страница", "14 октября 2026"],
  1003: ["files/1003.pdf", "1,1 МБ", "2 страницы", "29 августа 2026"],
  170: ["files/170.pdf", "2,8 МБ", "6 страниц", "3 марта 2026"],
  1526: ["files/1526-1.pdf", "852 КБ", "2 страницы", "2 декабря 2026"],
  1495: ["files/1495.pdf", "1,7 МБ", "5 страниц", "28 ноября 2026"],
  1441: ["files/1441.pdf", "3,8 МБ", "8 страниц", "19 ноября 2026"],
};
function downloadDocument(num) {
  const key = String(num ?? "");
  const entry = Object.hasOwn(documentsByNumber, key)
    ? documentsByNumber[key]
    : null;
  if (!entry) return "";
  const [src, size, pages, publicationDate] = entry;
  const safeNum = key.replace(/[^0-9A-Za-z_-]/g, "") || "doc";
  return (
    '<p class="note">Опубликовано ' + escapeHtml(publicationDate) + '</p>' +
    renderPdfLink(src, size, pages, "postanovlenie-" + safeNum + ".pdf")
  );
}
const publicationRulesById = {
  56185: (norm, words, parsed) =>
    !parsed.roadOrLight &&
    (hasAnyStem(words, ["уваров", "шоссейн", "подсобн"]) ||
      hasAnyExact(words, ["56185", "лпх"]) ||
      /39:08:290001:176/.test(norm) ||
      (hasAnyStem(words, ["аренд"]) &&
        hasAnyStem(words, ["участ", "земел", "земл"]))),
  56175: (norm, words) =>
    hasAnyExact(words, ["56175"]) ||
    hasAnyStem(words, ["хвойн", "елк", "сосн", "леснич", "вырубк"]) ||
    words.some((w) => /^(ель|ели|елей|рубк[а-я]*)$/.test(w)) ||
    (hasAnyStem(words, ["новогод"]) && hasAnyStem(words, ["дерев", "лес"])),
  56162: (norm, words, parsed) =>
    !parsed.roadOrLight &&
    (hasAnyExact(words, ["56162"]) ||
      hasAnyStem(words, ["росреестр", "егрн", "межев"]) ||
      (hasAnyStem(words, ["границ"]) &&
        hasAnyStem(words, ["участ", "земел", "земл"]))),
  56032: (norm, words) =>
    hasAnyExact(words, ["56032"]) || hasAnyStem(words, ["кадастр"]),
  55975: (norm, words, parsed) =>
    hasAnyExact(words, ["55975"]) || docRulesByNum[1526](parsed),
  55940: (norm, words) =>
    hasAnyExact(words, ["55940"]) || hasAnyStem(words, ["парков", "стоянк"]),
  56157: (norm, words, parsed) =>
    !parsed.roadOrLight &&
    (hasAnyExact(words, ["56157", "лпх", "ижс"]) ||
      hasAnyStem(words, ["вознесенск", "подсобн", "аукцион"]) ||
      /северн[а-я]*\s+улиц/.test(norm) ||
      /молодежн[а-я]*\s+переул/.test(norm) ||
      (hasAnyStem(words, ["северн"]) && hasAnyStem(words, ["участ", "земел"]))),
  56119: (norm, words, parsed) =>
    !parsed.roadOrLight &&
    (hasAnyExact(words, ["56119"]) ||
      /39:08:010003:247/.test(norm) ||
      hasAnyStem(words, ["январск", "аукцион", "торг"]) ||
      (hasAnyStem(words, ["аренд"]) &&
        hasAnyStem(words, ["участ", "земел", "земл"]))),
  55947: (norm, words, parsed) =>
    hasAnyExact(words, ["55947"]) || docRulesByNum[1495](parsed),
  55956: (norm, words) =>
    hasAnyExact(words, ["55956", "1493"]) ||
    /эффективн[а-я]*\s+финанс/.test(norm) ||
    hasAnyStem(words, ["финанс"]),
  55840: (norm, words) =>
    hasAnyExact(words, ["55840"]) ||
    hasAnyStem(words, ["бюджет", "слушан"]) ||
    /публичн[а-я]*\s+слушан/.test(norm),
};

function matchPublications(q, excludeDoc0, excludeDoc1 = false) {
  const parsed = parseQuery(q);
  if (!parsed.rawNorm) return [];
  const res = [];
  sortedPublicationIndices().forEach((i) => {
    const post = publications[i];
    if (!post) return;
    const postId = String(post[0] ?? "");
    if (postId === "55975" && excludeDoc0 && !hasAnyExact(parsed.topicWords, ["55975"])) return;
    if (postId === "55947" && excludeDoc1 && !hasAnyExact(parsed.topicWords, ["55947"])) return;
    if (parsed.rawNorm.length >= 4 && normalizeText(post[3] + " " + post[4]).includes(parsed.rawNorm)) {
      res.push([post, i]);
      return;
    }
    if (Object.hasOwn(publicationRulesById, postId)) {
      if (publicationRulesById[postId](parsed.topicNorm, parsed.topicWords, parsed)) {
        res.push([post, i]);
      }
      return;
    }
    const kw = tokenize(post[5] || "");
    const titleWords = tokenize(post[3] || "");
    if (
      parsed.topicWords.some(
        (w) =>
          w.length >= 3 &&
          (kw.some((k) => k.length >= 3 && w.startsWith(k)) ||
            titleWords.some((tw) => tw.length >= 4 && tw.startsWith(w.slice(0, 4)))),
      )
    ) {
      res.push([post, i]);
    }
  });
  return res;
}

function newsRow(item, index) {
  return row(
    "story" + index,
    String(item[3] ?? ""),
    String(item[1] ?? "") + " · " + String(item[2] ?? ""),
  );
}
function go(k, photoIndex, docNum = "") {
  if (/^department\d+$/.test(k)) return showDepartment(k.slice(10));
  if (/^story[0-9]+$/.test(k)) {
    const item = publications[Number(k.slice(5))];
    if (!item) return;
    const [post, date, category, title, summary] = item;
    return show(
      String(title ?? ""),
      '<p class="sub">' +
        escapeHtml(date) +
        " · " +
        escapeHtml(category) +
        "</p><p>" +
        escapeHtml(summary) +
        "</p>" +
        publicationValidityNote(post) +
        (post === "55975"
          ? row(
              docGoKeyByNum("1526"),
              "Постановление № 1526",
              "Карточка и PDF",
              "right",
              "1526",
            )
          : "") +
        (post === "55947"
          ? row(
              docGoKeyByNum("1495"),
              "Постановление № 1495",
              "Карточка и PDF",
              "right",
              "1495",
            )
          : "") +
        (post === "56157"
          ? row(
              "ref2",
              "Заявление об участии в земельном аукционе",
              "Бланк PDF · 1 стр. · заполняется вне портала",
            )
          : "") +
        row("news", "Все новости и извещения"),
      true,
    );
  }

  if (/^guideXloc[0-9]+$/.test(k)) {
    selectExtraPlace(Number(k.slice(9)), false);
    return go("visit");
  }
  if (/^xloc[0-9]+$/.test(k)) return selectExtraPlace(Number(k.slice(4)));
  if (/^guideLoc[0-5]$/.test(k)) {
    selectPlace(Number(k.slice(-1)), false);
    return go("visit");
  }
  if (k.startsWith("loc")) return selectPlace(Number(k.slice(3)));
  if (k.match(/^ref[0-9]+$/)) {
    const item = referenceDocs[Number(k.slice(3))];
    if (!item) return;
    const relIdx = item.relatedPostId
      ? findPublicationIndexById(item.relatedPostId)
      : -1;
    return show(
      item.title,
      '<p class="sub">' +
        escapeHtml(item.subtitle) +
        '</p><div class="info"><b>Кратко</b><br>' +
        escapeHtml(item.summary) +
        (item.limit ? "<br><small>" + escapeHtml(item.limit) + "</small>" : "") +
        "</div>" +
        renderPdfLink(item.pdfPath, item.size, item.pages, item.downloadName) +
        (relIdx >= 0 && publications[relIdx]
          ? newsRow(publications[relIdx], relIdx)
          : "") +
        (item.departmentId !== undefined && departments[item.departmentId]
          ? contact(departments[item.departmentId])
          : "") +
        cards([["docs", "Все документы"], people]),
    );
  }
  if (/^doc(?::.+|\d+)$/.test(k)) {
    const index = resolveDocByTarget(k.slice(3), docNum);
    if (index < 0) return;
    const [num, t, date, txt, link] = docs[index];
    const numKey = String(num ?? "");
    const ev = Object.hasOwn(docEvidence, numKey) ? docEvidence[numKey] : null;
    const linkedDept = getDocDept(numKey);
    return show(
      "Постановление № " + numKey,
      '<p class="sub">' +
        escapeHtml(date) +
        "</p><h3>" +
        escapeHtml(t) +
        '</h3><div class="info"><b>Кратко</b><br>' +
        escapeHtml(txt) +
        (ev ? "<br><small>" + escapeHtml(ev.limit) + "</small>" : "") +
        "</div>" +
        downloadDocument(numKey) +
        (linkedDept ? contact(linkedDept) : "") +
        cards([
          people,
          [
            "reportFromDoc" + index,
            "Написать обращение по постановлению № " + numKey,
            "Откроет черновик без отправки",
            "right",
            numKey,
          ],
          ["docs", "Все документы"],
        ]),
    );
  }
  if (/^reportFromDoc(?::.+|\d+)$/.test(k)) {
    const index = resolveDocByTarget(k.slice(13), docNum);
    if (index < 0) return;
    const [num, title, date] = docs[index];
    const numKey = String(num ?? "");
    const template = Object.hasOwn(docDraftTemplates, numKey)
      ? docDraftTemplates[numKey]
      : "Прошу разъяснить положения постановления № " +
        numKey +
        " от " +
        date +
        " года («" +
        title +
        "»).";
    return reportForm(template);
  }
  switch (k) {
    case "close":
      return d && d.close();
    case "resetAccess":
      return updateReading(true);
    case "access":
      return access();
    case "staff":
      return staffDemo();
    case "staffLink":
      staffState.mergeStatus = "linked";
      staffState.history.push(
        "Сотрудник связал обращение с учебной заявкой #УЧ-14 для общей работы.",
      );
      return staffDemo("Заявки связаны (#УЧ-14). Решение записано в историю.");
    case "staffSplit":
      staffState.mergeStatus = "separate";
      staffState.history.push(
        "Сотрудник оставил обращение раздельной заявкой.",
      );
      return staffDemo("Обращение оставлено отдельным. Решение записано в историю.");
    case "guidePlace":
    case "place": {
      const fromGuide = k === "guidePlace";
      const renderPlaceRows = (filterText) => {
        const qNorm = normalizeText(filterText);
        if (!qNorm) {
          return (
            places
              .map((x, i) =>
                row(
                  (fromGuide ? "guideLoc" : "loc") + i,
                  localityLabel(x),
                  customPlace === null && loc === i ? "Выбрано" : "",
                  customPlace === null && loc === i ? "check" : "right",
                ),
              )
              .join("") +
            (customPlace !== null
              ? row(
                  (fromGuide ? "guideXloc" : "xloc") + customPlace,
                  "п. " + extraSettlements[customPlace][0],
                  "Выбрано · " +
                    territorialDivisions[extraSettlements[customPlace][1]][0],
                  "check",
                )
              : "")
          );
        }
        const outRows = [];
        places.forEach((x, i) => {
          if (normalizeText(x).includes(qNorm)) {
            outRows.push(
              row(
                (fromGuide ? "guideLoc" : "loc") + i,
                x,
                customPlace === null && loc === i ? "Выбрано" : "Быстрый выбор",
                customPlace === null && loc === i ? "check" : "right",
              ),
            );
          }
        });
        extraSettlements.forEach(([name, divIdx], idx) => {
          const divName = territorialDivisions[divIdx][0];
          if (
            normalizeText(name).includes(qNorm) ||
            normalizeText(divName).includes(qNorm)
          ) {
            outRows.push(
              row(
                (fromGuide ? "guideXloc" : "xloc") + idx,
                "п. " + name,
                (customPlace === idx ? "Выбрано · " : "") + divName,
                customPlace === idx ? "check" : "right",
              ),
            );
          }
        });
        return outRows.join("");
      };
      show(
        "Населённый пункт",
        "<p>Выбранный населённый пункт появится в обращении и вопросе к эфиру. На главной изменятся гид и местные контакты.</p>" +
          '<label for="placeFilter">Найти посёлок или теротдел</label>' +
          '<input id="placeFilter" type="search" placeholder="Например, Уварово или Пригородное">' +
          '<p id="placeStatus" class="sub" role="status"></p>' +
          '<div id="placeList">' +
          renderPlaceRows("") +
          "</div>" +
          '<details class="source-check"><summary>Другие населённые пункты</summary>' +
          territorialDivisions
            .map(([divName, , address, , phoneDisp], divIdx) => {
              const items = extraSettlements
                .map((item, idx) => [item[0], item[1], idx])
                .filter((item) => item[1] === divIdx);
              return (
                '<p class="note" style="padding:8px 14px 0"><b>' +
                escapeHtml(divName) +
                "</b>" +
                (phoneDisp || address
                  ? "<br><small>" +
                    escapeHtml([address, phoneDisp].filter(Boolean).join(" · ")) +
                    "</small>"
                  : "") +
                "</p>" +
                items
                  .map(([name, , idx]) =>
                    row(
                      (fromGuide ? "guideXloc" : "xloc") + idx,
                      "п. " + name,
                      customPlace === idx ? "Выбрано" : divName,
                      customPlace === idx ? "check" : "right",
                    ),
                  )
                  .join("")
              );
            })
            .join("") +
          "</details>",
      );
      $("placeFilter").oninput = (e) => {
        const val = e.target.value.trim();
        const html = renderPlaceRows(val);
        $("placeList").innerHTML =
          html ||
          "<p>Такого населённого пункта в перечне муниципального округа не найдено. Выберите «Все населённые пункты».</p>";
        const count = $("placeList").querySelectorAll("button.row").length;
        $("placeStatus").textContent = val
          ? count
            ? "Найдено населённых пунктов: " + count
            : "Совпадений не найдено."
          : "";
      };
      return;
    }
    case "news":
      return show(
        "Новости и извещения",
        '<p class="sub">Публикации администрации</p>' +
          sortedPublicationIndices()
            .map((idx) => newsRow(publications[idx], idx))
            .join(""),
      );
    case "symbols":
      return show(
        "Символика",
        '<div class="symbols"><figure><img src="assets/crest.jpg" alt="Герб Нестеровского муниципального округа"><figcaption>Нестеровский муниципальный округ</figcaption></figure><figure><img src="assets/flag.svg" alt="Белая, синяя и красная горизонтальные полосы"><figcaption>Государственный флаг Российской Федерации</figcaption></figure></div>',
      );
    case "reception":
      return show(
        "График личного приёма",
        '<div class="info"><b>Глава администрации — Родин Алексей Владимирович</b><br>Каждый первый и третий вторник месяца с 14:00.<br>Адрес: 238010, Калининградская область, г. Нестеров, ул. Черняховского, д. 20.</div>' +
          '<section class="dept"><h3>Предварительная запись на приём</h3>' +
          '<p class="note">Запись ведёт специалист-консультант общего отдела Федянина В. А.<br>Приёмная: +7 (40144) 2-22-35 · факс: +7 (40144) 2-22-55<br>Эл. почта: <a href="mailto:admnesterov@gov39.ru">admnesterov@gov39.ru</a></p>' +
          '<a href="tel:+74014421235" aria-label="Позвонить для записи на приём, +7 (40144) 2-12-35">' +
          svg("phone") +
          "+7 (40144) 2-12-35</a></section>" +
          "<h3>Часы приёма отдельных подразделений</h3>" +
          '<ul class="walk-list">' +
          "<li><b>Отдел земельных отношений</b><small>ул. Черняховского, 20, каб. 3 · пн–пт 8:00–17:00 (обед 13:00–14:00); по арендной плате — вторник 8:00–17:00</small></li>" +
          "<li><b>Управление социальной защиты населения</b><small>ул. Черняховского, 11 · пн–пт 8:00–17:00, приём граждан 8:00–16:00 (обед 13:00–14:00)</small></li>" +
          "<li><b>Отдел ЗАГС</b><small>ул. Октябрьская, 7 · вт–сб 9:00–18:00 (обед 13:00–14:00), приём граждан: вт–ср 9:00–17:30, пт 9:00–13:00</small></li>" +
          "</ul>" +
          '<p class="note">Порядок и сроки рассмотрения обращений регулируются Федеральным законом от 02.05.2006 № 59-ФЗ и Федеральным законом от 27.07.2006 № 152-ФЗ «О персональных данных».</p>' +
          cards([
            ["head", "Глава администрации", "Алексей Владимирович Родин"],
            people,
            report,
          ]),
      );
    case "head":
      return show(
        "Глава администрации",
        '<div class="bio"><img src="assets/rodin.jpg" alt="Алексей Владимирович Родин"><div><h3>Родин Алексей Владимирович</h3><p>Глава администрации муниципального образования «Нестеровский муниципальный округ Калининградской области»</p></div></div>' +
          '<h3>Личный приём граждан</h3><p>Каждый первый и третий вторник месяца с 14:00.<br>238010, г. Нестеров, ул. Черняховского, д. 20.</p>' +
          '<div class="info"><b>Запись на приём</b><br><a href="tel:+74014421235">+7 (40144) 2-12-35</a> (Федянина В. А., общий отдел)<br>Приёмная: <a href="tel:+74014422235">+7 (40144) 2-22-35</a> · факс +7 (40144) 2-22-55<br>Эл. почта: <a href="mailto:admnesterov@gov39.ru">admnesterov@gov39.ru</a></div>' +
          '<p class="note"><b>Глава муниципального образования:</b> Судиян Владимир Владимирович · тел. <a href="tel:+74014422145">+7 (40144) 2-21-45</a>.</p>' +
          row("reception", "График и порядок личного приёма") +
          cards([live, report]),
      );
    case "menu":
      return show(
        "Меню",
        cards([
          [
            "auth",
            demoAuth
              ? "Кабинет (" + demoAuth.shortLabel + ")"
              : "Вход (учебный)",
            "Госуслуги и MAX",
          ],
          ["place", localityLabel(currentPlaceName()), "Выбрать населённый пункт"],
          ["news", "Новости и извещения"],
          [
            "head",
            "Глава администрации",
            "Алексей Владимирович Родин · Личный приём",
          ],
          ["reception", "График личного приёма", "1-й и 3-й вторник с 14:00"],
          ["docs", "Документы"],
          people,
          report,
          live,
          visit,
          ["symbols", "Символика"],
          ["access", "Доступность"],
          ["staff", "Карточка для сотрудника", "Учебный пример"],
          ["about", "О прототипе"],
        ]) +
          (apiReady
            ? '<a class="doc-download" href="admin.html">' +
              svg("write") +
              "<span>Кабинет сотрудника</span></a>"
            : ""),
      );
    case "about": {
      return show(
        "О прототипе",
        '<div class="info">' +
          (apiReady
            ? "Прототип портала Нестеровского муниципального округа. Заявки сохраняются только на сервере прототипа и не поступают в официальную канцелярию. Не вводите реальные персональные данные."
            : "Прототип портала Нестеровского муниципального округа. Обращения не отправляются; черновик хранится в браузере только до обновления страницы.") +
          "</div>" +
          (apiReady
            ? '<a class="doc-download" href="admin.html">' +
              svg("write") +
              "<span>Кабинет сотрудника</span></a>"
            : "") +
          demoQueriesBlock() +
          row("staff", "Карточка для сотрудника", "Учебный пример") +
          '<button type="button" class="secondary" data-go="close">Закрыть</button>',
      );
    }
    case "docs":
      show(
        "Документы",
        '<label for="filter">Номер или тема</label><input id="filter" type="search" autocomplete="off" enterkeyhint="search" maxlength="160" placeholder="Номер, тема или текст документа"><p id="docsStatus" class="sub" role="status"></p><div id="docsList">' +
          list("") +
          "</div>",
      );
      $("filter").onkeydown = (e) => {
        if (e.key !== "Enter") return;
        e.preventDefault();
        $("filter").blur();
        $("docsList").querySelector("button")?.focus({ preventScroll: true });
      };
      $("filter").oninput = (e) => {
        box.scrollTop = 0;
        d.scrollTop = 0;
        const val = e.target.value.trim();
        const count =
          matchDocs(val, { partial: true }).length +
          matchReferenceDocs(val, { partial: true }).length;
        $("docsList").innerHTML = list(val);
        revealResults($("docsList"));
        $("docsStatus").textContent = val
          ? count
            ? "Найдено документов: " + count
            : "Совпадений не найдено."
          : "";
      };
      return;
    case "people":
      return directory();
    case "report":
      return reportForm();
    case "reportFromSearch": {
      let queryToTransfer = lastSearchQuery;
      const activePlace = currentPlaceName();
      const hasSpecificPlace = customPlace !== null || loc > 0;
      if (
        hasSpecificPlace &&
        queryToTransfer &&
        !/^(№\s*)?\d+$/.test(queryToTransfer) &&
        !normalizeText(queryToTransfer).includes(normalizeText(activePlace))
      ) {
        queryToTransfer = activePlace + ": " + queryToTransfer;
      }
      return reportForm(queryToTransfer);
    }
    case "clear":
      draft = "";
      lastSubmitSig = "";
      lastSubmitKey = "";
      if (draftHintTimer !== null) {
        clearTimeout(draftHintTimer);
        draftHintTimer = null;
      }
      $("draft").value = "";
      clearTransferNotice();
      updateDraftRouteHint();
      $("draft").focus();
      $("notice").textContent = "Текст удалён.";
      return;
    case "save":
      return frame();
    case "dlMediaVideo":
      return downloadPendingMedia("video");
    case "del":
      stopSquareRecording(true);
      pendingMedia.video = null;
      renderMediaQueue();
      clearVideoUrl();
      $("resultFile").textContent = pendingMedia.video_frame
        ? "Видео убрано. Сохранённый кадр остался во вложениях."
        : "Видео убрано.";
      if ($("squareStatus")) $("squareStatus").textContent = "";
      $("file").value = "";
      $("preview").innerHTML = "";
      syncAllFileDrops();
      $("file").focus();
      return;
    case "sample": {
      const activePlace = currentPlaceName();
      const hasSpecificPlace = customPlace !== null || loc > 0;
      $("draft").value =
        (draft ? draft + "\n" : "") +
        "Прошу проверить уличное освещение возле остановки. " +
        (hasSpecificPlace ? activePlace + ", " : "") +
        "Ориентир — …";
      $("draft").dispatchEvent(new Event("input"));
      $("draft").focus();
      return;
    }
    case "copy":
      return copyText();
    case "submitDemoReport":
      return submitDemoReport();
    case "checkTicketStatus":
      return checkTicketStatus();
    case "auth":
      return openAuthDialog();
    case "authPreviewGu":
      return openAuthDialog("gosuslugi_stub");
    case "authPreviewMax":
      return openAuthDialog("max_stub");
    case "authConfirmGu":
      demoAuth = AUTH_PROVIDERS.gosuslugi_stub;
      saveDemoSession();
      syncAuthUi();
      return openAuthDialog();
    case "authConfirmMax":
      demoAuth = AUTH_PROVIDERS.max_stub;
      saveDemoSession();
      syncAuthUi();
      return openAuthDialog();
    case "authLogout":
      demoAuth = null;
      sessionTickets = [];
      lastTicket = null;
      lastAcceptedReport = null;
      saveDemoSession();
      syncAuthUi();
      return openAuthDialog();
    case "toggleVoice":
      return toggleVoiceRecording();
    case "toggleSquare":
      return toggleSquareRecording();
    case "flipSquareCam":
      return flipSquareCamera();
    case "transcribeAudio":
      return transcribePendingAudio();
    case "rmMediaPhoto":
      return removePendingMedia("photo");
    case "rmMediaFrame":
      return removePendingMedia("video_frame");
    case "rmMediaAudio":
      return removePendingMedia("audio");
    case "dlMediaPhoto":
      return downloadPendingMedia("photo");
    case "dlMediaFrame":
      return downloadPendingMedia("video_frame");
    case "dlMediaAudio":
      return downloadPendingMedia("audio");
    case "live": {
      const cfg = broadcastConfig;
      const selectedPlace = currentPlaceName();
      const locOpts = allSettlementNames()
        .map(
          (name) =>
            '<option value="' +
            escapeHtml(name) +
            '"' +
            (name === selectedPlace ? " selected" : "") +
            ">" +
            escapeHtml(localityLabel(name)) +
            "</option>",
        )
        .join("");

      const liveNow = apiReady && isBroadcastLive(cfg);
      const hasQForm = apiReady && hasAnnouncement(cfg) && cfg.questionsOpen === true;
      const questionFormHtml = hasQForm
        ? '<section id="questionForm" class="search-block search-appeal live-side-card">' +
          '<h3 class="search-label">Задать вопрос к эфиру</h3>' +
          '<label for="bqLocality">Населённый пункт</label>' +
          '<select id="bqLocality">' +
          locOpts +
          "</select>" +
          '<label for="bqAuthor">Имя (необязательно)</label>' +
          '<input id="bqAuthor" type="text" maxlength="100" placeholder="Например, Алексей">' +
          '<label for="bqText">Ваш вопрос</label>' +
          '<textarea id="bqText" rows="3" maxlength="1000" placeholder="Кратко сформулируйте вопрос к следующему эфиру"></textarea>' +
          '<button type="button" class="primary" id="bqSubmitBtn">Отправить вопрос</button>' +
          '<p class="note">Вопрос останется в демоверсии. Не указывайте личные данные.</p>' +
          '<div id="bqStatus" role="status"></div>' +
          "</section>"
        : "";
      const chatHtml = liveNow
        ? '<section id="liveComments" class="live-chat" aria-labelledby="liveChatTitle">' +
          '<div class="live-chat-head">' +
          '<h3 id="liveChatTitle">Комментарии эфира</h3>' +
          '<span class="live-chat-count" id="lcCount" aria-label="Количество комментариев">0</span>' +
          "</div>" +
          '<div id="lcList" class="live-chat-list" role="log" aria-live="polite" aria-relevant="additions text">' +
          '<p class="note live-chat-empty">Загрузка комментариев…</p>' +
          "</div>" +
          '<form id="lcForm" class="live-chat-form" novalidate>' +
          '<label class="sr-only" for="lcAuthor">Имя (необязательно)</label>' +
          '<input id="lcAuthor" type="text" maxlength="60" placeholder="Имя (необязательно)" value="' +
          escapeHtml(liveCommentAuthor) +
          '">' +
          '<label class="sr-only" for="lcText">Ваш комментарий</label>' +
          '<textarea id="lcText" rows="2" maxlength="400" placeholder="Напишите комментарий к эфиру…"></textarea>' +
          '<div class="live-chat-foot">' +
          '<p class="note live-chat-hint">Видно зрителям во время эфира. Без личных данных.</p>' +
          '<button type="submit" class="primary live-chat-send" id="lcSubmitBtn">Отправить</button>' +
          "</div>" +
          '<div id="lcStatus" role="status" aria-live="polite"></div>' +
          "</form></section>"
        : "";
      const sideHtml = liveNow ? chatHtml : questionFormHtml;
      const layoutCls =
        "live-layout" + (liveNow ? " has-chat" : hasQForm ? " has-questions" : "");

      show(
        "Эфиры и видеоконференции",
        '<div class="' +
          layoutCls +
          '"><div class="broadcast-details"></div>' +
          sideHtml +
          '</div><div class="live-footer-links">' +
          cards([report, people]) +
          "</div>",
      );
      renderBroadcastDetails(box.querySelector(".broadcast-details"));
      if (liveNow && $("lcForm")) {
        const submitComment = async () => {
          const btn = $("lcSubmitBtn");
          const out = $("lcStatus");
          const textEl = $("lcText");
          const authorEl = $("lcAuthor");
          if (!btn || !textEl || btn.disabled) return;
          const bodyText = (textEl.value || "").trim();
          const authorName = (authorEl?.value || "").trim();
          liveCommentAuthor = authorName;
          if (bodyText.length < 2) {
            out.innerHTML = '<p class="note">Напишите комментарий (минимум 2 символа).</p>';
            textEl.focus();
            return;
          }
          btn.disabled = true;
          out.innerHTML = '<p class="note">Отправка…</p>';
          try {
            const res = await fetch("/api/broadcast/comments", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                body: bodyText,
                authorName,
                locality: currentPlaceName(),
              }),
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
              out.innerHTML =
                '<p class="note">' +
                escapeHtml(data.error || "Не удалось отправить комментарий.") +
                "</p>";
              return;
            }
            if (!btn.isConnected) return;
            textEl.value = "";
            out.innerHTML = '<p class="note">Комментарий опубликован.</p>';
            lastLiveCommentsSig = "";
            await fetchLiveComments();
          } catch {
            out.innerHTML =
              '<p class="note">Не удалось связаться с сервером. Попробуйте позже.</p>';
          } finally {
            if (btn.isConnected) btn.disabled = false;
          }
        };
        $("lcForm").onsubmit = (e) => {
          e.preventDefault();
          submitComment();
        };
        if ($("lcText")) {
          $("lcText").onkeydown = (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
              e.preventDefault();
              submitComment();
            }
          };
        }
        startLiveCommentsPoll();
      }
      if ($("bqSubmitBtn")) {
        $("bqSubmitBtn").onclick = async () => {
          const btn = $("bqSubmitBtn");
          const out = $("bqStatus");
          const question = ($("bqText").value || "").trim();
          if (question.length < 5) {
            out.innerHTML = '<p class="note">Напишите вопрос (минимум 5 символов).</p>';
            $("bqText").focus();
            return;
          }
          btn.disabled = true;
          out.innerHTML = '<p class="note">Отправка вопроса…</p>';
          try {
            const res = await fetch("/api/broadcast/questions", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                question,
                locality: $("bqLocality").value || currentPlaceName(),
                authorName: ($("bqAuthor").value || "").trim(),
              }),
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
              out.innerHTML =
                '<p class="note">' +
                escapeHtml(data.error || "Не удалось отправить вопрос.") +
                "</p>";
              return;
            }
            if (!btn.isConnected) return;
            $("bqText").value = "";
            out.innerHTML =
              '<div class="info"><b>Вопрос принят (#' +
              escapeHtml(String(data.id)) +
              ")</b><br>Населённый пункт: " +
              escapeHtml(localityLabel(data.locality || places[0])) +
              ".</div>";
          } catch {
            out.innerHTML =
              '<p class="note">Не удалось связаться с сервером. Попробуйте позже.</p>';
          } finally {
            btn.disabled = false;
          }
        };
      }
      return;
    }
    case "photo": {
      const card = document.querySelectorAll(".p-place-card")[photoIndex];
      if (!card) return;
      const photo = card.querySelector("img").cloneNode();
      photo.className = "guide-photo";
      return show(
        card.querySelector("strong").textContent,
        photo.outerHTML +
          "<p>" +
          escapeHtml(card.querySelector(".p-place-body span").textContent) +
          "</p>" +
          contact(departments[3]) +
          row("visit", "Гид по муниципальному округу"),
      );
    }
    case "walk":
      return show(
        "Пешая прогулка по Нестерову",
        '<p class="sub">Пеший маршрут · г. Нестеров</p>' +
          '<div class="info"><b>Перед прогулкой</b><br>Покрытие, ступени и доступность для колясок на местности не проверялись. Закладывайте запас времени до обратного поезда.</div>' +
          '<ol class="walk-list">' +
          "<li><b>Железнодорожная станция Нестеров</b> — точка старта и возврата.<small>Доступность переходов и платформ не проверена.</small></li>" +
          "<li><b>Сквер и памятник С. К. Нестерову</b> — тихий прогулочный сквер в центре города.<small>Покрытие и безбарьерные съезды не проверены.</small></li>" +
          "<li><b>Историческая кирпичная застройка и Школа креативных индустрий</b> — центр Нестерова, общественное пространство и обновлённые пешеходные участки.<small>Режим работы и доступность входа уточняйте заранее.</small></li>" +
          "<li><b>Пожарное депо с башней-каланчой (ул. Загородная, 1)</b> — узнаваемый исторический ориентир Нестерова (наружный осмотр).<small>Покрытие тротуаров и наличие мест отдыха по пути не проверены.</small></li>" +
          "</ol>" +
          contact(departments[3]) +
          row("visit", "Вернуться в гид по муниципальному округу"),
      );
    case "visit": {
      const guide = currentGuide();
      const placeName = currentPlaceName();
      const picture = guide.photo ? guide : placeGuides[1];
      const guideCredits = {
        "assets/krasnolesye.jpg": {
          author: "Ksana39",
          license: "CC BY-SA 4.0",
          licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
          sourceUrl:
            "https://commons.wikimedia.org/wiki/File:%D0%A0%D1%8F%D0%B4%D0%BE%D0%BC_%D1%81_%D0%B8%D1%81%D1%82%D0%BE%D0%BA%D0%BE%D0%BC_%D1%80%D0%B5%D0%BA%D0%B8_%D0%9A%D1%80%D0%B0%D1%81%D0%BD%D0%BE%D0%B9.jpg",
        },
        "assets/yasnaya-polyana.jpg": {
          author: "Anna smi",
          license: "CC BY-SA 4.0",
          licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
          sourceUrl:
            "https://commons.wikimedia.org/wiki/File:%D0%9F%D0%B0%D0%BC%D1%8F%D1%82%D0%BD%D0%B8%D0%BA_%D0%B6%D0%B5%D1%80%D0%B5%D0%B1%D1%86%D1%83_%D0%A2%D0%B5%D0%BC%D0%BF%D0%B5%D0%BB%D1%8C%D1%85%D1%8E%D1%82%D0%B5%D1%80%D1%83._%D0%9F%D0%B0%D1%80%D0%BA_%D0%BF%D0%BE%D1%81._%D0%AF%D1%81%D0%BD%D0%B0%D1%8F_%D0%9F%D0%BE%D0%BB%D1%8F%D0%BD%D0%B0_(Trakehnen),_%D0%9A%D0%B0%D0%BB%D0%B8%D0%BD%D0%B8%D0%BD%D0%B3%D1%80%D0%B0%D0%B4%D1%81%D0%BA%D0%B0%D1%8F_%D0%BE%D0%B1%D0%BB%D0%B0%D1%81%D1%82%D1%8C.jpg",
        },
        "assets/chistye-prudy.jpg": {
          author: "Artyom Svetlov",
          license: "CC BY 4.0",
          licenseUrl: "https://creativecommons.org/licenses/by/4.0/",
          sourceUrl:
            "https://commons.wikimedia.org/wiki/File:Donelaitis_Memorial_Museum_2025-05_313.jpg",
        },
      };
      const credit = guide.photo ? guideCredits[picture.photo] : null;
      const creditHtml = credit
        ? '<p class="note guide-credit">Фото: ' +
          escapeHtml(credit.author) +
          ' · <a href="' +
          escapeHtml(credit.sourceUrl) +
          '" target="_blank" rel="noopener noreferrer">Викисклад<span class="sr-only"> (откроется в новой вкладке)</span></a>, <a href="' +
          escapeHtml(credit.licenseUrl) +
          '" target="_blank" rel="noopener noreferrer">' +
          escapeHtml(credit.license) +
          '<span class="sr-only"> (откроется в новой вкладке)</span></a> (кадрировано).</p>'
        : "";
      const image = '<img class="guide-photo" src="' +
        escapeHtml(safeAssetSrc(picture.photo)) + '" alt="' + escapeHtml(picture.photoAlt) + '">' +
        (guide.photo ? creditHtml : '<p class="note">На фото — центр Нестерова</p>');
      let guideNote =
        guide.note ||
        "Перед поездкой уточните часы работы и доступность маршрута для людей на колясках.";
      let extraGuide = "";
      if (customPlace !== null) {
        guideNote =
          guide.note ||
          "Территориальный отдел: " + guide.divName + ".";
        const placeStoryIdx = findPublicationIndexById(guide.storyId);
        extraGuide =
          (placeStoryIdx >= 0 && publications[placeStoryIdx]
            ? newsRow(publications[placeStoryIdx], placeStoryIdx)
            : "") +
          renderTerritorialCard(guide.divIdx) +
          row("report", "Подготовить обращение по посёлку");
      } else if (loc === 0 || loc === 4) {
        guideNote =
          guide.note ||
          "Действующий железнодорожный мост. Условия подхода, безопасность и доступность маршрута не проверялись — уточняйте перед поездкой.";
        extraGuide =
          (loc === 0
            ? row(
                "walk",
                "Пешая прогулка по Нестерову",
                "Четыре точки в центре города",
              )
            : "") +
          ext(
            "https://visit-kaliningrad.ru/entertainment/sights/bridges/zheleznodorozhnyy-most-cherez-reku-krasnuyu/",
            "О мосте на туристическом портале области",
          );
      } else if (loc === 1) {
        extraGuide = row(
          "walk",
          "Пешая прогулка по Нестерову",
          "Четыре точки в центре города",
        );
      } else if (loc === 5) {
        guideNote =
          guide.note ||
          "Литературный музей в посёлке Чистые Пруды (ранее — музей К. Донелайтиса). Доступность входа для маломобильных посетителей уточняйте перед поездкой.";
        extraGuide =
          '<section class="dept"><h3>Литературный музей в посёлке Чистые Пруды (филиал КОИХМ)</h3>' +
          '<p class="note">Ориентировочно: вт–вс 10:00–18:00 (касса до 17:00), пн — выходной. Актуальный график уточняйте по телефону.</p>' +
          '<a href="tel:+74014493227" aria-label="Позвонить. Литературный музей в посёлке Чистые Пруды, +7 (40144) 9-32-27">' +
          svg("phone") +
          "+7 (40144) 9-32-27</a></section>" +
          ext(
            "https://koihm.ru/museums/literary",
            "Страница музея на сайте КОИХМ",
          ) +
          ext(
            "https://visit-kaliningrad.ru/entertainment/culture/museums/literaturnyy-muzey-v-p-chistye-prudy/",
            "Карточка музея на visit-kaliningrad.ru",
          );
      }
      const extraItems = extraGuidesForPlace(placeName);
      const extraItemsHtml =
        extraItems.length > 0
          ? "<h3>" +
            (placeName === places[0]
              ? "Другие места муниципального округа"
              : "Ещё в разделе «" + escapeHtml(localityLabel(placeName)) + "»") +
            "</h3>" +
            extraItems
              .map((item) => {
                const src = item.photo ? safeAssetSrc(item.photo) : "";
                return (
                  '<article class="dept guide-extra-card">' +
                  "<h4>" +
                  escapeHtml(item.title) +
                  "</h4>" +
                  (item.spot || item.locality
                    ? '<p class="sub">' +
                      escapeHtml(item.spot || item.locality) +
                      "</p>"
                    : "") +
                  (src && src !== "#"
                    ? '<img class="guide-photo" src="' +
                      escapeHtml(src) +
                      '" alt="' +
                      escapeHtml(item.photoAlt || item.title) +
                      '">'
                    : "") +
                  "<p>" +
                  escapeHtml(item.summary) +
                  "</p>" +
                  (item.note
                    ? '<p class="note">' + escapeHtml(item.note) + "</p>"
                    : "") +
                  "</article>"
                );
              })
              .join("")
          : "";
      return show(
        "Гид по муниципальному округу",
        '<div class="guide-layout">' +
          '<div class="guide-media-col">' +
          image +
          "</div>" +
          '<div class="guide-info-col">' +
          '<p class="sub">' +
          escapeHtml(localityLabel(placeName)) +
          "</p><h3>" +
          escapeHtml(guide.title) +
          "</h3><p>" +
          escapeHtml(guide.text) +
          '</p><div class="info">' +
          escapeHtml(guideNote) +
          "</div></div></div>" +
          extraItemsHtml +
          row("guidePlace", "Выбрать населённый пункт") +
          contact(departments[3]) +
          extraGuide,
      );
    }
  }
}

document.addEventListener("click", (e) => {
  const chip = e.target.closest("[data-place-chip]");
  if (chip) {
    const top = chip.getBoundingClientRect().top;
    selectPlace(Number(chip.dataset.placeChip), false);
    window.scrollBy({ top: chip.getBoundingClientRect().top - top, behavior: "instant" });
    return;
  }
  const qfill = e.target.closest("[data-qfill]");
  if (qfill && $("query") && $("search")) {
    $("query").value = qfill.dataset.qfill;
    $("search").requestSubmit();
    return;
  }
  const dbtn = e.target.closest("[data-dept]");
  if (dbtn) {
    if (d && !d.open) lastDialogTrigger = dbtn;
    if (dbtn.matches("a[href]")) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      showDepartment(new URL(dbtn.href).searchParams.get("department"));
    } else directory(dbtn.dataset.dept);
    return;
  }
  const b = e.target.closest("[data-go], [data-jump]");
  if (b && b.matches("input")) return;
  if (b) {
    if (d && !d.open && !d.contains(b)) lastDialogTrigger = b;
    if (b.closest("#quickResults")) {
      lastDialogTrigger = $("query");
      $("quickResults").hidden = true;
    }
    go(b.dataset.go || b.dataset.jump, b.dataset.photo, b.dataset.docNum);
  }
  else if (d && e.target === d) {
    const r = d.getBoundingClientRect();
    if (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    ) {
      d.close();
    }
  }
});

function updateQuickResults() {
  const results = $("quickResults");
  if (!results) return;
  const q = $("query").value.trim();
  results.hidden = true;
  if (q.length < 2 || d?.open || document.activeElement !== $("query")) return;
  const items = matchDocs(q, {partial:true}).slice(0, 2).map(i => row(...docCatalogEntry(i)));
  const refs = matchReferenceDocs(q, {partial:true});
  if (refs.length) items.push(row("ref" + refs[0], referenceDocs[refs[0]].title));
  const department = matchDept(q, {partial:true})[0];
  if (department) items.push(row("department" + departments.indexOf(department), department[0]));
  const story = matchPublications(q, false, false)[0];
  if (story) items.push(newsRow(...story));
  if (!items.length) return;
  results.innerHTML = '<div class="quick-list">' + items.slice(0, 3).join("") + "</div>" +
    '<button class="all-results" type="submit">Все результаты поиска</button>';
  results.hidden = false;
}
if ($("quickResults")) {
  const hide = () => { $("quickResults").hidden = true; };
  let suppressQuickClick = false;
  $("query").addEventListener("input", updateQuickResults);
  $("search").addEventListener("keydown", e => { if (e.key === "Escape") hide(); });
  // In WebKit a tap can blur the input before the button receives its click.
  document.addEventListener("focusin", e => { if (!$("search").contains(e.target)) hide(); });
  document.addEventListener("pointerdown", e => {
    if ($("quickResults").hidden || $("search").contains(e.target)) return;
    if (e.target === document.body && matchMedia("(max-width: 860px)").matches) {
      suppressQuickClick = true;
      window.setTimeout(() => { suppressQuickClick = false; }, 400);
      $("query").blur();
    }
    hide();
  });
  document.addEventListener("click", e => {
    if (!suppressQuickClick) return;
    suppressQuickClick = false;
    e.preventDefault();
    e.stopImmediatePropagation();
  }, true);
}
window.addEventListener("portal-pages-ready", () => {
  if ($("filter")?.value) $("filter").dispatchEvent(new Event("input"));
  else if ($("term") && lastSearchQuery && box.scrollTop === 0 &&
           document.activeElement === $("title") && pageMatches(lastSearchQuery).size)
    $("search").requestSubmit();
  else updateQuickResults();
});
if ($("search")) {
  $("search").onsubmit = (e) => {
    e.preventDefault();
    if ($("quickResults")) $("quickResults").hidden = true;
    const rawQuery = $("query").value.replace(/\s+/g, " ").trim();
    const q = normalizeText(rawQuery);
    lastSearchQuery = rawQuery;
    if (!d.open) lastDialogTrigger = $("query");
    let out = "";
    let summary = "Введите запрос на главной или выберите раздел.";
    if (!q) {
      out =
        cards([
          ["docs", "Документы", "Поиск по номеру или теме"],
          people,
          report,
          live,
          visit,
        ]) + demoQueriesBlock();
    } else {
      const parsed = parseQuery(rawQuery);
      const words = parsed.rawWords;
      const topicNorm = parsed.topicNorm;
      const topicWords = parsed.topicWords;
      const matchedDocs = matchDocs(rawQuery, { partial: false }).sort(
        (a, b) => Number(docs[b][0]) - Number(docs[a][0]),
      );
      const matchedRefDocs = matchReferenceDocs(rawQuery, { partial: false });
      const matchedDepts = matchDept(rawQuery, { partial: false });
      matchedDocs.forEach((docIdx) => {
        const linked = getDocDept(docs[docIdx][0]);
        if (linked && !matchedDepts.some((item) => item[1] === linked[1])) {
          matchedDepts.push(linked);
        }
      });
      const matchedDocNums = new Set(
        matchedDocs.map((docIdx) => String(docs[docIdx][0] ?? "")),
      );
      const matchedStories = matchPublications(
        rawQuery,
        matchedDocNums.has("1526"),
        matchedDocNums.has("1495"),
      );
      const extraRows = [];

      if (
        hasAnyStem(words, ["родин"]) ||
        words.some((w) => /^глав[аеыу]$/.test(w)) ||
        /личн[а-я]*\s+прием/.test(q) ||
        /график[а-я]*\s+прием/.test(q) ||
        /запис[ьяи][а-я]*\s+.*прием/.test(q)
      ) {
        extraRows.push([
          "head",
          "Алексей Владимирович Родин",
          "Глава администрации · График и запись на приём",
        ]);
      }
      if (hasAnyStem(topicWords, ["символ", "герб", "флаг"])) {
        extraRows.push(["symbols", "Символика муниципального округа и России"]);
      }
      if (hasAnyStem(topicWords, ["новост", "извещен", "публикац"])) {
        extraRows.push(["news", "Новости и извещения"]);
      }
      if (
        matchedDocs.length === 0 &&
        hasAnyStem(topicWords, ["документ", "постановлен", "решени"])
      ) {
        extraRows.push(["docs", "Документы", "Постановления администрации"]);
      }
      if (
        hasAnyStem(words, ["эфир", "родин", "трансляц", "видеоприем"]) ||
        /прям[а-я]*\s+лин/.test(q)
      ) {
        extraRows.push(live);
      }
      const tourismIntent =
        hasAnyStem(topicWords, [
          "туризм",
          "турист",
          "прогул",
          "путешеств",
          "достопримеч",
          "маршрут",
          "экскурс",
          "музе",
          "донелайтис",
          "виштын",
          "досуг",
        ]) ||
        topicWords.some((w) => /^(гид|пущ[аеуи]|башн[а-я]*)$/.test(w));
      const placeOnlyIntent =
        matchedDocs.length === 0 &&
        matchedDepts.length === 0 &&
        (hasAnyStem(words, ["краснолес", "токарев"]) ||
          /чист[а-я]*\s+пруд/.test(q) ||
          /ясн[а-я]*\s+полян/.test(q));
      if (tourismIntent || placeOnlyIntent) {
        extraRows.push(visit);
      }

      const contactIntent = hasAnyStem(topicWords, [
        "телефон",
        "позвон",
        "контакт",
        "приемн",
        "отдел",
        "справочник",
        "адрес",
      ]);
      const appealIntent =
        hasAnyStem(topicWords, ["обращ", "жалоб", "пожалов", "черновик"]) ||
        /сообщ[а-я]*\s+о\s+проблем/.test(topicNorm);

      const hasMatch =
        matchedDocs.length > 0 ||
        matchedRefDocs.length > 0 ||
        matchedDepts.length > 0 ||
        matchedStories.length > 0 ||
        extraRows.length > 0 ||
        contactIntent ||
        appealIntent;

      const count =
        matchedDocs.length +
        matchedRefDocs.length +
        matchedDepts.length +
        matchedStories.length +
        extraRows.length;
      const term = "«" + rawQuery + "»";
      if (count) {
        const noun = count % 100 >= 11 && count % 100 <= 14 ? "совпадений" :
          count % 10 === 1 ? "совпадение" : [2, 3, 4].includes(count % 10) ? "совпадения" : "совпадений";
        summary = "По запросу " + term + " найдено " + count + " " + noun + ".";
      } else {
        summary = hasMatch ? "С запросом " + term + " можно обратиться в администрацию." :
          "По запросу " + term + " ничего не найдено.";
      }
      const appealSection =
        '<section class="search-block search-appeal">' +
        '<h3 class="search-label">Подготовить обращение</h3>' +
        '<p class="note">Если в черновике уже есть текст, запрос добавится в конец. Вы сможете отредактировать его. Обращение не отправляется и хранится до обновления страницы.</p>' +
        '<button class="primary" data-go="reportFromSearch">Подготовить обращение по запросу</button>' +
        "</section>";

      const searchNotes = [];
      if (parsed.removedLandmarks.length > 0) {
        searchNotes.push(
          "Ориентир «" +
            parsed.removedLandmarks.join("», «") +
            "» не учитывался при выборе темы.",
        );
      }
      matchedDocs.forEach((docIdx) => {
        const num = String(docs[docIdx][0] ?? "");
        const ev = Object.hasOwn(docEvidence, num) ? docEvidence[num] : null;
        if (ev && ev.limit) {
          searchNotes.push("Постановление № " + num + ": " + ev.limit);
        }
      });
      const verificationDetails = searchNotes.length
        ? '<details class="source-check"><summary>Примечания к результатам</summary><ul>' +
          searchNotes.map((line) => "<li>" + escapeHtml(line) + "</li>").join("") +
          "</ul></details>"
        : "";

      if (!hasMatch) {
        out =
          '<p class="search-empty">Попробуйте другие слова, уточните вопрос в приёмной или подготовьте обращение.</p>' +
          appealSection +
          verificationDetails +
          '<section class="search-block"><h3 class="search-label">Другие разделы</h3>' +
          cards([people, ["docs", "Документы"]]) +
          "</section>";
      } else {
        if (matchedDocs.length > 0) {
          out +=
            '<section class="search-block"><h3 class="search-label">' +
            (matchedDocs.length === 1
              ? "Подходящий документ"
              : "Подходящие документы") +
            "</h3>" +
            matchedDocs.map(i => searchDocCard(i, rawQuery)).join("") +
            "</section>";
        } else if (matchedDepts.length > 0 && matchedRefDocs.length === 0) {
          out +=
            '<p class="note search-no-doc">Подходящих постановлений нет.</p>';
        }

        if (matchedRefDocs.length > 0) {
          out +=
            '<section class="search-block"><h3 class="search-label">Устав, бюджет и бланки</h3>' +
            matchedRefDocs.map(i => refDocRow(i, rawQuery)).join("") +
            "</section>";
        }

        if (matchedDepts.length > 0) {
          out +=
            '<section class="search-block"><h3 class="search-label">' +
            (matchedDepts.length === 1
              ? "Подходящий отдел"
              : "Подходящие отделы") +
            "</h3>" +
            matchedDepts.map(contact).join("") +
            "</section>";
        }

        if (matchedStories.length > 0 || extraRows.length > 0) {
          out +=
            '<section class="search-block"><h3 class="search-label">Материалы и разделы</h3>' +
            matchedStories.map(([post, idx]) => newsRow(post, idx)).join("") +
            cards(extraRows) +
            "</section>";
        }

        out += appealSection + verificationDetails;

        const fallbackRows = [people];
        if (
          appealIntent &&
          matchedDocs.length === 0 &&
          !extraRows.some((r) => r[0] === "docs")
        ) {
          fallbackRows.push(["docs", "Документы"]);
        }
        out +=
          '<section class="search-block"><h3 class="search-label">Справочник</h3>' +
          cards(fallbackRows) +
          "</section>";
      }
    }
    show(
      q ? "Результаты поиска" : "Что вы ищете?",
      '<p id="term" class="sub" role="status">' + escapeHtml(summary) + "</p>" +
        out +
        '<button class="' +
        (q ? "secondary" : "primary") +
        '" data-go="close">Вернуться на главную</button>',
    );
  };
}

sync();
initVariantBIndex();

const ticketStatusLabels = {
  new: "Новая",
  in_progress: "В работе",
  linked: "Связана с дублем",
  resolved: "Решена",
  archived: "В архиве",
};

function renderReportPoint() {
  if (!$("locateReport")) return;
  $("openReportMap").hidden = Boolean(reportPoint);
  $("openReportMap").disabled = $("locateReport").disabled;
  $("pointMap").hidden = $("pointRemove").hidden = !reportPoint;
  $("pointMap").removeAttribute("href");
  $("pointStatus").textContent = "";
  $("locateReport").textContent = reportPoint ? "Уточнить геопозицию" : "Добавить мою геопозицию";
  if (!reportPoint) return;
  const { lat, lon, accuracy } = reportPoint;
  $("pointStatus").textContent = "Метка добавлена · " + lat + ", " + lon + (accuracy ? " · точность около " + accuracy + " м" : "");
  $("pointMap").href = "https://yandex.ru/maps/?pt=" + lon + "," + lat + ",pm2rdm&z=17";
}

function locateReport() {
  const btn = $("locateReport");
  const showErr = (msg) => {
    if (!btn.isConnected) return;
    btn.disabled = false;
    $("pointRemove").disabled = false;
    renderReportPoint();
    $("pointStatus").textContent =
      ($("pointStatus").textContent ? $("pointStatus").textContent + " " : "") + msg;
  };
  if (!navigator.geolocation) {
    return showErr(
      location.protocol !== "https:" && location.hostname !== "localhost" && location.hostname !== "127.0.0.1"
        ? "Геолокация работает только по защищённому соединению HTTPS."
        : "Браузер не поддерживает геолокацию. Укажите адрес в тексте.",
    );
  }
  btn.disabled = $("pointRemove").disabled = $("openReportMap").disabled = true;
  $("pointStatus").textContent = "Определяем местоположение…";
  const onSuccess = ({ coords }) => {
    if (!btn.isConnected) return;
    reportPoint = {
      lat: +coords.latitude.toFixed(6),
      lon: +coords.longitude.toFixed(6),
      accuracy: Math.ceil(coords.accuracy),
    };
    btn.disabled = $("pointRemove").disabled = false;
    renderReportPoint();
  };
  const onFinalError = (err) => {
    if (err && err.code === 1) {
      return showErr("Доступ к геолокации запрещён. Выберите точку на карте или укажите адрес в тексте.");
    }
    showErr("Не удалось определить место. Выберите точку на карте или укажите адрес в тексте.");
  };
  navigator.geolocation.getCurrentPosition(
    onSuccess,
    (err) => {
      if (err && (err.code === 2 || err.code === 3)) {
        navigator.geolocation.getCurrentPosition(onSuccess, onFinalError, {
          enableHighAccuracy: false,
          timeout: 10000,
          maximumAge: 60000,
        });
        return;
      }
      onFinalError(err);
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 },
  );
}

function pendingMediaSignature() {
  return ["video", "photo", "video_frame", "audio"]
    .map((s) =>
      pendingMedia[s]
        ? s +
          ":" +
          pendingMedia[s].filename +
          ":" +
          pendingMedia[s].sizeBytes +
          ":" +
          pendingMedia[s].dataUrl.slice(-16)
        : "",
    )
    .join("|");
}

let lastAcceptedReport;
async function submitDemoReport() {
  if (isSubmittingReport) return;
  const out = $("crmResult");
  if (!out) return;
  if ($("locateReport")?.disabled) {
    out.textContent = "Дождитесь определения геопозиции.";
    return;
  }
  if (squareRecorder && squareRecorder.state === "recording") {
    out.textContent = "Сначала остановите запись видео.";
    if ($("squareBtn")) $("squareBtn").focus();
    return;
  }
  if (voiceRecorder && voiceRecorder.state === "recording") {
    out.textContent = "Сначала остановите запись голосового сообщения.";
    if ($("voiceBtn")) $("voiceBtn").focus();
    return;
  }
  const media = { ...pendingMedia };
  if (Object.values(media).filter(Boolean).length > 3) {
    out.textContent = "Можно прикрепить до трёх файлов. Уберите одно вложение.";
    $("mediaQueue").scrollIntoView({ block: "center" });
    return;
  }
  let text = (draft || "").trim();
  if (text.length < 5) {
    if (pendingMedia.audio) {
      text = "Голосовое обращение (см. аудиовложение).";
    } else if (media.video && !text) {
      text = media.video.isSquare
        ? "Видеообращение (см. вложение)."
        : "Видеообращение (см. видео).";
    } else {
      out.textContent = "Опишите ситуацию подробнее (не менее 5 символов).";
      if ($("draft")) $("draft").focus();
      return;
    }
  }
  const btn = document.querySelector('dialog [data-go="submitDemoReport"]');
  isSubmittingReport = true;
  if (btn) btn.disabled = true;

  const locality =
    ($("reportLocality") && $("reportLocality").value.trim()) ||
    currentPlaceName();
  const authStub = demoAuth ? demoAuth.provider : "";
  const location = reportPoint && { lat: reportPoint.lat, lon: reportPoint.lon };
  const mediaSignature = pendingMediaSignature();
  const sig = locality + "||" + authStub + "||" + text + "||" + JSON.stringify(location) + "||" + mediaSignature;
  if (lastAcceptedReport?.signature === sig && Date.now() - lastAcceptedReport.at < 60000) {
    out.textContent = "Это обращение уже принято. Номер заявки — " + lastAcceptedReport.id + ".";
    isSubmittingReport = false;
    if (btn) btn.disabled = false;
    return;
  }
  if (sig !== lastSubmitSig) {
    lastSubmitSig = sig;
    lastSubmitKey =
      "nest-" + Date.now() + "-" + Math.random().toString(36).slice(2, 10);
  }
  out.textContent = "Сохраняем заявку…";
  try {
    const mediaFingerprint = Object.values(media).some(Boolean) && window.crypto?.subtle
      ? Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(mediaSignature))),
          byte => byte.toString(16).padStart(2, "0")).join("")
      : "";
    const res = await fetch("/api/reports", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        locality,
        location,
        authStub,
        idempotencyKey: lastSubmitKey,
        mediaFingerprint,
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      out.textContent = data.error || "Не удалось сохранить заявку.";
      return;
    }
    lastTicket = { id: data.id, trackToken: data.trackToken };
    rememberSessionTicket({
      id: data.id,
      trackToken: data.trackToken,
      topic: data.topic,
      locality: data.locality,
      status: data.status,
      createdAt: data.createdAt,
    });
    if ($("trackId")) $("trackId").value = data.id;
    if ($("trackToken")) $("trackToken").value = data.trackToken;

    let uploadedCount = 0;
    const uploadErrors = [];
    for (const slot of ["video", "photo", "video_frame", "audio"]) {
      const m = media[slot];
      if (!m) continue;
      out.textContent = "Загружаем вложение: " + m.filename + "…";
      try {
        const upRes = await fetch(
          "/api/reports/" + encodeURIComponent(data.id) + "/attachments",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-Track-Token": String(data.trackToken || ""),
              "X-Attachment-Kind": m.kind,
            },
            body: JSON.stringify({
              kind: m.kind,
              filename: m.filename,
              mimeType: m.mimeType,
              dataBase64: m.file ? await blobToDataUrl(m.file) : m.dataUrl,
              originalSizeBytes: m.originalSizeBytes,
              exifStripped: m.exifStripped,
              durationSec: m.durationSec,
              transcript: m.transcript || "",
              idempotencyKey: lastSubmitKey + "-" + slot,
            }),
          },
        );
        if (upRes.ok) {
          uploadedCount += 1;
          if (pendingMedia[slot] === m) pendingMedia[slot] = null;
        } else {
          const upErr = await upRes.json().catch(() => ({}));
          uploadErrors.push(m.filename + ": " + (upErr.error || "ошибка загрузки"));
        }
      } catch {
        uploadErrors.push(m.filename + ": нет связи с сервером");
      }
    }
    if (uploadedCount > 0) {
      if (!pendingMedia.photo && $("photoFile")) $("photoFile").value = "";
      if (!pendingMedia.audio && $("audioFile")) $("audioFile").value = "";
      renderMediaQueue();
    }
    if (!pendingMedia.video) {
      if ($("preview")) $("preview").innerHTML = "";
      if ($("file")) $("file").value = "";
      if ($("squareStatus")) $("squareStatus").textContent = "";
      clearVideoUrl();
    }
    if (!uploadErrors.length) {
      lastSubmitSig = "";
      lastSubmitKey = "";
      reportPoint = null;
      renderReportPoint();
      lastAcceptedReport = {
        signature: locality + "||" + authStub + "||" + text + "||null||" + pendingMediaSignature(),
        at: Date.now(), id: data.id,
      };
    } else {
      lastSubmitSig =
        locality + "||" + authStub + "||" + text + "||" + JSON.stringify(location) + "||" + pendingMediaSignature();
    }

    out.innerHTML =
      '<div class="info"><b>' +
      (uploadErrors.length ? "Не все вложения загружены. Заявка " : "Учебная заявка сохранена: ") +
      escapeHtml(data.id) +
      "</b><br>Код проверки статуса: <code>" +
      escapeHtml(data.trackToken) +
      "</code><br>Тема: " +
      escapeHtml(data.topic) +
      " · Отдел: " +
      escapeHtml(data.department ? data.department.name : "") +
      (data.authStubLabel
        ? "<br>Вход: " + escapeHtml(data.authStubLabel)
        : "") +
      (uploadedCount > 0
        ? "<br>Прикреплено файлов: <b>" + uploadedCount + "</b>"
        : "") +
      (uploadErrors.length
        ? "<br>Не удалось загрузить: " + escapeHtml(uploadErrors.join("; ")) + "<br>Повторите отправку без изменения заявки, чтобы догрузить файлы."
        : "") +
      (data.duplicateCandidateId
        ? "<br>Найдена похожая учебная заявка: <b>" +
          escapeHtml(data.duplicateCandidateId) +
          "</b>"
        : "") +
      "<br><small>" +
      escapeHtml(data.demoNotice || "") +
      "</small></div>";
  } catch {
    out.textContent =
      "Не удалось отправить заявку. Скопируйте текст для официальной приёмной.";
  } finally {
    isSubmittingReport = false;
    if (btn) btn.disabled = false;
    const curBtn = document.querySelector('dialog [data-go="submitDemoReport"]');
    if (curBtn) curBtn.disabled = false;
  }
}

async function checkTicketStatus() {
  const out = $("trackResult");
  if (!out) return;
  out.onclick = null;
  const id = ($("trackId") ? $("trackId").value : "").trim();
  const token = ($("trackToken") ? $("trackToken").value : "").trim();
  if (!id || !token) {
    out.textContent = "Укажите номер заявки и код проверки.";
    return;
  }
  out.textContent = "Проверяем статус…";
  try {
    const res = await fetch("/api/reports/" + encodeURIComponent(id), {
      headers: { "X-Track-Token": token },
      cache: "no-store",
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (res.status === 404 && data.error) {
        const item = sessionTickets.find(t => t.id === id && t.trackToken === token);
        if (item) removeSessionTickets([item]);
      }
      out.textContent = data.error || "Заявка не найдена или неверный код.";
      return;
    }
    const statusLabel = Object.hasOwn(ticketStatusLabels, data.status)
      ? ticketStatusLabels[data.status]
      : data.status;
    const attachments = [];
    const attachmentsHtml =
      Array.isArray(data.attachments) && data.attachments.length
        ? "<br>Файлы (" +
          data.attachments.length +
          "): " +
          data.attachments
            .map((a) => {
              const fname = String((a && a.filename) || "файл");
              const rawUrl = String((a && a.url) || "").split("?")[0];
              const attUrl =
                rawUrl.startsWith("/api/reports/") &&
                !rawUrl.includes("..") &&
                !/[\s"'<>\\]/.test(rawUrl)
                  ? rawUrl
                  : a && a.id !== undefined && a.id !== null && /^[0-9]+$/.test(String(a.id))
                    ? "/api/reports/" +
                      encodeURIComponent(String(data.id ?? id)) +
                      "/attachments/" +
                      encodeURIComponent(String(a.id))
                    : "";
              if (!attUrl) return escapeHtml(fname);
              const idx = attachments.length;
              attachments.push({
                url: attUrl,
                filename: fname.replace(/[\\/]/g, "_") || "file",
              });
              return (
                '<button type="button" class="att-link-btn" data-open-att="' +
                idx +
                '">' +
                escapeHtml(fname) +
                "</button>"
              );
            })
            .join(", ")
        : "";
    out.innerHTML =
      '<div class="info"><b>' +
      escapeHtml(data.id) +
      " · " +
      escapeHtml(statusLabel) +
      "</b><br>Тема: " +
      escapeHtml(data.topic) +
      " · Отдел: " +
      escapeHtml(data.department ? data.department.name : "") +
      (data.authStubLabel
        ? "<br>Вход: " + escapeHtml(data.authStubLabel)
        : "") +
      attachmentsHtml +
      (data.linkedToId
        ? "<br>Связана с заявкой: " + escapeHtml(data.linkedToId)
        : "") +
      (data.publicReply
        ? "<br><b>Ответ сотрудника:</b> " + escapeHtml(data.publicReply)
        : "<br><small>Ответа сотрудника пока нет.</small>") +
      "</div>";
    if (attachments.length) {
      out.onclick = async (ev) => {
        const btn = ev.target.closest("[data-open-att]");
        if (!btn) return;
        const att = attachments[Number(btn.dataset.openAtt)];
        if (!att || btn.disabled) return;
        btn.disabled = true;
        try {
          const aRes = await fetch(att.url, {
            headers: { "X-Track-Token": token },
            cache: "no-store",
          });
          if (!aRes.ok) {
            const errData = await aRes.json().catch(() => ({}));
            const errEl =
              out.querySelector(".att-err") || document.createElement("p");
            errEl.className = "sub att-err";
            errEl.textContent =
              errData.error || "Не удалось открыть вложение.";
            if (!errEl.isConnected) out.appendChild(errEl);
            return;
          }
          const blob = await aRes.blob();
          const blobUrl = URL.createObjectURL(blob);
          const link = document.createElement("a");
          link.href = blobUrl;
          link.download = att.filename;
          document.body.appendChild(link);
          link.click();
          link.remove();
          setTimeout(() => URL.revokeObjectURL(blobUrl), 60000);
        } catch {
          const errEl =
            out.querySelector(".att-err") || document.createElement("p");
          errEl.className = "sub att-err";
          errEl.textContent = "Не удалось загрузить вложение.";
          if (!errEl.isConnected) out.appendChild(errEl);
        } finally {
          if (btn.isConnected) btn.disabled = false;
        }
      };
    }
  } catch {
    out.textContent = "Не удалось связаться с сервером.";
  }
}

function renderBulletinFromPublications() {
  const ul = document.querySelector("#news ul");
  if (!ul) return;
  const active = sortedPublicationIndices()
    .map((idx) => [publications[idx], idx])
    .filter(([p]) => {
      const key = String(p[0] ?? "");
      const dl = Object.hasOwn(publicationDeadlines, key)
        ? publicationDeadlines[key]
        : null;
      if (!dl) return true;
      return new Date().toISOString().slice(0, 10) <= dl.until;
    });
  const topFour = active.slice(0, 4);
  if (!topFour.length) return;
  ul.innerHTML = topFour
    .map(([item, idx]) => {
      const shortDate = String(item[1] ?? "").replace(/\s+20\d\d$/, "");
      return (
        '<li><button type="button" data-go="story' +
        idx +
        '"><span>' +
        escapeHtml(shortDate) +
        "<small>" +
        escapeHtml(item[2]) +
        "</small></span><strong>" +
        escapeHtml(item[3]) +
        '</strong><i data-icon="right">' +
        svg("right") +
        "</i></button></li>"
      );
    })
    .join("");
}

function hydrateHotlinesFromDepartments() {
  const hotCards = document.querySelectorAll(".p-hot-card");
  const hotMap = [0, 1, 2, 4];
  hotCards.forEach((card, i) => {
    const dept = departments[hotMap[i]];
    if (!dept) return;
    card.setAttribute("href", deptTelHref(dept[1]));
    const strong = card.querySelector("strong");
    if (strong) strong.textContent = fmtTel(dept[1]);
  });
}

async function hydrateFromApi() {
  if (location.protocol !== "http:" && location.protocol !== "https:") return;
  let health = null;
  for (let attempt = 0; attempt < 2; attempt += 1) {
    try {
      const hRes = await fetch("/api/health", { cache: "no-store" });
      if (hRes.ok && (hRes.headers.get("content-type") || "").includes("application/json")) {
        const parsed = await hRes.json().catch(() => null);
        if (parsed && parsed.ok) {
          health = parsed;
          break;
        }
      }
    } catch {}
    if (attempt === 0) await new Promise((r) => setTimeout(r, 1500));
  }
  if (!health) return;
  apiReady = true;
  refreshSessionTickets();
  sttReady = Boolean(health.stt && health.stt.available);
  sttEngine =
    health.stt && typeof health.stt.engine === "string"
      ? health.stt.engine
      : "";
  // Если житель успел открыть форму обращения или окно эфира до ответа /api/health — обновим их без потери текста
  if (d && d.open && $("draft") && !$("locateReport")) {
    draft = $("draft").value;
    reportForm();
  } else if (d && d.open && $("title") && $("title").textContent.includes("Эфиры") && !$("bqSubmitBtn")) {
    go("live");
  }
  if (!broadcastPollTimer) {
    broadcastPollTimer = window.setInterval(pollBroadcastStatus, 10000);
  }
  try {
    const cRes = await fetch("/api/catalog", { cache: "no-store" });
    if (!cRes.ok) return;
    const cat = await cRes.json().catch(() => ({}));
    if (Array.isArray(cat.departments) && cat.departments.length) {
      departments.length = 0;
      cat.departments.forEach((item) => {
        departments.push([
          String(item.name ?? ""),
          String(item.phone ?? ""),
          String(item.keys ?? ""),
          String(item.meta ?? ""),
        ]);
      });
      hydrateHotlinesFromDepartments();
      if ($("draftRouteHint")) updateDraftRouteHint();
    }
    if (Array.isArray(cat.documents) && cat.documents.length) {
      cat.documents.forEach((item) => {
        const numKey = String(item.num ?? "");
        const idx = docs.findIndex((dRow) => dRow[0] === numKey);
        if (idx >= 0) {
          const title = String(item.title ?? "");
          const docDate = String(item.docDate ?? "");
          docs[idx][1] = title;
          docs[idx][2] = docDate;
          docs[idx][3] = municipalText(item.summary);
          docs[idx][4] = String(item.sourceUrl ?? "");
          if (
            numKey &&
            !UNSAFE_OBJ_KEYS.has(numKey) &&
            Object.hasOwn(item, "departmentId")
          ) {
            if (
              typeof item.departmentId === "number" &&
              Number.isInteger(item.departmentId)
            ) {
              docDeptByNum[numKey] = item.departmentId;
            } else if (item.departmentId === null) {
              delete docDeptByNum[numKey];
            }
          }
          if (Object.hasOwn(documentsByNumber, numKey)) {
            documentsByNumber[numKey] = [
              String(item.pdfPath || documentsByNumber[numKey][0]),
              String(item.pdfSize || documentsByNumber[numKey][1]),
              String(item.pdfPages || documentsByNumber[numKey][2]),
              String(item.pubDate || documentsByNumber[numKey][3]),
            ];
          }
          if (Object.hasOwn(docEvidence, numKey)) {
            docEvidence[numKey] = {
              pages: String(item.verifiedPages || docEvidence[numKey].pages),
              limit: String(item.limitNote || docEvidence[numKey].limit),
            };
          }
        }
      });
    }
    if (Array.isArray(cat.publications) && cat.publications.length) {
      const byId = new Map();
      const extras = [];
      cat.publications.forEach((item) => {
        const idStr = String(item.id ?? "");
        const rowData = [
          idStr,
          String(item.pubDate ?? ""),
          String(item.category ?? ""),
          municipalText(item.title),
          municipalText(item.summary),
          String(item.keywords ?? ""),
        ];
        if (CANONICAL_PUBLICATION_IDS.includes(idStr)) {
          byId.set(idStr, rowData);
        } else {
          extras.push(rowData);
        }
        if (
          idStr &&
          idStr !== "__proto__" &&
          idStr !== "constructor" &&
          idStr !== "prototype"
        ) {
          if (item.validUntil) {
            const validStr = String(item.validUntil);
            const existing = Object.hasOwn(publicationDeadlines, idStr)
              ? publicationDeadlines[idStr]
              : null;
            publicationDeadlines[idStr] =
              existing && existing.until === validStr
                ? existing
                : {
                    until: validStr,
                    label: "Актуально до " + validStr,
                  };
          } else {
            delete publicationDeadlines[idStr];
          }
        }
      });
      publications.length = 0;
      CANONICAL_PUBLICATION_IDS.forEach((cid) => {
        publications.push(byId.has(cid) ? byId.get(cid) : null);
      });
      extras.forEach((rowData) => publications.push(rowData));
      renderBulletinFromPublications();
    }
    if (Array.isArray(cat.guides)) {
      catalogGuides = cat.guides.filter((g) => g && g.published !== false);
      sync();
    }
    if (cat.broadcast && typeof cat.broadcast === "object") {
      broadcastConfig = { ...broadcastConfig, ...cat.broadcast };
      renderHomepageBroadcast();
      if (d?.open && $("title")?.textContent === "Эфиры и видеоконференции" && !$("bqText")) go("live");
    }
  } catch {
    // Не сбрасываем apiReady: /api/health уже подтвердил доступность сервера
  }
}

renderHomepageBroadcast();
hydrateFromApi();

// Постоянные ссылки на разделы и документы по номеру, без привязки к порядку выдачи.
function openPublicSection() {
  const params = new URLSearchParams(location.search);
  const section = params.get("section");
  const docParam = (params.get("document") || "").trim();
  const index = findDocIndexByNum(docParam);
  if (params.has("department")) showDepartment(params.get("department"));
  else if (index >= 0) go("doc" + index, undefined, docParam);
  else if (["docs", "people", "report"].includes(section)) go(section);
}
openPublicSection();

/* Variant B: Real-photo city gallery switcher (01 / 02 / 03) */
const citySlides = [
  {
    src: "assets/photo-platforma.jpg",
    alt: "Школа креативных индустрий в Нестерове",
    tag: "Современный Нестеров",
    title: "Школа креативных индустрий",
    note: "Творческое образование для подростков в Нестерове",
    cta: "Эфиры и жизнь муниципального округа",
    go: "live",
  },
  {
    src: "assets/photo-firehouse.jpg",
    alt: "Историческое пожарное депо с башней-каланчой в Нестерове",
    tag: "Символ города",
    title: "Пожарное депо с башней-каланчой",
    note: "Ул. Загородная, 1 · исторический ориентир Нестерова",
    cta: "Открыть гид по муниципальному округу",
    go: "visit",
  },
  {
    src: "assets/photo-street.jpg",
    alt: "Тихая кирпичная улица Нестерова под липами с красной геранью",
    tag: "Городская среда",
    title: "Тихие улицы и благоустройство",
    note: "Постановление № 1495 и контакты отдела ЖКХ",
    cta: "Смотреть постановления",
    go: "docs",
  },
];

document.addEventListener("click", (e) => {
  const sbtn = e.target.closest("[data-city-slide]");
  if (!sbtn) return;
  const idx = Number(sbtn.dataset.citySlide);
  const slide = citySlides[idx];
  if (!slide) return;
  const img = $("citySlideImg");
  if (img) {
    img.src = slide.src;
    img.alt = slide.alt;
  }
  if ($("citySlideTag")) $("citySlideTag").textContent = slide.tag;
  if ($("citySlideTitle")) $("citySlideTitle").textContent = slide.title;
  if ($("citySlideNote")) $("citySlideNote").textContent = slide.note;
  if ($("citySlideBtn")) {
    $("citySlideBtn").dataset.go = slide.go;
    const span = $("citySlideBtn").querySelector("span");
    if (span) span.textContent = slide.cta;
  }
  document.querySelectorAll("[data-city-slide]").forEach((b) => {
    b.setAttribute("aria-pressed", String(Number(b.dataset.citySlide) === idx));
  });
});
