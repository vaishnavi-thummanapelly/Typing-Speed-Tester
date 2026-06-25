import tkinter as tk
from tkinter import messagebox
import time
import random
import sqlite3

# =========================
# DATABASE SETUP
# =========================

conn = sqlite3.connect("typing_scores.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS scores(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    wpm REAL,
    accuracy REAL
)
""")

conn.commit()

# =========================
# PARAGRAPHS
# =========================

paragraphs = [
    "Python is one of the most popular programming languages in the world.",
    "Artificial intelligence is transforming industries across the globe.",
    "Practice makes a person perfect and improves typing skills over time.",
    "Software development requires patience consistency and problem solving.",
    "Data science combines programming statistics and domain knowledge."
]

sample_text = random.choice(paragraphs)

# =========================
# FUNCTIONS
# =========================

start_time = 0
timer_running = False


def start_test():
    global start_time, timer_running

    start_time = time.time()
    timer_running = True

    update_timer()

    result_label.config(
        text="Test Started! Begin typing..."
    )


def update_timer():
    if timer_running:
        elapsed = int(time.time() - start_time)

        timer_label.config(
            text=f"Time: {elapsed} sec"
        )

        root.after(1000, update_timer)


def submit_test():
    global timer_running

    typed_text = typing_box.get(
        "1.0",
        tk.END
    ).strip()

    if start_time == 0:
        messagebox.showwarning(
            "Warning",
            "Please click Start Test first!"
        )
        return

    elapsed_time = time.time() - start_time

    if elapsed_time == 0:
        elapsed_time = 1

    words = len(typed_text.split())

    wpm = words / (elapsed_time / 60)

    correct_chars = 0

    for i in range(
            min(len(sample_text),
                len(typed_text))):

        if sample_text[i] == typed_text[i]:
            correct_chars += 1

    accuracy = (
        correct_chars /
        len(sample_text)
    ) * 100

    if wpm >= 60:
        rating = "Excellent"
    elif wpm >= 40:
        rating = "Good"
    else:
        rating = "Needs Improvement"

    cursor.execute(
        """
        INSERT INTO scores(wpm,accuracy)
        VALUES(?,?)
        """,
        (wpm, accuracy)
    )

    conn.commit()

    timer_running = False

    result_label.config(
        text=f"""
WPM: {wpm:.2f}

Accuracy: {accuracy:.2f}%

Performance: {rating}
"""
    )


def reset_test():
    global start_time
    global timer_running

    start_time = 0
    timer_running = False

    typing_box.delete(
        "1.0",
        tk.END
    )

    result_label.config(text="")

    timer_label.config(
        text="Time: 0 sec"
    )


def show_history():

    history_window = tk.Toplevel(root)

    history_window.title(
        "Score History"
    )

    history_window.geometry(
        "500x400"
    )

    title = tk.Label(
        history_window,
        text="Previous Scores",
        font=("Arial", 16, "bold")
    )

    title.pack(pady=10)

    cursor.execute(
        """
        SELECT *
        FROM scores
        ORDER BY id DESC
        """
    )

    records = cursor.fetchall()

    if not records:
        tk.Label(
            history_window,
            text="No records found."
        ).pack()

        return

    for record in records:

        tk.Label(
            history_window,
            text=f"""
Attempt {record[0]}
WPM: {record[1]:.2f}
Accuracy: {record[2]:.2f}%
--------------------
""",
            font=("Arial", 10)
        ).pack()


def clear_history():

    cursor.execute(
        "DELETE FROM scores"
    )

    conn.commit()

    messagebox.showinfo(
        "Success",
        "History Cleared!"
    )


# =========================
# GUI
# =========================

root = tk.Tk()

root.title(
    "Typing Speed Tester"
)

root.geometry(
    "900x700"
)

root.configure(
    bg="#EAF6FF"
)

title_label = tk.Label(
    root,
    text="Typing Speed Tester",
    font=("Arial", 24, "bold"),
    bg="#EAF6FF",
    fg="navy"
)

title_label.pack(
    pady=15
)

paragraph_label = tk.Label(
    root,
    text=sample_text,
    wraplength=800,
    justify="left",
    font=("Arial", 14),
    bg="#EAF6FF"
)

paragraph_label.pack(
    pady=15
)

typing_box = tk.Text(
    root,
    height=8,
    width=80,
    font=("Arial", 12)
)

typing_box.pack(
    pady=10
)

timer_label = tk.Label(
    root,
    text="Time: 0 sec",
    font=("Arial", 14, "bold"),
    bg="#EAF6FF"
)

timer_label.pack(
    pady=10
)

start_btn = tk.Button(
    root,
    text="Start Test",
    font=("Arial", 12),
    width=15,
    command=start_test
)

start_btn.pack(
    pady=5
)

submit_btn = tk.Button(
    root,
    text="Submit",
    font=("Arial", 12),
    width=15,
    command=submit_test
)

submit_btn.pack(
    pady=5
)

reset_btn = tk.Button(
    root,
    text="Reset",
    font=("Arial", 12),
    width=15,
    command=reset_test
)

reset_btn.pack(
    pady=5
)

history_btn = tk.Button(
    root,
    text="View History",
    font=("Arial", 12),
    width=15,
    command=show_history
)

history_btn.pack(
    pady=5
)

clear_btn = tk.Button(
    root,
    text="Clear History",
    font=("Arial", 12),
    width=15,
    command=clear_history
)

clear_btn.pack(
    pady=5
)

result_label = tk.Label(
    root,
    text="",
    font=("Arial", 14, "bold"),
    bg="#EAF6FF",
    fg="green"
)

result_label.pack(
    pady=20
)

root.mainloop()

conn.close()