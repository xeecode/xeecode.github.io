"""Creepy - a small rule-based chatbot that answers questions about Zeeshan.
Runs in the browser through Pyodide (see the script at the bottom of index.html). Pure Python, no libraries.

How it works
  1. The message is cleaned and split into words.
  2. Misspelled words are fixed ("linkdin" -> "linkedin") with difflib.
  3. Every intent in INTENTS gets a score from its keywords; the best one answers.
  4. If nothing matches, Creepy decides whether the question is off-topic, private or just unclear.
To teach Creepy something new: add an entry to INTENTS (name, keywords, answer)."""

import re
import random
import difflib

EMAIL = "imzeeshanrafiq@outlook.com"
GITHUB = "https://github.com/xeecode"
LINKEDIN = "https://www.linkedin.com/in/zeeshan-rafiq-646a9a307"
UPWORK = "https://www.upwork.com/freelancers/~015288e1fa213f4e35"

# (name, keywords, answer). Single words match whole words, phrases (with a space) match anywhere.
INTENTS = [
    ("greet", ["hi", "hello", "hey", "salam", "assalam", "aoa", "hola", "yo"],
     "Ssssss... Hi! I'm Creepy. Ask me about Zeeshan: his skills, projects, education, or how to hire him."),

    ("howareyou", ["how are you", "how r u", "kaise ho", "kese ho", "kya haal", "whats up", "what's up", "sup"],
     "Doing great, only a little explosive. Ask me anything about Zeeshan!"),

    ("creepy", ["creepy", "your name", "who are you", "tum kon", "aap kon", "tera naam", "apka naam"],
     "I'm Creepy, the creeper who lives on this page. I explode... with information about Zeeshan, not TNT."),

    ("maker", ["who made you", "who built you", "who created you", "are you ai", "are you real", "are you human",
               "are you a bot", "kisne banaya", "tumhe kisne"],
     "I'm a small chatbot written in Python for this portfolio, and I run right here in your browser. Zeeshan built me."),

    ("capabilities", ["what can you do", "what do you do", "help", "madad", "kya kar sakte", "commands", "options", "menu"],
     "I can tell you about Zeeshan's skills, projects (PITC Bill Viewer, SNGPL Gas Bill Viewer, Moto-Repair, YT Manager, Milk Dairy), education, and how to contact or hire him. Just ask!"),

    ("joke", ["joke", "funny", "laugh", "mazak", "lateefa"],
     ["Why did the creeper fail the exam? He kept blowing it. Ssss... ask me about Zeeshan now!",
      "I'd tell you a UDP joke, but you might not get it. Ask me about Zeeshan instead!",
      "Why do Flutter devs love widgets? Everything is one. Even this joke. Now, ask about Zeeshan!"]),

    ("about", ["about", "who is zeeshan", "who is he", "introduce", "introduction", "bio", "biodata", "kon hai", "kaun hai",
               "kon hain", "tell me about him", "tell me about zeeshan", "profile"],
     "Zeeshan Rafiq is a Flutter app developer and a Software Engineering student at IUB. He builds clean, fast and useful apps for real businesses and real people, both personal projects and paid client work."),

    ("skills", ["skill", "skills", "tech", "stack", "technology", "technologies", "know", "good at", "expertise",
                "tools", "language", "languages", "framework", "frameworks"],
     "Mobile: Flutter, Dart, Android, Windows desktop layouts. Backend and data: Firebase, Firestore, FCM push notifications, SQLite, REST APIs, Dio and web scraping. Tools: Git and GitHub, Python, AI integration, clean code and AI-assisted development."),

    ("flutter", ["flutter", "dart"],
     "Flutter and Dart are Zeeshan's main tools. He has shipped apps for Android and built proper desktop layouts for Windows, all from one codebase."),

    ("firebase", ["firebase", "firestore", "fcm", "notification", "notifications"],
     "Zeeshan uses Firebase Firestore as a backend and FCM for push notifications. The Milk Dairy system uses both."),

    ("ai", ["ai", "artificial", "intelligence", "gemini", "gpt", "llm", "machine"],
     "Zeeshan integrates AI into his apps. In YT Manager, an AI analyst studies each video in depth and gives actionable suggestions to improve it. He also builds with AI-assisted development."),

    ("python", ["python", "chatbot", "bot", "pyodide"],
     "I'm written in Python! A small rule-based bot that runs in your browser using Pyodide. Zeeshan also uses Python alongside his Flutter work."),

    ("projects", ["project", "projects", "work", "portfolio", "built", "made", "apps", "app", "kaam"],
     "Zeeshan's personal projects: PITC Bill Viewer, SNGPL Gas Bill Viewer and Moto-Repair. Client projects: YT Manager (in progress) and the Milk Dairy dual app system. Ask me about any of them."),

    ("pitc", ["pitc", "electricity", "mepco", "lesco", "fesco", "bijli", "light bill"],
     "PITC Bill Viewer is a free app to check electricity bills for Pakistani power companies like MEPCO, LESCO and FESCO. It runs on-device so portal blocking doesn't stop it, handles the captcha, saves bills for offline viewing and shows PAID / UNPAID status. Code: https://github.com/xeecode/pitc-bill-viewer"),

    ("sngpl", ["sngpl", "gas"],
     "SNGPL Gas Bill Viewer is live! It checks SNGPL gas bills quickly from just the consumer details, and anyone can download it from GitHub: https://github.com/xeecode/sngpl-gas-bill-viewer"),

    ("yt", ["youtube", "yt", "analytics", "channel", "manager"],
     "YT Manager is an in-progress client project: a YouTube analytics app for creators. It supports multiple channels, keeps Shorts and long videos separate, shows per-video stats like first-hour views, likes and CTR, and has an AI analyst that studies each video in depth and suggests actionable improvements. Data is stored locally and syncs when online."),

    ("dairy", ["dairy", "milk", "doodh", "gawala"],
     "The Milk Dairy Dual App System is a client project with an admin app and a customer app. It covers daily delivery logging, monthly billing, balances, OTP login, push notifications and online receipts."),

    ("moto", ["moto", "motorcycle", "bike", "repair", "inventory", "pos", "shop"],
     "Moto-Repair is an offline inventory and point-of-sale system for a motorcycle repair and spare parts shop, built with Flutter and SQLite. Code: https://github.com/xeecode/Moto-Repair"),

    ("education", ["education", "study", "studying", "university", "iub", "semester", "degree", "student", "college",
                   "qualification", "parhta", "parhai"],
     "Zeeshan studies BS Software Engineering at The Islamia University of Bahawalpur (IUB), currently in the 5th semester."),

    ("location", ["where", "location", "live", "lives", "city", "country", "pakistan", "bahawalpur", "kahan"],
     "Zeeshan is from Pakistan and studies at IUB in Bahawalpur."),

    ("hire", ["hire", "hiring", "freelance", "freelancer", "available", "client", "job", "rate", "price", "cost", "quote", "budget"],
     "Yes, Zeeshan is open to new projects! Find him on Upwork (" + UPWORK + ") or email " + EMAIL + " to discuss your idea and budget."),

    # --- contact: one intent per platform so "linkedin" gets the LinkedIn link, "github" the GitHub link, etc.
    ("linkedin", ["linkedin", "linkdin", "linked"],
     "Zeeshan's LinkedIn: " + LINKEDIN),

    ("github", ["github", "git", "repo", "repos", "repository", "repositories", "code", "source"],
     "Zeeshan's GitHub: " + GITHUB + " (all his projects are there)."),

    ("upwork", ["upwork"],
     "Zeeshan's Upwork profile: " + UPWORK),

    ("email", ["email", "mail", "gmail", "outlook"],
     "You can email Zeeshan at " + EMAIL + "."),

    ("contact", ["contact", "reach", "social", "socials", "link", "links", "raabta", "connect", "message", "profiles"],
     "Email: " + EMAIL + ". GitHub: " + GITHUB + ". LinkedIn: " + LINKEDIN + ". Upwork: " + UPWORK + "."),

    ("cv", ["cv", "resume", "curriculum"],
     "Tap the View My CV button at the top of the page to read Zeeshan's CV right in your browser. You can download the PDF from there too."),

    ("thanks", ["thanks", "thank", "thx", "shukriya", "shukria", "ty", "great", "nice", "cool", "awesome", "wow"],
     "Anytime! Ssssss... I mean, you're welcome."),

    ("bye", ["bye", "goodbye", "allah hafiz", "khuda hafiz", "see you", "cya"],
     "Bye! Don't forget to check out the projects before you go."),
]

GENERIC = {"about", "projects", "greet", "location", "contact", "capabilities"}

# Things Creepy knows nothing about on purpose (private info)
PRIVATE = ["phone", "whatsapp", "address", "age", "old", "salary", "family", "married", "wife", "girlfriend", "religion",
           "cnic", "birthday", "birth", "father", "mother", "brother", "sister"]
PRIVATE_ANSWER = ("That's private, so I don't have it. If you need to reach Zeeshan, email " + EMAIL +
                  " or message him on LinkedIn: " + LINKEDIN)

# Obvious off-topic subjects
OFFTOPIC = ["weather", "temperature", "football", "cricket", "movie", "movies", "song", "songs", "music", "recipe", "politics",
            "president", "minister", "election", "bitcoin", "crypto", "stock", "news", "capital", "calculate", "translate",
            "homework", "essay", "poem", "story", "game", "games", "pubg", "minecraft", "religion", "god", "love", "dating"]
OFFTOPIC_ANSWERS = [
    "That's outside my little block of the world. I only know about Zeeshan: his skills, projects, education and how to contact him.",
    "Hmm, I'm just a creeper with a Zeeshan-shaped brain. Try asking about his projects, skills or how to hire him!",
    "I'd love to help, but I only know about Zeeshan. Ask me about his skills, projects or education instead.",
]
RUDE = ["stupid", "idiot", "dumb", "fuck", "shit", "bakwas", "pagal", "gadha", "bewakoof", "useless"]
RUDE_ANSWER = "Whoa, easy! Creepers explode when upset. Ask me something about Zeeshan and let's keep it friendly."
UNCLEAR_ANSWERS = [
    "Hmm, I didn't get that. Try asking about Zeeshan's skills, projects, education, or how to contact him.",
    "I'm not sure what you mean. You can ask me things like \"what are his skills?\", \"show me his projects\" or \"how can I hire him?\"",
    "Ssss... that one went over my head. Ask me about his skills, projects, education, LinkedIn or GitHub!",
]

# every single-word keyword, used to fix spelling mistakes
_VOCAB = sorted({kw for _n, kws, _a in INTENTS for kw in kws if " " not in kw and len(kw) >= 4})


def _words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def _fix_spelling(words):
    fixed = []
    for w in words:
        if len(w) >= 4 and w not in _VOCAB:
            m = difflib.get_close_matches(w, _VOCAB, n=1, cutoff=0.82)
            if m:
                w = m[0]
        fixed.append(w)
    return fixed


def _pick(answer):
    return random.choice(answer) if isinstance(answer, list) else answer


def reply(text):
    text = (text or "").strip()[:300]
    if not text:
        return "Say something, I won't explode. Probably."
    lowered = text.lower()
    words = _fix_spelling(_words(text))
    wordset = set(words)
    joined = " " + " ".join(words) + " "

    best_score, best_answer = 0, None
    for name, keywords, answer in INTENTS:
        weight = 1 if name in GENERIC else 3  # specific topics beat generic ones
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in lowered or (" " + kw + " ") in joined:
                    score += weight * 2
            elif kw in wordset:
                score += weight
        if score > best_score:
            best_score, best_answer = score, answer
    if best_answer is not None:
        return _pick(best_answer)

    if wordset & set(RUDE):
        return RUDE_ANSWER
    if wordset & set(PRIVATE):
        return PRIVATE_ANSWER
    if wordset & set(OFFTOPIC):
        return random.choice(OFFTOPIC_ANSWERS)
    return random.choice(UNCLEAR_ANSWERS)
