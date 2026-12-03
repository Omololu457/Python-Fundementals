"""Word of the Day - terminal version.

The window app is gui.py (or "Word of the Day" in your Applications folder).
Both save to the same progress and history.

Run it:
    python3 app.py              -> open the terminal menu
    python3 app.py --notify     -> just send today's word as a Mac notification
    python3 app.py --install    -> send the notification automatically every day
    python3 app.py --uninstall  -> stop the daily notification
"""

import random
import sys

import core
from python_practice import coding_challenge, predict_the_output
from words import WORDS


def show_word(entry):
    print("\n" + "=" * 50)
    print(f"📖  WORD OF THE DAY:  {entry['word'].upper()}")
    print("=" * 50)
    print(f"Category: {entry['category']}")
    print(f"Meaning : {entry['meaning']}")
    print(f"Example : {entry['example']}")
    print(f"Synonym : {entry['synonym']}")
    print("=" * 50)


def ask(question):
    """Ask one quiz question in the terminal. Returns True if correct."""
    print("\n" + question["prompt"])
    if question["options"]:
        for number, option in enumerate(question["options"], start=1):
            print(f"  {number}. {option}")
        choice = input("Pick a number: ").strip()
        given = ""
        if choice.isdigit() and 1 <= int(choice) <= len(question["options"]):
            given = question["options"][int(choice) - 1]
    else:
        given = input("Your answer: ")

    if core.is_correct(question, given):
        print("✅ Correct!")
        return True
    print(f"❌ The answer was: {question['answer']}")
    return False


def quiz_on_word(entry):
    return sum(ask(q) for q in core.make_quiz(entry))


def todays_quiz(progress):
    entry = core.todays_word()
    show_word(entry)
    input("\nStudy it, then press Enter to start the quiz...")
    score = quiz_on_word(entry)
    print(f"\n🏁 You scored {score}/4 on today's word!")
    progress["quiz_points"] += score
    core.update_quiz_streak(progress)
    core.log_activity(progress, "word_quiz", entry["word"], score, 4)
    print(f"🔥 Quiz streak: {progress['streak']} day(s)")


def review_quiz(progress):
    seen = [w for w in WORDS if w["word"] in progress["seen_words"]]
    if not seen:
        print("\nYou haven't seen any words yet - do today's quiz first!")
        return
    entry = random.choice(seen)
    print(f"\n🔁 Review time! Let's see if you remember '{entry['word']}'.")
    score = quiz_on_word(entry)
    print(f"\n🏁 You scored {score}/4")
    progress["quiz_points"] += score
    core.log_activity(progress, "review_quiz", entry["word"], score, 4)


def python_menu(progress):
    while True:
        print("\n🐍 PYTHON PRACTICE")
        print("  1. Predict the output (5 questions)")
        print("  2. Coding challenge (write a function)")
        print("  0. Back")
        choice = input("Choose: ").strip()
        if choice == "1":
            score = predict_the_output()
            progress["python_points"] += score
            core.log_activity(progress, "python_predict", "Predict the output", score, 5)
        elif choice == "2":
            title, passed, total = coding_challenge()
            if passed == total:
                progress["python_points"] += 3
            core.log_activity(progress, "python_challenge", title, passed, total,
                              "passed" if passed == total else "not yet")
        elif choice == "0":
            return
        else:
            print("Please pick 1, 2 or 0.")


def show_stats(progress):
    print("\n📊 YOUR STATS")
    print(f"  Words learned   : {len(progress['seen_words'])}")
    print(f"  Quiz points     : {progress['quiz_points']}")
    print(f"  Python points   : {progress['python_points']}")
    print(f"  Quiz streak     : {progress['streak']} day(s)")
    print(f"  Activity streak : {core.activity_streak(progress)} day(s)")
    print(f"  Days active     : {len(core.active_days(progress))}")


def show_history(progress):
    print("\n🗓  HISTORY (most recent first)")
    if not progress["history"]:
        print("  Nothing yet - go complete something!")
    current_date = None
    for item in reversed(progress["history"][-40:]):
        if item["date"] != current_date:
            current_date = item["date"]
            print(f"\n  {current_date}")
        score = f"  {item['score']}/{item['out_of']}" if item["out_of"] else ""
        print(f"    {item['time']}  {core.KIND_LABELS.get(item['kind'], item['kind'])}: "
              f"{item['title']}{score}")


def main_menu():
    progress = core.load_progress()
    entry = core.todays_word()
    core.mark_word_seen(progress, entry)
    if not core.already_logged_today(progress, "word_viewed", entry["word"]):
        core.log_activity(progress, "word_viewed", entry["word"])
    print(f"\n👋 Welcome back! Today's word is: {entry['word'].upper()}")

    while True:
        print("\nWhat do you want to do?")
        print("  1. See today's word")
        print("  2. Take today's quiz")
        print("  3. Review an old word")
        print("  4. Practise Python")
        print("  5. My stats")
        print("  6. My history")
        print("  0. Quit")
        choice = input("Choose: ").strip()

        if choice == "1":
            show_word(entry)
        elif choice == "2":
            todays_quiz(progress)
        elif choice == "3":
            review_quiz(progress)
        elif choice == "4":
            python_menu(progress)
        elif choice == "5":
            show_stats(progress)
        elif choice == "6":
            show_history(progress)
        elif choice == "0":
            print("See you tomorrow! 👋")
            break
        else:
            print("Please pick a number from the menu.")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "--notify":
        print("Sent notification:", core.send_notification())
    elif command == "--install":
        core.install_daily_notification()
        print(f"✅ Daily notification set for {core.NOTIFY_HOUR:02d}:{core.NOTIFY_MINUTE:02d}.")
    elif command == "--uninstall":
        print("Removed." if core.uninstall_daily_notification() else "Nothing was installed.")
    else:
        try:
            main_menu()
        except (KeyboardInterrupt, EOFError):
            print("\nBye! 👋")
