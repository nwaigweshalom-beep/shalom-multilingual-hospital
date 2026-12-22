import re 
from datetime import datetime

DOCTORS = {
    "dr okoro": {"specialty": "general", "days":["monday", "friday", "wednesday,"], "fee": 5000},
    "dr ada": {"specialty": "dentist", "days":["tuesday", "friday"], "fee": 7000},
    "dr musa": {"specialty": "pediatrician", "days":["monday", "thursday"], "fee": 8000},
    "dr funke": {"specialty": "gynecologist", "days": ["wednesday", "saturday"], "fee": 10000},
    "dr chidi": {"specialty": "eye doctor", "days": ["tuesday", "thursday"], "fee": 5000},
}

SERVICES = {
    "general_checkup": 5000,
    "dental_checkup": 7000,
    "child_checkup": 8000,
    "antenatal": 10000,
    "eye_test": 5000,
}

LAB_TESTS = {
    "malaria test": 3000,
    "blood test": 5000,
    "urine test": 3000,
    "ultrasound": 15000,
    "scan": 20000,
    "hiv test": 5000,
    "typhoid test": 4000,
}

HOSPITAL_INFO = {
    "name": "Shalom Hospital",
    "address": "owerri, IMO STATE",
    "phone": "0800-000-0000",
    "emergency": "0800-111-1111",
    "opening_hours": "Monday - Saturday: 8am - 8pm, Sunday: 10am - 4pm, Emergency: 24hrs",
    "pharmacy": "Yes, pharmacy inside hospital",
    "nhis": "Yes, we accept NHIS and some insurance",
    "payment": "Cash, Transfer, POS",

}

# Symptoms in Pidgin / Igbo / Yoruba / Hausa / French -> English
TRANSLATE_SYMPTOMS = {
    # Pidgin
    "belle dey pain": "stomach pain",
    "head dey pain": "headache",
    "body dey hot": "fever",
    "pikin dey cough": "child cough",
    "my belle": "stomach pain",
    # Igbo
    "isi na-ewu m mgbu": "headache",
    "afọ na-ewu m mgbu": "stomach pain",
    # Yoruba
    "ori n dun mi": "headache",
    "inu mi n dun": "stomach pain",
    # Hausa
    "kai na ciwo": "headache",
    "ciki na ciwo": "stomach pain",
    # French
    "j'ai mal a la tete": "headache",
    "j'ai mal à la tête": "headache",
    "j'ai de la fievre": "fever",
    "j'ai de la fièvre": "fever",
    "j'ai mal au ventre": "stomach pain",
    "mon enfant tousse": "child cough",
    "je veux prendre rendez-vous": "i want to book appointment",
    "je veux voir un docteur": "i want to see doctor",
    "j'ai mal aux dents": "tooth pain",
    "j'ai mal aux yeux": "eye pain",
}

def fix_typos(t):
    t = t.lower()
    for local, english in TRANSLATE_SYMPTOMS.items():
        if local in t:
            t = t.replace(local, english)
    t = t.replace("docttor", "doctor").replace("docta", "doctor")
    t = t.replace("apoitment", "appointment").replace("appoitment", "appointment")
    t = t.replace("headace", "headache").replace("hedache", "headache")
    t = t.replace("maleria", "malaria").replace("feva", "fever")
    t = t.replace("wan", "want").replace("dey", "is")
    t = t.replace("pikin", "child").replace("belle", "stomach")
    t = t.replace("dentis", "dentist").replace("pediatrican", "pediatrician")
    t = t.replace("rendez vous", "appointment").replace("rendez-vous", "appointment")
    t = t.replace("docteur", "doctor").replace("medecin", "doctor").replace("médecin", "doctor")
    return t

def detect_language(state):
    last = state["messages"][-1].content.lower()
    if any(w in last for w in ["bonjour", "merci", "s'il vous plait", "s'il vous plaît", "je veux", "j'ai", "rendez-vous", "docteur", "mon enfant", "j'ai mal"]):
        return {"language": "french"}
    if any(w in last for w in ["wan", "dey", "abeg", "na", "wey", "belle", "no wahala", "pikin"]):
        return {"language": "pidgin"}
    if any(w in last for w in ["biko", "ndewo", "mgbu", "afọ", "isi", "daalu"]):
        return {"language": "igbo"}
    if any(w in last for w in ["bawo", "dun", "e se", "jowo", "ẹ n lẹ"]):
        return {"language": "yoruba"}
    if any(w in last for w in ["sannu", "don allah", "ciwo", "na gode"]):
        return {"language": "hausa"}
    return {"language": "english"}

# ========== 3. SAVE NAME ==========
def save_name(state):
    last = state["messages"][-1].content.lower()
    if "my name is" in last:
        return {"name": last.split("is")[-1].strip()}
    if "my name na" in last:
        return {"name": last.split("na")[-1].strip()}
    if "je m'appelle" in last:
        return {"name": last.split("je m'appelle")[-1].strip()}
    if "mon nom est" in last:
        return {"name": last.split("mon nom est")[-1].strip()}
    if "i be" in last and len(last.split("i be")[-1].strip()) < 30:
        return {"name": last.split("i be")[-1].strip()}
    return {}

def book_appointment(state):
    raw = state["messages"][-1].content
    last = fix_typos(raw)
    old_history = state.get("appointment_history", "") or ""
    old_doctor = state.get("doctor", "") or ""
    old_day = state.get("appointment_day", "") or ""

    if any(w in last for w in ["thank you", "thanks", "thank u", "daalu", "e se", "na gode", "merci"]):
        return {"appointment_history": old_history, "doctor": old_doctor, "appointment_day": old_day}

    if "cancel appointment" in last or "cancel all" in last or "start over" in last or "annuler" in last:
        return {"appointment_history": "", "doctor": "", "appointment_day": ""}

    doctor = old_doctor
    day = old_day
    history = old_history

    for doc_name, info in DOCTORS.items():
        if doc_name in last or info["specialty"] in last:
            doctor = doc_name
            break
    if "headache" in last or "fever" in last or "malaria" in last or "stomach pain" in last:
        if not doctor:
            doctor = "dr okoro"
    if "tooth" in last or "teeth" in last:
        doctor = "dr ada"
    if "child" in last or "pikin" in last or "cough" in last:
        doctor = "dr musa"
    if "pregnant" in last or "antenatal" in last or "pregnancy" in last:
        doctor = "dr funke"
    if "eye" in last:
        doctor = "dr chidi"

    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    french_days = {"lundi": "Monday", "mardi": "Tuesday", "mercredi": "Wednesday", "jeudi": "Thursday", "vendredi": "Friday", "samedi": "Saturday", "dimanche": "Sunday"}
    for d in days:
        if d in last:
            day = d.capitalize()
            break
    for f_day, e_day in french_days.items():
        if f_day in last:
            day = e_day
            break
    if "today" in last or "aujourd'hui" in last or "aujourd hui" in last:
        day = datetime.now().strftime("%A")
    if "tomorrow" in last or "demain" in last:
        from datetime import timedelta
        day = (datetime.now() + timedelta(days=1)).strftime("%A")

    if doctor and day:
        fee = DOCTORS[doctor]["fee"]
        if day in DOCTORS[doctor]["days"]:
            new_entry = f"{doctor} on {day} = N{fee}"
            if new_entry not in history:
                history = (history + " | " + new_entry).strip(" |")

    return {"doctor": doctor, "appointment_day": day, "appointment_history": history}