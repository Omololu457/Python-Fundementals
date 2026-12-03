"""Shared logic for the Word of the Day app.

Both the window app (gui.py) and the terminal version (app.py) use this file,
so they always agree on today's word and save to the same progress + history.
"""

import json
import os
import plistlib
import random
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta

from words import WORDS

# Your progress lives in your Library folder, so it survives rebuilding the app.
DATA_FOLDER = os.path.expanduser("~/Library/Application Support/Word of the Day")
PROGRESS_FILE = os.path.join(DATA_FOLDER, "progress.json")
OLD_PROGRESS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress.json")

LAUNCH_AGENT_NAME = "com.wordoftheday.notify"
LAUNCH_AGENT_FILE = os.path.expanduser(f"~/Library/LaunchAgents/{LAUNCH_AGENT_NAME}.plist")
NOTIFY_HOUR = 9     # change these to pick when the daily notification arrives
NOTIFY_MINUTE = 0

# The kinds of activity that get recorded in your history.
KIND_LABELS = {
    "word_viewed": "📖 Studied word",
    "word_quiz": "📝 Word quiz",
    "review_quiz": "🔁 Review quiz",
    "python_predict": "🐍 Predict the output",
    "python_challenge": "🧩 Coding challenge",
}


# ----------------------------------------------------------------------------
# Picking the word
# ----------------------------------------------------------------------------
def word_for(day):
    """Pick the word for a date.

    - The same date always gives the same word, so the notification and the app agree.
    - No word repeats until every word in the list has been used once.
    - Each full pass through the list uses a different shuffled order.
    """
    day_number = day.toordinal()
    cycle = day_number // len(WORDS)        # which pass through the list we're on
    position = day_number % len(WORDS)      # which day within that pass
    order = list(range(len(WORDS)))
    random.Random(cycle).shuffle(order)     # seeded, so it's the same every time
    return WORDS[order[position]]


def todays_word():
    return word_for(date.today())


# ----------------------------------------------------------------------------
# Progress and history
# ----------------------------------------------------------------------------
def empty_progress():
    return {"seen_words": [], "last_quiz_day": None, "streak": 0,
            "quiz_points": 0, "python_points": 0, "history": []}


def load_progress():
    os.makedirs(DATA_FOLDER, exist_ok=True)
    # Move progress from the old location (next to app.py) the first time.
    if not os.path.exists(PROGRESS_FILE) and os.path.exists(OLD_PROGRESS_FILE):
        shutil.move(OLD_PROGRESS_FILE, PROGRESS_FILE)

    progress = empty_progress()
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            progress.update(json.load(f))
    return progress


def save_progress(progress):
    os.makedirs(DATA_FOLDER, exist_ok=True)
    temp_file = PROGRESS_FILE + ".tmp"
    with open(temp_file, "w") as f:
        json.dump(progress, f, indent=2)
    os.replace(temp_file, PROGRESS_FILE)   # never leaves a half-written file


def log_activity(progress, kind, title, score=None, out_of=None, details=""):
    """Record that you finished something, with the date and time, then save."""
    now = datetime.now()
    progress["history"].append({
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M"),
        "kind": kind,
        "title": title,
        "score": score,
        "out_of": out_of,
        "details": details,
    })
    save_progress(progress)


def already_logged_today(progress, kind, title):
    today = date.today().isoformat()
    return any(h["date"] == today and h["kind"] == kind and h["title"] == title
               for h in progress["history"])


def mark_word_seen(progress, entry):
    if entry["word"] not in progress["seen_words"]:
        progress["seen_words"].append(entry["word"])


def update_quiz_streak(progress):
    """Doing today's quiz on consecutive days builds your quiz streak."""
    today = date.today()
    last = progress["last_quiz_day"]
    if last == today.isoformat():
        return
    if last and (today - date.fromisoformat(last)).days == 1:
        progress["streak"] += 1
    else:
        progress["streak"] = 1
    progress["last_quiz_day"] = today.isoformat()


def active_days(progress):
    """Every date on which you completed at least one thing."""
    return sorted({h["date"] for h in progress["history"]})


def activity_streak(progress):
    """How many days in a row (up to today or yesterday) you did *anything*."""
    days = set(active_days(progress))
    day = date.today()
    if day.isoformat() not in days:
        day -= timedelta(days=1)
    streak = 0
    while day.isoformat() in days:
        streak += 1
        day -= timedelta(days=1)
    return streak


# ----------------------------------------------------------------------------
# Quiz questions
# ----------------------------------------------------------------------------
def blank_out(entry):
    sentence = entry["example"].replace(entry["word"], "_____")
    return sentence.replace(entry["word"].capitalize(), "_____")


def make_quiz(entry):
    """Build the 4 questions for a word.

    Each question is a dict: prompt, answer, and options (None = typed answer).
    """
    others = [w for w in WORDS if w["word"] != entry["word"]]

    def choices(correct, key):
        options = [correct] + random.sample([w[key] for w in others], k=3)
        random.shuffle(options)
        return options

    return [
        {"prompt": f"What does '{entry['word']}' mean?",
         "answer": entry["meaning"], "options": choices(entry["meaning"], "meaning")},
        {"prompt": f"Which word means: '{entry['meaning']}'?",
         "answer": entry["word"], "options": choices(entry["word"], "word")},
        {"prompt": f"Which is closest in meaning to '{entry['word']}'?",
         "answer": entry["synonym"], "options": choices(entry["synonym"], "synonym")},
        {"prompt": f"Fill in the blank:\n\n{blank_out(entry)}",
         "answer": entry["word"], "options": None},
    ]


def is_correct(question, given):
    return given.strip().lower() == question["answer"].lower()


# ----------------------------------------------------------------------------
# Notifications (macOS)
# ----------------------------------------------------------------------------
def send_notification():
    entry = todays_word()
    title = f"Word of the Day ({entry['category']}): {entry['word']}"
    message = f"{entry['meaning']}. Open Word of the Day to take the quiz!"
    # AppleScript strings use double quotes, so swap any in our text.
    title = title.replace('"', "'")
    message = message.replace('"', "'")
    script = f'display notification "{message}" with title "{title}" sound name "Glass"'
    subprocess.run(["osascript", "-e", script], check=False)
    return title


def notification_command():
    """What the daily job should run: the .app itself if we're the built app."""
    if getattr(sys, "frozen", False):
        return [sys.executable, "--notify"]
    return [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py"),
            "--notify"]


def notifications_installed():
    return os.path.exists(LAUNCH_AGENT_FILE)


def install_daily_notification():
    """Create a macOS LaunchAgent that sends the notification every day."""
    log_file = os.path.join(DATA_FOLDER, "notify.log")
    os.makedirs(DATA_FOLDER, exist_ok=True)
    plist = {
        "Label": LAUNCH_AGENT_NAME,
        "ProgramArguments": notification_command(),
        "StartCalendarInterval": {"Hour": NOTIFY_HOUR, "Minute": NOTIFY_MINUTE},
        "StandardOutPath": log_file,
        "StandardErrorPath": log_file,
    }
    os.makedirs(os.path.dirname(LAUNCH_AGENT_FILE), exist_ok=True)
    subprocess.run(["launchctl", "unload", LAUNCH_AGENT_FILE], check=False, capture_output=True)
    with open(LAUNCH_AGENT_FILE, "wb") as f:
        plistlib.dump(plist, f)
    subprocess.run(["launchctl", "load", LAUNCH_AGENT_FILE], check=True)


def uninstall_daily_notification():
    if os.path.exists(LAUNCH_AGENT_FILE):
        subprocess.run(["launchctl", "unload", LAUNCH_AGENT_FILE], check=False, capture_output=True)
        os.remove(LAUNCH_AGENT_FILE)
        return True
    return False
