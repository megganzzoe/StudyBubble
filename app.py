# app.py
from flask import Flask, request, jsonify
from stress_check import stress_questionnaire, calculate_stress
from datetime import datetime, timedelta
from google_calendar import get_upcoming_events


app = Flask(__name__)

# -----------------------------
# In-memory storage
# -----------------------------
users = {
    "zoe": {
        "tasks": [],
        "pet": {"name": "Buddy", "energy": 50, "badges": [], "motivation": ""},
        "last_check": None
    }
}

# -----------------------------
# Endpoint to add tasks
# -----------------------------
@app.route("/add_task", methods=["POST"])
def add_task():
    data = request.get_json()
    username = data.get("username", "zoe")
    task_name = data.get("task")
    deadline_str = data.get("deadline")  # e.g., "2025-10-06 18:00"
    if not task_name or not deadline_str:
        return jsonify({"error": "Task name and deadline required"}), 400

    task = {"name": task_name, "deadline": deadline_str, "completed": False}
    users[username]["tasks"].append(task)
    return jsonify({"message": f"Task '{task_name}' added!"})

# -----------------------------
# Generate schedule
# -----------------------------
from google_calendar import get_upcoming_events

@app.route("/generate_schedule", methods=["GET"])
def generate_schedule():
    username = request.args.get("username", "zoe")

    # 1️⃣ Pull Google Calendar events
    calendar_tasks = get_upcoming_events()
    
    # 2️⃣ Merge them with your current tasks
    user_tasks = users[username]["tasks"]
    
    # Avoid duplicate tasks (by name and deadline)
    existing = {(t['name'], t['deadline']) for t in user_tasks}
    for cal_task in calendar_tasks:
        if (cal_task['name'], cal_task['deadline']) not in existing:
            user_tasks.append(cal_task)

    # 3️⃣ Generate schedule
    schedule = []
    now = datetime.now()
    for task in user_tasks:
        task_time = datetime.strptime(task["deadline"], "%Y-%m-%dT%H:%M:%S%z") \
                    if "T" in task["deadline"] else datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M")
        schedule.append({
            "task": task["name"],
            "start": (task_time - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"),
            "end": task_time.strftime("%Y-%m-%d %H:%M")
        })

    return jsonify({"schedule": schedule})



# -----------------------------
# Pet status
# -----------------------------
@app.route("/pet_status", methods=["GET"])
def pet_status():
    username = request.args.get("username", "zoe")
    return jsonify(users[username]["pet"])

# -----------------------------
# Complete task
# -----------------------------
@app.route("/complete_task", methods=["POST"])
def complete_task():
    data = request.get_json()
    username = data.get("username", "zoe")
    task_name = data.get("task")

    for task in users[username]["tasks"]:
        if task["name"] == task_name:
            task["completed"] = True
            users[username]["pet"]["energy"] += 10
            users[username]["pet"]["badges"].append(f"Completed {task_name}")
            if users[username]["pet"]["energy"] > 100:
                users[username]["pet"]["energy"] = 100
            return jsonify({"message": f"Task '{task_name}' completed!"})

    return jsonify({"error": "Task not found"}), 404

# -----------------------------
# Reminders
# -----------------------------
@app.route("/reminders", methods=["GET"])
def reminders():
    username = request.args.get("username", "zoe")
    reminders_list = []
    now = datetime.now()
    for task in users[username]["tasks"]:
        if not task["completed"]:
            deadline = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M")
            delta = (deadline - now).total_seconds() / 60
            if delta <= 60:
                reminders_list.append(f"Task '{task['name']}' is due soon!")
    return jsonify({"reminders": reminders_list})

# -----------------------------
# Stress check endpoints
# -----------------------------
@app.route('/stress_check', methods=['GET'])
def get_stress_questions():
    return jsonify(stress_questionnaire())

@app.route('/stress_check', methods=['POST'])
def submit_stress_answers():
    data = request.get_json()
    answers = data.get("answers", [])
    result = calculate_stress(answers)
    result = calculate_stress(answers)
    users[username]["pet"]["stress_score"] = result["score"]

    
    # Update pet motivation based on stress
    username = data.get("username", "zoe")
    score = result.get("score", 0)
    if score > 3.5:
        motivation = "Take a short break! Your buddy is cheering for you!"
        users[username]["pet"]["energy"] -= 5
    else:
        motivation = "You're doing great! Keep going!"
        users[username]["pet"]["energy"] += 5
        if users[username]["pet"]["energy"] > 100:
            users[username]["pet"]["energy"] = 100
    users[username]["pet"]["motivation"] = motivation

    return jsonify(result)

# -----------------------------
# Run the app
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
from google_calendar import get_upcoming_events

@app.route("/calendar_events", methods=["GET"])
def calendar_events():
    events = get_upcoming_events()
    return jsonify({"events": events})

