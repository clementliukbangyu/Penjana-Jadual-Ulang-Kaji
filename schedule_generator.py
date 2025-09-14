import random
import math
import re
import customtkinter as ctk
from tkinter import messagebox

# -------------------------
# Tetapan nama subjek
# -------------------------
kategori1_subjects = [
    "Bahasa Melayu", "English", "Chinese", "Science", "Mathematics",
    "Sejarah", "Geografi", "Pendidikan Moral", "Pendidikan Seni Visual",
    "Asas Sains Komputer", "Pendidikan Jasmani dan Kesihatan"
]

subject_options = {
    1: "Bahasa Melayu",
    2: "English",
    3: "Chinese",
    4: "Science",
    5: "Mathematics",
    6: "Sejarah",
    7: "Geografi",
    8: "Account",
    9: "Pendidikan Seni Visual",
    10: "Sains Komputer",
    11: "Pendidikan Moral",
    12: "Pendidikan Islam",
    13: "Additional Mathematics",
    14: "Physics",
    15: "Biologi",
    16: "Chemistry"
}

def _norm(s):
    return re.sub(r'\s+', '', s.strip().lower())

_all_canonical = []
for s in kategori1_subjects:
    if s not in _all_canonical:
        _all_canonical.append(s)
for s in subject_options.values():
    if s not in _all_canonical:
        _all_canonical.append(s)
_norm_to_canon = { _norm(s): s for s in _all_canonical }

def parse_chosen_input(chosen_input):
    if not chosen_input or not chosen_input.strip():
        return []
    s = chosen_input.strip()
    for sep in ['，', '、', ';', '；', '/', '\\', '|', ':']:
        s = s.replace(sep, ',')
    s = re.sub(r',+', ',', s).strip(',')
    if ',' in s:
        tokens = [t.strip() for t in s.split(',') if t.strip()]
    else:
        parts = [p for p in re.split(r'\s+', s) if p]
        if parts and all(re.fullmatch(r'\d+', p) for p in parts):
            tokens = parts
        else:
            tokens = [s]

    chosen, seen = [], set()
    for tok in tokens:
        if tok.isdigit():
            n = int(tok)
            if n in subject_options:
                name = subject_options[n]
                if name not in seen:
                    chosen.append(name); seen.add(name)
            continue
        kn = _norm(tok)
        if kn in _norm_to_canon:
            name = _norm_to_canon[kn]
            if name not in seen:
                chosen.append(name); seen.add(name)
            continue
    return chosen

def generate_weekly_schedule(subjects, difficulties, daily_hours, subjects_per_day):
    if not subjects:
        raise ValueError("Tiada subjek diberikan.")
    minutes_per_day = int(round(float(daily_hours) * 60))
    total_slots = 7 * subjects_per_day
    if total_slots < len(subjects):
        subjects_per_day = math.ceil(len(subjects) / 7)
        total_slots = 7 * subjects_per_day

    days = [[] for _ in range(7)]
    order = subjects.copy()
    random.shuffle(order)
    for subj in order:
        min_len = min(len(d) for d in days)
        for i in range(7):
            if len(days[i]) == min_len and len(days[i]) < subjects_per_day:
                days[i].append(subj)
                break
    for i in range(7):
        while len(days[i]) < subjects_per_day:
            avail = [s for s in subjects if s not in days[i]]
            pool = avail if avail else subjects
            weights = [difficulties.get(s, 1) for s in pool]
            chosen = random.choices(pool, weights=weights, k=1)[0]
            days[i].append(chosen)

    weekly_plan = {}
    for i, day in enumerate(days):
        weights = [difficulties.get(s, 1) for s in day]
        total_w = sum(weights)
        day_minutes = [0]*len(day)
        if total_w <= 0:
            base = minutes_per_day // len(day)
            day_minutes = [base]*len(day)
            rem = minutes_per_day - sum(day_minutes)
            for j in range(rem):
                day_minutes[j % len(day)] += 1
        else:
            for j, s in enumerate(day):
                day_minutes[j] = int(round(minutes_per_day * (difficulties.get(s,1) / total_w)))
            diff = minutes_per_day - sum(day_minutes)
            if diff != 0:
                max_idx = max(range(len(day)), key=lambda j: weights[j])
                day_minutes[max_idx] += diff
        day_agg = {}
        for idx, s in enumerate(day):
            day_agg[s] = day_agg.get(s, 0) + day_minutes[idx]
        formatted = {}
        for s, mins in day_agg.items():
            hours = round(mins / 60, 2)
            formatted[s] = {"minutes": mins, "hours": hours}
        weekly_plan[f"Hari {i+1}"] = formatted
    return weekly_plan

# -------------------------
# GUI dengan customtkinter
# -------------------------
def run_gui():
    ctk.set_appearance_mode("dark")   # dark theme
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("📚 Penjana Jadual Ulang Kaji")
    root.geometry("900x600")

    frame = ctk.CTkFrame(root, corner_radius=15)
    frame.pack(padx=20, pady=20, fill="both", expand=True)

    title = ctk.CTkLabel(frame, text="📅 Penjana Jadual Ulang Kaji", font=("Arial", 24, "bold"))
    title.pack(pady=10)

    kategori_var = ctk.StringVar(value="1")
    ctk.CTkLabel(frame, text="Kategori Murid:").pack()
    kategori_menu = ctk.CTkOptionMenu(frame, variable=kategori_var, values=["1", "2", "3"])
    kategori_menu.pack(pady=5)

    subjects_entry = ctk.CTkEntry(frame, placeholder_text="Masukkan nombor / nama subjek (untuk kategori 2 & 3)")
    subjects_entry.pack(pady=5, fill="x", padx=40)

    hours_entry = ctk.CTkEntry(frame, placeholder_text="Jumlah jam belajar sehari (cth: 3.5)")
    hours_entry.pack(pady=5, fill="x", padx=40)

    spd_entry = ctk.CTkEntry(frame, placeholder_text="Bilangan subjek maksimum sehari")
    spd_entry.pack(pady=5, fill="x", padx=40)

    diff_entry = ctk.CTkEntry(frame, placeholder_text="Kesukaran subjek (cth: Math=5, English=2)")
    diff_entry.pack(pady=5, fill="x", padx=40)

    output_box = ctk.CTkTextbox(frame, height=250)
    output_box.pack(pady=10, fill="both", expand=True, padx=20)

    def generate():
        kategori = int(kategori_var.get())
        if kategori == 1:
            subjects = kategori1_subjects.copy()
        else:
            subjects = parse_chosen_input(subjects_entry.get())
        try:
            daily_hours = float(hours_entry.get())
            spd = int(spd_entry.get())
        except:
            messagebox.showerror("Error", "Sila masukkan jam & subjek sehari yang sah!")
            return
        diffs = {}
        raw = diff_entry.get().split(",")
        for item in raw:
            if "=" in item:
                k,v = item.split("=")
                k = k.strip(); v=v.strip()
                if k and v.isdigit():
                    diffs[k] = int(v)
        for s in subjects:
            if s not in diffs:
                diffs[s] = 3
        plan = generate_weekly_schedule(subjects, diffs, daily_hours, spd)
        output_box.delete("1.0", "end")
        for day, info in plan.items():
            output_box.insert("end", f"\n{day}:\n")
            for subj, v in info.items():
                output_box.insert("end", f"  - {subj}: {v['minutes']} min ({v['hours']} jam)\n")

    gen_btn = ctk.CTkButton(frame, text="🚀 Jana Jadual", command=generate)
    gen_btn.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    run_gui()
