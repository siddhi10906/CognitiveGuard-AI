import os
import re
import joblib
import pytesseract
from PIL import Image
from flask import Flask, request, jsonify
from flask_cors import CORS

# Tesseract OCR path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)
CORS(app)

# -------------------------------
# Load Working SMS ML Model
# -------------------------------
sms_model = joblib.load("models/final_sms_model.pkl")
sms_vectorizer = joblib.load("models/final_sms_vectorizer.pkl")
sms_label_encoder = joblib.load("models/final_sms_label_encoder.pkl")

email_model = joblib.load("models/final_email_model.pkl")
email_vectorizer = joblib.load("models/final_email_vectorizer.pkl")

url_model = joblib.load("models/final_url_model.pkl")
url_vectorizer = joblib.load("models/final_url_vectorizer.pkl")


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+|www\S+", " url ", text)
    text = re.sub(r"\S+@\S+", " email ", text)
    text = re.sub(r"\b\d{10,}\b", " phone ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_techniques(text):
    text_lower = text.lower()

    techniques = []
    reasoning = []
    highlighted_words = []

    urgency_words = [
        "urgent", "immediately", "now", "limited time", "act fast",
        "within 24 hours", "final reminder", "today", "expires today",
        "last warning", "action required", "verify immediately",
        "payment required", "deadline", "cancelled"
    ]

    fear_words = [
        "blocked", "suspended", "locked", "warning", "risk", "failed",
        "compromised", "cancelled", "disabled", "terminated",
        "deactivated", "fraud detected", "unauthorized"
    ]

    authority_words = [
        "bank", "government", "police", "admin", "support", "security",
        "paypal", "amazon", "google", "university", "student portal",
        "college", "sbi", "hdfc", "office", "tax department"
    ]

    credential_words = [
        "verify", "password", "otp", "login", "account", "credentials",
        "identity", "payment", "tuition", "banking", "card details",
        "cvv", "upi", "pin"
    ]

    reward_words = [
        "winner", "reward", "gift", "prize", "cashback", "free",
        "won", "claim", "bonus", "lottery", "offer", "voucher"
    ]

    for word in urgency_words:
        if word in text_lower:
            techniques.append("Urgency")
            reasoning.append(f"Keyword '{word}' creates immediate action pressure.")
            highlighted_words.append({"word": word, "meaning": "Urgency tactic"})

    for word in fear_words:
        if word in text_lower:
            techniques.append("Fear")
            reasoning.append(f"Keyword '{word}' creates fear or panic.")
            highlighted_words.append({"word": word, "meaning": "Fear trigger"})

    for word in authority_words:
        if word in text_lower:
            techniques.append("Authority Impersonation")
            reasoning.append(f"Reference to '{word}' may impersonate a trusted authority.")
            highlighted_words.append({"word": word, "meaning": "Authority signal"})

    for word in credential_words:
        if word in text_lower:
            techniques.append("Credential Harvesting")
            reasoning.append(f"Keyword '{word}' indicates possible credential harvesting.")
            highlighted_words.append({"word": word, "meaning": "Sensitive information target"})

    for word in reward_words:
        if word in text_lower:
            techniques.append("Reward Bait")
            reasoning.append(f"Keyword '{word}' indicates reward-based manipulation.")
            highlighted_words.append({"word": word, "meaning": "Reward bait"})

    techniques = list(set(techniques))
    return techniques, reasoning, highlighted_words

def predict_text(text, model_type="sms"):
    cleaned = clean_text(text)

    if model_type == "email":
        vector = email_vectorizer.transform([cleaned])
        prediction = email_model.predict(vector)[0]
        probabilities = email_model.predict_proba(vector)[0]
        confidence = max(probabilities)

    elif model_type == "url":
        vector = url_vectorizer.transform([cleaned])
        prediction = url_model.predict(vector)[0]
        probabilities = url_model.predict_proba(vector)[0]
        confidence = max(probabilities)

    else:
        vector = sms_vectorizer.transform([cleaned])
        prediction_encoded = sms_model.predict(vector)[0]
        prediction = sms_label_encoder.inverse_transform([prediction_encoded])[0]

        if hasattr(sms_model, "predict_proba"):
            probabilities = sms_model.predict_proba(vector)[0]
            confidence = max(probabilities)
        else:
            confidence = 0.70

    techniques, _, _ = detect_techniques(text)
    boost = min(len(techniques) * 0.08, 0.30)
    confidence = min(float(confidence) + boost, 0.99)

    return prediction, confidence



def build_response(text, prediction, confidence):
    techniques, reasoning, highlighted_words = detect_techniques(text)

    risky_prediction = (
        str(prediction).lower() in ["phishing", "spam", "smishing", "fraud"]
        or len(techniques) >= 3
    )

    is_confirmed_threat = (
        (str(prediction).lower() in ["phishing", "spam", "smishing", "fraud"] and confidence >= 0.70)
        or len(techniques) >= 4
    )

    is_suspicious = risky_prediction or len(techniques) >= 2

    if is_confirmed_threat:
        threat_score = max(75, int(confidence * 100))
        threat_level = "HIGH"
        classification = "SCAM DETECTED"
        attack_goal = "Credential Theft" if "Credential Harvesting" in techniques else "Social Engineering"
        psychological_trigger = " + ".join(techniques[:2]) if techniques else "Manipulation Detected"
        safety = [
            "Do not click suspicious links.",
            "Do not share OTP, password, or banking details.",
            "Verify the sender from official sources.",
            "Report the message as phishing."
        ]

    elif is_suspicious:
        threat_score = max(45, int(confidence * 100))
        threat_level = "MEDIUM"
        classification = "SUSPICIOUS"
        attack_goal = "Possible Social Engineering"
        psychological_trigger = " + ".join(techniques[:2]) if techniques else "Unclear / Needs Review"
        safety = [
            "Message shows suspicious pattern similarity.",
            "Verify sender before taking action.",
            "Do not share sensitive information.",
            "Avoid clicking unknown links."
        ]

    else:
        threat_score = 10
        threat_level = "LOW"
        classification = "SAFE"
        attack_goal = "None detected"
        psychological_trigger = "None"
        safety = [
            "No strong phishing pattern detected.",
            "No strong social engineering technique found.",
            "Still verify unknown links before clicking.",
            "Stay alert for unusual requests."
        ]

    radar_scores = {
        "Fear": 90 if "Fear" in techniques else 10,
        "Urgency": 95 if "Urgency" in techniques else 10,
        "Authority": 80 if "Authority Impersonation" in techniques else 10,
        "Reward": 75 if "Reward Bait" in techniques else 10,
        "Trust Abuse": 70 if techniques else 10,
        "Pressure": 85 if techniques else 10,
    }

    return {
        "classification": classification,
        "raw_prediction": str(prediction),
        "confidence": round(float(confidence) * 100, 2),
        "threat_score": int(threat_score),
        "threat_level": threat_level,
        "attack_goal": attack_goal,
        "psychological_trigger": psychological_trigger,
        "techniques": techniques,
        "radar_scores": radar_scores,
        "highlighted_words": highlighted_words[:8],
        "deep_explanation": reasoning[:8],
        "safety_recommendations": safety
    }


@app.route("/")
def home():
    return jsonify({
        "message": "CognitiveGuard AI Backend Running",
        "model": "TF-IDF SMS Model + OCR + Rule Explainability Engine"
    })


@app.route("/analyze-message", methods=["POST"])
def analyze_message():
    data = request.get_json()
    text = data.get("text", "")

    prediction, confidence = predict_text(text)
    result = build_response(text, prediction, confidence)

    return jsonify(result)

@app.route("/analyze-email", methods=["POST"])
def analyze_email():
    data = request.get_json()
    text = data.get("text", "")

    prediction, confidence = predict_text(text, model_type="email")
    result = build_response(text, prediction, confidence)

    return jsonify(result)

@app.route("/analyze-url", methods=["POST"])
def analyze_url():
    data = request.get_json()
    url = data.get("text", "")

    prediction, confidence = predict_text(url, model_type="url")
    result = build_response(url, prediction, confidence)

    return jsonify(result)

@app.route("/analyze-screenshot", methods=["POST"])
def analyze_screenshot():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]

    upload_folder = "uploads"
    os.makedirs(upload_folder, exist_ok=True)

    image_path = os.path.join(upload_folder, image_file.filename)
    image_file.save(image_path)

    extracted_text = pytesseract.image_to_string(Image.open(image_path))

    if not extracted_text.strip():
        return jsonify({
            "classification": "OCR FAILED",
            "raw_prediction": "no_text_found",
            "confidence": 0,
            "threat_score": 0,
            "threat_level": "UNKNOWN",
            "attack_goal": "Unable to analyze",
            "psychological_trigger": "No readable text found",
            "techniques": [],
            "radar_scores": {
                "Fear": 10,
                "Urgency": 10,
                "Authority": 10,
                "Reward": 10,
                "Trust Abuse": 10,
                "Pressure": 10,
            },
            "highlighted_words": [],
            "deep_explanation": ["No readable text was extracted from the screenshot."],
            "safety_recommendations": ["Upload a clearer screenshot with readable text."],
            "extracted_text": ""
        })

    prediction, confidence = predict_text(extracted_text)
    result = build_response(extracted_text, prediction, confidence)
    result["extracted_text"] = extracted_text

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)