import json
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

DATA_FILE = Path("moods.json")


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


def get_trend(moods):
    if len(moods) < 3:
        return "?", "onvoldoende data"

    last3 = moods[-3:]
    if last3[-1] > last3[0]:
        return "↑", "stijgend"
    elif last3[-1] < last3[0]:
        return "↓", "dalend"
    else:
        return "→", "stabiel"


def get_ma3(moods):
    if len(moods) < 3:
        return None
    last3 = moods[-3:]
    return sum(last3) / 3


st.set_page_config(page_title="Mood Dashboard", layout="wide")

st.title("Mood Dashboard")
st.caption("Jouw vibe coding project in dashboard-vorm")

entries = load_entries()

with st.sidebar:
    st.header("Nieuwe entry")
    mood = st.number_input("Mood (1-10)", min_value=1, max_value=10, value=7, step=1)
    note = st.text_input("Note", value="")

    if st.button("Opslaan"):
        new_entry = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "mood": int(mood),
            "note": note.strip(),
        }
        entries.append(new_entry)
        save_entries(entries)
        st.success("Entry opgeslagen!")
        st.rerun()

if not entries:
    st.info("Nog geen entries. Voeg links je eerste mood toe.")
    st.stop()

entries = sorted(entries, key=lambda e: e["timestamp"])
moods = [int(e["mood"]) for e in entries]

last_entry = entries[-1]
last_mood = int(last_entry["mood"])
last_ts = last_entry["timestamp"].replace("T", " ")

avg = sum(moods) / len(moods)
mn = min(moods)
mx = max(moods)

trend_symbol, trend_text = get_trend(moods)
ma3 = get_ma3(moods)

now = datetime.now()
start7 = now - timedelta(days=7)
start14 = now - timedelta(days=14)

last7_entries = [e for e in entries if parse_ts(e) >= start7]
prev7_entries = [e for e in entries if start14 <= parse_ts(e) < start7]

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

col1, col2, col3 = st.columns(3)
col4, col5, col6 = st.columns(3)

col1.metric("Laatste mood", last_mood)
col2.metric("Gemiddelde mood", f"{avg:.2f}")
col3.metric("Aantal entries", len(moods))

col4.metric("Hoogste mood", mx)
col5.metric("Laagste mood", mn)
col6.metric("Trend (laatste 3)", f"{trend_symbol} {trend_text}")

st.subheader("Extra analyse")

left, right = st.columns(2)

with left:
    if ma3 is None:
        st.write("**MA(3):** onvoldoende data")
    else:
        st.write(f"**MA(3):** {ma3:.2f}")

with right:
    st.write("**Week vergelijking**")
    if avg_last7 is None:
        st.write("Gemiddelde laatste 7 dagen: onvoldoende data")
    else:
        st.write(f"Gemiddelde laatste 7 dagen: {avg_last7:.2f}")

    if avg_prev7 is None:
        st.write("Gemiddelde week ervoor: onvoldoende data")
    else:
        st.write(f"Gemiddelde week ervoor: {avg_prev7:.2f}")

    if delta is None:
        st.write("Verschil: onvoldoende data")
    else:
        st.write(f"Verschil: {delta:+.2f} {arrow}")

st.subheader("Mood grafiek")

times = [parse_ts(e) for e in entries]
fig, ax = plt.subplots()
ax.plot(times, moods, marker="o")
ax.set_title("Mood over time")
ax.set_xlabel("Tijd")
ax.set_ylabel("Mood (1-10)")
ax.set_ylim(1, 10)
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
st.pyplot(fig)

st.subheader("Entries")

table_data = []
for i, e in enumerate(reversed(entries), start=1):
    table_data.append(
        {
            "#": i,
            "timestamp": e["timestamp"].replace("T", " "),
            "mood": e["mood"],
            "note": e["note"],
        }
    )

df = pd.DataFrame(table_data)
st.dataframe(df, use_container_width=True)

st.subheader("Laatste 7 dagen (ASCII vibe)")

if not last7_entries:
    st.write("Geen entries in de laatste 7 dagen.")
else:
    ascii_lines = []
    for i, e in enumerate(last7_entries, start=1):
        mood_val = int(e["mood"])
        bar = "#" * (mood_val * 2)
        ts = e["timestamp"][0:16].replace("T", " ")
        note_val = e["note"]
        line = f"{i}) {ts} | {mood_val} | {bar}"
        if note_val:
            line += f" ({note_val})"
        ascii_lines.append(line)

    st.code("\n".join(ascii_lines))