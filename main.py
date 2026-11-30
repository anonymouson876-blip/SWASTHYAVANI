from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pathlib import Path

app = FastAPI(title="SWASTHYAVANI")

ROOT = Path(__file__).resolve().parent

class SymptomRequest(BaseModel):
    language: str = Field(pattern="^(te|hi|en)$")
    symptoms: str = Field(min_length=2, max_length=1200)
    selected_level: str = Field(
        pattern="^(low|medium|high|emergency)$"
    )

# Basic health-related keyword validation.
# This is a demo filter, not a medical AI classifier.
HEALTH_WORDS = [
    # English
    "fever", "headache", "pain", "cough", "cold",
    "vomit", "vomiting", "diarrhea", "dizziness",
    "stomach", "throat", "injury", "swelling",
    "rash", "itching", "breathing", "chest",
    "bleeding", "sick", "illness", "symptom",
    "doctor", "hospital", "medicine", "medical",
    "prescription", "health", "allergy", "burn",
    "fracture", "infection", "weakness",
       "eye pain", "left eye pain ", "right eye pain",
    "hand pain",
    "leg pain",
    "joint pain",
    "back pain",
    "neck pain",
    "stomach pain",
    "ear pain",
    "throat pain",
    "toothache"

    # Telugu
    "జ్వరం", "తలనొప్పి", "నొప్పి", "దగ్గు",
    "జలుబు", "వాంతులు", "కడుపునొప్పి",
    "గొంతునొప్పి", "తల తిరగడం", "దురద",
    "వాపు", "రక్తస్రావం", "ఊపిరి", "శ్వాస",
    "అనారోగ్యం", "వైద్యుడు", "డాక్టర్",
    "ఆసుపత్రి", "మందు", "మందులు",
    "ప్రిస్క్రిప్షన్", "అలర్జీ", "గాయం",
      "కళ్ళ నొప్పి",
    "కంటి నొప్పి",
    "చేతుల నొప్పి",
    "కాళ్ళ నొప్పి",
    "కీళ్ల నొప్పి",
    "వెన్నునొప్పి",
    "మెడ నొప్పి",
    "కడుపు నొప్పి",
    "చెవి నొప్పి",
    "గొంతు నొప్పి",
    "పంటి నొప్పి",

    # Hindi
    "बुखार", "सिरदर्द", "दर्द", "खांसी",
    "जुकाम", "उल्टी", "पेट दर्द", "चक्कर",
    "सूजन", "खुजली", "सांस", "सीने में दर्द",
    "बीमारी", "डॉक्टर", "अस्पताल", "दवा",
    "प्रिस्क्रिप्शन", "एलर्जी", "चोट"
    "आँखों में दर्द", "हाथों में दर्द", "पैरों में दर्द", "जोड़ों में दर्द", "	पीठ दर्द", "पेट दर्द", "सिरदर्द", "बुखार", "खाँसी", "गले में दर्द"
]

EMERGENCY_WORDS = [
    "chest pain", "difficulty breathing",
    "cannot breathe", "unconscious",
    "heavy bleeding", "seizure",
    "ఛాతి నొప్పి", "శ్వాస తీసుకోవడం కష్టం",
    "స్పృహ లేదు", "తీవ్రమైన రక్తస్రావం",
    "सीने में दर्द", "सांस लेने में कठिनाई",
    "बेहोश", "दौरा"
]

GUIDANCE = {
    "te": {
        "low": (
            "తక్కువ స్థాయి",
            "ప్రస్తుతం మీరు ఎంచుకున్న స్థాయి తక్కువగా ఉంది. "
            "విశ్రాంతి తీసుకోండి. మీ సమస్య కొనసాగితే డాక్టర్‌ను "
            "సంప్రదించండి. మీరే మందులు ఎంచుకుని వాడకండి."
        ),
        "medium": (
            "మధ్యస్థ స్థాయి",
            "దయచేసి డాక్టర్‌ను సంప్రదించండి. "
            "మీరు స్వయంగా మందులు ప్రారంభించవద్దు."
        ),
        "high": (
            "అధిక స్థాయి",
            "ఆలస్యం చేయకుండా సమీప ఆసుపత్రికి వెళ్లి "
            "వైద్య సహాయం పొందండి."
        ),
        "emergency": (
            "అత్యవసర పరిస్థితి",
            "వెంటనే అత్యవసర వైద్య సహాయం పొందండి. "
            "భారతదేశంలో 112కు కాల్ చేయండి."
        )
    },
    "hi": {
        "low": (
            "कम स्तर",
            "आराम करें। समस्या जारी रहने पर डॉक्टर से सलाह लें। "
            "खुद से दवा न लें।"
        ),
        "medium": (
            "मध्यम स्तर",
            "कृपया डॉक्टर से सलाह लें। खुद से दवा शुरू न करें।"
        ),
        "high": (
            "उच्च स्तर",
            "बिना देर किए नज़दीकी अस्पताल जाएँ।"
        ),
        "emergency": (
            "आपातकालीन स्थिति",
            "तुरंत चिकित्सा सहायता लें। भारत में 112 पर कॉल करें।"
        )
    },
    "en": {
        "low": (
            "LOW LEVEL",
            "Rest and monitor your symptoms. "
            "If the problem continues, consult a doctor. "
            "Do not choose medicines yourself."
        ),
        "medium": (
            "MEDIUM LEVEL",
            "Please consult a doctor. "
            "Do not start medicines on your own."
        ),
        "high": (
            "HIGH LEVEL",
            "Please visit the nearest hospital promptly."
        ),
        "emergency": (
            "EMERGENCY",
            "Get emergency medical help now. "
            "In India, call 112."
        )
    }
}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/assess")
def assess(data: SymptomRequest):

    text = data.symptoms.strip().lower()

    # Reject questions without recognized health keywords.
    if not any(word.lower() in text for word in HEALTH_WORDS):
        messages = {
            "te": "ఈ ప్రశ్న ఆరోగ్యానికి సంబంధించినది కాదు. "
                  "దయచేసి మీ ఆరోగ్య సమస్యను వివరించండి.",
            "hi": "यह सवाल स्वास्थ्य से संबंधित नहीं है। "
                  "कृपया अपनी स्वास्थ्य समस्या बताएं।",
            "en": "This question is not health-related. "
                  "Please describe your medical concern."
        }

        return {
            "accepted": False,
            "message": messages[data.language]
        }

    # Emergency keyword warning
    if any(word.lower() in text for word in EMERGENCY_WORDS):
        level = "emergency"
    else:
        level = data.selected_level

    title, message = GUIDANCE[data.language][level]

    disclaimer = {
        "te": "ఇది Hackathon Demo మాత్రమే. "
              "ఇది వ్యాధిని నిర్ధారించదు. "
              "వైద్యుడి సలహాకు ప్రత్యామ్నాయం కాదు.",
        "hi": "यह केवल Hackathon Demo है। "
              "यह बीमारी का निदान नहीं करता।",
        "en": "This is a hackathon demo only. "
              "It does not diagnose illness or replace a doctor."
    }

    return {
        "accepted": True,
        "level": level,
        "title": title,
        "message": message,
        "disclaimer": disclaimer[data.language]
    }

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")
