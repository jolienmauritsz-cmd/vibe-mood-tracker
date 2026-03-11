import json
from datetime import datetime, timedelta
from pathlib import Path

DATA_FILE = Path("moods.json")

# ANSI kleuren (macOS Terminal)
RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
RED = "\033[31m"
CYAN = "\033[36m"
YELLOW = "\033[33m"


def pause():
    input("\n(Druk op Enter om door te gaan) ")


def load_entries():
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
        return data if isinstance(data, list) else []


def save_entries(entries):
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)


def parse_ts(entry):
    return datetime.fromisoformat(entry["timestamp"])


def input_int(prompt, min_value=None, max_value=None):
    """
    Vraag een integer. Lege input -> None.
    Validatie op min/max als meegegeven.
    """
    raw = input(prompt).strip()
    if raw == "":
        return None
    if not raw.isdigit():
        return None
    val = int(raw)
    if min_value is not None and val < min_value:
        return None
    if max_value is not None and val > max_value:
        return None
    return val


def add_entry():
    mood = None
    while mood is None:
        mood = input_int("Mood (1-10): ", 1, 10)
        if mood is None:
            print(RED + "Typ een getal tussen 1 en 10." + RESET)

    note = input("Note (optioneel): ").strip()

    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "mood": mood,
        "note": note,
    }

    entries = load_entries()
    entries.append(entry)
    save_entries(entries)

    print(GREEN + "✅ Opgeslagen!" + RESET)
    pause()


def list_entries(entries=None):
    if entries is None:
        entries = load_entries()

    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        return

    for i, e in enumerate(entries, start=1):
        ts = e.get("timestamp", "").replace("T", " ")
        mood = e.get("mood", "?")
        note = e.get("note", "")
        line = f"{i:2d}) {ts} | mood={mood}"
        if note:
            line += f" | {note}"
        print(line)


def stats():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        pause()
        return

    moods = []
    for e in entries:
        try:
            moods.append(int(e["mood"]))
        except Exception:
            pass

    if not moods:
        print(YELLOW + "Geen geldige moods gevonden." + RESET)
        pause()
        return

    avg = sum(moods) / len(moods)
    print(f"Aantal entries: {len(moods)}")
    print(f"Gemiddelde mood: {avg:.2f}")
    pause()


def remove_entry():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries om te verwijderen." + RESET)
        pause()
        return

    print(CYAN + "\n--- Entries ---" + RESET)
    list_entries(entries)

    idx = input_int("\nWelk nummer wil je verwijderen? (Enter = annuleren): ", 1, len(entries))
    if idx is None:
        print(YELLOW + "Geannuleerd." + RESET)
        pause()
        return

    target = entries[idx - 1]
    ts = target.get("timestamp", "").replace("T", " ")
    mood = target.get("mood", "?")
    note = target.get("note", "")

    print("\nJe gaat dit verwijderen:")
    print(f"- {ts} | mood={mood}" + (f" | {note}" if note else ""))

    confirm = input("Weet je het zeker? (y/n): ").strip().lower()
    if confirm != "y":
        print(YELLOW + "Geannuleerd." + RESET)
        pause()
        return

    entries.pop(idx - 1)
    save_entries(entries)
    print(GREEN + "🗑️ Verwijderd." + RESET)
    pause()


def filter_entries():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        pause()
        return

    print("\nFilter:")
    print("1) Today")
    print("2) This week (vanaf maandag)")
    print("3) Last 7 days")
    print("4) All")
    choice = input("Choose: ").strip()

    now = datetime.now()
    if choice == "1":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        filtered = [e for e in entries if parse_ts(e) >= start]
        title = "Today"
    elif choice == "2":
        start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        filtered = [e for e in entries if parse_ts(e) >= start]
        title = "This week"
    elif choice == "3":
        start = now - timedelta(days=7)
        filtered = [e for e in entries if parse_ts(e) >= start]
        title = "Last 7 days"
    elif choice == "4":
        filtered = entries
        title = "All"
    else:
        print(RED + "Ongeldige keuze." + RESET)
        pause()
        return

    print(CYAN + f"\n--- Entries: {title} ---" + RESET)
    if not filtered:
        print(YELLOW + "Geen entries in deze periode." + RESET)
        pause()
        return

    list_entries(filtered)
    pause()


def mood_graph_ascii():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        pause()
        return

    n = input_int("Hoeveel entries wil je tonen? (default 10): ", 1, 10000)
    if n is None:
        n = 10

    last = entries[-n:]
    print(CYAN + f"\n--- Mood Graph (last {len(last)}) ---" + RESET)
    for i, e in enumerate(last, start=1):
        mood = int(e.get("mood", 0))
        bar = "#" * (mood * 2)
        ts = e.get("timestamp", "").replace("T", " ")
        note = e.get("note", "")
        line = f"{i:2d}) {ts} | {mood:2d} | {bar}"
        if note:
            line += f"  ({note})"
        print(line)
    pause()


def mood_graph_plot():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        pause()
        return

    try:
        import matplotlib.pyplot as plt
    except Exception:
        print(RED + "matplotlib is niet geïnstalleerd." + RESET)
        print("Installeer met: python3 -m pip install matplotlib")
        pause()
        return

    xs, ys = [], []
    for e in entries:
        try:
            xs.append(parse_ts(e))
            ys.append(int(e["mood"]))
        except Exception:
            pass

    if not xs:
        print(YELLOW + "Geen geldige data om te plotten." + RESET)
        pause()
        return

    plt.figure()
    plt.plot(xs, ys, marker="o")
    plt.title("Mood over time")
    plt.xlabel("Time")
    plt.ylabel("Mood (1-10)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.show()
    pause()
def dashboard():
    entries = load_entries()
    if not entries:
        print(YELLOW + "Nog geen entries." + RESET)
        pause()
        return

    # Basis stats
    moods = []
    for e in entries:
        try:
            moods.append(int(e["mood"]))
        except Exception:
            pass

    if not moods:
        print(YELLOW + "Geen geldige moods gevonden." + RESET)
        pause()
        return

    last_entry = entries[-1]
    last_mood = int(last_entry.get("mood", 0))
    last_ts = last_entry.get("timestamp", "").replace("T", " ")
    avg = sum(moods) / len(moods)
    mn = min(moods)
    mx = max(moods)
    # Trend indicator (laatste 3 entries)
    trend_symbol = "?"
    trend_text = "onvoldoende data"
    

    if len(moods) >= 3:
        last3 = moods[-3:]
    if last3[-1] > last3[0]:
        trend_symbol = "↑"
        trend_text = "stijgend"
    elif last3[-1] < last3[0]:
        trend_symbol = "↓"
        trend_text = "dalend"
    else:
        trend_symbol = "→"
        trend_text = "stabiel"
    # Moving average (laatste 3)
    ma3 = None
    if len(moods) >= 3:
        last3 = moods[-3:]
    ma3 = sum(last3) / 3

    # Laatste 7 dagen (voor mini-ascii)
    # Week vergelijking: laatste 7 dagen vs week ervoor
    now = datetime.now()
    start7 = now - timedelta(days=7)
    start14 = now - timedelta(days=14)

    last7_entries = [e for e in entries if parse_ts(e) >= start7]
    prev7_entries = [e for e in entries if start14 <= parse_ts(e) < start7]
    def avg_mood(entry_list):
        vals = []
        for e in entry_list:
            try:
                vals.append(int(e["mood"]))
            except Exception:
                pass

        if not vals:
            return None

        return sum(vals) / len(vals)
    avg_last7 = avg_mood(last7_entries)
    avg_prev7 = avg_mood(prev7_entries)

    delta = None
    arrow = ""
    if avg_last7 is not None and avg_prev7 is not None:
        delta = avg_last7 - avg_prev7
        if delta > 0:
            arrow = "↑"
        elif delta < 0:
            arrow = "↓"
        else:
            arrow = "→"

    print(BOLD + CYAN + "\n========== MOOD DASHBOARD ==========" + RESET)
    print(f"Laatste mood:        {last_mood}   ({last_ts})")
    print(f"Gemiddelde mood:     {avg:.2f}")
    print(f"Aantal entries:      {len(moods)}")
    print(f"Hoogste mood:        {mx}")
    print(f"Laagste mood:        {mn}")
    print(f"Trend (laatste 3):   {trend_symbol} {trend_text}")
    if ma3 is None:
        print("MA(3):              onvoldoende data")
    else:
        print(f"MA(3):              {ma3:.2f}")
        print("\nWeek vergelijking:")
    if avg_last7 is None:
        print("Gemiddelde laatste 7 dagen: onvoldoende data")
    else:
        print(f"Gemiddelde laatste 7 dagen: {avg_last7:.2f}")

    if avg_prev7 is None:
        print("Gemiddelde week ervoor:     onvoldoende data")
    else:
        print(f"Gemiddelde week ervoor:     {avg_prev7:.2f}")

    if delta is None:
        print("Verschil:                   onvoldoende data")
    else:
        print(f"Verschil:                   {delta:+.2f} {arrow}")

    print(CYAN + "\nTrend laatste 7 dagen (ASCII):" + RESET)
    if not last7_entries:
        print(YELLOW + "(geen entries in de laatste 7 dagen)" + RESET)
    else:
        for i, e in enumerate(last7_entries[-10:], start=1):  # toon max 10 regels
            mood = int(e.get("mood", 0))
            bar = "#" * (mood * 2)
            ts = e.get("timestamp", "")[0:16].replace("T", " ")
            note = e.get("note", "")
            line = f"{i:2d}) {ts} | {mood:2d} | {bar}"
            if note:
                line += f"  ({note})"
            print(line)

    print(BOLD + CYAN + "====================================" + RESET)

    pause()

    # Auto-open de echte grafiek
    mood_graph_plot()

def main():
    while True:
        print(BOLD + CYAN + "\n--- Mood Tracker ---" + RESET)
        print("1) Add entry")
        print("2) List entries")
        print("3) Stats")
        print("4) Remove entry")
        print("5) Filter entries")
        print("6) Mood graph (ASCII)")
        print("7) Mood graph (Plot)")
        print("8) Dashboard")
        print("9) Exit")

        choice = input("Choose: ").strip()

        if choice == "1":
            add_entry()
        elif choice == "2":
            list_entries()
            pause()
        elif choice == "3":
            stats()
        elif choice == "4":
            remove_entry()
        elif choice == "5":
            filter_entries()
        elif choice == "6":
            mood_graph_ascii()
        elif choice == "7":
            mood_graph_plot()
        elif choice == "8":
            dashboard()
        elif choice == "9":
            print("Bye 👋")
            break
        else:
            print(RED + "Ongeldige keuze." + RESET)
            pause()


if __name__ == "__main__":
    main()