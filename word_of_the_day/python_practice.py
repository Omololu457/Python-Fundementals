"""Python practice: 'predict the output' questions and small coding challenges."""

import random

# --- Predict the output -------------------------------------------------------
# You see some code and type what you think it prints.
OUTPUT_QUESTIONS = [
    {"code": "print(3 * 'ab')", "answer": "ababab"},
    {"code": "print(10 // 3)", "answer": "3"},
    {"code": "print(10 % 3)", "answer": "1"},
    {"code": "print(2 ** 4)", "answer": "16"},
    {"code": "print(len('python'))", "answer": "6"},
    {"code": "print('Hello'[1])", "answer": "e"},
    {"code": "print('Hello'[-1])", "answer": "o"},
    {"code": "print(type(3.0).__name__)", "answer": "float"},
    {"code": "print(int('7') + 3)", "answer": "10"},
    {"code": "print('7' + '3')", "answer": "73"},
    {"code": "nums = [1, 2, 3]\nnums.append(4)\nprint(len(nums))", "answer": "4"},
    {"code": "print([1, 2, 3][1:])", "answer": "[2, 3]"},
    {"code": "print('python'.upper())", "answer": "PYTHON"},
    {"code": "print(bool(0))", "answer": "False"},
    {"code": "print(5 > 3 and 2 > 4)", "answer": "False"},
    {"code": "x = 5\nx += 2\nprint(x)", "answer": "7"},
    {"code": "for i in range(3):\n    print(i, end='')", "answer": "012"},
    {"code": "d = {'a': 1, 'b': 2}\nprint(d['b'])", "answer": "2"},
    {"code": "print(round(3.7))", "answer": "4"},
    {"code": "print('a,b,c'.split(','))", "answer": "['a', 'b', 'c']"},
]

# --- Coding challenges --------------------------------------------------------
# You write a function; the app runs it against some tests.
CHALLENGES = [
    {
        "title": "Double it",
        "task": "Write a function double(n) that returns n times 2.",
        "func": "double",
        "tests": [((2,), 4), ((0,), 0), ((-5,), -10)],
    },
    {
        "title": "Is it even?",
        "task": "Write a function is_even(n) that returns True if n is even, otherwise False.",
        "func": "is_even",
        "tests": [((4,), True), ((7,), False), ((0,), True)],
    },
    {
        "title": "Say hello",
        "task": "Write a function greet(name) that returns 'Hello, <name>!'  e.g. greet('Sam') -> 'Hello, Sam!'",
        "func": "greet",
        "tests": [(("Sam",), "Hello, Sam!"), (("Ada",), "Hello, Ada!")],
    },
    {
        "title": "Biggest number",
        "task": "Write a function biggest(nums) that returns the largest number in a list (try it without max()!).",
        "func": "biggest",
        "tests": [(([1, 5, 3],), 5), (([-2, -8],), -2), (([7],), 7)],
    },
    {
        "title": "Reverse a word",
        "task": "Write a function reverse(word) that returns the word backwards. e.g. 'cat' -> 'tac'",
        "func": "reverse",
        "tests": [(("cat",), "tac"), (("python",), "nohtyp"), (("",), "")],
    },
    {
        "title": "Count vowels",
        "task": "Write a function count_vowels(text) that returns how many vowels (a, e, i, o, u) are in text.",
        "func": "count_vowels",
        "tests": [(("hello",), 2), (("sky",), 0), (("AEIOU",), 5)],
    },
    {
        "title": "Sum a list",
        "task": "Write a function total(nums) that adds up all the numbers in a list using a loop.",
        "func": "total",
        "tests": [(([1, 2, 3],), 6), (([],), 0), (([10, -4],), 6)],
    },
    {
        "title": "FizzBuzz",
        "task": ("Write a function fizzbuzz(n) that returns 'Fizz' if n is divisible by 3, "
                 "'Buzz' if divisible by 5, 'FizzBuzz' if both, otherwise str(n)."),
        "func": "fizzbuzz",
        "tests": [((3,), "Fizz"), ((5,), "Buzz"), ((15,), "FizzBuzz"), ((7,), "7")],
    },
]


def predict_the_output(rounds=5):
    """Ask a few 'what does this print?' questions. Returns the score."""
    score = 0
    questions = random.sample(OUTPUT_QUESTIONS, k=min(rounds, len(OUTPUT_QUESTIONS)))
    for number, q in enumerate(questions, start=1):
        print(f"\nQuestion {number}/{len(questions)} - what does this print?\n")
        for line in q["code"].splitlines():
            print("    " + line)
        guess = input("\nYour answer: ").strip()
        if guess == q["answer"]:
            print("✅ Correct!")
            score += 1
        else:
            print(f"❌ Not quite. The answer is: {q['answer']}")
    print(f"\nYou scored {score}/{len(questions)}")
    return score


def read_code_from_user():
    """Let the user type several lines of code. A blank line twice in a row ends it."""
    print("Type your code below. Press Enter on an empty line twice to finish.\n")
    lines = []
    blank_count = 0
    while True:
        line = input("... ")
        if line.strip() == "":
            blank_count += 1
            if blank_count == 2:
                break
        else:
            blank_count = 0
        lines.append(line)
    return "\n".join(lines)


def run_tests(challenge, code):
    """Run the user's code against a challenge's tests.

    Returns (passed, total, report_lines).
    """
    namespace = {}
    try:
        exec(code, namespace)  # runs YOUR code, on your own computer
    except Exception as error:
        return 0, len(challenge["tests"]), [f"💥 Your code has an error: {type(error).__name__}: {error}"]

    func = namespace.get(challenge["func"])
    if not callable(func):
        return 0, len(challenge["tests"]), [
            f"🤔 I couldn't find a function called {challenge['func']}. Check the name!"]

    passed = 0
    lines = []
    for args, expected in challenge["tests"]:
        call = f"{challenge['func']}({', '.join(repr(a) for a in args)})"
        try:
            result = func(*args)
        except Exception as error:
            result = f"<error: {error}>"
        if result == expected:
            lines.append(f"✅ {call} -> {result!r}")
            passed += 1
        else:
            lines.append(f"❌ {call} -> {result!r}   (expected {expected!r})")
    return passed, len(challenge["tests"]), lines


def coding_challenge():
    """Terminal version: give one random challenge and test it.

    Returns (title, passed, total).
    """
    challenge = random.choice(CHALLENGES)
    print(f"\n🧩 Challenge: {challenge['title']}")
    print(challenge["task"] + "\n")

    code = read_code_from_user()
    passed, total, lines = run_tests(challenge, code)
    print()
    for line in lines:
        print("  " + line)
    if passed == total:
        print(f"\n🎉 All {total} tests passed!")
    else:
        print(f"\n{passed}/{total} tests passed. Keep going, you've got this!")
    return challenge["title"], passed, total
