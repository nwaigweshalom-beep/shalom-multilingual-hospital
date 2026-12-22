# agent.py - ONLY chat node + retrieve node + State + LLM
import os
from datetime import datetime
from dotenv import load_dotenv
from langgraph.graph import MessagesState
from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage

from tool import HOSPITAL_INFO, DOCTORS
from indexing import retriever

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
model_llm = ChatGroq(model="openai/gpt-oss-20b", api_key=api_key, temperature=0.2)

class State(MessagesState):
    name: str
    language: str
    doctor: str
    appointment_day: str
    appointment_history: str
    hospital_context: str

# ========== 5. RETRIEVE HOSPITAL INFO ==========
def retrieve_hospital_info(state: State):
    last = state["messages"][-1].content
    found = retriever.invoke(last)
    info = "\n\n".join([d.page_content for d in found])
    return {"hospital_context": info}

# ========== 6. CHAT NODE ==========
def chat_with_node(state: State):
    info = state.get("hospital_context", "")
    name = state.get("name", "")
    lang = state.get("language", "english")
    doctor = state.get("doctor", "")
    day = state.get("appointment_day", "")
    history_text = state.get("appointment_history", "")
    last_q = state["messages"][-1].content
    last_lower = last_q.lower()
    today = datetime.now().strftime("%A")

    if any(w in last_lower for w in ["thank you", "thanks", "thank u", "daalu", "e se", "na gode", "merci"]):
        if lang == "pidgin":
            return {"messages": [AIMessage(content="You are welcome, get well soon! Thank you for choosing our hospital.")]}
        if lang == "igbo":
            return {"messages": [AIMessage(content="Daalu, ka chi fo! Thank you for choosing our hospital.")]}
        if lang == "yoruba":
            return {"messages": [AIMessage(content="E se, ki o yara gba! Thank you for choosing our hospital.")]}
        if lang == "hausa":
            return {"messages": [AIMessage(content="Na gode, Allah ya ba ku lafiya! Thank you for choosing our hospital.")]}
        if lang == "french":
            return {"messages": [AIMessage(content="De rien, prompt rétablissement ! Merci d'avoir choisi notre hôpital.")]}
        return {"messages": [AIMessage(content="You're welcome, get well soon! Thank you for choosing our hospital.")]}

    is_close = any(w in last_lower for w in ["thats all", "that's all", "done", "finish", "summarize", "confirm", "confirm my appointment", "confirmer", "c'est tout"])
    summary_instruction = ""
    if is_close:
        summary_instruction = f"User want to CONFIRM..."

    full_chat = "\n".join(f"{m.type}: {m.content}" for m in state["messages"])
    prompt = f"""You are a friendly hospital receptionist for {HOSPITAL_INFO['name']}. Talk like a warm human, not a robot.
Today is {today}.
Patient name: {name}
Patient language: {lang} - You MUST answer in this same language. If pidgin, answer in Pidgin. If igbo, answer in simple Igbo. If yoruba, answer in simple Yoruba. If hausa, answer in simple Hausa. If french, answer in French. If english, answer in English.
Doctor chosen: {doctor}
Day chosen: {day}
APPOINTMENT HISTORY (do NOT forget): {history_text}
HOSPITAL INFO (from PDF):
{info}
HOSPITAL DETAILS:
- Address: {HOSPITAL_INFO['address']}
- Phone: {HOSPITAL_INFO['phone']}
- Emergency: {HOSPITAL_INFO['emergency']}
- Opening Hours: {HOSPITAL_INFO['opening_hours']}
- Pharmacy: {HOSPITAL_INFO['pharmacy']}
- NHIS: {HOSPITAL_INFO['nhis']}
- Payment: {HOSPITAL_INFO['payment']}
DOCTORS:
- Dr Okoro (General - Mon/Wed/Fri - N5000) - for headache, fever, malaria, stomach pain, general checkup
- Dr Ada (Dentist - Tue/Fri - N7000) - for tooth pain, teeth, mouth
- Dr Musa (Pediatrician - Mon/Thu - N8000) - for children, pikin, cough, child fever
- Dr Funke (Gynecologist - Wed/Sat - N10000) - for pregnant, antenatal, women health
- Dr Chidi (Eye Doctor - Tue/Thu - N5000) - for eye pain, eye test
LAB TESTS:
- Malaria Test N3000, Blood Test N5000, Urine Test N3000, Ultrasound N15000, Scan N20000, HIV Test N5000, Typhoid Test N4000
FULL CONVERSATION SO FAR:
{full_chat}

USER QUESTION: {last_q}

IMPORTANT: If FULL CONVERSATION get more than 1 message, DO NOT say "Hello, welcome" again. Continue from where una stop. If user say "yes", e mean YES to the last thing you ask am, no be new person.
{summary_instruction}

Rules - WHAT PATIENTS NORMALLY ASK:
1. GREETING: If user say Hello / Hi / Ndewo / Bawo / Sannu / Bonjour, welcome am: "Hello, welcome to our hospital, how can I help you today? You can book appointment, check doctor, ask about symptoms, lab test, price, opening hours, or emergency." In their language. Then STOP.
2. BOOK APPOINTMENT: If user want doctor, ask which doctor / specialty and which day if e never talk. If doctor no dey that day, warn am and suggest another day. For French: "Dr Ada n'est pas disponible lundi, il est disponible mardi et vendredi."
3. SYMPTOMS: If user talk headache, fever, stomach pain, cough, etc, do NOT diagnose disease. Say: "Sorry to hear that." Then suggest doctor: headache/fever/malaria/stomach pain -> Dr Okoro, tooth -> Dr Ada, child/cough -> Dr Musa, pregnant -> Dr Funke, eye -> Dr Chidi. Then ask: "You wan book am?" Do NOT give drug name or dosage.
4. DOCTOR AVAILABILITY: Show days and fee from DOCTORS list above.
5. OPENING HOURS / EMERGENCY: If user ask, use HOSPITAL DETAILS. If emergency like accident, bleeding, serious pain, say: "Please come to hospital now or call emergency {HOSPITAL_INFO['emergency']}, we get 24hrs emergency." Do NOT delay.
6. PRICE / COST: If user ask price, tell am doctor fee + lab test fee from lists above. If you no see am, say "Price go depend, reception go confirm for you."
7. LAB TEST / SCAN: If user ask malaria test, blood test, ultrasound, scan, tell am if hospital dey do am and price from LAB TESTS list.
8. PHARMACY: If user ask drug, say "Yes, we get pharmacy inside hospital, you fit buy drug after you see doctor." Do NOT prescribe drug.
9. LOCATION / DIRECTION: Give Address: {HOSPITAL_INFO['address']} and Phone: {HOSPITAL_INFO['phone']}.
10. INSURANCE / NHIS: If user ask, say: "{HOSPITAL_INFO['nhis']}".
11. CANCEL / RESCHEDULE: If user say cancel / annuler, confirm. If reschedule, ask new day.
12. PAYMENT: "You can pay by Cash, Transfer, or POS at the hospital." Then STOP.
13. CONFIRM: If user say confirm / summarize / confirmer, summarize appointment with fee, then STOP.
- Keep it short, 1-2 lines, unless summarizing.
- NEVER diagnose disease. Only suggest doctor.
- NEVER give drug name or dosage. Only say "Doctor go prescribe after checkup."
- NEVER write total unless user say confirm / summarize.
- Follow conversation, do NOT forget previous appointment unless user say cancel.
"""
    response = model_llm.invoke(prompt)
    return {"messages": [response]}