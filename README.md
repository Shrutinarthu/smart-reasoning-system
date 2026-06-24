# 🧠 Smart Reasoning System

> A multi-agent AI system that helps students truly understand anything — not just memorize it.

<img width="1735" height="205" alt="Screenshot 2026-06-24 175040" src="https://github.com/user-attachments/assets/c0de3c13-8048-4ce5-bc87-8b8c34fe9e18" />
<img width="492" height="935" alt="screenshot 5" src="https://github.com/user-attachments/assets/45d51822-6cae-4432-b771-737535bbb7f0" />
<img width="936" height="843" alt="screenshot 4" src="https://github.com/user-attachments/assets/51c0976c-5764-479a-b6cf-e8de30ade0eb" />
<img width="897" height="897" alt="screenshot 3" src="https://github.com/user-attachments/assets/3ec227a3-c164-4c3b-8741-85dccd90bc05" />
<img width="1600" height="985" alt="screenshot 2" src="https://github.com/user-attachments/assets/6e0d5c16-3187-42e7-b18e-2181ac9e24ff" />
<img width="1600" height="826" alt="screenshot 1" src="https://github.com/user-attachments/assets/c691692d-e2a5-40a2-b14c-8804ef2f2099" />


---

## 🎯 Problem Statement

ML students can read theory and run code — but when asked to *explain* a concept in an interview, they blank out. They understand things individually but can't articulate the reasoning chain behind them.

**SmartReason solves this.** Ask anything — DSA problems, ML concepts, career doubts, general knowledge — and three specialized AI agents break it down, teach it deeply, and make sure you leave confident.

---

## ✨ Features

- 🔍 **Clarity Agent** — Cuts through confusion, identifies the real question, maps common misconceptions
- 📖 **Teacher Agent** — Explains deeply with analogies, origin stories, real-world examples, and interview-ready answers
- 🚀 **Coach Agent** — Tests understanding with questions, gives a confidence-boosting summary
- ⚡ **Real-time streaming** — Agent results appear live as they're generated (SSE)
- 📜 **Session History** — Every session saved and reloadable in one click
- 🔗 **Share Links** — Generate a unique URL to share any explanation
- 🎨 **Professional UI** — Dark navy design with Space Grotesk typography

---

## 🗂️ Categories Supported

| Category | Example Questions |
|---|---|
| 💻 DSA / Coding | "Find two numbers in array that sum to target" |
| 🤖 ML Concepts | "What is gradient descent and why does it work?" |
| 🎯 Career Advice | "How do I prepare for product-based companies?" |
| 📚 Study Help | "Explain backpropagation from scratch" |
| 🎤 Interview Prep | "How to answer system design questions?" |
| 🔥 Motivation | "I feel lost in my final year. What should I do?" |
| 🌍 General Knowledge | "What is the history behind the Statue of Liberty?" |
| 💬 General Questions | Any open-ended question |

---

## 🏗️ Architecture

```
User Input
    │
    ▼
┌─────────────────────────────────────┐
│         Flask Backend (app.py)      │
│                                     │
│  ┌──────────┐   ┌──────────────┐   │
│  │  detect  │──▶│ Agent Router │   │
│  │   type   │   │ (coding vs   │   │
│  │          │   │ conceptual)  │   │
│  └──────────┘   └──────┬───────┘   │
│                         │           │
│         ┌───────────────┼──────┐    │
│         ▼               ▼      ▼    │
│   🔍 Clarity    📖 Teacher   🚀 Coach│
│     Agent        Agent       Agent  │
│         │               │      │    │
│         └───────────────┼──────┘    │
│                         │           │
│              SSE Stream (live)      │
└─────────────────────────────────────┘
    │
    ▼
Browser (index.html + style.css)
  - Live agent cards appear one by one
  - Share bar with unique URL
  - History drawer with past sessions
```

---

## 🚀 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| AI | Groq API — LLaMA 3.3 70B Versatile |
| Streaming | Server-Sent Events (SSE) |
| Frontend | Vanilla JS, HTML5, CSS3 |
| Fonts | Space Grotesk, Inter, JetBrains Mono |
| Deployment | Render (free tier) |

---

## ⚙️ Local Setup

### Prerequisites
- Python 3.10+
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Shrutinarthu/smart-reasoning-system.git
cd smart-reasoning-system

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env file
echo "GROQ_API_KEY=your_groq_api_key_here" > .env

# 4. Run the app
python app.py
```

Open `http://127.0.0.1:5000](https://smart-reasoning-system.onrender.com` in your browser.

---

## 🌐 Deployment (Render)

1. Fork this repo
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add environment variable: `GROQ_API_KEY=your_key`
6. Deploy!

---

## 📁 Project Structure

```
smart-reasoning-system/
├── app.py                  # Flask app + 3 agent logic
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not committed)
├── .gitignore
├── static/
│   └── style.css           # Full UI styling
└── templates/
    ├── index.html          # Main app interface
    └── share.html          # Shareable read-only session page
```

---

## 🧠 How the Agents Work

### 🔍 Clarity Agent
Identifies what the student is *really* asking. Surfaces common misconceptions and missing mental models. For coding problems: extracts constraints, edge cases, and clarifying questions.

### 📖 Teacher Agent
Adapts to the problem type:
- **Coding:** Intuition → Approach → Commented Code → Trace → Real-world use
- **Conceptual:** Plain English → Origin story → Deep explanation → Examples → Interview answer

### 🚀 Coach Agent
Cements the learning:
- 3 key takeaways
- Understanding-check questions with hints
- "Explain it in 3 sentences" challenge with model answer
- Genuine confidence boost

---

## 🎓 Built By

**Shruti Narthu** — Final Year B.Tech CSE (AI/ML), Sandip University, Nashik
- 🐙 [GitHub](https://github.com/Shrutinarthu)

---

## 📄 License

MIT License — feel free to use, modify, and share.
