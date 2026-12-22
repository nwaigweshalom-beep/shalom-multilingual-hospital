import fitz  # PyMuPDF

doc = fitz.open()

NAVY = (0.04, 0.16, 0.30)
TEAL = (0.0, 0.55, 0.55)
DARK = (0.15, 0.15, 0.15)
GREY = (0.45, 0.45, 0.45)

# --- PAGE 1 - COVER ---
p = doc.new_page(width=595, height=842)
p.draw_rect(fitz.Rect(0,0,595,842), color=NAVY, fill=NAVY)
p.insert_text((40, 160), "SHALOM", fontsize=52, color=(1,1,1), fontname="hebo")
p.insert_text((40, 215), "MULTILINGUAL", fontsize=38, color=(0,0.85,0.85), fontname="hebo")
p.insert_text((40, 260), "HOSPITAL", fontsize=38, color=(1,1,1), fontname="hebo")
p.insert_text((40, 310), "Healthcare that speaks your language.", fontsize=14, color=(0.85,0.9,0.95), fontname="helv")
p.insert_text((40, 335), "English  •  Pidgin  •  Igbo  •  Yoruba  •  Hausa  •  French", fontsize=10, color=(1,1,1), fontname="helv")

p.draw_rect(fitz.Rect(40, 380, 515, 560), color=(1,1,1), fill=(1,1,1))
p.insert_text((60, 410), "AI-POWERED HOSPITAL ASSISTANT", fontsize=10, color=TEAL, fontname="hebo")
p.insert_text((60, 440), "Book appointments. Ask questions.", fontsize=15, color=DARK, fontname="hebo")
p.insert_text((60, 465), "Understand your health — in your own language.", fontsize=15, color=DARK, fontname="hebo")
p.insert_text((60, 500), "Built with LangGraph  •  RAG  •  FAISS  •  Hugging Face", fontsize=10, color=GREY, fontname="helv")
p.insert_text((60, 525), "Safety-first: No final diagnosis. Always refers to a doctor.", fontsize=9, color=GREY, fontname="helv")

# --- PAGE 2 - LANGUAGES ---
p = doc.new_page(width=595, height=842)
p.draw_rect(fitz.Rect(0,0,595,110), color=NAVY, fill=NAVY)
p.insert_text((40, 70), "6 Languages, One Hospital", fontsize=26, color=(1,1,1), fontname="hebo")
y = 150
languages = [
    "English:  How can we help you today?",
    "Pidgin:  How we fit help you today?",
    "Igbo:  Kedu ka anyi ga-esi nyere gi aka taa?",
    "Yoruba:  Bawo ni a se le ran e lowo loni?",
    "Hausa:  Yaya za mu iya taimaka muku yau?",
    "French:  Comment pouvons-nous vous aider aujourd'hui?",
    "",
    "Same question. Same care. Different language.",
    "",
    "Patient speaks his language.",
    "Doctor understands. No confusion.",
]
for line in languages:
    p.insert_text((40, y), line, fontsize=12, color=DARK, fontname="helv")
    y += 30

# --- PAGE 3 - FEATURES & SAFETY ---
p = doc.new_page(width=595, height=842)
p.draw_rect(fitz.Rect(0,0,595,110), color=NAVY, fill=NAVY)
p.insert_text((40, 70), "What The System Does", fontsize=26, color=(1,1,1), fontname="hebo")
y = 150
features = [
    "Multilingual Chat - 6 Languages including French",
    "Appointment Booking - Department, doctor, date & time",
    "Hospital Info - Opening hours, departments, location",
    "Symptom Guidance - General info only, no diagnosis",
    "Translation Help - Patient <-> Doctor live translation",
    "",
    "SAFETY RULES:",
    "1. NEVER give a final diagnosis",
    "2. NEVER prescribe dosage for a specific person",
    "3. ALWAYS say: Please see a doctor",
    "4. NEVER invent hours, prices, or doctor names",
    "5. If unsure, say I don't know",
]
for line in features:
    p.insert_text((40, y), line, fontsize=12, color=DARK, fontname="helv")
    y += 28

# --- PAGE 4 - ROADMAP ---
p = doc.new_page(width=595, height=842)
p.draw_rect(fitz.Rect(0,0,595,110), color=NAVY, fill=NAVY)
p.insert_text((40, 70), "Roadmap & Impact", fontsize=26, color=(1,1,1), fontname="hebo")
y = 150
roadmap = [
    "PHASE 1 - Foundation: venv, FAISS, safety guardrail",
    "PHASE 2 - Multilingual: English + Pidgin + French first",
    "PHASE 3 - Booking + RAG: Real hospital data",
    "PHASE 4 - Testing & Launch: Test with real patients",
    "",
    "IMPACT:",
    "- Less fear for patients who don't speak English",
    "- French patients from Cameroon / Benin feel welcome",
    "- Faster appointments, less queue confusion",
    "- Safer AI - no false diagnosis",
]
for line in roadmap:
    p.insert_text((40, y), line, fontsize=12, color=DARK, fontname="helv")
    y += 28

doc.save("shalom_hospital.pdf")
print("PDF created: shalom_hospital.pdf")
