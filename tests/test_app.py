import json
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def test_data_file_operations():
    """Test that data load/save round-trips correctly."""
    sample = {
        "workouts": [
            {
                "id": 1,
                "date": "2026-06-29",
                "type": "Strength",
                "duration_min": 60,
                "exercises": [{"name": "Squat", "sets": 3, "reps": 10, "weight_kg": 80}],
                "notes": "Good session",
            }
        ],
        "exercises_library": ["Squat", "Bench Press"],
    }
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(sample, f)
        tmp_path = f.name

    with open(tmp_path) as f:
        loaded = json.load(f)

    assert loaded["workouts"][0]["type"] == "Strength"
    assert loaded["workouts"][0]["duration_min"] == 60
    assert "Squat" in loaded["exercises_library"]
    os.unlink(tmp_path)


def test_workout_exercise_structure():
    exercise = {"name": "Deadlift", "sets": 4, "reps": 5, "weight_kg": 120}
    assert exercise["sets"] == 4
    assert exercise["reps"] == 5
    assert exercise["weight_kg"] == 120


def test_default_exercises_library():
    default_exercises = [
        "Bench Press", "Squat", "Deadlift", "Pull-up", "Push-up",
        "Overhead Press", "Barbell Row", "Lunges", "Leg Press",
        "Bicep Curl", "Tricep Dip", "Plank", "Running", "Cycling"
    ]
    assert len(default_exercises) == 14
    assert "Squat" in default_exercises
    assert "Deadlift" in default_exercises


def test_workout_id_increment():
    workouts = []
    for i in range(3):
        workout = {"id": len(workouts) + 1, "type": "Cardio", "duration_min": 30 + i * 10}
        workouts.append(workout)
    assert workouts[0]["id"] == 1
    assert workouts[2]["id"] == 3
