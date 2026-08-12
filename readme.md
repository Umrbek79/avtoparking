<!-- SLIDE 1: TITLE -->
<div class="slide slide-title active" id="s1">
  <div class="title-logo">🅿️</div>
  <div class="badge badge-blue">Версия 2.0</div>
  <h1>Автоматик <span class="title-highlight">Парковка</span><br>Бошқарув Тизими</h1>
  <div class="divider"></div>
  <p class="subtitle">Камера орқали давлат рақамини автоматик таниш,<br>реал вақтда чиқиш хабарномаси ва тўлов бошқаруви</p>
  <div style="display:flex; gap:20px; margin-top:30px; flex-wrap:wrap;">
    <div style="display:flex;align-items:center;gap:8px;color:#4ade80;font-size:16px;">✅ WebSocket — онлайн хабарнома</div>
    <div style="display:flex;align-items:center;gap:8px;color:#60a5fa;font-size:16px;">📷 ANPR — автоматик рақам таниш</div>
    <div style="display:flex;align-items:center;gap:8px;color:#fb923c;font-size:16px;">🧾 Термопринтер чек чиқариш</div>
  </div>
  <span class="version-tag">avtoparking.uz · 2026 йил</span>
  <div class="slide-num">01 / 12</div>
</div>

<!-- SLIDE 2: OVERVIEW -->
<div class="slide slide-blue" id="s2">
  <div class="badge badge-blue">Умумий кўриниш</div>
  <h2>Тизим нима қилади?</h2>
  <div class="grid-3">
    <div class="card">
      <div class="card-icon">📷</div>
      <h3>Автоматик кириш/чиқиш</h3>
      <p>Камера давлат рақамини ўқийди — қўл билан ҳеч нарса киритиш шарт эмас</p>
    </div>
    <div class="card">
      <div class="card-icon">⚡</div>
      <h3>Реал вақтда хабарнома</h3>
      <p>WebSocket орқали чиқиш ойначаси 0.1 сонияда очилади</p>
    </div>
    <div class="card">
      <div class="card-icon">💰</div>
      <h3>Автоматик тариф ҳисоби</h3>
      <p>Стоянкада қанча вақт ўтирса — шунга қараб нарх автоматик ҳисобланади</p>
    </div>
    <div class="card">
      <div class="card-icon">🌟</div>
      <h3>ВИП ва абонемент</h3>
      <p>ВИП рўйхатидаги ёки абонемент сотиб олган машиналар учун бепул</p>
    </div>
    <div class="card">
      <div class="card-icon">🚫</div>
      <h3>Қора рўйхат</h3>
      <p>Муаммоли автомобиллар рўйхати — оператор дарҳол огоҳлантирилади</p>
    </div>
    <div class="card">
      <div class="card-icon">🔄</div>
      <h3>Такрорий ташриф бепул</h3>
      <p>Бугун тўлаган машина ҳалиги куни яна кирса — автоматик бепул</p>
    </div>
  </div>
  <div class="slide-num">02 / 12</div>
</div>

<!-- SLIDE 3: ENTRY/EXIT FLOW -->
<div class="slide slide-green" id="s3">
  <div class="badge badge-green">Жараён</div>
  <h2>Кириш ва чиқиш жараёни</h2>
  <div class="steps">
    <div class="step">
      <div class="step-circle" style="background:rgba(34,197,94,0.2);color:#4ade80;">📷</div>
      <div class="step-label">Камера рақамни ўқийди</div>
    </div>
    <div class="step-arrow">→</div>
    <div class="step">
      <div class="step-circle" style="background:rgba(59,130,246,0.2);color:#60a5fa;">🖥️</div>
      <div class="step-label">Тизим сессия очади</div>
    </div>
    <div class="step-arrow">→</div>
    <div class="step">
      <div class="step-circle" style="background:rgba(249,115,22,0.2);color:#fb923c;">📷</div>
      <div class="step-label">Чиқишда камера яна ўқийди</div>
    </div>
    <div class="step-arrow">→</div>
    <div class="step">
      <div class="step-circle" style="background:rgba(168,85,247,0.2);color:#c084fc;">⚡</div>
      <div class="step-label">WebSocket орқали хабар</div>
    </div>
    <div class="step-arrow">→</div>
    <div class="step">
      <div class="step-circle" style="background:rgba(20,184,166,0.2);color:#2dd4bf;">👨‍💼</div>
      <div class="step-label">Оператор ойнача кўради</div>
    </div>
    <div class="step-arrow">→</div>
    <div class="step">
      <div class="step-circle" style="background:rgba(239,68,68,0.2);color:#f87171;">🚧</div>
      <div class="step-label">Оператор шлагбаум очади</div>
    </div>
  </div>
  <div style="margin-top:30px;">
    <div class="mock-ui" style="max-width:700px;">
      <div class="mock-header">
        <div class="mock-dot" style="background:#ef4444;"></div>
        <div class="mock-dot" style="background:#f59e0b;"></div>
        <div class="mock-dot" style="background:#22c55e;"></div>
        <span class="mock-title-bar">Чиқиш ойначаси — реал вақтда</span>
      </div>
      <div class="mock-body">
        <div style="display:flex;align-items:center;justify-content:space-between;">
          <div>
            <div style="font-size:28px;font-weight:700;color:#f1f5f9;">80C784EB</div>
            <div style="font-size:13px;color:#64748b;margin-top:4px;">Кириш: 10:04 · Чиқиш: 11:09 · 1ч 4мин</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:26px;font-weight:700;color:#4ade80;">5 000 сўм</div>
            <div class="tag tag-orange" style="margin-top:6px;">⏳ Тасдиқ кутилмоқда</div>
          </div>
        </div>
        <div style="display:flex;gap:10px;margin-top:14px;">
          <button style="flex:1;background:#22c55e;border:none;color:#fff;padding:10px;border-radius:8px;font-size:14px;cursor:pointer;">✓ Тўловни тасдиқлаш</button>
          <button style="flex:1;background:#334155;border:none;color:#94a3b8;padding:10px;border-radius:8px;font-size:14px;cursor:pointer;">✕ Ёпиш</button>
        </div>
      </div>
    </div>
  </div>
  <div class="slide-num">03 / 12</div>
</div>

<!-- SLIDE 4: DASHBOARD -->
<div class="slide slide-blue" id="s4">
  <div class="badge badge-blue">Дашборд</div>
  <h2>Оператор дашборди</h2>
  <div class="mock-ui">
    <div class="mock-header">
      <div class="mock-dot" style="background:#ef4444;"></div>
      <div class="mock-dot" style="background:#f59e0b;"></div>
      <div class="mock-dot" style="background:#22c55e;"></div>
      <span class="mock-title-bar">avtoparking.uz — Парковка №1 Бошқарув Панели</span>
    </div>
    <div class="mock-body">
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-val text-blue">12</div>
          <div class="stat-lbl">Ҳозир стоянкада</div>
        </div>
        <div class="stat-card">
          <div class="stat-val text-green">47</div>
          <div class="stat-lbl">Бугун чиқди</div>
        </div>
        <div class="stat-card">
          <div class="stat-val text-orange">235 000</div>
          <div class="stat-lbl">Бугунги тушум (сўм)</div>
        </div>
        <div class="stat-card">
          <div class="stat-val text-purple">3</div>
          <div class="stat-lbl">ВИП машина</div>
        </div>
      </div>
      <table class="table-mock">
        <thead>
          <tr>
            <th>Давлат рақами</th>
            <th>Кириш вақти</th>
            <th>Чиқиш вақти</th>
            <th>Давомийлик</th>
            <th>Ҳолат</th>
            <th>Сумма</th>
          </tr>
        </thead>
        <tbody>
          <tr><td>01A777AA</td><td>09:15</td><td>—</td><td>2ч 45мин</td><td><span class="tag tag-blue">Стоянкада</span></td><td>—</td></tr>
          <tr><td>80C784EB</td><td>10:04</td><td>11:09</td><td>1ч 5мин</td><td><span class="tag tag-green">Тўланди</span></td><td>5 000 сўм</td></tr>
          <tr><td>10F001TT</td><td>08:30</td><td>10:10</td><td>1ч 40мин</td><td><span class="tag tag-purple">ВИП</span></td><td>Бепул</td></tr>
          <tr><td>70B123CC</td><td>11:20</td><td>—</td><td>1ч 40мин</td><td><span class="tag tag-red">Қора рўйхат</span></td><td>—</td></tr>
        </tbody>
      </table>
    </div>
  </div>
  <div class="slide-num">04 / 12</div>
</div>

<!-- SLIDE 5: TARIFFS -->
<div class="slide slide-orange" id="s5">
  <div class="badge badge-orange">Тариф тизими</div>
  <h2>Вақтга асосланган тарифлар</h2>
  <div class="two-col">
    <div>
      <p>Ҳар бир парковка учун алоҳида тариф жадвали созланади. Тизим машинанинг стоянкада ўтирган вақтига қараб автоматик нарх ҳисоблайди.</p>
      <br>
      <div class="tarif-row">
        <div class="tarif-time">0 — 10 дақиқа</div>
        <div class="tarif-bar"><div class="tarif-fill" style="width:10%;background:#22c55e;"></div></div>
        <div class="tarif-price" style="color:#4ade80;">Бепул</div>
      </div>
      <div class="tarif-row">
        <div class="tarif-time">10 — 60 дақиқа</div>
        <div class="tarif-bar"><div class="tarif-fill" style="width:40%;"></div></div>
        <div class="tarif-price">3 000 сўм</div>
      </div>
      <div class="tarif-row">
        <div class="tarif-time">60 — 180 дақиқа</div>
        <div class="tarif-bar"><div class="tarif-fill" style="width:70%;"></div></div>
        <div class="tarif-price">5 000 сўм</div>
      </div>
      <div class="tarif-row">
        <div class="tarif-time">180 — 1440 дақиқа</div>
        <div class="tarif-bar"><div class="tarif-fill" style="width:90%;"></div></div>
        <div class="tarif-price">10 000 сўм</div>
      </div>
      <div class="tarif-row">
        <div class="tarif-time">1440+ дақиқа (кўп кун)</div>
        <div class="tarif-bar"><div class="tarif-fill" style="width:100%;background:linear-gradient(to right,#f97316,#ef4444);"></div></div>
        <div class="tarif-price">× кунлар</div>
      </div>
    </div>
    <div>
      <ul class="feat-list">
        <li>Ҳар бир парковка учун ўз тарифи</li>
        <li>Чексиз тариф диапазонлари қўшиш мумкин</li>
        <li>Агар машина охирги диапазондан ошса — охирги тариф ишлайди</li>
        <li>Кўп кунлик стоянка учун: кунлар сони × нарх</li>
        <li>Иш вақтидан ташқари кирган машиналар — <span class="text-green">бепул</span></li>
        <li>Тарифлар кэшда сақланади — тезлик оптималлаштирилган</li>
      </ul>
      <br>
      <div class="card" style="border-color:rgba(249,115,22,0.3);">
        <h3 style="color:#fb923c;">⚙️ Созлаш осон</h3>
        <p>Администратор исталган вақт браузердан тариф жадвалини ўзгартира олади. Ўзгариш дарҳол кучга киради.</p>
      </div>
    </div>
  </div>
  <div class="slide-num">05 / 12</div>
</div>

<!-- SLIDE 6: VIP -->
<div class="slide slide-purple" id="s6">
  <div class="badge badge-purple">ВИП рўйхат</div>
  <h2>ВИП автомобиллар — доим бепул</h2>
  <div class="two-col">
    <div>
      <ul class="feat-list" style="margin-top:10px;">
        <li>ВИП рўйхатига давлат рақами қўшилади</li>
        <li>Рўйхатдаги машина чиқишда <span class="text-purple">автоматик бепул</span></li>
        <li>Оператор экранида <span class="tag tag-purple">ВИП</span> белгиси кўринади</li>
        <li>Рўйхат кэшда сақланади — серверга юк туширилган</li>
        <li>Ҳар бир парковка ўз ВИП рўйхатини бошқаради</li>
      </ul>
      <br>
      <div class="mock-ui">
        <div class="mock-header">
          <div class="mock-dot" style="background:#a855f7;"></div>
          <span class="mock-title-bar">ВИП рўйхати</span>
        </div>
        <div class="mock-body">
          <table class="table-mock">
            <thead><tr><th>Давлат рақами</th><th>Изоҳ</th><th>Қўшилди</th></tr></thead>
            <tbody>
              <tr><td><span class="tag tag-purple">10F001TT</span></td><td>Директор</td><td>01.01.2026</td></tr>
              <tr><td><span class="tag tag-purple">30A000BB</span></td><td>Инвестор</td><td>15.02.2026</td></tr>
              <tr><td><span class="tag tag-purple">01B555AA</span></td><td>Ҳамкор</td><td>10.03.2026</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
    <div>
      <div class="card" style="border-color:rgba(168,85,247,0.3); margin-bottom:16px;">
        <div class="card-icon">🌟</div>
        <h3 style="color:#c084fc;">Абонемент ҳам ВИП каби ишлайди</h3>
        <p>Абонемент сотиб олган машина ҳам тўловдан озод — тизим мудат тугамаганини текширади.</p>
      </div>
      <div class="card" style="border-color:rgba(168,85,247,0.3);">
        <div class="card-icon">⚡</div>
        <h3 style="color:#c084fc;">Текширув тезлиги</h3>
        <p>ВИП рўйхати 60 сония кэшда сақланади. Ҳар бир чиқишда базага мурожаат йўқ — жуда тез.</p>
      </div>
    </div>
  </div>
  <div class="slide-num">06 / 12</div>
</div>

<!-- SLIDE 7: ABONEMENT -->
<div class="slide slide-teal" id="s7">
  <div class="badge badge-teal">Абонемент</div>
  <h2>Ойлик ва йиллик абонемент</h2>
  <div class="grid-4" style="margin-bottom:24px;">
    <div class="card" style="text-align:center; border-color:rgba(20,184,166,0.3);">
      <div class="card-icon">📅</div>
      <h3 style="color:#2dd4bf;">1 ойлик</h3>
      <p style="font-size:20px;color:#f1f5f9;font-weight:700;margin-top:8px;">60 000 сўм</p>
    </div>
    <div class="card" style="text-align:center; border-color:rgba(20,184,166,0.3);">
      <div class="card-icon">📅</div>
      <h3 style="color:#2dd4bf;">3 ойлик</h3>
      <p style="font-size:20px;color:#f1f5f9;font-weight:700;margin-top:8px;">180 000 сўм</p>
    </div>
    <div class="card" style="text-align:center; border-color:rgba(20,184,166,0.3);">
      <div class="card-icon">📅</div>
      <h3 style="color:#2dd4bf;">6 ойлик</h3>
      <p style="font-size:20px;color:#f1f5f9;font-weight:700;margin-top:8px;">360 000 сўм</p>
    </div>
    <div class="card" style="text-align:center; border-color:rgba(20,184,166,0.3);">
      <div class="card-icon">🏆</div>
      <h3 style="color:#2dd4bf;">Йиллик</h3>
      <p style="font-size:20px;color:#f1f5f9;font-weight:700;margin-top:8px;">720 000 сўм</p>
    </div>
  </div>
  <div class="two-col">
    <ul class="feat-list">
      <li>Абонемент сотиб олиш учун рақам ва телефон киритилади</li>
      <li>Муддат тугаш санаси автоматик ҳисобланади</li>
      <li>Муддат давомида машина <span class="text-teal">чексиз бепул</span> чиқиш</li>
      <li>Муддат ўтса — оддий тариф ишга тушади</li>
      <li>SMS хабарнома: абонемент тугаши ҳақида</li>
    </ul>
    <div class="mock-ui">
      <div class="mock-header">
        <div class="mock-dot" style="background:#14b8a6;"></div>
        <span class="mock-title-bar">Абонемент рўйхати</span>
      </div>
      <div class="mock-body">
        <table class="table-mock">
          <thead><tr><th>Рақам</th><th>Тариф</th><th>Тугайди</th><th>Ҳолат</th></tr></thead>
          <tbody>
            <tr><td>01A100BB</td><td>3 ойлик</td><td>15.06.2026</td><td><span class="tag tag-green">Актив</span></td></tr>
            <tr><td>30B200AA</td><td>Йиллик</td><td>01.01.2027</td><td><span class="tag tag-green">Актив</span></td></tr>
            <tr><td>10C300TT</td><td>1 ойлик</td><td>05.04.2026</td><td><span class="tag tag-red">Тугаган</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="slide-num">07 / 12</div>
</div>

<!-- SLIDE 8: BLACKLIST -->
<div class="slide slide-red" id="s8">
  <div class="badge badge-red">Қора рўйхат</div>
  <h2>Муаммоли автомобиллар назорати</h2>
  <div class="two-col">
    <div>
      <ul class="feat-list">
        <li>Исталган машинани қора рўйхатга қўшиш</li>
        <li>Оператор экранида <span class="tag tag-red" style="font-size:14px;">⚠ Қора рўйхат</span> огоҳлантириш</li>
        <li>Чиқишда автоматик аниқланади</li>
        <li>Сабаб кўрсатиш мумкин: қарздорлик, қоида бузиш ва бошқалар</li>
        <li>"Чиқишда қўшилди" — ўзбек тилида: <span class="text-red">«Чиқишда қўшилди»</span></li>
        <li>Рўйхат барча парковкаларда умумий — бир марта қўшилади</li>
      </ul>
      <br>
      <div class="card" style="border-color:rgba(239,68,68,0.3);">
        <h3 style="color:#f87171;">🔍 Автоматик текшириш</h3>
        <p>Ҳар бир чиқишда тизим рақамни қора рўйхатга солиштиради. Кэш туфайли текшириш миллисониялар олади.</p>
      </div>
    </div>
    <div>
      <div class="mock-ui">
        <div class="mock-header">
          <div class="mock-dot" style="background:#ef4444;"></div>
          <span class="mock-title-bar">Қора рўйхат</span>
        </div>
        <div class="mock-body">
          <table class="table-mock">
            <thead><tr><th>Давлат рақами</th><th>Сабаб</th><th>Сана</th></tr></thead>
            <tbody>
              <tr><td><span class="tag tag-red">70B123CC</span></td><td>Чиқишда қўшилди</td><td>29.04.2026</td></tr>
              <tr><td><span class="tag tag-red">01F999AA</span></td><td>Қарздорлик</td><td>15.03.2026</td></tr>
              <tr><td><span class="tag tag-red">30G555BB</span></td><td>Қоида бузиш</td><td>01.02.2026</td></tr>
            </tbody>
          </table>
          <br>
          <div style="background:rgba(239,68,68,0.1);border:1px solid rgba(239,68,68,0.3);border-radius:8px;padding:10px 14px;">
            <div style="color:#f87171;font-size:14px;font-weight:600;">⚠ 70B123CC — ҚОРА РЎЙХАТ</div>
            <div style="color:#64748b;font-size:12px;margin-top:4px;">Сабаб: Чиқишда қўшилди · 29.04.2026</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="slide-num">08 / 12</div>
</div>

<!-- SLIDE 9: REPEAT VISIT -->
<div class="slide slide-green" id="s9">
  <div class="badge badge-green">Такрорий ташриф</div>
  <h2>Бугун тўлаган — кейинги кириш бепул</h2>
  <div class="two-col" style="align-items:center;">
    <div>
      <p>Агар машина бугун бир марта тўлов қилган бўлса, ҳалиги куни яна кирса — <span class="text-green">автоматик бепул</span>.</p>
      <br>
      <div class="steps" style="flex-direction:column; gap:12px;">
        <div style="display:flex;align-items:center;gap:16px;">
          <div class="step-circle" style="background:rgba(34,197,94,0.2);color:#4ade80;min-width:48px;height:48px;">1</div>
          <div style="font-size:16px;color:#cbd5e1;">Машина кирди → чиқди → 5 000 сўм тўлади</div>
        </div>
        <div style="display:flex;align-items:center;gap:16px;padding-left:24px;color:#334155;">↓</div>
        <div style="display:flex;align-items:center;gap:16px;">
          <div class="step-circle" style="background:rgba(34,197,94,0.2);color:#4ade80;min-width:48px;height:48px;">2</div>
          <div style="font-size:16px;color:#cbd5e1;">Машина яна кирди — ҳалиги кун давомида</div>
        </div>
        <div style="display:flex;align-items:center;gap:16px;padding-left:24px;color:#334155;">↓</div>
        <div style="display:flex;align-items:center;gap:16px;">
          <div class="step-circle" style="background:rgba(34,197,94,0.2);color:#4ade80;min-width:48px;height:48px;">✓</div>
          <div style="font-size:16px;color:#4ade80;font-weight:600;">Тизим автоматик «Бепул» деб белгилайди</div>
        </div>
      </div>
    </div>
    <div>
      <div class="card" style="border-color:rgba(34,197,94,0.3);margin-bottom:16px;">
        <h3 style="color:#4ade80;">🔧 Техник ишлаш принципи</h3>
        <p>Тизим ўша куни тасдиқланган ва суммаси > 0 бўлган сессияни базадан излайди. Натижа 5 дақиқа кэшда сақланади.</p>
      </div>
      <div class="card" style="border-color:rgba(34,197,94,0.3);">
        <h3 style="color:#4ade80;">📅 Кун ўтса</h3>
        <p>Эртаси куни кирса — оддий тариф бўйича тўлайди. Имтиёз фақат ўша куни ишлайди.</p>
      </div>
    </div>
  </div>
  <div class="slide-num">09 / 12</div>
</div>

<!-- SLIDE 10: WEBSOCKET (was 11) -->
<div class="slide slide-purple" id="s10">
  <div class="badge badge-purple">WebSocket технологияси</div>
  <h2>Реал вақтда — 0.1 сонияда хабар</h2>
  <div class="ws-flow">
    <div class="ws-box">
      <div class="icon">📷</div>
      <div style="font-size:15px;font-weight:600;color:#e2e8f0;">Камера</div>
      <div class="lbl">Рақам таниди</div>
    </div>
    <div class="ws-arrow">→</div>
    <div class="ws-box">
      <div class="icon">🖥️</div>
      <div style="font-size:15px;font-weight:600;color:#e2e8f0;">Django сервер</div>
      <div class="lbl">Чиқишни қайд этди</div>
    </div>
    <div class="ws-arrow">→</div>
    <div class="ws-box" style="border-color:rgba(220,38,38,0.4);">
      <div class="icon">⚡</div>
      <div style="font-size:15px;font-weight:600;color:#f87171;">Redis</div>
      <div class="lbl">Channel Layer</div>
    </div>
    <div class="ws-arrow">→</div>
    <div class="ws-box" style="border-color:rgba(168,85,247,0.4);">
      <div class="icon">🔌</div>
      <div style="font-size:15px;font-weight:600;color:#c084fc;">WebSocket</div>
      <div class="lbl">wss://avtoparking.uz/ws/exits/</div>
    </div>
    <div class="ws-arrow">→</div>
    <div class="ws-box">
      <div class="icon">👨‍💼</div>
      <div style="font-size:15px;font-weight:600;color:#e2e8f0;">Оператор</div>
      <div class="lbl">Ойнача очилди + 🔔</div>
    </div>
  </div>
  <div class="grid-3" style="margin-top:30px;">
    <div class="card" style="border-color:rgba(168,85,247,0.3);">
      <h3 style="color:#c084fc;">🔔 Товуш сигнал</h3>
      <p>Чиқиш ойначаси очилиши билан браузер товуш беради — оператор эшитади</p>
    </div>
    <div class="card" style="border-color:rgba(168,85,247,0.3);">
      <h3 style="color:#c084fc;">🔄 Автоматик резерв</h3>
      <p>WebSocket узилса — тизим 1 сониялик поллингга ўтади. Уланиш тикланса қайтади</p>
    </div>
    <div class="card" style="border-color:rgba(168,85,247,0.3);">
      <h3 style="color:#c084fc;">📊 Солиштирма</h3>
      <p>Поллинг: 1-2 сония кечикиш. WebSocket: &lt;100 миллисония. 10-20x тезроқ</p>
    </div>
  </div>
  <div class="slide-num">10 / 12</div>
</div>

<!-- SLIDE 11: SETTINGS (was 12) -->
<div class="slide slide-teal" id="s11">
  <div class="badge badge-teal">Созламалар</div>
  <h2>Парковка созламалари</h2>
  <div class="two-col">
    <div>
      <ul class="feat-list">
        <li><span class="text-teal">Иш бошлаш вақти</span> — масалан: 08:00</li>
        <li><span class="text-teal">Иш тугаш вақти</span> — масалан: 22:00</li>
        <li>Иш вақтидан ташқари кирган машина — бепул</li>
        <li><span class="text-teal">Авто-ёпиш</span> — N кун ўтган очиқ сессиялар автоматик ёпилади</li>
        <li><span class="text-teal">Чек чиқариш</span> — ёқилса термопринтерга юборади</li>
      </ul>
    </div>
    <div>
      <div class="mock-ui">
        <div class="mock-header">
          <div class="mock-dot" style="background:#14b8a6;"></div>
          <span class="mock-title-bar">Парковка созламалари</span>
        </div>
        <div class="mock-body" style="display:flex;flex-direction:column;gap:16px;">
          <div>
            <div style="font-size:12px;color:#64748b;margin-bottom:6px;">ИШ ВАҚТИ</div>
            <div style="display:flex;gap:10px;">
              <div style="flex:1;background:#0f172a;border:1px solid #334155;border-radius:8px;padding:8px 12px;color:#e2e8f0;font-size:14px;">08:00</div>
              <div style="color:#64748b;padding:8px;">—</div>
              <div style="flex:1;background:#0f172a;border:1px solid #334155;border-radius:8px;padding:8px 12px;color:#e2e8f0;font-size:14px;">22:00</div>
            </div>
          </div>
          <div>
            <div style="font-size:12px;color:#64748b;margin-bottom:6px;">АВТО-ЁПИШ (КУН)</div>
            <div style="background:#0f172a;border:1px solid #334155;border-radius:8px;padding:8px 12px;color:#e2e8f0;font-size:14px;">3</div>
          </div>
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <div style="font-size:14px;color:#e2e8f0;">Чек чиқариш</div>
            <div style="width:44px;height:24px;background:#14b8a6;border-radius:12px;position:relative;">
              <div style="width:18px;height:18px;background:#fff;border-radius:50%;position:absolute;right:3px;top:3px;"></div>
            </div>
          </div>
          <div>
            <button style="width:100%;background:#14b8a6;border:none;color:#fff;padding:10px;border-radius:8px;font-size:14px;cursor:pointer;">Сақлаш</button>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="slide-num">11 / 12</div>
</div>

<!-- SLIDE 12: SUMMARY (was 14) -->
<div class="slide slide-title" id="s12">
  <div class="badge badge-green">Хулоса</div>
  <h2>Тизимнинг афзалликлари</h2>
  <div class="grid-2" style="margin-top:10px;">
    <ul class="feat-list">
      <li>Камера орқали <strong>тўлиқ автоматик</strong> кириш/чиқиш</li>
      <li>WebSocket туфайли <strong>&lt;0.1 сония</strong>да хабар</li>
      <li>Тариф, ВИП, абонемент — <strong>мослашувчан</strong> созлаш</li>
      <li>Қора рўйхат — барча парковкаларда <strong>умумий</strong></li>
      <li>Такрорий ташриф — мижозлар учун <strong>қулайлик</strong></li>
      <li>Термопринтерда <strong>автоматик чек</strong> чиқариш</li>
    </ul>
    <ul class="feat-list">
      <li>Кэш туфайли <strong>кам юк</strong> — серверга ортиқча мурожаат йўқ</li>
      <li>Nginx медиа файлларни <strong>бевосита узатади</strong></li>
      <li>WebSocket узилса — <strong>поллинг резерви</strong> ишга тушади</li>
      <li>Бир интерфейсдан <strong>кўп парковка</strong> бошқариш</li>
      <li>Иш вақтидан ташқари — <strong>автоматик бепул</strong></li>
      <li>Ҳар бир парковка учун <strong>алоҳида созламалар</strong></li>
    </ul>
  </div>  
</div>

