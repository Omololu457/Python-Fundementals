"""Word of the Day - window app (built with customtkinter).

Run it from source:   .venv/bin/python gui.py
Build the Mac app:     double-click build_app.command

Everything you complete (studying the word, quizzes, reviews, Python practice)
is saved with its date and time, and shown on the History and Stats pages.
"""

import random
import re
import sys
from datetime import date, timedelta

import customtkinter as ctk

import core
from python_practice import CHALLENGES, OUTPUT_QUESTIONS, run_tests
from words import WORDS

ACCENT = "#7c5cff"
GOOD = "#2fbf71"
BAD = "#e5484d"
MUTED = "gray60"
CARD = ("gray90", "gray17")
MONO = ("Menlo", 15)


class WordOfTheDayApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Word of the Day")
        self.geometry("1040x700")
        self.minsize(860, 600)

        self.progress = core.load_progress()
        self.word = core.todays_word()
        core.mark_word_seen(self.progress, self.word)
        if not core.already_logged_today(self.progress, "word_viewed", self.word["word"]):
            core.log_activity(self.progress, "word_viewed", self.word["word"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)

        self.show_today()

    # ------------------------------------------------------------------ layout helpers
    def build_sidebar(self):
        bar = ctk.CTkFrame(self, width=220, corner_radius=0)
        bar.grid(row=0, column=0, sticky="ns")
        bar.grid_propagate(False)

        ctk.CTkLabel(bar, text="📚 Word of the Day",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(padx=20, pady=(26, 4), anchor="w")
        ctk.CTkLabel(bar, text=date.today().strftime("%A %d %B %Y"),
                     text_color=MUTED).pack(padx=20, pady=(0, 20), anchor="w")

        pages = [
            ("📖  Today's word", self.show_today),
            ("📝  Today's quiz", lambda: self.start_quiz(self.word, "word_quiz")),
            ("🔁  Review old words", self.start_review),
            ("🐍  Predict the output", self.start_predict),
            ("🧩  Coding challenge", self.show_challenge),
            ("🗓  History", self.show_history),
            ("📊  Stats & settings", self.show_stats),
        ]
        for text, command in pages:
            ctk.CTkButton(bar, text=text, anchor="w", height=40, fg_color="transparent",
                          hover_color=("gray80", "gray25"), text_color=("gray10", "gray90"),
                          font=ctk.CTkFont(size=15), command=command).pack(fill="x", padx=10, pady=2)

        self.streak_label = ctk.CTkLabel(bar, text="", justify="left",
                                         font=ctk.CTkFont(size=14))
        self.streak_label.pack(side="bottom", padx=20, pady=24, anchor="w")
        self.refresh_sidebar()

    def refresh_sidebar(self):
        self.streak_label.configure(
            text=f"🔥 {core.activity_streak(self.progress)}-day streak\n"
                 f"✅ {len(self.progress['history'])} completed")

    def clear(self):
        self.unbind("<Return>")
        for child in self.content.winfo_children():
            child.destroy()
        return self.content

    def heading(self, parent, text, sub=None):
        ctk.CTkLabel(parent, text=text, font=ctk.CTkFont(size=28, weight="bold"),
                     anchor="w").pack(fill="x")
        if sub:
            ctk.CTkLabel(parent, text=sub, text_color=MUTED, anchor="w",
                         font=ctk.CTkFont(size=14)).pack(fill="x", pady=(2, 0))

    def card(self, parent, **pack):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)
        frame.pack(fill="x", pady=(16, 0), **pack)
        return frame

    def log(self, kind, title, score=None, out_of=None, details=""):
        core.log_activity(self.progress, kind, title, score, out_of, details)
        self.refresh_sidebar()

    # ------------------------------------------------------------------ Today
    def show_today(self):
        page = self.clear()
        w = self.word
        self.heading(page, "Today's word", f"{w['category']}  •  {date.today():%d %B %Y}")

        box = self.card(page)
        ctk.CTkLabel(box, text=w["word"], text_color=ACCENT,
                     font=ctk.CTkFont(size=46, weight="bold")).pack(padx=26, pady=(22, 6), anchor="w")
        for label, value in [("Meaning", w["meaning"]), ("Example", w["example"]),
                             ("Synonym", w["synonym"])]:
            ctk.CTkLabel(box, text=label.upper(), text_color=MUTED,
                         font=ctk.CTkFont(size=12, weight="bold")).pack(padx=26, pady=(12, 0), anchor="w")
            ctk.CTkLabel(box, text=value, font=ctk.CTkFont(size=18), wraplength=680,
                         justify="left").pack(padx=26, anchor="w")
        ctk.CTkFrame(box, height=20, fg_color="transparent").pack()

        done_today = core.already_logged_today(self.progress, "word_quiz", w["word"])
        ctk.CTkButton(page, text="Take the quiz again" if done_today else "Take today's quiz  →",
                      height=46, font=ctk.CTkFont(size=16, weight="bold"), fg_color=ACCENT,
                      command=lambda: self.start_quiz(w, "word_quiz")).pack(pady=22, anchor="w")
        if done_today:
            ctk.CTkLabel(page, text="✅ You've already done today's quiz.",
                         text_color=GOOD).pack(anchor="w")

    # ------------------------------------------------------------------ word quizzes
    def start_review(self):
        seen = [w for w in WORDS if w["word"] in self.progress["seen_words"]]
        others = [w for w in seen if w["word"] != self.word["word"]]
        self.start_quiz(random.choice(others or seen), "review_quiz")

    def start_quiz(self, entry, kind):
        self.quiz = {"entry": entry, "kind": kind, "questions": core.make_quiz(entry),
                     "index": 0, "score": 0}
        self.show_question()

    def show_question(self):
        page = self.clear()
        q = self.quiz
        question = q["questions"][q["index"]]
        title = "Today's quiz" if q["kind"] == "word_quiz" else "Review"
        self.heading(page, title, f"Question {q['index'] + 1} of {len(q['questions'])}  •  "
                                  f"Score so far: {q['score']}")
        bar = ctk.CTkProgressBar(page, progress_color=ACCENT)
        bar.pack(fill="x", pady=(10, 0))
        bar.set(q["index"] / len(q["questions"]))

        box = self.card(page)
        ctk.CTkLabel(box, text=question["prompt"], font=ctk.CTkFont(size=20), wraplength=680,
                     justify="left").pack(padx=24, pady=22, anchor="w")

        self.answer_widgets = []
        if question["options"]:
            for option in question["options"]:
                button = ctk.CTkButton(page, text=option, height=46, anchor="w",
                                       fg_color=CARD, text_color=("gray10", "gray90"),
                                       hover_color=("gray80", "gray28"), font=ctk.CTkFont(size=15),
                                       command=lambda o=option: self.check_answer(o))
                button.pack(fill="x", pady=4)
                self.answer_widgets.append(button)
        else:
            row = ctk.CTkFrame(page, fg_color="transparent")
            row.pack(fill="x", pady=8)
            entry = ctk.CTkEntry(row, height=44, font=ctk.CTkFont(size=16),
                                 placeholder_text="Type the missing word")
            entry.pack(side="left", fill="x", expand=True)
            entry.focus()
            submit = ctk.CTkButton(row, text="Check", height=44, width=110, fg_color=ACCENT,
                                   command=lambda: self.check_answer(entry.get()))
            submit.pack(side="left", padx=(8, 0))
            entry.bind("<Return>", lambda _e: self.check_answer(entry.get()))
            self.answer_widgets += [entry, submit]

        self.feedback = ctk.CTkLabel(page, text="", font=ctk.CTkFont(size=16, weight="bold"),
                                     wraplength=680, justify="left")
        self.feedback.pack(anchor="w", pady=(12, 0))
        self.next_button = ctk.CTkButton(page, text="Next  →", height=42, fg_color=ACCENT,
                                         command=self.next_question)

    def check_answer(self, given):
        q = self.quiz
        if q.get("answered"):
            return
        q["answered"] = True
        question = q["questions"][q["index"]]
        right = core.is_correct(question, given)
        q["score"] += right

        for widget in self.answer_widgets:
            widget.configure(state="disabled")
            if isinstance(widget, ctk.CTkButton) and question["options"]:
                if widget.cget("text") == question["answer"]:
                    widget.configure(fg_color=GOOD, text_color_disabled="white")
                elif widget.cget("text") == given:
                    widget.configure(fg_color=BAD, text_color_disabled="white")

        if right:
            self.feedback.configure(text="✅ Correct!", text_color=GOOD)
        else:
            self.feedback.configure(text=f"❌ The answer was: {question['answer']}", text_color=BAD)
        last = q["index"] == len(q["questions"]) - 1
        self.next_button.configure(text="See result  →" if last else "Next  →")
        self.next_button.pack(anchor="w", pady=14)
        # wait a moment so the Enter that submitted the answer doesn't also skip ahead
        self.after(200, lambda: self.bind("<Return>", lambda _e: self.next_question()))

    def next_question(self):
        self.unbind("<Return>")
        q = self.quiz
        q["answered"] = False
        q["index"] += 1
        if q["index"] < len(q["questions"]):
            self.show_question()
        else:
            self.finish_quiz()

    def finish_quiz(self):
        q = self.quiz
        entry, score, total = q["entry"], q["score"], len(q["questions"])
        self.progress["quiz_points"] += score
        if q["kind"] == "word_quiz":
            core.update_quiz_streak(self.progress)
        self.log(q["kind"], entry["word"], score, total)

        page = self.clear()
        self.heading(page, "Quiz complete! 🎉" if score == total else "Quiz complete")
        box = self.card(page)
        ctk.CTkLabel(box, text=f"{score} / {total}", text_color=GOOD if score >= 3 else ACCENT,
                     font=ctk.CTkFont(size=54, weight="bold")).pack(padx=26, pady=(20, 0), anchor="w")
        ctk.CTkLabel(box, text=f"on '{entry['word']}' — saved to your history at "
                               f"{self.progress['history'][-1]['time']}",
                     text_color=MUTED).pack(padx=26, pady=(0, 20), anchor="w")
        row = ctk.CTkFrame(page, fg_color="transparent")
        row.pack(anchor="w", pady=20)
        ctk.CTkButton(row, text="Review another word", height=42, fg_color=ACCENT,
                      command=self.start_review).pack(side="left")
        ctk.CTkButton(row, text="Practise Python", height=42, fg_color="gray30",
                      command=self.show_challenge).pack(side="left", padx=10)

    # ------------------------------------------------------------------ predict the output
    def start_predict(self):
        self.predict = {"questions": random.sample(OUTPUT_QUESTIONS, 5), "index": 0, "score": 0}
        self.show_predict_question()

    def show_predict_question(self):
        page = self.clear()
        p = self.predict
        question = p["questions"][p["index"]]
        self.heading(page, "Predict the output",
                     f"Question {p['index'] + 1} of 5  •  What does this code print?")

        code = ctk.CTkTextbox(page, height=150, font=MONO, corner_radius=14)
        code.pack(fill="x", pady=(16, 10))
        code.insert("1.0", question["code"])
        code.configure(state="disabled")

        row = ctk.CTkFrame(page, fg_color="transparent")
        row.pack(fill="x")
        entry = ctk.CTkEntry(row, height=44, font=MONO, placeholder_text="Exactly what it prints")
        entry.pack(side="left", fill="x", expand=True)
        entry.focus()
        feedback = ctk.CTkLabel(page, text="", font=ctk.CTkFont(size=16, weight="bold"))

        def check(_event=None):
            if p.get("answered"):
                return go_next()
            p["answered"] = True
            entry.configure(state="readonly")
            if entry.get().strip() == question["answer"]:
                p["score"] += 1
                feedback.configure(text="✅ Correct!", text_color=GOOD)
            else:
                feedback.configure(text=f"❌ It prints:  {question['answer']}", text_color=BAD)
            button.configure(text="Next  →" if p["index"] < 4 else "See result  →")

        def go_next():
            p["answered"] = False
            p["index"] += 1
            if p["index"] < len(p["questions"]):
                self.show_predict_question()
            else:
                self.finish_predict()

        button = ctk.CTkButton(row, text="Check", height=44, width=130, fg_color=ACCENT, command=check)
        button.pack(side="left", padx=(8, 0))
        entry.bind("<Return>", check)
        feedback.pack(anchor="w", pady=14)

    def finish_predict(self):
        self.unbind("<Return>")
        score = self.predict["score"]
        self.progress["python_points"] += score
        self.log("python_predict", "Predict the output", score, 5)
        page = self.clear()
        self.heading(page, "Round complete")
        box = self.card(page)
        ctk.CTkLabel(box, text=f"{score} / 5", text_color=GOOD if score >= 4 else ACCENT,
                     font=ctk.CTkFont(size=54, weight="bold")).pack(padx=26, pady=(20, 0), anchor="w")
        ctk.CTkLabel(box, text=f"Saved to your history at {self.progress['history'][-1]['time']}",
                     text_color=MUTED).pack(padx=26, pady=(0, 20), anchor="w")
        ctk.CTkButton(page, text="Play another round", height=42, fg_color=ACCENT,
                      command=self.start_predict).pack(anchor="w", pady=20)

    # ------------------------------------------------------------------ coding challenge
    def show_challenge(self, title=None):
        page = self.clear()
        titles = [c["title"] for c in CHALLENGES]
        title = title or random.choice(titles)
        challenge = next(c for c in CHALLENGES if c["title"] == title)
        passed_before = any(h["kind"] == "python_challenge" and h["title"] == title
                            and h["details"] == "passed" for h in self.progress["history"])

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text="Coding challenge",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")
        picker = ctk.CTkOptionMenu(top, values=titles, fg_color="gray30", button_color="gray25",
                                   command=self.show_challenge)
        picker.set(title)
        picker.pack(side="right")

        box = self.card(page)
        ctk.CTkLabel(box, text=f"🧩 {title}" + ("   ✅ solved before" if passed_before else ""),
                     font=ctk.CTkFont(size=18, weight="bold")).pack(padx=22, pady=(16, 4), anchor="w")
        ctk.CTkLabel(box, text=challenge["task"], wraplength=680, justify="left",
                     font=ctk.CTkFont(size=15)).pack(padx=22, pady=(0, 16), anchor="w")

        signature = re.search(r"function (\w+\([^)]*\))", challenge["task"])
        starter = f"def {signature.group(1) if signature else challenge['func'] + '()'}:\n    "
        editor = ctk.CTkTextbox(page, height=200, font=MONO, corner_radius=14)
        editor.pack(fill="x", pady=(14, 8))
        editor.insert("1.0", starter)
        editor.focus()
        editor.bind("<Tab>", lambda _e: (editor.insert("insert", "    "), "break")[1])

        results = ctk.CTkTextbox(page, height=130, font=("Menlo", 13), corner_radius=14)

        def run():
            passed, total, lines = run_tests(challenge, editor.get("1.0", "end"))
            solved = passed == total
            if solved:
                self.progress["python_points"] += 3
            self.log("python_challenge", title, passed, total, "passed" if solved else "not yet")
            summary = (f"🎉 All {total} tests passed!" if solved
                       else f"{passed}/{total} tests passed — keep going!")
            results.configure(state="normal")
            results.delete("1.0", "end")
            results.insert("1.0", "\n".join(lines + ["", summary,
                                                     f"(saved to history at "
                                                     f"{self.progress['history'][-1]['time']})"]))
            results.configure(state="disabled")
            results.pack(fill="x", pady=(8, 0))

        row = ctk.CTkFrame(page, fg_color="transparent")
        row.pack(fill="x")
        ctk.CTkButton(row, text="▶  Run tests", height=42, fg_color=ACCENT, command=run).pack(side="left")
        ctk.CTkButton(row, text="New challenge", height=42, fg_color="gray30",
                      command=lambda: self.show_challenge()).pack(side="left", padx=10)
        ctk.CTkLabel(row, text="Tip: Tab inserts 4 spaces", text_color=MUTED).pack(side="right")

    # ------------------------------------------------------------------ history
    def show_history(self, filter_name="All"):
        page = self.clear()
        history = self.progress["history"]
        self.heading(page, "History",
                     f"{len(history)} things completed on {len(core.active_days(self.progress))} "
                     f"different days")

        filters = {"All": None,
                   "Words": {"word_viewed", "word_quiz", "review_quiz"},
                   "Python": {"python_predict", "python_challenge"}}
        picker = ctk.CTkSegmentedButton(page, values=list(filters),
                                        command=self.show_history, selected_color=ACCENT)
        picker.set(filter_name)
        picker.pack(anchor="w", pady=(14, 6))

        kinds = filters[filter_name]
        items = [h for h in history if kinds is None or h["kind"] in kinds]

        scroll = ctk.CTkScrollableFrame(page, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        if not items:
            ctk.CTkLabel(scroll, text="Nothing here yet — go complete something!",
                         text_color=MUTED).pack(pady=30)
            return

        current = None
        for item in reversed(items):
            if item["date"] != current:
                current = item["date"]
                day = date.fromisoformat(current)
                label = ("Today" if day == date.today()
                         else "Yesterday" if day == date.today() - timedelta(days=1)
                         else day.strftime("%A %d %B %Y"))
                count = sum(1 for h in items if h["date"] == current)
                ctk.CTkLabel(scroll, text=f"{label}   ·   {count} completed",
                             font=ctk.CTkFont(size=15, weight="bold"),
                             text_color=ACCENT).pack(anchor="w", pady=(14, 4))
            row = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=10)
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=item["time"], text_color=MUTED, width=60,
                         font=("Menlo", 13)).pack(side="left", padx=(12, 4), pady=8)
            ctk.CTkLabel(row, text=f"{core.KIND_LABELS.get(item['kind'], item['kind'])}:  "
                                   f"{item['title']}", font=ctk.CTkFont(size=14)).pack(side="left")
            if item["out_of"]:
                full = item["score"] == item["out_of"]
                ctk.CTkLabel(row, text=f"{item['score']}/{item['out_of']}",
                             text_color=GOOD if full else ("gray20", "gray80"),
                             font=ctk.CTkFont(size=14, weight="bold")).pack(side="right", padx=14)

    # ------------------------------------------------------------------ stats & settings
    def show_stats(self):
        page = self.clear()
        progress, history = self.progress, self.progress["history"]
        self.heading(page, "Stats & settings")

        def count(kind, **match):
            return sum(1 for h in history if h["kind"] == kind
                       and all(h.get(k) == v for k, v in match.items()))

        tiles = [
            ("🔥 Activity streak", f"{core.activity_streak(progress)} days"),
            ("📝 Quiz streak", f"{progress['streak']} days"),
            ("🗓 Days active", len(core.active_days(progress))),
            ("📚 Words seen", len(progress["seen_words"])),
            ("📝 Word quizzes", count("word_quiz") + count("review_quiz")),
            ("🧩 Challenges solved", count("python_challenge", details="passed")),
            ("⭐ Quiz points", progress["quiz_points"]),
            ("🐍 Python points", progress["python_points"]),
        ]
        grid = ctk.CTkFrame(page, fg_color="transparent")
        grid.pack(fill="x", pady=(14, 0))
        for i, (label, value) in enumerate(tiles):
            tile = ctk.CTkFrame(grid, fg_color=CARD, corner_radius=12)
            tile.grid(row=i // 4, column=i % 4, padx=5, pady=5, sticky="nsew")
            grid.grid_columnconfigure(i % 4, weight=1)
            ctk.CTkLabel(tile, text=str(value), font=ctk.CTkFont(size=26, weight="bold")
                         ).pack(padx=16, pady=(12, 0), anchor="w")
            ctk.CTkLabel(tile, text=label, text_color=MUTED).pack(padx=16, pady=(0, 12), anchor="w")

        # Last 28 days: one square per day, filled in if you completed anything.
        ctk.CTkLabel(page, text="Last 4 weeks", font=ctk.CTkFont(size=16, weight="bold")
                     ).pack(anchor="w", pady=(20, 6))
        per_day = {}
        for h in history:
            per_day[h["date"]] = per_day.get(h["date"], 0) + 1
        days_row = ctk.CTkFrame(page, fg_color="transparent")
        days_row.pack(anchor="w")
        for offset in range(27, -1, -1):
            day = date.today() - timedelta(days=offset)
            n = per_day.get(day.isoformat(), 0)
            colour = (ACCENT if n >= 3 else "#5a45b8" if n == 2 else "#3d3175" if n == 1
                      else ("gray80", "gray22"))
            ctk.CTkLabel(days_row, text=day.strftime("%d"), width=26, height=26, corner_radius=6,
                         fg_color=colour, font=ctk.CTkFont(size=10)).pack(side="left", padx=2)

        # Daily notification setting
        box = self.card(page)
        on = core.notifications_installed()
        ctk.CTkLabel(box, text=f"🔔 Daily notification: {'ON' if on else 'OFF'}  "
                               f"({core.NOTIFY_HOUR:02d}:{core.NOTIFY_MINUTE:02d} every day)",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(side="left", padx=20, pady=16)

        def toggle():
            if core.notifications_installed():
                core.uninstall_daily_notification()
            else:
                core.install_daily_notification()
            self.show_stats()

        ctk.CTkButton(box, text="Turn off" if on else "Turn on", width=100, fg_color="gray30",
                      command=toggle).pack(side="right", padx=(6, 20))
        ctk.CTkButton(box, text="Send test", width=100, fg_color=ACCENT,
                      command=core.send_notification).pack(side="right")


if __name__ == "__main__":
    if "--notify" in sys.argv:
        core.send_notification()      # used by the daily scheduled job
    else:
        WordOfTheDayApp().mainloop()
