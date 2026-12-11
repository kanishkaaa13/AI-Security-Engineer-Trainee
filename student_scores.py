import csv
import math
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import requests


# Assumption: this sample student dataset is hosted as JSON on GitHub because
# a suitable public student-scores API is not being used for this exercise.
DATA_URL = (
    "https://raw.githubusercontent.com/"
    "kanishkaaa13/AI-Security-Engineer-Trainee/main/student_scores.json"
)

response = requests.get(DATA_URL, timeout=10)
response.raise_for_status()
data = response.json()

if not isinstance(data, list):
    raise ValueError("Expected the API response to be a list of student records.")

students = []
for index, record in enumerate(data, start=1):
    if not isinstance(record, dict):
        print(f"Skipping record {index}: expected a JSON object.")
        continue

    name = record.get("name")
    score = record.get("score")

    if not isinstance(name, str) or not name.strip():
        print(f"Skipping record {index}: missing a valid name.")
        continue

    if (
        isinstance(score, bool)
        or not isinstance(score, (int, float))
        or not math.isfinite(score)
        or not 0 <= score <= 100
    ):
        print(f"Skipping record {index}: score must be a number from 0 to 100.")
        continue

    students.append({"name": name.strip(), "score": score})

if not students:
    raise ValueError("No valid student records were returned; cannot calculate an average.")

names = [student["name"] for student in students]
scores = [student["score"] for student in students]
average_score = mean(scores)

output_dir = Path.cwd()
csv_path = output_dir / "student_scores.csv"

with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=["name", "score"])
    writer.writeheader()
    writer.writerows(students)

print(f"Valid student records: {len(students)}")
print(f"Average score: {average_score:.2f}")
print(f"CSV saved to: {csv_path}")

colors = [
    "#4C78A8" if score >= average_score else "#F58518"
    for score in scores
]

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(names, scores, color=colors)
ax.axhline(
    average_score,
    color="red",
    linestyle="--",
    label=f"Average: {average_score:.2f}",
)
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 100)
ax.set_xlabel("Student")
ax.set_ylabel("Test score")
ax.set_title("Student Test Scores")
ax.tick_params(axis="x", labelrotation=45)
ax.legend()
fig.tight_layout()

chart_path = output_dir / "scores.png"
fig.savefig(chart_path, dpi=150)
print(f"Chart saved to: {chart_path}")
plt.show()
