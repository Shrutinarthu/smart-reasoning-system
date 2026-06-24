import os
import json
import uuid
import markdown
from datetime import datetime
from flask import Flask, render_template, request, Response, stream_with_context, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

# In-memory session store (resets on server restart — upgrade to SQLite for persistence)
sessions = {}  # { session_id: { id, problem, category, results, timestamp } }

def md(text):
    return markdown.markdown(text, extensions=["fenced_code", "tables"])

def call_groq(system: str, user: str) -> str:
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user}
            ],
            temperature=0.75,
            max_tokens=2048,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise RuntimeError(f"Groq API error: {e}")

def detect_type(problem: str, category: str) -> str:
    if category == "DSA / Coding":
        return "coding"
    keywords = ["code", "implement", "algorithm", "function", "program", "write a", "debug"]
    if any(k in problem.lower() for k in keywords):
        return "coding"
    return "conceptual"

def agent_clarity(problem: str, category: str, ptype: str) -> str:
    if ptype == "coding":
        system = "You are a sharp technical mentor. Help students understand what a problem is really asking before coding. Be warm, clear, and encouraging."
        user = f"""A student has this {category} problem: "{problem}"

### 🔍 What This Problem Is Really Asking
Explain in plain English what the problem wants.

### 🧩 Key Concepts Involved
List the core CS concepts, data structures, or algorithms this problem touches.

### ⚠️ Common Misconceptions
What do students typically misunderstand about this type of problem?

### 📋 Before You Code — Clarify These
List 3-4 clarifying questions or assumptions to state before writing code.

End with one sentence of encouragement."""
    else:
        system = "You are a brilliant, warm mentor — like a senior friend who genuinely wants students to understand things deeply. Your tone is conversational, clear, and uplifting."
        user = f"""A student has this question in the "{category}" category: "{problem}"

### 🔍 What You're Really Asking
Restate what the student wants to understand, cutting through any confusion.

### 🌫️ Where the Confusion Usually Comes From
Why do most students find this confusing? What mental model are they missing?

### 🗺️ The Big Picture
Where does this topic fit in the larger picture? Why does it matter?

End with one warm sentence that makes the student feel capable."""
    return call_groq(system, user)

def agent_teacher(problem: str, category: str, ptype: str, clarity: str) -> str:
    if ptype == "coding":
        system = "You are an expert engineer and gifted teacher. Explain solutions building intuition, not just correct code. Always connect to real-world thinking."
        user = f"""Problem: "{problem}"
Context: {clarity}

### 💡 The Intuition
Why does the right approach work? Explain like telling a story.

### 🛠️ The Approach
Step-by-step logic, no code yet — pure thinking.

### 💻 The Code
Clean, well-commented Python. Every non-obvious line explains *why*, not just *what*.

### 🔎 Trace Through an Example
Walk through the code with a concrete example.

### 🌍 Real World Connection
Where would you use this technique in production or in an ML/AI system?"""
    else:
        system = "You are the best teacher a student never had — patient, deep, and excited about knowledge. Explain with analogies, stories, and real examples. Never use jargon without explaining it."
        user = f"""Student's question: "{problem}"
Category: {category}
Context: {clarity}

### 📖 What It Is — In Plain English
Define it as if explaining to a smart 16-year-old.

### 🤔 Why It Exists — The Origin Story
Why was this created? What problem does it solve?

### ⚙️ How It Actually Works
Deep explanation with step-by-step breakdown.

### 🌟 Real World Examples
Give 2-3 concrete, relatable examples from real life, tech, or CS/AI/ML.

### 🔗 How It Connects
How does this relate to other things they might know?

### 💬 How to Explain It in an Interview
Give them 3-4 sentences they could say out loud in a placement interview."""
    return call_groq(system, user)

def agent_coach(problem: str, category: str, ptype: str, teacher_output: str) -> str:
    if ptype == "coding":
        system = "You are a supportive technical coach who cements learning and builds confidence. Test understanding without making students feel tested."
        user = f"""The student just learned about: "{problem}"
Teaching: {teacher_output[:800]}

### ✅ The Key Takeaways
3 bullet points — the most important things to remember.

### 🧠 Test Your Understanding
Ask 3 questions that check true understanding. Give a hint for each:
*Hint: think about...*

### ⏱️ Time & Space Complexity
- **Time:** O(?) — explain why in one sentence
- **Space:** O(?) — explain why in one sentence

### 🚀 You've Got This
3-4 sentences of genuine encouragement referencing what they just learned."""
    else:
        system = "You are a warm, motivating academic coach. Make students feel confident and clear. Test understanding gently and always end by making them feel capable."
        user = f"""Student just learned about: "{problem}"
Category: {category}
Teaching summary: {teacher_output[:800]}

### ✅ The 3 Things to Remember
Most important takeaways, written to stick.

### 🧠 Quick Understanding Check
Ask 3 questions that test real conceptual understanding.
After each, add: *Hint: think about...*

### 🗣️ Can You Explain It Now?
Give them the challenge: explain [topic] to an imaginary friend in 3 sentences.
Then give a model answer to check against.

### 🌟 You're Doing Great
3-4 warm, specific sentences. Tell them what they now understand that most students don't."""
    return call_groq(system, user)

def sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.route("/stream", methods=["POST"])
def stream():
    problem    = request.form.get("problem", "").strip()
    category   = request.form.get("category", "General Knowledge")
    difficulty = request.form.get("difficulty", "Detailed")
    session_id = str(uuid.uuid4())

    def generate():
        if not problem:
            yield sse("error", {"message": "Please enter your question or problem."})
            return
        try:
            ptype = detect_type(problem, category)
            yield sse("meta", {"type": ptype, "session_id": session_id})

            results = {}

            # Agent 1 — Clarity
            yield sse("agent_start", {"agent": "clarity"})
            clarity_raw = agent_clarity(problem, category, ptype)
            clarity_html = md(clarity_raw)
            results["clarity"] = clarity_html
            yield sse("agent_done", {"agent": "clarity", "html": clarity_html})

            # Agent 2 — Teacher
            yield sse("agent_start", {"agent": "teacher"})
            teacher_raw = agent_teacher(problem, category, ptype, clarity_raw)
            teacher_html = md(teacher_raw)
            results["teacher"] = teacher_html
            yield sse("agent_done", {"agent": "teacher", "html": teacher_html})

            # Agent 3 — Coach
            yield sse("agent_start", {"agent": "coach"})
            coach_raw = agent_coach(problem, category, ptype, teacher_raw)
            coach_html = md(coach_raw)
            results["coach"] = coach_html
            yield sse("agent_done", {"agent": "coach", "html": coach_html})

            # Save to session store
            sessions[session_id] = {
                "id": session_id,
                "problem": problem,
                "category": category,
                "type": ptype,
                "results": results,
                "timestamp": datetime.now().strftime("%d %b %Y, %I:%M %p")
            }

            yield sse("complete", {"session_id": session_id})

        except RuntimeError as e:
            yield sse("error", {"message": str(e)})

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )


@app.route("/session/<session_id>")
def get_session(session_id):
    """Return saved session for share link."""
    s = sessions.get(session_id)
    if not s:
        return jsonify({"error": "Session not found or expired."}), 404
    return jsonify(s)


@app.route("/history")
def get_history():
    """Return list of all sessions (most recent first)."""
    history = sorted(sessions.values(), key=lambda x: x["timestamp"], reverse=True)
    # Return summary only (no full HTML for performance)
    return jsonify([{
        "id": s["id"],
        "problem": s["problem"][:80] + ("..." if len(s["problem"]) > 80 else ""),
        "category": s["category"],
        "timestamp": s["timestamp"]
    } for s in history])


@app.route("/share/<session_id>")
def share_page(session_id):
    """Render a shareable read-only page for a session."""
    s = sessions.get(session_id)
    if not s:
        return render_template("index.html")
    return render_template("share.html", session=s)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)