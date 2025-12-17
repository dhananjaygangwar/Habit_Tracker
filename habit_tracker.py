import tkinter as tk
import json
import os
from datetime import date, timedelta

DAYS_AHEAD = 90
today = date.today()
DATA_FILE = "planner.json"
HABITS_FILE = "habits.json"

def load_habits():
    if os.path.exists(HABITS_FILE):
        with open(HABITS_FILE, "r") as f:
            return json.load(f)
    return []

def save_habits(habits):
    with open(HABITS_FILE, "w") as f:
        json.dump(habits, f, indent=2)

habits = load_habits()

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        planner_data = json.load(f)
else:
    planner_data = {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(planner_data, f, indent=2)

root = tk.Tk()
root.title("90-Day Habit Planner")
root.geometry("1200x600")

root.protocol("WM_DELETE_WINDOW", lambda: (save_data(), root.destroy()))

top_bar = tk.Frame(root)
top_bar.pack(fill="x", padx=10, pady=5)

tk.Label(
    top_bar,
    text="90-Day Habit Planner",
    font=("Arial", 16, "bold")
).pack(side="left")

tk.Button(
    top_bar,
    text="SAVE",
    font=("Arial", 11, "bold"),
    bg="lightgreen",
    width=10,
    command=save_data
).pack(side="right")

container = tk.Frame(root)
container.pack(fill="both", expand=True)

canvas = tk.Canvas(container, height=350)
h_scroll = tk.Scrollbar(container, orient="horizontal", command=canvas.xview)
canvas.configure(xscrollcommand=h_scroll.set)

scroll_frame = tk.Frame(canvas)
canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

canvas.pack(fill="both", expand=True)
h_scroll.pack(fill="x")

def update_scroll():
    scroll_frame.update_idletasks()
    canvas.configure(scrollregion=canvas.bbox("all"))

dates = [today + timedelta(days=i) for i in range(DAYS_AHEAD)]

def draw_table():
    for w in scroll_frame.winfo_children():
        w.destroy()

   
    tk.Label(
        scroll_frame,
        text="Habit",
        width=22,
        anchor="w",
        font=("Arial", 10, "bold"),
        relief="solid",
        borderwidth=1
    ).grid(row=0, column=0, sticky="nsew")
  
    for col, d in enumerate(dates, start=1):
        header_text = d.strftime("%a\n%d %b\n%Y")
        is_week_end = d.weekday() == 6  # Sunday

        tk.Label(
            scroll_frame,
            text=header_text,
            width=7,
            font=("Arial", 8),
            relief="solid",
            borderwidth=1,
            bg="#f0f0f0"
        ).grid(
            row=0,
            column=col,
            padx=(2, 10) if is_week_end else 2,
            sticky="nsew"
        )

   
    for row, habit in enumerate(habits, start=1):
        tk.Label(
            scroll_frame,
            text=habit,
            width=22,
            anchor="w",
            relief="solid",
            borderwidth=1
        ).grid(row=row, column=0, sticky="nsew")

        planner_data.setdefault(habit, {})

        for col, d in enumerate(dates, start=1):
            d_str = d.isoformat()
            var = tk.BooleanVar(value=planner_data[habit].get(d_str, False))
            is_week_end = d.weekday() == 6

            def make_cmd(h=habit, day=d_str, v=var):
                return lambda: planner_data[h].__setitem__(day, v.get())

            tk.Checkbutton(
                scroll_frame,
                variable=var,
                command=make_cmd()
            ).grid(
                row=row,
                column=col,
                padx=(2, 10) if is_week_end else 2
            )

    update_scroll()

controls = tk.Frame(root)
controls.pack(pady=10)

tk.Label(controls, text="Add Habit:").grid(row=0, column=0)
entry = tk.Entry(controls, width=30)
entry.grid(row=0, column=1, padx=5)

def add_habit():
    new = entry.get().strip()
    if new and new not in habits:
        habits.append(new)
        planner_data[new] = {}
        save_habits(habits)
        entry.delete(0, tk.END)
        refresh_listbox()
        draw_table()

tk.Button(controls, text="Add", command=add_habit).grid(row=0, column=2)

listbox = tk.Listbox(controls, height=4, width=40)
listbox.grid(row=1, column=0, columnspan=2, pady=5)

def delete_habit():
    sel = listbox.curselection()
    if sel:
        habit = habits.pop(sel[0])
        planner_data.pop(habit, None)
        save_habits(habits)
        save_data()
        refresh_listbox()
        draw_table()

tk.Button(controls, text="Delete Selected", command=delete_habit).grid(row=1, column=2)

def refresh_listbox():
    listbox.delete(0, tk.END)
    for h in habits:
        listbox.insert(tk.END, h)

refresh_listbox()
draw_table()
root.mainloop()
