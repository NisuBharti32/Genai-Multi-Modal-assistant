from utils.emotion_detector import detect_emotion
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

data = [
    ("I'm so frustrated, nothing works!", "angry"),
    ("Yaar ye kya bakwas hai!", "angry"),
    ("I don't understand how this works", "confused"),
    ("I failed my exam and feel down", "sad"),
    ("Aaj mann nahi lag raha, udaas hoon", "sad"),
    ("This is amazing, I'm so excited!", "happy"),
    ("Aaj main bahut khush hoon!", "happy"),
    ("What is the capital of India?", "neutral"),
    # add many more
]

labels = ["angry", "confused", "sad", "happy", "neutral"]
y_true = [label for _, label in data]
y_pred = [detect_emotion(text) for text, _ in data]

print("Accuracy:", accuracy_score(y_true, y_pred))
print(classification_report(y_true, y_pred, labels=labels, zero_division=0))
print(confusion_matrix(y_true, y_pred, labels=labels))