import streamlit as st
import pandas as pd
import json
import os
from datetime import date, datetime

DATA_FILE = "gym_data.json"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"workouts": [], "exercises_library": [
        "Bench Press", "Squat", "Deadlift", "Pull-up", "Push-up",
        "Overhead Press", "Barbell Row", "Lunges", "Leg Press",
        "Bicep Curl", "Tricep Dip", "Plank", "Running", "Cycling"
    ]}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_workout_stats(data):
    workouts = data["workouts"]
    if not workouts:
        return None
    df = pd.DataFrame(workouts)
    df["date"] = pd.to_datetime(df["date"])
    return df


st.set_page_config(page_title="Gym Tracker", page_icon="💪", layout="wide")

st.markdown("""
<style>
    .main-header {font-size: 2.5rem; font-weight: 700; color: #1a1a2e; margin-bottom: 0.5rem;}
    .sub-header {font-size: 1rem; color: #555; margin-bottom: 2rem;}
    .metric-card {background: #f8f9fa; border-radius: 12px; padding: 1.2rem; border-left: 4px solid #e94560; margin-bottom: 1rem;}
    .metric-label {font-size: 0.85rem; color: #666; text-transform: uppercase; letter-spacing: 0.05em;}
    .metric-value {font-size: 2rem; font-weight: 700; color: #1a1a2e;}
    .stButton>button {background-color: #e94560; color: white; border-radius: 8px; border: none; font-weight: 600;}
    .stButton>button:hover {background-color: #c73652;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">💪 Gym Tracker</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Track your workouts, exercises, and progress</div>', unsafe_allow_html=True)

data = load_data()

tabs = st.tabs(["📋 Log Workout", "📅 Workout History", "📊 Progress", "🏋️ Exercise Library"])

# ── Tab 1: Log Workout ──────────────────────────────────────────────────────
with tabs[0]:
    st.subheader("Log a New Workout")

    col1, col2 = st.columns(2)
    with col1:
        workout_date = st.date_input("Workout Date", value=date.today())
        workout_type = st.selectbox("Workout Type", ["Strength", "Cardio", "HIIT", "Flexibility", "Sports", "Other"])
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=300, value=45)

    with col2:
        selected_exercises = st.multiselect(
            "Exercises Performed",
            options=data["exercises_library"],
            default=[]
        )
        notes = st.text_area("Notes (optional)", height=120)

    exercise_details = []
    if selected_exercises:
        st.markdown("**Set Details**")
        for exercise in selected_exercises:
            with st.expander(f"📌 {exercise}"):
                c1, c2, c3 = st.columns(3)
                with c1:
                    sets = st.number_input(f"Sets", min_value=1, max_value=20, value=3, key=f"sets_{exercise}")
                with c2:
                    reps = st.number_input(f"Reps", min_value=1, max_value=200, value=10, key=f"reps_{exercise}")
                with c3:
                    weight = st.number_input(f"Weight (kg)", min_value=0.0, max_value=500.0, value=0.0, step=0.5, key=f"weight_{exercise}")
                exercise_details.append({"name": exercise, "sets": sets, "reps": reps, "weight_kg": weight})

    if st.button("Save Workout", use_container_width=True):
        if not selected_exercises:
            st.warning("Please select at least one exercise.")
        else:
            workout = {
                "id": len(data["workouts"]) + 1,
                "date": str(workout_date),
                "type": workout_type,
                "duration_min": duration,
                "exercises": exercise_details,
                "notes": notes,
                "logged_at": datetime.now().isoformat()
            }
            data["workouts"].append(workout)
            save_data(data)
            st.success(f"Workout logged successfully! {len(exercise_details)} exercise(s) recorded.")
            st.rerun()

# ── Tab 2: Workout History ───────────────────────────────────────────────────
with tabs[1]:
    st.subheader("Workout History")

    if not data["workouts"]:
        st.info("No workouts logged yet. Start by logging your first workout!")
    else:
        df = get_workout_stats(data)

        # Filter
        col1, col2 = st.columns(2)
        with col1:
            types = ["All"] + sorted(df["type"].unique().tolist())
            filter_type = st.selectbox("Filter by Type", types)
        with col2:
            sort_order = st.selectbox("Sort by", ["Newest First", "Oldest First"])

        filtered = df.copy()
        if filter_type != "All":
            filtered = filtered[filtered["type"] == filter_type]
        filtered = filtered.sort_values("date", ascending=(sort_order == "Oldest First"))

        for _, row in filtered.iterrows():
            exercises = row.get("exercises", [])
            ex_names = ", ".join(e["name"] for e in exercises) if exercises else "—"
            with st.expander(f"**{row['date'].strftime('%b %d, %Y')}** — {row['type']} ({row['duration_min']} min)"):
                c1, c2, c3 = st.columns(3)
                c1.metric("Type", row["type"])
                c2.metric("Duration", f"{row['duration_min']} min")
                c3.metric("Exercises", len(exercises))
                st.write(f"**Exercises:** {ex_names}")
                if exercises:
                    ex_df = pd.DataFrame(exercises)
                    st.dataframe(ex_df, use_container_width=True, hide_index=True)
                if row.get("notes"):
                    st.write(f"**Notes:** {row['notes']}")

        # Delete
        st.divider()
        if st.button("🗑️ Clear All Workouts", type="secondary"):
            data["workouts"] = []
            save_data(data)
            st.success("All workouts cleared.")
            st.rerun()

# ── Tab 3: Progress ──────────────────────────────────────────────────────────
with tabs[2]:
    st.subheader("Progress Overview")

    if not data["workouts"]:
        st.info("Log some workouts to see your progress charts.")
    else:
        df = get_workout_stats(data)

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Workouts", len(data["workouts"]))
        col2.metric("Total Duration", f"{df['duration_min'].sum()} min")
        col3.metric("Avg Duration", f"{df['duration_min'].mean():.0f} min")
        col4.metric("Workout Types", df["type"].nunique())

        st.divider()

        # Workouts per week
        df["week"] = df["date"].dt.to_period("W").apply(lambda r: str(r.start_time.date()))
        weekly = df.groupby("week").size().reset_index(name="count")
        st.write("**Workouts Per Week**")
        st.bar_chart(weekly.set_index("week")["count"])

        # Duration trend
        st.write("**Duration Trend (minutes)**")
        trend = df.sort_values("date")[["date", "duration_min"]].copy()
        trend["date"] = trend["date"].astype(str)
        st.line_chart(trend.set_index("date")["duration_min"])

        # Workout type distribution
        type_counts = df["type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        st.write("**Workout Type Distribution**")
        st.bar_chart(type_counts.set_index("type")["count"])

        # Exercise frequency
        all_exercises = []
        for w in data["workouts"]:
            for e in w.get("exercises", []):
                all_exercises.append(e["name"])
        if all_exercises:
            ex_counts = pd.Series(all_exercises).value_counts().head(10)
            st.write("**Top 10 Most Performed Exercises**")
            st.bar_chart(ex_counts)

# ── Tab 4: Exercise Library ───────────────────────────────────────────────────
with tabs[3]:
    st.subheader("Exercise Library")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**Current Exercises**")
        for i, ex in enumerate(sorted(data["exercises_library"]), 1):
            st.write(f"{i}. {ex}")

    with col2:
        st.write("**Add Custom Exercise**")
        new_exercise = st.text_input("Exercise Name")
        if st.button("Add Exercise"):
            if not new_exercise.strip():
                st.warning("Enter an exercise name.")
            elif new_exercise.strip() in data["exercises_library"]:
                st.warning("Exercise already exists.")
            else:
                data["exercises_library"].append(new_exercise.strip())
                save_data(data)
                st.success(f"'{new_exercise.strip()}' added!")
                st.rerun()

        st.divider()
        st.write("**Remove Exercise**")
        to_remove = st.selectbox("Select to remove", ["—"] + sorted(data["exercises_library"]))
        if st.button("Remove Exercise", type="secondary"):
            if to_remove != "—":
                data["exercises_library"].remove(to_remove)
                save_data(data)
                st.success(f"'{to_remove}' removed.")
                st.rerun()
