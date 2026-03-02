# 🚗 Abdul Gani Motors – AI Chatbot

> **Free-tier, production-ready** conversational AI assistant for Toyota/Lexus dealerships.
> No WhatsApp Business API. No Twilio. No paid LLMs required.

---

## 📁 Project Structure

```
abdulgani-chatbot/
├── backend/
│   ├── main.py              ← FastAPI server (main entry point)
│   ├── chatbot_engine.py    ← Intent detection + conversation logic
│   ├── car_database.py      ← Car catalog (easy to extend)
│   ├── lead_manager.py      ← Lead storage (JSON files, upgrade to DB later)
│   ├── admin_routes.py      ← Admin API endpoints
│   └── requirements.txt
├── frontend/
│   ├── chat-widget.html     ← Full demo page (open directly in browser)
│   ├── chatbot-embed.js     ← ONE script tag → floating widget on any site
│   └── admin-dashboard.html ← Lead management dashboard
└── data/
    ├── showrooms.json       ← Showroom locations
    ├── leads.json           ← Auto-created when first lead is saved
    └── feedback.json        ← Auto-created when first feedback is saved
```

---

## 🚀 Quick Start (Free, Zero Cost)

### Step 1 – Install backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```
Backend runs at `http://localhost:8000`

### Step 2 – Open the chat
```bash
# Just open this file in your browser:
open frontend/chat-widget.html

# Or open admin dashboard:
open frontend/admin-dashboard.html
```

### Step 3 – Embed on Abdul Gani Motors website
Add ONE line before `</body>` on your website:
```html
<script src="https://your-server.com/chatbot-embed.js"></script>
```
That's it! A floating red chat button appears on every page.

---

## 🆓 Free Tier Architecture

| Component | Free Solution | Paid Upgrade |
|-----------|--------------|--------------|
| **LLM / AI** | Ollama (local, offline) | OpenAI GPT-4 |
| **Database** | JSON files | PostgreSQL / MongoDB |
| **Messaging** | Website widget only | WhatsApp Web.js (unofficial) |
| **CRM** | leads.json | Zoho / HubSpot API |
| **Hosting** | Your own PC / VPS | AWS / Azure |
| **Analytics** | Admin dashboard | Power BI |

**Total monthly cost for free tier: PKR 0** ✅

---

## 🤖 Enable Free Local LLM (Ollama)

Ollama gives you GPT-quality responses running 100% on your own machine — free forever.

```bash
# 1. Install Ollama
curl https://ollama.ai/install.sh | sh

# 2. Download a model (Llama 3.2 is excellent, ~2GB)
ollama pull llama3.2

# 3. Start Ollama (runs in background)
ollama serve

# 4. Now restart the chatbot — it will auto-detect Ollama
python main.py
```

The chatbot will log: `✅ Ollama LLM connected (free local inference)`

---

## 📱 Website Integration (Abdul Gani Motors)

### Option A – Floating Widget (Recommended)
```html
<!-- In website's <head> -->
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">

<!-- Before </body> -->
<script>
  // Configure before loading
  window.AGM_CONFIG = {
    apiBase: "https://api.abdulganimitores.com",  // Your server
    brandName: "Abdul Gani Motors",
    primaryColor: "#C8102E",
  };
</script>
<script src="https://your-server.com/chatbot-embed.js"></script>
```

### Option B – Inline Chat Section
Embed `chat-widget.html` content inside a page section.

---

## 🔧 Customize the Car Catalog

Edit `backend/car_database.py` – just add entries to the `CARS` list:

```python
{
    "id": "fortuner-legender",
    "name": "Toyota Fortuner Legender",
    "brand": "Toyota",
    "fuel": "Diesel",
    "seats": 7,
    "price_pkr": 14500000,
    "price_usd": 52000,
    "price_display": "PKR 1.45 Crore",
    "tagline": "The ultimate SUV for Pakistan's roads.",
    "specs": {
        "Engine": "2.8L Diesel",
        "Power": "204 hp",
        # ... add more specs
    },
}
```

---

## 💡 Improvements Roadmap (Free → Paid)

### Phase 1 – Free (Current)
- [x] Rule-based intent detection
- [x] Multi-turn conversation (test drive booking flow)
- [x] Car comparison engine
- [x] Smart recommendations based on budget/family size
- [x] Lead capture to JSON
- [x] Admin dashboard
- [x] Embeddable widget
- [x] Offline fallback responses

### Phase 2 – Enhanced Free
- [ ] **Ollama LLM** – natural language understanding (llama3.2 model)
- [ ] **Arabic language support** – translate responses for Urdu/Arabic speakers
- [ ] **Google Sheets integration** – leads auto-saved to a Google Sheet (free)
- [ ] **Email alerts** – Gmail SMTP (free) when new lead arrives
- [ ] **WhatsApp Web.js** – unofficial WhatsApp bot using QR scan (free)

### Phase 3 – Professional (Optional Paid)
- [ ] OpenAI GPT-4 for richer responses
- [ ] PostgreSQL for lead database
- [ ] CRM integration (Zoho free tier → HubSpot → Salesforce)
- [ ] Appointment calendar sync (Google Calendar API – free)
- [ ] Multi-branch routing
- [ ] Car image carousel in widget

---

## 📊 Admin Dashboard

Open `frontend/admin-dashboard.html` to:
- View all test drive leads
- See pending vs confirmed bookings
- Monitor average customer rating
- Refresh in real-time (auto-updates every 30s)

**Pro tip:** Host the admin dashboard on a private URL or add basic password protection.

---

## 🔒 Security Notes for Production

```python
# In main.py, restrict CORS to your domain only:
allow_origins=["https://abdulganimitores.com"]

# Add a simple API key check:
from fastapi import Header, HTTPException

async def verify_key(x_api_key: str = Header(...)):
    if x_api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=403)
```

---

## 📞 Contact & Support

Built for **Abdul Gani Motors** – Toyota / Lexus Dealership
- Website: abdulganimitores.com
- Chatbot API: `http://localhost:8000/docs` (FastAPI auto-docs)

---

*This project uses only open-source, free tools. No WhatsApp Business API, no Twilio, no paid LLM required.*
