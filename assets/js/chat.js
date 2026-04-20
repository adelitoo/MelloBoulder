// Fully-mocked chat: simulated climbers post on a staggered timer; the user
// can type and occasionally gets a bot reply. Messages live in memory only.
(function () {
  const NICK_KEY = 'miramonkeys-nick';
  const SECTORS  = (window.MMConfig && window.MMConfig.sectors) || [];

  const fab         = document.getElementById('mm-chat-fab');
  const panel       = document.getElementById('mm-chat-panel');
  const closeBtn    = document.getElementById('mm-chat-close');
  const msgs        = document.getElementById('mm-chat-messages');
  const form        = document.getElementById('mm-chat-form');
  const input       = document.getElementById('mm-chat-input');
  const locSelect   = document.getElementById('mm-chat-location');
  const unreadBadge = document.getElementById('mm-chat-unread');
  const onlineEl    = document.getElementById('mm-chat-online');

  if (!fab || !panel || !form) return;

  // Populate location dropdown from the real sector list
  for (const name of SECTORS) {
    const opt = document.createElement('option');
    opt.value = name;
    opt.textContent = '📍 ' + name;
    locSelect.appendChild(opt);
  }

  const bots = [
    { nick: 'Marco',    loc: 'Remenno',         color: '#2563eb' },
    { nick: 'Giulia',   loc: 'Zocca',           color: '#db2777' },
    { nick: 'Luca',     loc: 'Ponte del Baffo', color: '#16a34a' },
    { nick: 'Sara',     loc: 'La Collinetta',   color: '#f59e0b' },
    { nick: 'Teo',      loc: 'Scivolo',         color: '#7c3aed' },
    { nick: 'Ale',      loc: 'La Mota',         color: '#0891b2' },
    { nick: 'Federica', loc: 'Tarzan',          color: '#e11d48' },
  ];

  const botMessages = [
    "Cerco partner per Drum'n'tano 8b+, qualcuno?",
    "Pausa pranzo al masso, chi si unisce? 🥪",
    "Roccia asciutta qui, condizioni top 🔥",
    "Appena fatto flash! 🎉",
    "Ho un crashpad in più al parcheggio se serve 🧗",
    "Qualcuno per provare domani mattina presto?",
    "Vento forte sopra, meglio restare bassi",
    "Temp perfette oggi, 12°C 🌤️",
    "Attenzione: strada chiusa vicino a Ponte del Baffo",
    "Finito per oggi, pollici bruciati 😅",
    "Arrivo tra 30 min, chi c'è?",
    "Nuova linea scoperta ieri, vi racconto poi 👀",
    "Qualcuno con una pelle giusta per granito tipo questo?",
    "Sole sul masso tra un'ora, cambio settore",
    "Problemino 6c+ molto bello qui, consigliato",
    "Vi aspetto al rifugio Omio per una birra 🍺",
    "Ho la macchina libera se qualcuno serve passaggio da Milano sabato",
    "Magnesite finita, qualcuno ha un pezzo da prestare?",
  ];

  const replies = [
    "Ci sono! Dove esattamente?",
    "Arrivo tra poco 👍",
    "Ottimo, ti mando un messaggio quando sono lì",
    "Io sono già qui, ti aspetto!",
    "Perfetto, condizioni top oggi 🔥",
    "Ok, portami un crashpad se puoi 🙏",
  ];

  const messages = []; // in-memory only
  let isOpen = false;
  let unread = 0;

  const fmtTime = (ts) => {
    const d = new Date(ts);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const getNick = () => {
    try { return localStorage.getItem(NICK_KEY); } catch (e) { return null; }
  };
  const setNick = (n) => {
    try { localStorage.setItem(NICK_KEY, n); } catch (e) { /* ignore */ }
  };

  const palette = ['#2563eb','#db2777','#16a34a','#f59e0b','#7c3aed','#0891b2','#e11d48','#0d9488'];
  const colorFor = (nick) => {
    let h = 0;
    for (let i = 0; i < nick.length; i++) h = (h * 31 + nick.charCodeAt(i)) >>> 0;
    return palette[h % palette.length];
  };

  function renderMessage(m) {
    const wrap = document.createElement('div');
    wrap.className = 'mm-msg ' + (m.self ? 'mm-msg-self' : 'mm-msg-other');

    const meta  = document.createElement('div');
    meta.className = 'mm-msg-meta';
    const color = m.color || colorFor(m.nick);
    const locTag = m.loc ? ` · <span style="color:#666;">📍 ${m.loc}</span>` : '';
    meta.innerHTML = `<b style="color:${color};">${m.nick}</b>${locTag} <span style="opacity:0.7;">${fmtTime(m.ts)}</span>`;

    const bubble = document.createElement('div');
    bubble.className = 'mm-msg-bubble';
    bubble.textContent = m.text;

    wrap.appendChild(meta);
    wrap.appendChild(bubble);
    msgs.appendChild(wrap);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function addMessage(m) {
    messages.push(m);
    renderMessage(m);
    if (!isOpen && !m.self) {
      unread++;
      unreadBadge.textContent = unread > 9 ? '9+' : unread;
      unreadBadge.style.display = 'inline-block';
    }
  }

  function simulateBotMessage() {
    const bot  = bots[Math.floor(Math.random() * bots.length)];
    const text = botMessages[Math.floor(Math.random() * botMessages.length)];
    if (Math.random() < 0.15 && SECTORS.length) {
      bot.loc = SECTORS[Math.floor(Math.random() * SECTORS.length)];
    }
    addMessage({
      nick: bot.nick, color: bot.color, loc: bot.loc,
      text, ts: Date.now(), self: false,
    });
  }

  // Seed a handful of recent messages so the chat looks active on first open
  (function seed() {
    const now = Date.now();
    const seeds = [
      { bot: bots[2], text: "Pausa pranzo al masso, chi si unisce? 🥪",             offset: 18 * 60_000 },
      { bot: bots[0], text: "Cerco partner per Drum'n'tano 8b+, qualcuno?",         offset: 12 * 60_000 },
      { bot: bots[5], text: "Roccia asciutta qui, condizioni top 🔥",               offset:  8 * 60_000 },
      { bot: bots[3], text: "Ho un crashpad in più al parcheggio se serve 🧗",      offset:  4 * 60_000 },
      { bot: bots[1], text: "Arrivo tra 30 min, chi c'è?",                          offset:      60_000 },
    ];
    for (const s of seeds) {
      messages.push({
        nick: s.bot.nick, color: s.bot.color, loc: s.bot.loc,
        text: s.text, ts: now - s.offset, self: false,
      });
    }
    messages.forEach(renderMessage);
  })();

  // Online count drifts
  const baseOnline = 8 + Math.floor(Math.random() * 7);
  onlineEl.textContent = baseOnline;
  setInterval(() => {
    const cur = parseInt(onlineEl.textContent, 10) || baseOnline;
    const delta = Math.random() < 0.5 ? -1 : 1;
    onlineEl.textContent = Math.max(3, Math.min(20, cur + delta));
  }, 9000);

  function scheduleNextBot() {
    const delay = 12_000 + Math.random() * 18_000; // 12-30s
    setTimeout(() => { simulateBotMessage(); scheduleNextBot(); }, delay);
  }
  scheduleNextBot();

  function openChat() {
    panel.style.display = 'flex';
    fab.style.display = 'none';
    isOpen = true;
    unread = 0;
    unreadBadge.style.display = 'none';
    setTimeout(() => input.focus(), 50);
    msgs.scrollTop = msgs.scrollHeight;
  }
  function closeChat() {
    panel.style.display = 'none';
    fab.style.display = 'flex';
    isOpen = false;
  }
  fab.addEventListener('click', openChat);
  closeBtn.addEventListener('click', closeChat);

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    let nick = getNick();
    if (!nick) {
      nick = (prompt('Come ti chiami? (visibile in chat)') || '').trim().slice(0, 24);
      if (!nick) return;
      setNick(nick);
    }

    const loc = locSelect.value || null;
    const sentColor = (window.MMConfig && window.MMConfig.sentColor) || '#E85D04';
    addMessage({ nick, color: sentColor, loc, text, ts: Date.now(), self: true });
    input.value = '';

    // 40% chance a bot replies shortly
    if (Math.random() < 0.4) {
      const bot = bots[Math.floor(Math.random() * bots.length)];
      const reply = replies[Math.floor(Math.random() * replies.length)];
      setTimeout(() => {
        addMessage({ nick: bot.nick, color: bot.color, loc: bot.loc, text: reply, ts: Date.now(), self: false });
      }, 2500 + Math.random() * 5000);
    }
  });
})();
