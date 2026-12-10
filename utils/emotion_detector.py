# ============================================
# EMOTION DETECTOR - 10-LABEL ROBERTA
# ============================================

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np

# 1. Model path (relative to project root)
MODEL_PATH = "models/my_emotion_model_10label/my_emotion_model_10label"
THRESHOLD = 0.4

# 2. 10-label list (must match training order)
LABELS_10 = [
    "joy", "sadness", "anger", "fear", "surprise",
    "love", "gratitude", "confusion", "curiosity", "neutral"
]

# 3. Map 10 labels -> 5 Flask emotions
LABEL_MAP = {
    "joy": "happy",
    "love": "happy",
    "gratitude": "happy",
    "sadness": "sad",
    "anger": "angry",
    "fear": "neutral",
    "surprise": "confused",
    "confusion": "confused",
    "curiosity": "confused",
    "neutral": "neutral"
}

# 4. Style instructions for GenAI
STYLE_INSTRUCTIONS = {
    "happy": "Respond warmly and positively, matching the user's upbeat mood.",
    "sad": "Respond with empathy and gentle support; avoid being overly cheerful.",
    "angry": "Respond calmly and de-escalate; acknowledge frustration without matching it.",
    "confused": "Respond clearly and step-by-step; break down the answer into simple parts.",
    "neutral": "Respond helpfully and directly with a neutral, informative tone."
}

# 5. Load model once at startup
print(f"Loading emotion model from {MODEL_PATH}...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()
print("Emotion model loaded.")

# 6. Detection function
def detect_emotion(text: str) -> dict:
    """
    Detects emotion from text using the 10-label RoBERTa model.
    Returns dict with:
      - emotion (5-label: happy/sad/angry/confused/neutral)
      - confidence (float)
      - raw_labels (top 3 raw 10-label predictions)
      - style_instruction (str for GenAI)
    """
    inputs = tokenizer(text, truncation=True, padding="max_length", max_length=128, return_tensors="pt")
    with torch.no_grad():
        logits = model(**inputs).logits
    probs = torch.sigmoid(logits).squeeze().numpy()

    # Apply threshold
    binary = (probs > THRESHOLD).astype(int)

    # Get top 3 raw labels by probability
    top_indices = np.argsort(probs)[::-1][:3]
    raw_labels = [(LABELS_10[i], float(probs[i])) for i in top_indices]

    # Map to 5-label emotion (pick highest-prob label that maps)
    emotion = "neutral"
    best_score = 0.0
    for i, flag in enumerate(binary):
        if flag == 1:
            mapped = LABEL_MAP[LABELS_10[i]]
            if probs[i] > best_score:
                best_score = probs[i]
                emotion = mapped

    # Fallback: if nothing passed threshold, use highest prob label
    if best_score == 0.0:
        top_idx = int(np.argmax(probs))
        emotion = LABEL_MAP[LABELS_10[top_idx]]
        best_score = float(probs[top_idx])

    return {
        "emotion": emotion,
        "confidence": round(best_score, 4),
        "raw_labels": raw_labels,
        "style_instruction": STYLE_INSTRUCTIONS[emotion]
    }

# 7. Quick test (runs only if executed directly)
if __name__ == "__main__":
    tests = [
        "I am so happy today!",
        "I feel really sad and alone.",
        "This is making me angry.",
        "I don't understand how this works.",
        "What is the weather like?"
    ]
    for t in tests:
        result = detect_emotion(t)
        print(f"Text: {t}")
        print(f"  -> Emotion: {result['emotion']} (conf: {result['confidence']})")
        print(f"  -> Style: {result['style_instruction']}")
        print()