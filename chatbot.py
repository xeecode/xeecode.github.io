"""Creepy - a tiny rule-based chatbot that answers questions about Zeeshan.
Runs in the browser through Pyodide (see the script at the bottom of index.html). Pure Python, no libraries.
To teach Creepy something new: add an entry to INTENTS (keywords + answer)."""

import re

EMAIL = "imzeeshanrafiq@outlook.com"
GITHUB = "https://github.com/xeecode"
UPWORK = "https://www.upwork.com/freelancers/~015288e1fa213f4e35"
LINKEDIN = "https://www.linkedin.com/in/zeeshan-rafiq-646a9a307"

# Each intent: (name, keywords, answer). Keywords match whole words,
# phrases (with a space) match anywhere. Roman Urdu keywords are included.
INTENTS = [
    ("greet", ["hi", "hello", "hey", "salam", "assalam", "aoa", "hola"],
     "Ssssss... Hi! I'm Creepy. Ask me anything about Zeeshan: his skills, projects, education or how to hire him."),

    ("creepy", ["creepy", "your name", "who are you", "tum kon", "aap kon"],
     "I'm Creepy, the creeper who lives on this page. I explode... with information about Zeeshan, not TNT."),

    ("about", ["about", "who is zeeshan", "who is he", "introduce", "introduction", "bio", "biodata", "kon hai", "kaun hai", "kon hain"],
     "Zeeshan Rafiq is a Flutter app developer and a Software Engineering student at IUB. He builds clean, fast and useful apps for real businesses and real people, both personal projects and paid client work."),

    ("skills", ["skill", "skills", "tech", "stack", "technology", "technologies", "know", "good at", "expertise"],
     "Mobile: Flutter, Dart, Android, Windows desktop layouts. Backend and data: Firebase, Firestore, FCM push notifications, SQLite, REST APIs, Dio and web scraping. Tools: Git and GitHub, Python, clean code and AI-assisted development."),

    ("flutter", ["flutter", "dart"],
     "Flutter and Dart are Zeeshan's main tools. He has shipped apps for Android and built proper desktop layouts for Windows, all from one codebase."),

    ("firebase", ["firebase", "firestore", "fcm", "notification", "notifications"],
     "Zeeshan uses Firebase Firestore as a backend and FCM for push notifications. The Milk Dairy system uses both."),

    ("python", ["python", "chatbot", "bot"],
     "I'm written in Python! A small rule-based bot that runs right here in your browser using Pyodide. Zeeshan also uses Python alongside his Flutter work."),

    ("projects", ["project", "projects", "work", "portfolio", "built", "made", "apps", "app", "kaam"],
     "Zeeshan's personal projects: PITC Bill Viewer, SNGPL Gas Bill Viewer and Moto-Repair. Client projects: YT Manager (in progress) and the Milk Dairy dual app system. Ask me about any of them."),

    ("pitc", ["pitc", "electricity", "mepco", "lesco", "fesco", "bijli", "light bill"],
     "PITC Bill Viewer is a free app to check electricity bills for Pakistani power companies like MEPCO, LESCO and FESCO. It runs on-device so portal blocking doesn't stop it, handles the captcha, saves bills for offline viewing and shows PAID / UNPAID status. Code: https://github.com/xeecode/pitc-bill-viewer"),

    ("sngpl", ["sngpl", "gas"],
     "SNGPL Gas Bill Viewer is live! It checks SNGPL gas bills quickly from just the consumer details, and anyone can download it from GitHub: https://github.com/xeecode/sngpl-gas-bill-viewer"),

    ("yt", ["youtube", "yt", "analytics", "channel", "manager"],
     "YT Manager is an in-progress client project: a dashboard for a YouTube channel that organizes channel data and builds timelines, like a simple YouTube Studio (no uploading)."),

    ("dairy", ["dairy", "milk", "doodh", "gawala"],
     "The Milk Dairy Dual App System is a client project with an admin app and a customer app. It covers daily delivery logging, monthly billing, balances, OTP login, push notifications and online receipts."),

    ("moto", ["moto", "motorcycle", "bike", "repair", "inventory", "pos", "shop"],
     "Moto-Repair is an offline inventory and point-of-sale system for a motorcycle repair and spare parts shop, built with Flutter and SQLite. Code: https://github.com/xeecode/Moto-Repair"),

    ("education", ["education", "study", "studying", "university", "iub", "semester", "degree", "student", "parhta", "parhai"],
     "Zeeshan studies BS Software Engineering at The Islamia University of Bahawalpur (IUB), currently in the 5th semester."),

    ("location", ["where", "location", "live", "city", "country", "pakistan", "kahan"],
     "Zeeshan is from Pakistan and studies at IUB in Bahawalpur."),

    ("hire", ["hire", "hiring", "freelance", "freelancer", "upwork", "available", "client", "job", "rate", "price", "cost"],
     "Yes, Zeeshan is open to new projects! You can find him on Upwork (" + UPWORK + ") or email " + EMAIL + "."),

    ("contact", ["contact", "email", "mail", "reach", "linkedin", "github", "social", "raabta"],
     "Email: " + EMAIL + ". GitHub: " + GITHUB + ". LinkedIn: " + LINKEDIN + ". Upwork: " + UPWORK + "."),

    ("cv", ["cv", "resume"],
     "You can use the Download CV button at the top of the page."),

    ("thanks", ["thanks", "thank", "thx", "shukriya", "shukria"],
     "Anytime! Ssssss... I mean, you're welcome."),

    ("bye", ["bye", "goodbye", "allah hafiz", "khuda hafiz"],
     "Bye! Don't forget to check out the projects before you go."),
]

GENERIC = {"about", "projects", "greet", "location"}

FALLBACK = ("Hmm, I don't know that one yet. Try asking about Zeeshan's skills, projects, "
            "education, or how to contact him.")


def _words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def reply(text):
    text = (text or "").strip()
    if not text:
        return "Say something, I won't explode. Probably."
    lowered = text.lower()
    words = set(_words(text))
    best_score, best_answer = 0, FALLBACK
    for name, keywords, answer in INTENTS:
        weight = 1 if name in GENERIC else 3  # specific topics beat generic ones
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in lowered:
                    score += weight * 2
            elif kw in words:
                score += weight
        if score > best_score:
            best_score, best_answer = score, answer
    return best_answer
