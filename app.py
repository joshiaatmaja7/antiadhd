from flask import Flask, request, redirect
from groq import Groq
import os

app = Flask(__name__)

# API key environment variable se aayegi
api_key = os.environ.get("GROQ_API_KEY")

# Agar key nahi mile to error message
if not api_key:
    raise ValueError("GROQ_API_KEY environment variable not set")

client = Groq(api_key=api_key)

chat_history = []
chat_history = []
chat_history = []
notes_data = []
recently_opened = []
tasks_data = []
recent_tasks = []


def ask_ai(user_message):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",   # ✅ Updated working model
        messages=[
            {
                "role": "system",
                "content": "You are an emotional ADHD-friendly productivity assistant. Help the adhd type brained user plan their schedule, manage tasks, reduce overwhelm and stay focused. Speak warmly and clearly.explain step by step and clearly and write or give output systematically.."
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        temperature=0.7,
        max_tokens=300
    )

    return response.choices[0].message.content

def layout(content, title="App"):

    return f"""
<!DOCTYPE html>
<html>
<head>
<head>
<meta name="viewport"...>
<title>...</title>

<link rel="manifest" href="/static/manifest.json">
<meta name="theme-color" content="#6366f1">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">

<style>

:root {{
    --bg: #f3f4f6;
    --card: rgba(255,255,255,0.7);
    --text: #111827;
    --sub: #6b7280;
    --accent: linear-gradient(135deg,#6366f1,#ec4899);
}}

body.dark {{
    --bg: #0f172a;
    --card: rgba(30,41,59,0.6);
    --text: #f1f5f9;
    --sub: #94a3b8;
}}

* {{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:'Inter',sans-serif;
}}

body {{
    background: var(--bg);
    color: var(--text);
    display:flex;
    transition:0.3s;
}}

.sidebar {{
    width:240px;
    height:100vh;
    backdrop-filter:blur(20px);
    background: var(--card);
    padding:30px 20px;
    position:fixed;
    left:0;
    top:0;
    transition:0.3s;
}}

.sidebar h2 {{
    margin-bottom:30px;
}}

.sidebar a {{
    display:block;
    margin-bottom:15px;
    text-decoration:none;
    color: var(--text);
    font-weight:600;
    padding:10px;
    border-radius:12px;
    transition:0.2s;
}}

.sidebar a:hover {{
    background:rgba(99,102,241,0.1);
}}

.main {{
    margin-left:240px;
    padding:40px;
    width:100%;
}}

.card {{
    background: var(--card);
    backdrop-filter:blur(20px);
    padding:25px;
    border-radius:20px;
    margin-bottom:20px;
    box-shadow:0 10px 30px rgba(0,0,0,0.08);
}}

button {{
    padding:10px 18px;
    border:none;
    border-radius:12px;
    background: var(--accent);
    color:white;
    cursor:pointer;
    font-weight:600;
}}

input, textarea {{
    width:100%;
    padding:12px;
    border-radius:12px;
    border:1px solid #ddd;
    margin-bottom:15px;
}}

.toggle-btn {{
    position:absolute;
    bottom:20px;
}}

.focus-player {{
    position:fixed;
    bottom:0;
    left:240px;
    right:0;
    height:70px;
    backdrop-filter:blur(20px);
    background: var(--card);
    display:flex;
    align-items:center;
    justify-content:space-between;
    padding:0 30px;
    box-shadow:0 -5px 20px rgba(0,0,0,0.1);
}}

.typing {{
    border-right:2px solid;
    animation: blink 1s infinite;
}}

@keyframes blink {{
    0%{{opacity:1}}
    50%{{opacity:0}}
    100%{{opacity:1}}
}}

@media(max-width:768px) {{
    .sidebar {{
        position:absolute;
        transform:translateX(-100%);
    }}
    .sidebar.active {{
        transform:translateX(0);
    }}
    .main {{
        margin-left:0;
    }}
    .focus-player {{
        left:0;
    }}
}}

</style>
</head>

<body>

<div class="sidebar" id="sidebar">
    <h2>Anti-ADHD</h2>
    <a href="/">Dashboard</a>
    <a href="/tasks">Tasks</a>
    <a href="/notes">Notes</a>
    <a href="/chat">AI Chat</a>
    <a href="/focus">Focus</a>
    <button class="toggle-btn" onclick="toggleDark()">🌙 Toggle</button>
</div>

<div class="main">
{content}
</div>

<div class="focus-player">
    <div>🎧 Focus Mode Ready</div>
    <div>
        <button onclick="location.href='/focus'">Open</button>
    </div>
</div>

<script>

function toggleDark() {{
    document.body.classList.toggle("dark");
    localStorage.setItem("darkMode",
        document.body.classList.contains("dark"));
}}

if(localStorage.getItem("darkMode")==="true") {{
    document.body.classList.add("dark");
}}

</script>

</body>
</html>
"""

@app.route("/")
def dashboard():
    global tasks_data, recent_tasks
    global notes_data, recently_opened

    done_count = len([t for t in tasks_data if t["status"]=="done"])
    pending_count = len([t for t in tasks_data if t["status"]=="pending"])
    todo_count = len([t for t in tasks_data if t["status"]=="todo"])

    recent_tasks_html = ""
    for task in recent_tasks[:3]:
        recent_tasks_html += f"<li>{task['title']} ({task['status']})</li>"

    recent_created_notes = ""
    for note in notes_data[:3]:
        recent_created_notes += f"<li><a href='/note/{note['id']}'>{note['title']}</a></li>"

    recent_opened_notes = ""
    for note in recently_opened[:3]:
        recent_opened_notes += f"<li><a href='/note/{note['id']}'>{note['title']}</a></li>"

    content = f"""
    <div class="dashboard-container">

        <h1 class="dash-title">Welcome back 👋</h1>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>To Do</h3>
                <p>{todo_count}</p>
            </div>
            <div class="stat-card">
                <h3>Pending</h3>
                <p>{pending_count}</p>
            </div>
            <div class="stat-card">
                <h3>Done</h3>
                <p>{done_count}</p>
            </div>
        </div>

        <div class="dash-grid">

            <div class="card">
                <h3>Recent Tasks</h3>
                <ul>
                    {recent_tasks_html if recent_tasks_html else "<li>No recent tasks</li>"}
                </ul>
            </div>

            <div class="card">
                <h3>Recently Created Notes</h3>
                <ul>
                    {recent_created_notes if recent_created_notes else "<li>No notes yet</li>"}
                </ul>
            </div>

            <div class="card">
                <h3>Recently Opened Notes</h3>
                <ul>
                    {recent_opened_notes if recent_opened_notes else "<li>No notes opened yet</li>"}
                </ul>
            </div>

        </div>

    </div>

    <!-- Spotify Style Focus Bar -->
    <div class="focus-bar">
        <div class="focus-left">
            <strong>Focus Mode</strong>
            <span id="timer">25:00</span>
        </div>
        <div class="focus-controls">
            <button onclick="startTimer()">Start</button>
            <button onclick="pauseTimer()">Pause</button>
            <button onclick="resetTimer()">Reset</button>
        </div>
    </div>

<style>

.dashboard-container {{
    padding-bottom:100px;
}}

.dash-title {{
    margin-bottom:30px;
}}

.stats-grid {{
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:20px;
    margin-bottom:40px;
}}

.stat-card {{
    background:white;
    padding:25px;
    border-radius:18px;
    box-shadow:0 10px 25px rgba(0,0,0,0.05);
    text-align:center;
}}

.stat-card h3 {{
    font-size:14px;
    color:#6b7280;
    margin-bottom:10px;
}}

.stat-card p {{
    font-size:28px;
    font-weight:700;
}}

.dash-grid {{
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:25px;
}}

.focus-bar {{
    position:fixed;
    bottom:0;
    left:260px;
    right:0;
    height:70px;
    background:rgba(255,255,255,0.9);
    backdrop-filter:blur(20px);
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding:0 40px;
    box-shadow:0 -5px 20px rgba(0,0,0,0.05);
}}

.focus-left span {{
    margin-left:15px;
    font-size:18px;
    font-weight:600;
}}

.focus-controls button {{
    margin-left:10px;
    padding:8px 16px;
    border:none;
    border-radius:12px;
    background:#6366f1;
    color:white;
    cursor:pointer;
}}

</style>

<script>

let time = 1500; // 25 min
let timerInterval = null;

function updateDisplay() {{
    let minutes = Math.floor(time / 60);
    let seconds = time % 60;
    document.getElementById("timer").innerText =
        String(minutes).padStart(2,'0') + ":" +
        String(seconds).padStart(2,'0');
}}

function startTimer() {{
    if (timerInterval) return;
    timerInterval = setInterval(function() {{
        if (time > 0) {{
            time--;
            updateDisplay();
        }}
    }}, 1000);
}}

function pauseTimer() {{
    clearInterval(timerInterval);
    timerInterval = null;
}}

function resetTimer() {{
    clearInterval(timerInterval);
    timerInterval = null;
    time = 1500;
    updateDisplay();
}}

updateDisplay();

</script>
    """

    return layout(content, "Dashboard")

@app.route("/chat", methods=["GET", "POST"])
def chat():
    global chat_history

    if request.method == "POST":
        user_msg = request.form.get("message")
        chat_history.append(("user", user_msg))
        ai_reply = ask_ai(user_msg)
        chat_history.append(("bot", ai_reply))
        return redirect("/chat")

    messages_html = ""

    for role, text in chat_history:
        if role == "user":
            messages_html += f"""
            <div class="msg user">
                <div class="bubble user-bubble">{text}</div>
            </div>
            """
        else:
            messages_html += f"""
            <div class="msg bot">
                <div class="bubble bot-bubble">{text}</div>
            </div>
            """

    content = f"""
    <div class="chat-wrapper">

        <div class="chat-messages">
            {messages_html}
        </div>

 <form method="POST" class="chat-input">
    <input id="messageInput" name="message" placeholder="Message your AI..." required>

    <button type="button" onclick="startVoice()" 
        style="background:#ec4899; border-radius:50%; width:50px;">
        🎙️
    </button>

    <button type="submit">Send</button>
</form>

<script>
function startVoice() {{
    if (!('webkitSpeechRecognition' in window)) {{
        alert("Voice not supported in this browser");
        return;
    }}

    const recognition = new webkitSpeechRecognition();
    recognition.lang = "en-US";
    recognition.start();

    recognition.onresult = function(event) {{
        document.getElementById("messageInput").value =
            event.results[0][0].transcript;
    }};

    recognition.onerror = function() {{
        alert("Voice recognition error");
    }};
}}
</script>
    </div>

    <style>
        .chat-wrapper {{
            height: 88vh;
            display: flex;
            flex-direction: column;
        }}

        .chat-messages {{
            flex: 1;
            overflow-y: auto;
            padding: 30px 10px;
        }}

        .msg {{
            display: flex;
            margin-bottom: 22px;
        }}

        .user {{
            justify-content: flex-end;
        }}

        .bot {{
            justify-content: flex-start;
        }}

        .bubble {{
            max-width: 65%;
            padding: 16px 20px;
            border-radius: 22px;
            font-size: 15px;
            line-height: 1.6;
            box-shadow: 0 8px 20px rgba(0,0,0,0.08);
        }}

        /* 🎀 USER – PASTEL PINK */
        .user-bubble {{
            background: #f9a8d4;
            color: #4a0d24;
        }}

        /* 💙 AI – PASTEL BLUE */
        .bot-bubble {{
            background: #bfdbfe;
            color: #0c3c78;
        }}

        .chat-input {{
            display: flex;
            gap: 12px;
            margin-top: 10px;
        }}

        .chat-input input {{
            flex: 1;
            padding: 15px;
            border-radius: 25px;
            border: 1px solid #e5e7eb;
            font-size: 15px;
            outline: none;
        }}

        .chat-input button {{
            padding: 15px 24px;
            border: none;
            border-radius: 25px;
            background: #6366f1;
            color: white;
            font-weight: 600;
            cursor: pointer;
        }}
    </style>
    """

    return layout(content, "Chat")

@app.route("/tasks", methods=["GET", "POST"])
def tasks():
    global tasks_data, recent_tasks

    if request.method == "POST":
        title = request.form.get("title")
        priority = request.form.get("priority")

        if title:
            task = {
                "id": len(tasks_data),
                "title": title,
                "priority": priority,
                "status": "todo"
            }
            tasks_data.insert(0, task)
            recent_tasks.insert(0, task)

        return redirect("/tasks")

    if request.args.get("move") and request.args.get("id"):
        task_id = int(request.args.get("id"))
        new_status = request.args.get("move")

        for task in tasks_data:
            if task["id"] == task_id:
                task["status"] = new_status
                if task not in recent_tasks:
                    recent_tasks.insert(0, task)
                break

        return redirect("/tasks")

    todo_tasks = [t for t in tasks_data if t["status"] == "todo"]
    pending_tasks = [t for t in tasks_data if t["status"] == "pending"]
    done_tasks = [t for t in tasks_data if t["status"] == "done"]

    def render_tasks(task_list):
        html = ""
        for task in task_list:
            html += f"""
            <div class="task-card priority-{task['priority']}">
                <div class="task-title">{task['title']}</div>
                <div class="task-actions">
                    <a href="/tasks?move=todo&id={task['id']}">To Do</a>
                    <a href="/tasks?move=pending&id={task['id']}">Pending</a>
                    <a href="/tasks?move=done&id={task['id']}">Done</a>
                </div>
            </div>
            """
        return html or "<p style='color:#9ca3af;'>No tasks</p>"

    content = f"""
    <h1 style="margin-bottom:25px;">Tasks</h1>

    <form method="POST" class="task-form">
        <input id="taskInput" name="title" placeholder="Enter task..." required>

        <select name="priority">
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
        </select>

        <button type="button" onclick="startVoice()">🎙️</button>
        <button type="submit">Add</button>
    </form>

    <div class="task-grid">

        <div>
            <h3>To Do</h3>
            {render_tasks(todo_tasks)}
        </div>

        <div>
            <h3>Pending</h3>
            {render_tasks(pending_tasks)}
        </div>

        <div>
            <h3>Done</h3>
            {render_tasks(done_tasks)}
        </div>

    </div>

<style>

.task-form {{
    display:flex;
    gap:10px;
    margin-bottom:35px;
}}

.task-form input {{
    flex:1;
    padding:12px;
    border-radius:12px;
    border:1px solid #ddd;
}}

.task-form select {{
    padding:12px;
    border-radius:12px;
    border:1px solid #ddd;
}}

.task-form button {{
    padding:12px 18px;
    border:none;
    border-radius:12px;
    background:#6366f1;
    color:white;
    cursor:pointer;
}}

.task-grid {{
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:25px;
}}

.task-card {{
    background:white;
    padding:18px;
    border-radius:16px;
    box-shadow:0 8px 20px rgba(0,0,0,0.05);
    margin-bottom:15px;
}}

.task-title {{
    font-weight:600;
    margin-bottom:10px;
}}

.task-actions a {{
    font-size:13px;
    margin-right:10px;
    text-decoration:none;
    color:#6366f1;
}}

.priority-high {{ border-left:4px solid #ef4444; }}
.priority-medium {{ border-left:4px solid #f59e0b; }}
.priority-low {{ border-left:4px solid #10b981; }}

</style>

<script>
function startVoice() {{
    if (!('webkitSpeechRecognition' in window)) {{
        alert("Voice not supported");
        return;
    }}

    const recognition = new webkitSpeechRecognition();
    recognition.start();

    recognition.onresult = function(event) {{
        document.getElementById("taskInput").value =
            event.results[0][0].transcript;
    }};
}}
</script>
    """

    return layout(content, "Tasks")


@app.route("/focus")
def focus():

    content = """
    <div class="focus-container">

        <h1 class="focus-title">Deep Focus Mode 🎯</h1>

        <div class="timer-circle">
            <div id="timerDisplay">25:00</div>
        </div>

        <div class="focus-buttons">
            <button onclick="startTimer()">Start</button>
            <button onclick="pauseTimer()">Pause</button>
            <button onclick="resetTimer()">Reset</button>
            <button onclick="startVoice()">🎙️ Voice</button>
        </div>

        <p class="voice-hint">
            Say: "start", "pause", "stop"
        </p>

    </div>

    <style>

    .focus-container {
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        height:80vh;
    }

    .focus-title {
        margin-bottom:40px;
    }

    .timer-circle {
        width:250px;
        height:250px;
        border-radius:50%;
        background:linear-gradient(135deg,#6366f1,#ec4899);
        display:flex;
        align-items:center;
        justify-content:center;
        color:white;
        font-size:40px;
        font-weight:700;
        box-shadow:0 20px 40px rgba(0,0,0,0.15);
        margin-bottom:40px;
    }

    .focus-buttons {
        display:flex;
        gap:15px;
    }

    .focus-buttons button {
        padding:12px 22px;
        border:none;
        border-radius:14px;
        background:#111827;
        color:white;
        font-weight:600;
        cursor:pointer;
        transition:0.2s;
    }

    .focus-buttons button:hover {
        background:#374151;
    }

    .voice-hint {
        margin-top:20px;
        color:#6b7280;
        font-size:14px;
    }

    </style>

    <script>

    let time = 1500;
    let interval = null;
    let recognition = null;
    let audio = null;

    function updateDisplay() {
        let minutes = Math.floor(time / 60);
        let seconds = time % 60;
        document.getElementById("timerDisplay").innerText =
            String(minutes).padStart(2,'0') + ":" +
            String(seconds).padStart(2,'0');
    }

    function startTimer() {
        if (interval) return;

        interval = setInterval(function() {
            if (time > 0) {
                time--;
                updateDisplay();
            } else {
                clearInterval(interval);
                interval = null;
                startBeep();
            }
        }, 1000);
    }

    function pauseTimer() {
        clearInterval(interval);
        interval = null;
    }

    function resetTimer() {
        clearInterval(interval);
        interval = null;
        time = 1500;
        updateDisplay();
        stopBeep();
    }

    function startBeep() {
        audio = new Audio("https://actions.google.com/sounds/v1/alarms/alarm_clock.ogg");
        audio.loop = true;
        audio.play();

        alert("Focus session complete! Click OK to stop alarm.");
        stopBeep();
    }

    function stopBeep() {
        if (audio) {
            audio.pause();
            audio.currentTime = 0;
            audio = null;
        }
    }

    function startVoice() {

        if (!('webkitSpeechRecognition' in window)) {
            alert("Use Google Chrome for voice support.");
            return;
        }

        recognition = new webkitSpeechRecognition();
        recognition.lang = "en-US";
        recognition.continuous = true;
        recognition.interimResults = false;

        recognition.onresult = function(event) {
            const command = event.results[event.results.length - 1][0].transcript.toLowerCase();

            if (command.includes("start")) {
                startTimer();
            }
            else if (command.includes("pause")) {
                pauseTimer();
            }
            else if (command.includes("stop") || command.includes("reset")) {
                resetTimer();
            }
        };

        recognition.start();
    }

    updateDisplay();

    </script>
    """

    return layout(content, "Focus")
@app.route("/notes", methods=["GET", "POST"])
def notes():
    global notes_data

    # Create new note
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")

        if title and content:
            note = {
                "id": len(notes_data),
                "title": title,
                "content": content
            }
            notes_data.insert(0, note)

        return redirect("/notes")

    notes_html = ""

    for note in notes_data:
        notes_html += f"""
        <a href="/note/{note['id']}" class="note-card">
            <div class="note-title">{note['title']}</div>
            <div class="note-preview">
                {note['content'][:120]}...
            </div>
        </a>
        """

    content = f"""
    <h1 style="margin-bottom:25px;">Notes</h1>

    <form method="POST" style="margin-bottom:40px;">
        <input name="title" placeholder="Note title" required
               style="width:100%;padding:14px;margin-bottom:10px;border-radius:12px;border:1px solid #ddd;">

        <textarea name="content" placeholder="Write your note..."
                  required style="width:100%;height:120px;padding:14px;border-radius:12px;border:1px solid #ddd;"></textarea>

        <button style="margin-top:10px;">Create Note</button>
    </form>

    <div class="notes-grid">
        {notes_html}
    </div>

    <style>
    .notes-grid {{
        display:grid;
        grid-template-columns:repeat(auto-fill,minmax(280px,1fr));
        gap:25px;
    }}

    .note-card {{
        display:block;
        background:white;
        padding:20px;
        border-radius:18px;
        box-shadow:0 12px 30px rgba(0,0,0,0.06);
        text-decoration:none;
        transition:0.25s;
    }}

    .note-card:hover {{
        transform:translateY(-4px);
        box-shadow:0 18px 35px rgba(0,0,0,0.08);
    }}

    .note-title {{
        font-weight:600;
        margin-bottom:10px;
        color:#111827;
    }}

    .note-preview {{
        font-size:14px;
        color:#6b7280;
    }}
    </style>
    """

    return layout(content, "Notes")

@app.route("/note/<int:note_id>")
def open_note(note_id):
    global notes_data, recently_opened

    note = next((n for n in notes_data if n["id"] == note_id), None)

    if not note:
        return redirect("/notes")

    # Track recently opened
    if note not in recently_opened:
        recently_opened.insert(0, note)

    content = f"""
    <h1 style="margin-bottom:15px;">{note['title']}</h1>

    <div style="
        background:white;
        padding:30px;
        border-radius:18px;
        box-shadow:0 12px 30px rgba(0,0,0,0.06);
        white-space:pre-wrap;
        line-height:1.7;
        color:#374151;
    ">
        {note['content']}
    </div>

    <br>
    <a href="/notes">← Back to Notes</a>
    """

    return layout(content, "Notes")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)