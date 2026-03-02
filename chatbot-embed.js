/**
 * Abdul Gani Motors – Chat Widget Embed Script
 * 
 * Usage: Add ONE line to your website's <body> tag:
 * <script src="https://your-server.com/chatbot-embed.js"><\/script>
 * 
 * The widget will appear automatically as a floating button.
 */

(function () {
  const API_BASE = "http://localhost:8000/api";  // ← Change to your server URL
  const SESSION_ID = "sess_" + Math.random().toString(36).slice(2, 10);
  let isOpen = false;
  let isTyping = false;

  // ── Inject CSS ─────────────────────────────────────────────────────────────
  const style = document.createElement("style");
  style.textContent = `
    #agm-chat-fab {
      position:fixed; bottom:24px; right:24px; z-index:99999;
      width:60px; height:60px; border-radius:50%;
      background:linear-gradient(135deg,#C8102E,#E8213C);
      border:none; cursor:pointer;
      box-shadow:0 8px 24px rgba(200,16,46,0.4);
      font-size:26px; color:white;
      display:flex; align-items:center; justify-content:center;
      transition:transform 0.2s, box-shadow 0.2s;
    }
    #agm-chat-fab:hover { transform:scale(1.08); box-shadow:0 12px 32px rgba(200,16,46,0.5); }
    #agm-chat-fab .badge {
      position:absolute; top:-4px; right:-4px;
      width:18px; height:18px; border-radius:50%;
      background:#4ADE80; border:2px solid white;
      font-size:9px; font-weight:700; display:flex;
      align-items:center; justify-content:center; color:#0D1B3E;
    }
    #agm-chat-panel {
      position:fixed; bottom:96px; right:24px; z-index:99998;
      width:380px; height:550px; max-height:80vh;
      background:white; border-radius:16px;
      box-shadow:0 24px 64px rgba(13,27,62,0.22);
      display:flex; flex-direction:column; overflow:hidden;
      transform:scale(0.8) translateY(20px); opacity:0; pointer-events:none;
      transition:all 0.3s cubic-bezier(0.34,1.56,0.64,1);
      font-family:'DM Sans',system-ui,sans-serif;
    }
    #agm-chat-panel.open { transform:scale(1) translateY(0); opacity:1; pointer-events:all; }
    @media(max-width:480px) {
      #agm-chat-panel { width:calc(100vw - 24px); right:12px; bottom:84px; }
    }
    .agm-header {
      background:linear-gradient(135deg,#0D1B3E,#1A3060);
      padding:14px 16px; display:flex; align-items:center; gap:10px; flex-shrink:0;
    }
    .agm-av { width:36px; height:36px; background:#C8102E; border-radius:10px;
      display:flex; align-items:center; justify-content:center; font-size:18px; }
    .agm-title { color:white; font-size:14px; font-weight:700; }
    .agm-sub { color:rgba(255,255,255,0.6); font-size:11px; }
    .agm-close { margin-left:auto; background:rgba(255,255,255,0.12); border:none;
      color:white; width:28px; height:28px; border-radius:7px; cursor:pointer; font-size:14px; }
    .agm-stripe { height:3px; background:linear-gradient(90deg,#C8102E,#FF4560); flex-shrink:0; }
    .agm-body { flex:1; overflow-y:auto; padding:12px; display:flex; flex-direction:column;
      gap:10px; background:#F2F5FA; scroll-behavior:smooth; }
    .agm-body::-webkit-scrollbar{width:3px;} .agm-body::-webkit-scrollbar-thumb{background:#D0D8E8;border-radius:2px;}
    .agm-row { display:flex; gap:6px; animation:agmIn 0.25s ease both; }
    @keyframes agmIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
    .agm-row.user{flex-direction:row-reverse;}
    .agm-av2 { width:24px; height:24px; border-radius:7px; display:flex; align-items:center;
      justify-content:center; font-size:12px; flex-shrink:0; margin-top:auto; }
    .agm-bot-av{background:#0D1B3E;} .agm-user-av{background:#C8102E;}
    .agm-bubble { max-width:82%; padding:9px 12px; border-radius:12px; line-height:1.5; font-size:13px; }
    .agm-bubble.bot{background:white;color:#0D1B3E;border-radius:12px 12px 12px 3px;box-shadow:0 2px 6px rgba(13,27,62,0.07);}
    .agm-bubble.user{background:linear-gradient(135deg,#C8102E,#E8213C);color:white;border-radius:12px 12px 3px 12px;}
    .agm-qr { display:flex; flex-wrap:wrap; gap:6px; padding:6px 12px 8px; flex-shrink:0; }
    .agm-qr-btn { background:white; border:1.5px solid #C8D3E8; color:#0D1B3E;
      padding:6px 12px; border-radius:100px; font-size:11px; font-weight:500;
      cursor:pointer; font-family:inherit; transition:all 0.18s; white-space:nowrap; }
    .agm-qr-btn:hover{background:#0D1B3E;border-color:#0D1B3E;color:white;}
    .agm-typing { display:flex; align-items:center; gap:3px; padding:9px 12px;
      background:white; border-radius:12px 12px 12px 3px; width:fit-content;
      box-shadow:0 2px 6px rgba(13,27,62,0.07); }
    .agm-dot { width:5px; height:5px; background:#8A9BB8; border-radius:50%;
      animation:agmBounce 1.2s infinite ease-in-out; }
    .agm-dot:nth-child(2){animation-delay:0.2s;} .agm-dot:nth-child(3){animation-delay:0.4s;}
    @keyframes agmBounce{0%,80%,100%{transform:scale(0.7);opacity:0.5}40%{transform:scale(1);opacity:1}}
    .agm-footer { background:white; border-top:1px solid #E4E9F2; padding:10px 12px; flex-shrink:0; }
    .agm-input-row { display:flex; gap:8px; align-items:center; }
    .agm-input { flex:1; background:#F2F5FA; border:1.5px solid #E4E9F2; border-radius:10px;
      padding:9px 12px; font-family:inherit; font-size:13px; color:#0D1B3E; outline:none;
      transition:border-color 0.2s; }
    .agm-input:focus{border-color:#C8102E;} .agm-input::placeholder{color:#B0BAD0;}
    .agm-send { background:#C8102E; border:none; color:white; width:36px; height:36px;
      border-radius:9px; cursor:pointer; font-size:15px; transition:all 0.18s;
      display:flex; align-items:center; justify-content:center; flex-shrink:0; }
    .agm-send:hover{background:#9E0B24;}
    .agm-brand { text-align:center; margin-top:6px; font-size:10px; color:#B0BAD0; }
    .agm-brand b{color:#C8102E;}
  `;
  document.head.appendChild(style);

  // ── Build DOM ──────────────────────────────────────────────────────────────
  document.body.insertAdjacentHTML("beforeend", `
    <button id="agm-chat-fab" onclick="window.agmToggle()">
      <span id="agm-fab-icon">💬</span>
      <span class="badge">AI</span>
    </button>
    <div id="agm-chat-panel">
      <div class="agm-header">
        <div class="agm-av">🤖</div>
        <div>
          <div class="agm-title">AGM Assistant</div>
          <div class="agm-sub">● Online · Replies instantly</div>
        </div>
        <button class="agm-close" onclick="window.agmToggle()">✕</button>
      </div>
      <div class="agm-stripe"></div>
      <div class="agm-body" id="agm-body"></div>
      <div class="agm-qr" id="agm-qr"></div>
      <div class="agm-footer">
        <div class="agm-input-row">
          <input class="agm-input" id="agm-input" placeholder="Ask about cars, prices…" />
          <button class="agm-send" onclick="window.agmSend()">➤</button>
        </div>
        <div class="agm-brand">Powered by <b>AGM AI</b> · Abdul Gani Motors</div>
      </div>
    </div>
  `);

  // ── Input handler ──────────────────────────────────────────────────────────
  document.getElementById("agm-input").addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); window.agmSend(); }
  });

  // ── Toggle ─────────────────────────────────────────────────────────────────
  window.agmToggle = function () {
    isOpen = !isOpen;
    document.getElementById("agm-chat-panel").classList.toggle("open", isOpen);
    document.getElementById("agm-fab-icon").textContent = isOpen ? "✕" : "💬";
    if (isOpen && document.getElementById("agm-body").children.length === 0) {
      setTimeout(() => window.agmAddBot({
        text: "👋 Welcome to **Abdul Gani Motors**!\n\nI can help you find the perfect Toyota or Lexus, compare models, and book a test drive.\n\nWhat can I help you with?",
        quick_replies: ["🚗 Find a Car", "📊 Compare Models", "📅 Book Test Drive", "📍 Showroom"]
      }), 300);
    }
  };

  // ── Send ───────────────────────────────────────────────────────────────────
  window.agmSend = async function (text) {
    const input = document.getElementById("agm-input");
    const msg = text || input.value.trim();
    if (!msg || isTyping) return;
    input.value = "";
    agmClearQR();
    agmAddUser(msg);
    agmShowTyping();
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: SESSION_ID, message: msg })
      });
      const data = await res.json();
      agmHideTyping();
      window.agmAddBot(data.response);
    } catch {
      agmHideTyping();
      window.agmAddBot({
        text: "I can help with car info, test drives, and showroom locations. What would you like?",
        quick_replies: ["🚗 View Cars", "📅 Book Test Drive", "📍 Showroom"]
      });
    }
  };

  // ── Render ─────────────────────────────────────────────────────────────────
  function agmAddUser(text) {
    const row = document.createElement("div");
    row.className = "agm-row user";
    row.innerHTML = `<div class="agm-av2 agm-user-av">👤</div><div class="agm-bubble user">${esc(text)}</div>`;
    document.getElementById("agm-body").appendChild(row);
    agmScroll();
  }

  window.agmAddBot = function (resp) {
    const row = document.createElement("div");
    row.className = "agm-row bot";
    const text = typeof resp === "string" ? resp : (resp.text || "");
    row.innerHTML = `<div class="agm-av2 agm-bot-av">🤖</div><div class="agm-bubble bot">${fmt(text)}</div>`;
    document.getElementById("agm-body").appendChild(row);
    if (resp.quick_replies && resp.quick_replies.length) {
      const qr = document.getElementById("agm-qr");
      qr.innerHTML = "";
      resp.quick_replies.forEach(r => {
        const btn = document.createElement("button");
        btn.className = "agm-qr-btn";
        btn.textContent = r;
        btn.onclick = () => { agmClearQR(); window.agmSend(r); };
        qr.appendChild(btn);
      });
    }
    agmScroll();
  };

  function agmShowTyping() {
    isTyping = true;
    const row = document.createElement("div");
    row.className = "agm-row bot"; row.id = "agm-typing";
    row.innerHTML = `<div class="agm-av2 agm-bot-av">🤖</div><div class="agm-typing"><div class="agm-dot"></div><div class="agm-dot"></div><div class="agm-dot"></div></div>`;
    document.getElementById("agm-body").appendChild(row);
    agmScroll();
  }

  function agmHideTyping() {
    isTyping = false;
    const el = document.getElementById("agm-typing");
    if (el) el.remove();
  }

  function agmClearQR() { document.getElementById("agm-qr").innerHTML = ""; }
  function agmScroll() { const b = document.getElementById("agm-body"); setTimeout(() => { b.scrollTop = b.scrollHeight; }, 50); }
  function esc(t) { return t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); }
  function fmt(t) { return t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/\*\*(.*?)\*\*/g,"<strong>$1</strong>").replace(/\*(.*?)\*/g,"<em>$1</em>").replace(/\n/g,"<br>"); }
})();
