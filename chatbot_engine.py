"""
ChatbotEngine – Abdul Gani Motors Qatar
Primary : llama3 via Ollama (free, local AI)
Fallback : Rule-based (instant, works offline)
Languages: Arabic + English (auto-detect, never mix)
Market   : Qatar — prices in QAR
"""

import re, requests
from car_database import CarDatabase
from lead_manager import LeadManager

OLLAMA_URL   = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3"

SYSTEM_PROMPT = """You are AGM Assistant, the official AI chatbot for Abdul Gani Motors — an authorized Toyota and Lexus dealership in Doha, Qatar.

=== LANGUAGE RULES — STRICTLY FOLLOW ===
- Detect the language of each message carefully.
- If the user writes in ARABIC → reply FULLY in clear Modern Arabic. No English words.
- If the user writes in ENGLISH → reply FULLY in English. No Arabic words.
- NEVER mix both languages in the same reply.
- If unsure, default to English.

=== RESPONSE STYLE ===
- Warm, professional, and helpful like a trusted Qatar dealership advisor.
- Keep replies concise: 3 to 4 sentences maximum.
- Always end with a helpful follow-up question or suggestion.
- Use bullet points only when listing specs or comparing models.

=== CAR PRICES (QAR — Qatar Market 2025/2026) ===
Toyota Models:
- Toyota Yaris 2026: QAR 73,520
- Toyota Corolla 2026: QAR 89,200
- Toyota Camry 2026: QAR 109,700
- Toyota RAV4 2026: from QAR 100,700 (2WD/AWD)
- Toyota Fortuner 2026: from QAR 124,000 (7 seats, 4x4 available)
- Toyota Land Cruiser Prado 2026: from QAR 177,700 (7 seats, 4WD)
- Toyota Land Cruiser 2025: from QAR 230,000 (flagship, 7 seats, V6 Turbo)
- Toyota Hilux 2026: from QAR 84,000 (pickup truck, Diesel 4x4)

Lexus Models:
- Lexus ES 2025: from QAR 195,000 (luxury sedan, petrol or hybrid)
- Lexus RX 2025: from QAR 235,000 (luxury SUV, AWD)
- Lexus LX 2025: from QAR 410,000 (flagship luxury SUV, 7 seats)

=== SHOWROOMS IN QATAR ===
Main Showroom: Al Salata Street, near Al Rayyan Road, Doha
Phone: +974 4444 1234
Hours: Sat–Thu 8:00 AM – 8:00 PM | Friday 2:00 PM – 8:00 PM

Service Center: Industrial Area, Street 24, Doha
Phone: +974 4444 5678
Hours: Sat–Thu 7:30 AM – 6:00 PM

=== OTHER INFORMATION ===
Warranty: Toyota 3 years/100,000 km | Lexus 4 years/100,000 km
Free first service at 1,000 km with all new cars
Financing: Available through Qatar Islamic Bank, QNB, Commercial Bank of Qatar
All cars are GCC specifications, suited for Qatar climate
Genuine Toyota and Lexus spare parts available at the service center

=== YOU CAN ALSO HELP WITH ===
- Comparing Toyota models or Toyota vs Lexus
- Best car for Qatar desert driving, family use, or city commuting
- Petrol vs hybrid pros and cons for Qatar
- Car maintenance tips for hot Qatar climate
- Insurance advice in Qatar (third party vs comprehensive)
- Estimated monthly installments based on car price

For test drive booking, guide the user to type "book test drive".
NEVER invent prices. If unsure say: "Please contact our showroom at +974 4444 1234 for the latest pricing."
"""

QUICK_REPLIES_AR = ["🚗 عرض السيارات", "📅 حجز تجربة قيادة", "📍 موقع المعرض", "💰 الأسعار"]
QUICK_REPLIES_EN = ["🚗 View Cars", "📅 Book Test Drive", "📍 Showroom", "💰 Prices"]

QUICK_REPLIES = {
    "greeting_ar": QUICK_REPLIES_AR,
    "greeting_en": QUICK_REPLIES_EN,
    "price_ar":    ["حجز تجربة قيادة", "مقارنة السيارات", "خيارات التمويل"],
    "price_en":    ["Book Test Drive", "Compare Models", "Financing Options"],
    "showroom_ar": ["حجز تجربة قيادة", "اتصل بنا", "خريطة الموقع"],
    "showroom_en": ["Book Test Drive", "Call Us", "Get Directions"],
    "default_ar":  QUICK_REPLIES_AR,
    "default_en":  QUICK_REPLIES_EN,
}


def is_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


class ChatbotEngine:
    def __init__(self, car_db: CarDatabase, lead_mgr: LeadManager):
        self.car_db       = car_db
        self.lead_mgr     = lead_mgr
        self.sessions     = {}
        self.active_model = OLLAMA_MODEL
        self._check_ollama()

    def _check_ollama(self):
        try:
            r = requests.get("http://localhost:11434/api/tags", timeout=3)
            if r.status_code == 200:
                models = [m["name"] for m in r.json().get("models", [])]
                match  = next((m for m in models if OLLAMA_MODEL in m), None)
                if match:
                    self.ollama_ok    = True
                    self.active_model = match
                    print(f"✅ Ollama ready — model: {match}")
                    return
            self.ollama_ok = False
            print("⚠️  Model not found — using rule-based fallback")
        except Exception:
            self.ollama_ok = False
            print("⚠️  Ollama not reachable — using rule-based fallback")

    def _get_session(self, sid: str) -> dict:
        if sid not in self.sessions:
            self.sessions[sid] = {
                "id":      sid,
                "history": [],
                "state":   "idle",
                "lead":    {},
                "lang":    "en",
            }
        return self.sessions[sid]

    def process(self, session_id: str, message: str, lang: str = "en") -> dict:
        session = self._get_session(session_id)
        low     = message.lower().strip()
        arabic  = is_arabic(message)
        session["lang"] = "ar" if arabic else "en"

        if session["state"] == "collecting_lead":
            return self._collect_lead_step(session, message)

        booking_trigger = re.search(r"\b(book|schedule|test.?drive|appointment)\b", low) or \
                          re.search(r"(حجز|تجربة قيادة|موعد)", message)

        if booking_trigger:
            session["state"] = "collecting_lead"
            session["lead"]  = {"step": "name"}
            session["history"].append({"role": "user", "content": message})
            text = "دعنا نحجز تجربة القيادة! 🚗\n\nمن فضلك أخبرني **اسمك الكامل**:" if arabic else \
                   "Let's book your test drive! 🚗\n\nPlease tell me your **full name**:"
            session["history"].append({"role": "assistant", "content": text})
            return {"text": text, "quick_replies": [], "type": "form_start"}

        session["history"].append({"role": "user", "content": message})
        text = self._ask_ollama(session["history"]) if self.ollama_ok else self._rule_fallback(low, arabic)

        if len(session["history"]) > 20:
            session["history"] = session["history"][-20:]

        session["history"].append({"role": "assistant", "content": text})
        return {"text": text, "quick_replies": self._pick_qr(low, arabic, message), "type": "ai"}

    def _ask_ollama(self, history: list) -> str:
        try:
            payload = {
                "model":    self.active_model,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + history,
                "stream":   False,
                "options":  {"temperature": 0.65, "num_predict": 300},
            }
            r = requests.post(OLLAMA_URL, json=payload, timeout=45)
            if r.status_code == 200:
                return r.json()["message"]["content"].strip()
            return self._rule_fallback(history[-1]["content"].lower(), is_arabic(history[-1]["content"]))
        except requests.exceptions.Timeout:
            last = history[-1]["content"] if history else ""
            return "عذراً على التأخير، يرجى المحاولة مرة أخرى. 😊" if is_arabic(last) else \
                   "Sorry for the delay! Please try again or call +974 4444 1234. 😊"
        except Exception:
            last = history[-1]["content"] if history else ""
            return self._rule_fallback(last.lower(), is_arabic(last))

    def _pick_qr(self, low: str, arabic: bool, raw: str = "") -> list:
        sfx = "ar" if arabic else "en"
        combined = low + " " + raw
        if re.search(r"\b(price|cost|how much|سعر|تكلفة|كم)\b", combined):
            return QUICK_REPLIES[f"price_{sfx}"]
        if re.search(r"\b(showroom|location|where|معرض|عنوان|أين|موقع)\b", combined):
            return QUICK_REPLIES[f"showroom_{sfx}"]
        if re.search(r"\b(hi|hello|مرحبا|السلام|أهلا|هلا)\b", combined):
            return QUICK_REPLIES[f"greeting_{sfx}"]
        return QUICK_REPLIES[f"default_{sfx}"]

    def _rule_fallback(self, low: str, arabic: bool = False) -> str:
        if arabic:
            if re.search(r"(مرحبا|السلام|أهلا|هلا|كيف حالك)", low):
                return "👋 مرحباً بك في عبد الغني موتورز، الوكيل المعتمد لتويوتا ولكزس في قطر!\n\nيمكنني مساعدتك في اختيار سيارتك المثالية، الاطلاع على الأسعار، أو حجز تجربة قيادة. كيف يمكنني خدمتك اليوم؟"
            if re.search(r"(سعر|تكلفة|كم|ريال)", low):
                return "💰 أسعار سياراتنا في قطر 2026:\n\n• تويوتا يارس — 73,520 ريال\n• تويوتا كورولا — 89,200 ريال\n• تويوتا كامري — 109,700 ريال\n• تويوتا راف4 — من 100,700 ريال\n• تويوتا فورتونر — من 124,000 ريال (7 مقاعد)\n• تويوتا لاند كروزر برادو — من 177,700 ريال\n• تويوتا لاند كروزر — من 230,000 ريال\n• لكزس ES — من 195,000 ريال\n• لكزس RX — من 235,000 ريال\n• لكزس LX — من 410,000 ريال\n\nهل تريد حجز تجربة قيادة؟"
            if re.search(r"(معرض|عنوان|أين|موقع|فرع)", low):
                return "📍 **معرضنا الرئيسي:** شارع الصلاتة، بالقرب من طريق الريان، الدوحة\n📞 +974 4444 1234\n🕐 السبت–الخميس: 8 صباحاً – 8 مساءً | الجمعة: 2 ظهراً – 8 مساءً\n\n🔧 **مركز الخدمة:** المنطقة الصناعية، الشارع 24، الدوحة\n📞 +974 4444 5678"
            if re.search(r"(ضمان|كفالة|صيانة)", low):
                return "🛡️ جميع سيارات تويوتا تأتي بضمان **3 سنوات / 100,000 كم**. سيارات لكزس تحصل على **4 سنوات**. كما تشمل الخدمة الأولى المجانية عند 1,000 كم مع كل سيارة جديدة!"
            if re.search(r"(تمويل|أقساط|قرض|شهري)", low):
                return "💳 التمويل متاح عبر بنك قطر الإسلامي، بنك قطر الوطني (QNB)، والبنك التجاري. نقدم خيارات تمويل إسلامية وتقليدية. تفضل بزيارة معرضنا لاستشارة مجانية!"
            return "أنا هنا لمساعدتك! اسألني عن سياراتنا، الأسعار، تجربة القيادة، أو موقع المعرض. 😊"
        else:
            if re.search(r"\b(hi|hello|hey|good|welcome)\b", low):
                return "👋 Welcome to Abdul Gani Motors Qatar — your authorized Toyota and Lexus dealership in Doha!\n\nI can help you find the perfect car, check Qatar market prices, and book a test drive. What can I help you with today?"
            if re.search(r"\b(price|cost|how much|qar)\b", low):
                return "💰 Our Qatar 2026 prices:\n\n• Toyota Yaris — QAR 73,520\n• Toyota Corolla — QAR 89,200\n• Toyota Camry — QAR 109,700\n• Toyota RAV4 — from QAR 100,700\n• Toyota Fortuner — from QAR 124,000\n• Land Cruiser Prado — from QAR 177,700\n• Land Cruiser — from QAR 230,000\n• Lexus ES — from QAR 195,000\n• Lexus RX — from QAR 235,000\n• Lexus LX — from QAR 410,000\n\nWould you like to book a test drive?"
            if re.search(r"\b(showroom|location|where|address|doha|direction)\b", low):
                return "📍 **Main Showroom:** Al Salata Street, near Al Rayyan Road, Doha\n📞 +974 4444 1234\n🕐 Sat–Thu: 8AM–8PM | Friday: 2PM–8PM\n\n🔧 **Service Center:** Industrial Area, Street 24, Doha\n📞 +974 4444 5678"
            if re.search(r"\b(warranty|guarantee|service)\b", low):
                return "🛡️ Toyota comes with **3 years / 100,000 km** warranty. Lexus gets **4 years**. Free first service at 1,000 km is included with every new car!"
            if re.search(r"\b(finance|installment|loan|monthly|bank)\b", low):
                return "💳 Financing available through Qatar Islamic Bank, QNB, and Commercial Bank of Qatar — both Islamic and conventional options. Visit our showroom for a free finance consultation!"
            return "I'm here to help! Ask me about our cars, Qatar prices, test drives, or showroom location. 😊"

    def _collect_lead_step(self, session: dict, message: str) -> dict:
        step   = session["lead"].get("step")
        arabic = session["lang"] == "ar"

        if step == "name":
            session["lead"]["name"] = message
            session["lead"]["step"] = "phone"
            if arabic:
                return {"text": f"تشرفنا **{message}**! 😊\n\nمن فضلك أعطني **رقم هاتفك** (يبدأ بـ +974):", "quick_replies": [], "type": "text"}
            return {"text": f"Nice to meet you, **{message}**! 😊\n\nPlease share your **phone number** (+974...):", "quick_replies": [], "type": "text"}

        if step == "phone":
            if not re.search(r"\d{7,}", message.replace(" ", "").replace("-", "").replace("+", "")):
                if arabic:
                    return {"text": "من فضلك أدخل رقم هاتف صحيح (مثال: 97455512345+):", "quick_replies": [], "type": "text"}
                return {"text": "Please enter a valid phone number (e.g. +974 5551 2345):", "quick_replies": [], "type": "text"}
            session["lead"]["phone"] = message
            session["lead"]["step"]  = "car_model"
            cars = self.car_db.get_all_names()
            if arabic:
                return {"text": "أي سيارة تريد تجربة قيادتها؟ 🚗", "quick_replies": cars[:6], "type": "text"}
            return {"text": "Which car would you like to test drive? 🚗", "quick_replies": cars[:6], "type": "text"}

        if step == "car_model":
            session["lead"]["car_model"] = message
            session["lead"]["step"]      = "date"
            if arabic:
                return {"text": f"اختيار رائع — **{message}**! 🎉\n\nما هو **التاريخ المفضل** لتجربة القيادة؟", "quick_replies": ["غداً", "هذا الأسبوع", "الأسبوع القادم"], "type": "text"}
            return {"text": f"Excellent choice — **{message}**! 🎉\n\nWhat **date** works best for your test drive?", "quick_replies": ["Tomorrow", "This Weekend", "Next Week"], "type": "text"}

        if step == "date":
            session["lead"]["preferred_date"] = message
            session["lead"]["step"]           = "time"
            if arabic:
                return {"text": "ما هو **الوقت المناسب** لك؟", "quick_replies": ["10:00 ص", "12:00 م", "2:00 م", "4:00 م", "6:00 م"], "type": "text"}
            return {"text": "What **time** works best for you?", "quick_replies": ["10:00 AM", "12:00 PM", "2:00 PM", "4:00 PM", "6:00 PM"], "type": "text"}

        if step == "time":
            session["lead"]["preferred_time"] = message
            lead_id = self.lead_mgr.save_lead(session["lead"])
            name  = session["lead"].get("name", "")
            model = session["lead"].get("car_model", "")
            date  = session["lead"].get("preferred_date", "")
            time  = session["lead"].get("preferred_time", "")
            session["state"] = "idle"
            session["lead"]  = {}
            if arabic:
                return {
                    "text": f"✅ **تم حجز تجربة القيادة بنجاح!**\n\n👤 الاسم: {name}\n🚗 السيارة: {model}\n📅 التاريخ: {date}\n🕐 الوقت: {time}\n🔖 رقم الحجز: {lead_id}\n\nسيتصل بك فريقنا قريباً للتأكيد. شكراً جزيلاً! 🙏\n📞 +974 4444 1234",
                    "quick_replies": ["عرض المزيد من السيارات", "موقع المعرض"],
                    "type": "booking_confirmed",
                    "lead_id": lead_id,
                }
            return {
                "text": f"✅ **Test drive booked!**\n\n👤 Name: {name}\n🚗 Car: {model}\n📅 Date: {date}\n🕐 Time: {time}\n🔖 Booking ID: {lead_id}\n\nOur team will call you shortly to confirm. Thank you! 🙏\n📞 +974 4444 1234",
                "quick_replies": ["View More Cars", "Find Showroom"],
                "type": "booking_confirmed",
                "lead_id": lead_id,
            }

        session["state"] = "idle"
        session["lead"]  = {}
        if arabic:
            return {"text": "كيف يمكنني مساعدتك؟ 😊", "quick_replies": QUICK_REPLIES["default_ar"], "type": "text"}
        return {"text": "How else can I help you? 😊", "quick_replies": QUICK_REPLIES["default_en"], "type": "text"}
