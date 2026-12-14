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
};

function svg(k) {
  return (
    '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true"><path d="' +
    paths[k] +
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
    title: "Железнодорожный мост в Токаревке",
    text: "Мост через реку Красную — один из самых высоких в области. Его высота — 21 метр, длина — 106 метров.",
    spot: "Гид по округу · Токаревка",
    heroHint:
      "В подборке три постановления, телефоны приёмной и восьми отделов.",
    photo: "assets/tokarevka.jpg",
    photoAlt: "Токаревский мост в осеннем лесу, вид сверху",
  },
  {
    title: "Исторический центр Нестерова",
    text: "Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и центра «ПлатФорма».",
    spot: "г. Нестеров · центр округа",
    heroHint:
      "Приёмная на ул. Черняховского, 20 · +7 (40144) 2-22-35. Постановление № 1526 по домам и ЖКХ.",
    photo: "assets/photo-heritage.jpg",
    photoAlt: "Историческое здание в центре Нестерова",
  },
  {
    title: "Краснолесье и Роминтская пуща",
    text: "Для прогулки по лесу заранее уточните открытые маршруты и правила посещения национального парка «Виштынецкий».",
    spot: "п. Краснолесье · река Красная",
    heroHint:
      "Вопросы по дорогам и уличному освещению: отдел ЖКХ +7 (40144) 2-11-22.",
  },
  {
    title: "Ясная Поляна",
    text: "Для прогулки по посёлку уточните расположение и доступность местных природных и исторических памятников.",
    spot: "п. Ясная Поляна · юг округа",
    heroHint:
      "Земельные вопросы — +7 (40144) 2-28-98. Благоустройство — постановление № 1495.",
  },
  {
    title: "Железнодорожный мост в Токаревке",
    photo: "assets/tokarevka.jpg",
    photoAlt:
      "Арочный мост через Красную среди осеннего леса у Токаревки, вид сверху",
    text: "Мост через реку Красную — один из самых высоких в области. Его высота — 21 метр, длина — 106 метров.",
    spot: "п. Токаревка · долина реки Красной",
    heroHint:
      "Управление по культуре и туризму: +7 (40144) 2-26-86. Доступность маршрута уточняйте заранее.",
  },
  {
    title: "Чистые Пруды и музей К. Донелайтиса",
    text: "Перед поездкой в Чистые Пруды проверьте режим работы мемориального комплекса и состояние подъездных дорог.",
    spot: "п. Чистые Пруды · запад округа",
    heroHint:
      "Культура и туризм: +7 (40144) 2-26-86 · ЖКХ и дороги: +7 (40144) 2-11-22.",
  },
];

const d = $("panel"),
  box = $("content"),
  root = document.documentElement;

let loc = 0,
  draft = "",
  url = "";

try {
  loc = places.indexOf(localStorage.nestPlace);
  if (loc < 0) loc = 0;
  for (let key of ["big", "contrast"]) {
    root.classList.toggle(key, localStorage["nest" + key] === "1");
  }
} catch {}

const base = "https://admnesterov.ru/",
  pub = base + "?page_id=12944";

function ext(link, label) {
  return (
    '<a href="' +
    link +
    '" rel="noopener noreferrer" target="_blank">' +
    label +
    svg("out") +
    "</a>"
  );
}

function row(k, t, s = "", c = "right") {
  return (
    '<button class="row" data-go="' +
    k +
    '"><span><b>' +
    t +
    "</b>" +
    (s ? "<small>" + s + "</small>" : "") +
    "</span>" +
    svg(c) +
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
];

const catalog = docs.map(([n, t, s], i) => [
  "doc" + i,
  t,
  "№ " + n + " · " + s,
]);

const people = [
    "people",
    "Контакты отделов",
    "Телефоны, адрес и график приёма",
  ],
  report = ["report", "Подать обращение", "Текст, вложения и способ подачи"],
  live = [
    "live",
    "Прямая линия с главой администрации",
    "Запись эфира 7 августа",
  ],
  visit = ["visit", "Гид по округу", "Места для прогулок и поездок"];

const departments = [
  ["Приёмная администрации", "22235", "приёмная глава родин администрация"],
  [
    "Отдел ЖКХ, капитального ремонта и дорожного хозяйства",
    "21122",
    "дорог ям фонар освещ жкх управляющ коммунальн ремонт",
  ],
  [
    "Отдел земельных отношений и муниципального земельного контроля",
    "22898",
    "земел участок участк",
  ],
  [
    "Управление по культуре, молодёжной политике и туризму",
    "22686",
    "туризм культур молодёж",
  ],
  [
    "Управление социальной защиты населения",
    "21258",
    "соцзащит социальн льгот пособ",
  ],
  ["Управление образования", "22856", "образован школ детсад"],
  [
    "Отдел архитектуры, строительства и газификации",
    "22891",
    "архитектур строит газификац",
  ],
  ["Архивный отдел", "22094", "архив"],
  ["Отдел ЗАГС", "22560", "загс брак"],
];

function fmtTel(num) {
  return "+7 (40144) " + num[0] + "-" + num.slice(1, 3) + "-" + num.slice(3);
}

function contact([name, num]) {
  const tel = fmtTel(num);
  return (
    '<section class="dept"><h3>' +
    name +
    '</h3><a href="tel:+740144' +
    num +
    '" aria-label="Позвонить. ' +
    name +
    ", " +
    tel +
    '">' +
    svg("phone") +
    tel +
    "</a></section>"
  );
}

function matchDept(q) {
  const norm = q.toLowerCase().replaceAll("ё", "е");
  return departments.filter(
    ([name, num, keys]) =>
      name.toLowerCase().replaceAll("ё", "е").includes(norm) ||
      num.includes(norm.replace(/[ -]/g, "")) ||
      keys
        .replaceAll("ё", "е")
        .split(" ")
        .some((k) => norm.includes(k) || k.startsWith(norm)),
  );
}

function sync() {
  document.querySelectorAll("#locality, [data-locality]").forEach((el) => {
    el.textContent = places[loc];
    const trigger = el.closest("button");
    if (trigger)
      trigger.setAttribute(
        "aria-label",
        "Выбрать населённый пункт. Сейчас выбран вариант «" + places[loc] + "»",
      );
  });
  if ($("near")) {
    $("near").textContent = loc ? places[loc] + " и округ" : "Жизнь округа";
  }
  const guide = placeGuides[loc];
  if ($("tour")) {
    $("tour").textContent = loc
      ? "Гид по округу · " + places[loc]
      : "Открыть гид по округу";
  }
  if ($("placeGuideTitle")) $("placeGuideTitle").textContent = guide.title;
  if ($("placeGuideText")) $("placeGuideText").textContent = guide.text;
  if ($("placeGuideSpot")) $("placeGuideSpot").textContent = guide.spot;
  const placeImage = $("placeGuidePhoto");
  if (placeImage) {
    // A guide without a matching photo shows the tourism contact instead.
    placeImage.closest(".p-vert-media").hidden = !guide.photo;
    const fallback = $("guideContact");
    if (fallback) fallback.hidden = Boolean(guide.photo);
  }
  if (placeImage && guide.photo) {
    placeImage.src = guide.photo;
    placeImage.alt = guide.photoAlt;
  }
  if ($("heroPlaceTitle"))
    $("heroPlaceTitle").textContent = loc
      ? places[loc] + " · " + guide.spot.split("·").pop().trim()
      : "Весь Нестеровский округ";
  if ($("heroPlaceNote")) $("heroPlaceNote").textContent = guide.heroHint;
  if ($("heroPlaceCta"))
    $("heroPlaceCta").textContent = loc
      ? "Обращение · " + places[loc]
      : "Подготовить обращение";

  document.querySelectorAll("[data-place-chip]").forEach((btn) => {
    const idx = Number(btn.dataset.placeChip);
    btn.setAttribute("aria-pressed", String(idx === loc));
  });

  if ($("query")) {
    $("query").placeholder = root.classList.contains("big")
      ? "Поиск"
      : $("query").dataset.placeholder ||
        "Поиск по округу: 1526, дороги, приёмная";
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
    title: "Гид по округу: Нестеров, Краснолесье, Токаревка",
    meta: "Места и маршруты",
    action: "Выбрать",
    go: "visit",
  },
  {
    letter: "Г",
    topic: "Обращения и приём",
    title: "График личного приёма граждан",
    meta: "admnesterov.ru",
    action: "Перейти",
    ext: base + "?page_id=45916",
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
    title: "ЗАГС Нестеровского округа",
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
    meta: "Подготовка текста и переход в приёмную",
    action: "Подготовить",
    go: "report",
  },
  {
    letter: "П",
    topic: "Обращения и приём",
    title: "Приёмная администрации округа",
    meta: "ул. Черняховского, 20 · +7 (40144) 2-22-35",
    action: "Позвонить",
    href: "tel:+74014422235",
  },
  {
    letter: "П",
    topic: "Документы и безопасность",
    title: "Постановление № 1526 — управляющие организации",
    meta: "1 декабря 2026 · Администрация округа",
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
    title: "Эфир с главой администрации Алексеем Родиным (7 августа)",
    meta: "32 мин 31 сек · ok.ru/nesterovonline",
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
        item.go +
        '">' +
        item.action +
        svg("right") +
        "</button>";
    } else if (item.href) {
      ctl =
        '<a class="idx-act" href="' +
        item.href +
        '">' +
        item.action +
        svg("phone") +
        "</a>";
    } else if (item.ext) {
      ctl =
        '<a class="idx-act" href="' +
        item.ext +
        '" target="_blank" rel="noopener noreferrer">' +
        item.action +
        svg("out") +
        "</a>";
    }
    return (
      '<li class="idx-row"><div class="idx-main"><span class="idx-title">' +
      item.title +
      '</span><span class="idx-meta">' +
      item.meta +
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
      indexSub.textContent = "Жизненные разделы округа";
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

function directory(initialQuery = "") {
  show(
    "Контакты отделов",
    '<label for="dept">Отдел или тема</label><input id="dept" type="search" placeholder="Например, дороги"><p class="note">Администрация · Нестеров, ул. Черняховского, 20</p><div id="phones">' +
      departments.map(contact).join("") +
      "</div>" +
      ext(base + "?page_id=23", "Полный справочник администрации") +
      ext(base + "?page_id=45916", "График личного приёма") +
      row("report", "Подготовить обращение"),
  );
  const renderDepts = (val) => {
    $("phones").innerHTML =
      matchDept(val.trim()).map(contact).join("") ||
      '<p role="status">Такой отдел не найден. Уточните в приёмной.</p>' +
        contact(departments[0]);
  };
  $("dept").oninput = (e) => renderDepts(e.target.value);
  if (initialQuery) {
    $("dept").value = initialQuery;
    renderDepts(initialQuery);
  }
}

function reportForm() {
  show(
    "Подготовить обращение",
    '<p class="note">Это черновик. Сайт не отправляет обращение и не загружает файлы на сервер. Текст хранится до обновления страницы. Используйте вымышленные данные.</p>' +
      '<label for="draft">Что произошло и где?</label><textarea rows="4" id="draft" placeholder="Укажите населённый пункт и ориентир"></textarea>' +
      '<div id="draftActions"><button data-go="sample"><u>Добавить пример</u></button><button data-go="clear"><u>Очистить текст</u></button></div>' +
      '<button class="primary" data-go="copy">Скопировать текст</button><div id="notice" role="status"></div>' +
      '<h3>Если у вас есть видео</h3><p class="note" id="filehint">Приёмная принимает изображения и документы до 10 МБ. Для видео можно сохранить отдельный кадр. Выберите ролик до 25 МБ и остановите его в нужном месте.</p>' +
      '<label for="file">Выбрать видео на устройстве</label><input id="file" type="file" accept="video/*" aria-describedby="filehint"><div id="preview"></div><div id="resultFile" role="status"></div>' +
      "<h3>Как отправить обращение</h3><p>Откройте приёмную, заполните форму и вставьте текст. Если сохраняли кадр, прикрепите его отдельно. Убедитесь, что на снимке нет чужих персональных данных.</p>" +
      ext(pub, "Открыть приёмную на admnesterov.ru") +
      ext(base + "?page_id=45916", "График личного приёма") +
      row("people", "Связаться по телефону"),
  );
  $("draft").value = draft;
  $("draft").oninput = (e) => {
    draft = e.target.value;
    $("notice").textContent = "";
  };
  $("file").onchange = (e) => {
    const file = e.target.files[0];
    $("resultFile").textContent = "";
    if (!file) return;
    if (!file.type.startsWith("video/") || file.size > 25 * 1024 * 1024) {
      $("resultFile").textContent = "Выберите видео до 25 МБ.";
      e.target.value = "";
      return;
    }
    clearFile();
    url = URL.createObjectURL(file);
    $("preview").innerHTML =
      '<video controls playsinline preload="auto" aria-label="Предпросмотр видео"></video><button class="primary" data-go="save">Сохранить кадр в JPG</button><button data-go="del">Убрать видео</button>';
    let video = $("preview").firstChild;
    video.onerror = () => {
      if (!video.isConnected) return;
      $("preview").querySelector('[data-go="save"]').disabled = true;
      $("resultFile").textContent =
        "Не удалось прочитать видео. Попробуйте другой файл или продолжите без него.";
    };
    video.src = url;
  };
}

function frame() {
  const video = $("preview").querySelector("video");
  if (video && video.error) return;
  if (!video || video.readyState < 2 || !video.videoWidth) {
    $("resultFile").textContent =
      "Запустите видео и остановите его на нужном кадре.";
    return;
  }
  video.pause();
  const canvas = document.createElement("canvas"),
    scale = Math.min(1, 1920 / Math.max(video.videoWidth, video.videoHeight));
  canvas.width = Math.round(video.videoWidth * scale);
  canvas.height = Math.round(video.videoHeight * scale);
  canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
  const link = document.createElement("a");
  link.href = canvas.toDataURL("image/jpeg", 0.9);
  link.download = "nesterov-kadr.jpg";
  link.click();
  $("resultFile").textContent =
    "Кадр подготовлен. Проверьте загрузки браузера. Файл в приёмную не отправлен.";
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
    note.textContent = "Скопировано. Теперь вставьте текст в форму приёмной.";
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
  const clean = q.toLowerCase().replaceAll("ё", "е").trim();
  const terms = clean
    .split(/[^а-яa-z0-9]+/)
    .filter((w) => w.length > 2 || w === "ук");
  if (!clean) return cards(catalog);
  return cards(
    catalog.filter((x, i) =>
      terms.some(
        (w) =>
          [...x, docs[i][5]].join(" ").toLowerCase().includes(w) ||
          docs[i][5].split(" ").some((k) => k.length > 2 && w.startsWith(k)),
      ),
    ),
  );
}

function clearFile() {
  if (url) URL.revokeObjectURL(url);
  url = "";
}

if (d) {
  d.onclose = () => {
    if (!d.open) {
      clearFile();
      box.replaceChildren();
    }
  };
}

function show(t, content) {
  if (!d) return;
  clearFile();
  $("title").textContent = t;
  box.innerHTML = content;
  if (!d.open) d.showModal();
  d.scrollTop = 0;
  $("title").focus({ preventScroll: true });
}

function selectPlace(i, closeModal = true) {
  loc = i;
  try {
    localStorage.nestPlace = places[loc];
  } catch {}
  sync();
  if (closeModal && d && d.open) d.close();
}

function toggle(key) {
  let state = root.classList.toggle(key);
  try {
    localStorage["nest" + key] = state ? "1" : "0";
  } catch {}
  sync();
  access();
  const focusBtn = d.querySelector('[data-go="' + key + '"]');
  if (focusBtn) focusBtn.focus();
}

function access() {
  show(
    "Доступность",
    ["big", "contrast"]
      .map((k, i) => {
        let on = root.classList.contains(k);
        return (
          '<button class="row" aria-pressed="' +
          on +
          '" data-go="' +
          k +
          '"><b>' +
          ["Крупный текст", "Высокий контраст"][i] +
          "</b><span>" +
          (on ? "Вкл." : "Выкл.") +
          "</span></button>"
        );
      })
      .join("") +
      '<p class="sub">Настройки сохраняются в этом браузере, если доступно локальное хранилище.</p><button class="primary" data-go="close">Готово</button>',
  );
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
    "Реестр общедоступных парковок округа",
    "На сайте администрации опубликован реестр парковок общего пользования за 2026 год. Таблицу можно скачать на странице публикации.",
    "парков стоянк транспорт",
  ],
];
const documentsByNumber = {
  1526: ["files/1526-1.pdf", "852 КБ", "2 страницы", "2 декабря 2026"],
  1495: ["files/1495.pdf", "1,7 МБ", "5 страниц", "28 ноября 2026"],
  1441: ["files/1441.pdf", "3,8 МБ", "8 страниц", "19 ноября 2026"],
};
function downloadDocument(num) {
  const [src, size, pages, publicationDate] = documentsByNumber[num];
  const openFile = location.protocol === "file:" && src.startsWith("files/");
  const attrs = openFile
    ? 'target="_blank" rel="noopener noreferrer"'
    : 'download="postanovlenie-' + num + '.pdf"';
  return (
    '<p class="note">Опубликовано ' +
    publicationDate +
    '</p><a class="doc-download" ' +
    attrs +
    ' href="' +
    src +
    '">' +
    svg("doc") +
    "<span>" +
    (openFile ? "Открыть" : "Скачать") +
    " PDF · " +
    size +
    " · " +
    pages +
    "</span></a>"
  );
}
function newsRow(item, index) {
  return row("story" + index, item[3], item[1] + " · " + item[2]);
}
function go(k, photoIndex) {
  if (/^story[0-9]+$/.test(k)) {
    const item = publications[Number(k.slice(5))];
    if (!item) return;
    const [post, date, category, title, summary] = item;
    return show(
      title,
      '<p class="sub">' +
        date +
        " · " +
        category +
        "</p><p>" +
        summary +
        "</p>" +
        (post === "55975"
          ? row("doc0", "Постановление № 1526", "Карточка и PDF")
          : "") +
        ext(base + "?p=" + post, "Читать на сайте администрации") +
        row("news", "Все новости и извещения"),
    );
  }

  if (/^guideLoc[0-5]$/.test(k)) {
    selectPlace(Number(k.slice(-1)), false);
    return go("visit");
  }
  if (k.startsWith("loc")) return selectPlace(Number(k.slice(3)));
  if (k.match(/^doc[0-2]$/)) {
    const [num, t, date, txt, link] = docs[+k[3]];
    return show(
      "Постановление № " + num,
      '<p class="sub">' +
        date +
        "</p><h3>" +
        t +
        '</h3><div class="info"><b>Коротко о документе</b><br>' +
        txt +
        "</div>" +
        downloadDocument(num) +
        ext(link, "Страница постановления на сайте администрации") +
        (num === "1526" ? contact(departments[1]) : "") +
        cards([people, report, ["docs", "Все документы"]]),
    );
  }
  switch (k) {
    case "close":
      return d && d.close();
    case "big":
    case "contrast":
      return toggle(k);
    case "access":
      return access();
    case "guidePlace":
    case "place":
      return show(
        "Населённый пункт",
        "<p>Гид и пример обращения учитывают выбранное место. Поиск документов работает по всему округу.</p>" +
          places
            .map((x, i) =>
              row(
                (k === "guidePlace" ? "guideLoc" : "loc") + i,
                x,
                loc === i ? "Выбрано" : "",
                loc === i ? "check" : "right",
              ),
            )
            .join("") +
          '<p class="sub">В прототипе доступна часть населённых пунктов.</p>',
      );
    case "news":
      return show(
        "Новости и извещения",
        '<p class="sub">Подборка на 15 декабря 2026 года</p>' +
          publications.map(newsRow).join("") +
          ext(base + "?page_id=28", "Все новости администрации"),
      );
    case "symbols":
      return show(
        "Символика",
        '<div class="symbols"><figure><img src="assets/crest.jpg" alt="Герб Нестеровского муниципального округа"><figcaption>Нестеровский муниципальный округ</figcaption></figure><figure><img src="assets/flag.svg" alt="Белая, синяя и красная горизонтальные полосы"><figcaption>Государственный флаг Российской Федерации</figcaption></figure></div>',
      );
    case "head":
      return show(
        "Глава администрации",
        '<div class="bio"><img src="assets/rodin.jpg" alt="Алексей Владимирович Родин"><div><h3>Родин Алексей Владимирович</h3><p>Глава администрации Нестеровского муниципального округа Калининградской области</p></div></div><h3>Личный приём</h3><p>Первый и третий вторник каждого месяца с 14:00. Нестеров, ул. Черняховского, 20.</p><div class="info"><b>Запись на приём</b><br><a href="tel:+74014421235">+7 (40144) 2-12-35</a></div>' +
          ext(base + "?page_id=45916", "Уточнить график приёма") +
          ext(base + "?page_id=12935", "Страница главы администрации") +
          cards([live, report]),
      );
    case "menu":
      return show(
        "Меню",
        cards([
          ["place", places[loc], "Выбрать населённый пункт"],
          ["news", "Новости и извещения"],
          [
            "head",
            "Глава администрации",
            "Алексей Владимирович Родин · Личный приём",
          ],
          ["docs", "Документы"],
          people,
          report,
          live,
          visit,
          ["symbols", "Символика"],
          ["access", "Доступность"],
        ]) + ext(base, "Администрация округа"),
      );
    case "docs":
      show(
        "Документы",
        '<label for="filter">Номер или тема</label><input id="filter" type="search" placeholder="Например, 1526"><div id="docsList" aria-live="polite">' +
          list("") +
          "</div>" +
          ext(base + "?page_id=12978", "Все документы на сайте округа"),
      );
      $("filter").oninput = (e) =>
        ($("docsList").innerHTML =
          list(e.target.value) ||
          "<p>Среди загруженных документов совпадений нет.</p>");
      return;
    case "people":
      return directory();
    case "report":
      return reportForm();
    case "clear":
      draft = "";
      $("draft").value = "";
      $("draft").focus();
      $("notice").textContent = "Текст удалён.";
      return;
    case "save":
      return frame();
    case "del":
      clearFile();
      $("resultFile").textContent = "Видео убрано.";
      $("file").value = "";
      $("preview").innerHTML = "";
      $("file").focus();
      return;
    case "sample":
      $("draft").value =
        (draft ? draft + "\n" : "") +
        "Прошу проверить уличное освещение возле остановки. " +
        (loc ? places[loc] + ", " : "") +
        "Ориентир — …";
      $("draft").dispatchEvent(new Event("input"));
      $("draft").focus();
      return;
    case "copy":
      return copyText();
    case "live":
      return show(
        "Эфиры главы администрации",
        '<p class="sub">7 августа · 32 минуты 31 секунда</p><h3>Прямая линия с Алексеем Родиным</h3><p>Запись размещена в сообществе администрации округа в Одноклассниках. Ищите публикацию от 7 августа.</p>' +
          ext("https://ok.ru/nesterovonline", "Открыть сообщество округа") +
          '<div class="info">Поиск по расшифровке и переход к минуте ответа запланированы для следующей версии.</div>' +
          cards([report, people]),
      );
    case "photo": {
      const card = document.querySelectorAll(".p-place-card")[photoIndex];
      if (!card) return;
      const photo = card.querySelector("img").cloneNode();
      photo.className = "guide-photo";
      return show(
        card.querySelector("strong").textContent,
        photo.outerHTML +
          "<p>" +
          card.querySelector(".p-place-body span").textContent +
          "</p>" +
          contact(departments[3]) +
          row("visit", "Гид по округу"),
      );
    }
    case "visit": {
      const image = placeGuides[loc].photo
        ? '<img class="guide-photo" src="' +
          placeGuides[loc].photo +
          '" alt="' +
          placeGuides[loc].photoAlt +
          '">'
        : "";
      const guide = placeGuides[loc];
      return show(
        "Гид по округу",
        '<p class="sub">' +
          places[loc] +
          "</p><h3>" +
          guide.title +
          "</h3>" +
          image +
          "<p>" +
          guide.text +
          '</p><div class="info">Перед поездкой уточните часы работы и доступность маршрута для людей на колясках.</div>' +
          row("guidePlace", "Выбрать населённый пункт") +
          contact(departments[3]) +
          (loc === 0 || loc === 4
            ? ext(
                "https://visit-kaliningrad.ru/news/news/KapitalnyyremontarochnogozheleznodorozhnogomostavTokarevke/",
                "О мосте на туристическом портале области",
              )
            : ""),
      );
    }
  }
}

document.addEventListener("click", (e) => {
  const chip = e.target.closest("[data-place-chip]");
  if (chip) {
    selectPlace(Number(chip.dataset.placeChip), false);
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
    directory(dbtn.dataset.dept);
    return;
  }
  const b = e.target.closest("[data-go]");
  if (b) go(b.dataset.go, b.dataset.photo);
  else if (
    d &&
    e.target === d &&
    e.target.getBoundingClientRect().top > e.clientY
  )
    d.close();
});

if ($("search")) {
  $("search").onsubmit = (e) => {
    e.preventDefault();
    let q = $("query").value.toLowerCase().trim(),
      out = "";
    if (!q)
      out = cards([
        ["docs", "Документы", "Попробуйте «1526» или «управляющая компания»"],
        people,
        report,
        live,
        visit,
      ]);
    else {
      out = list(q);
      if (/родин|глав[аеыу]|личн.*при[её]м|график|запис[ьи].*при[её]м/.test(q))
        out += row(
          "head",
          "Алексей Владимирович Родин",
          "Глава администрации · График и запись на приём",
        );
      if (/символ|герб|флаг/.test(q))
        out += row("symbols", "Символика округа и России");
      if (/новост|извещен|публикац/.test(q))
        out += row("news", "Новости и извещения");
      const words = q
        .replaceAll("ё", "е")
        .split(/[^а-я0-9]+/)
        .filter((w) => w.length >= 3);
      publications.forEach((post, i) => {
        if (i === 4 && out.includes('data-go="doc0"')) return;
        const text = post
          .slice(2, 5)
          .join(" ")
          .toLowerCase()
          .replaceAll("ё", "е");
        if (
          words.some(
            (w) =>
              text.includes(w) ||
              post[5].split(" ").some((key) => w.startsWith(key)),
          )
        )
          out += newsRow(post, i);
      });
      if (q.length > 1) out += matchDept(q).map(contact).join("");
      if (/документ|постановлен|решени/.test(q) && !out)
        out += row("docs", "Документы");
      if (/эфир|глав[аы]|родин|видео|конференц|трансляц/.test(q))
        out += row(...live);
      if (
        /тури|гост|культур|путеше|прогул|посмотр|краснолес|токарев|чистые пруды|ясная поляна|виштын|пуща|гид|маршрут|башн|досуг/.test(
          q,
        )
      )
        out += row(...visit);
      if (
        out ||
        /телефон|позвон|контакт|при[её]мн|управлен|отдел|адрес|связ/.test(q)
      )
        out += row(...people);
      if (
        out ||
        /фонар|дорог|ям[ауы]|заяв|свет|обращ|освещ|жалоб|сообщ|проблем/.test(q)
      )
        out += row(...report);
    }
    show(
      q ? "Результаты поиска" : "Что вы ищете?",
      '<p id="term" class="sub"></p>' +
        (out ||
          "<p>По этому запросу ничего не найдено. Можно уточнить вопрос в приёмной.</p>" +
            cards([people, report, ["docs", "Документы"]])) +
        '<button class="primary" data-go="close">Вернуться на главную</button>',
    );
    $("term").textContent = q
      ? "«" + q + "» · Поиск по сайту"
      : "Выберите раздел или введите запрос на главной.";
  };
}

sync();
initVariantBIndex();

/* Variant B: Real-photo city gallery switcher (01 / 02 / 03) */
const citySlides = [
  {
    src: "assets/photo-platforma.jpg",
    alt: "Молодёжный центр «ПлатФорма» в Нестерове",
    tag: "Современный Нестеров",
    title: "Молодёжный центр «ПлатФорма»",
    note: "Стеклянный фасад и открытое общественное пространство в центре города",
    cta: "Эфиры и жизнь округа",
    go: "live",
  },
  {
    src: "assets/photo-firehouse.jpg",
    alt: "Историческое пожарное депо с башней-каланчой в Нестерове",
    tag: "Символ города",
    title: "Пожарное депо с башней-каланчой",
    note: "Ул. Загородная, 1 · исторический ориентир Нестерова",
    cta: "Открыть гид по округу",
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
