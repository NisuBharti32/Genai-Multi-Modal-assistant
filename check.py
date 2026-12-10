from utils.emotion_detector import hinglish_clf

tests = [
    "Yaar ye kya bakwas hai!",
    "Mujhe bahut gussa aa raha hai, ye app crash ho raha hai.",
    "I'm so frustrated, nothing works!",
    "Aaj mann nahi lag raha, udaas hoon",
    "Aaj main bahut khush hoon!",
    "What is the capital of India?",
]

for t in tests:
    top = sorted(hinglish_clf(t)[0], key=lambda p: -p["score"])[:3]
    print(t, "->", [(p["label"], round(p["score"], 2)) for p in top])