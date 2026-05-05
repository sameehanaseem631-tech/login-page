from flask import Flask, request
from PyPDF2 import PdfReader
import requests
import io

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "tinyllama"

pdf_text = ""
notes_text = ""

# =========================
# 🏠 UI
# =========================
@app.route("/")
def home():
    return """
    <html>
    <head>
        <title>PagePilot AI</title>
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;700&display=swap" rel="stylesheet">

        <style>
            body {
                margin: 0;
                font-family: 'Poppins', sans-serif;
                background: #0F0F1A;
                color: white;
                display: flex;
            }

            .sidebar {
                width: 220px;
                background: rgba(255,255,255,0.05);
                padding: 40px 20px;
                height: 100vh;
            }

            .sidebar button {
                width: 100%;
                padding: 12px;
                margin-bottom: 15px;
                border-radius: 10px;
                border: none;
                background: rgba(255,255,255,0.1);
                color: white;
                cursor: pointer;
            }

            .sidebar button:hover {
                background: linear-gradient(90deg, #6D28D9, #3B82F6);
            }

            .main {
                flex: 1;
                padding: 20px;
            }

            h1 {
                text-align: center;
                font-size: 40px;
            }

            .content-box {
                width: 70%;
                margin: auto;
                padding: 20px;
                border-radius: 20px;
                background: rgba(255,255,255,0.06);
            }

            .container {
                display: flex;
                justify-content: center;
                gap: 25px;
                margin-top: 30px;
            }

            .card {
                width: 280px;
                padding: 20px;
                text-align: center;
                background: rgba(255,255,255,0.08);
                border-radius: 20px;
            }

            input, textarea {
                width: 90%;
                margin-top: 10px;
                padding: 10px;
                border-radius: 10px;
                border: none;
            }

            button.action {
                margin-top: 10px;
                background: linear-gradient(90deg, #6D28D9, #3B82F6);
                color: white;
                padding: 10px;
                border: none;
                border-radius: 10px;
            }
        </style>

        <script>
            function showContent(type) {
                let box = document.getElementById("content");
                let cards = document.getElementById("cards");

                cards.style.display = "none";

                if (type === "features") {
                    box.innerHTML = `
                    <h2>✨ Features</h2>
                    <p>
                    📄 <b>Instant PDF Upload</b><br>
                    Upload any document in seconds and start interacting immediately.<br><br>

                    💬 <b>Smart Question Answering</b><br>
                    Ask anything and get accurate answers based on your PDF.<br><br>

                    🔍 <b>Content Extraction</b><br>
                    Find key information without reading everything.<br><br>

                    ⚡ <b>Fast & Lightweight</b><br>
                    No lag, no clutter — just results.<br><br>

                    🧠 <b>AI Understanding</b><br>
                    Understands context, not just keywords.<br><br>

                    📔 <b>Personal Notes</b><br>
                    Write notes while learning.
                    </p>
                    <button onclick="goHome()">⬅ Back</button>`;
                }

                if (type === "about") {
                    box.innerHTML = `
                    <h2>📌 About PagePilot</h2>
                    <p>
                    PagePilot is an AI-powered PDF assistant that transforms how you read documents.<br><br>

                    Instead of reading long PDFs, you can ask questions and get answers instantly.<br><br>

                    Perfect for students, researchers, and professionals.<br><br>

                    🚀 Goal: Make document reading faster and smarter.
                    </p>
                    <button onclick="goHome()">⬅ Back</button>`;
                }

                if (type === "how") {
                    box.innerHTML = `
                    <h2>⚡ How It Works</h2>
                    <p>
                    📄 Step 1: Upload PDF<br><br>
                    💬 Step 2: Ask questions<br><br>
                    🧠 Step 3: Get answers<br><br>
                    📔 Step 4: Take notes<br><br>
                    ⚡ No login. No setup.
                    </p>
                    <button onclick="goHome()">⬅ Back</button>`;
                }
            }

            function goHome() {
                document.getElementById("content").innerHTML = "";
                document.getElementById("cards").style.display = "flex";
            }
        </script>

    </head>

    <body>

        <!-- SIDEBAR -->
        <div class="sidebar">
            <button onclick="showContent('features')">✨ Features</button>
            <button onclick="showContent('about')">📌 About</button>
            <button onclick="showContent('how')">⚡ How It Works</button>
        </div>

        <!-- MAIN -->
        <div class="main">

            <h1>🚀 PagePilot AI</h1>

            <div id="content"></div>

            <div id="cards" class="container">

                <div class="card">
                    <h3>📄 Upload</h3>
                    <form action="/upload" method="post" enctype="multipart/form-data">
                        <input type="file" name="file">
                        <button class="action">Upload</button>
                    </form>
                </div>

                <div class="card">
                    <h3>💬 Ask</h3>
                    <form action="/ask">
                        <input name="q">
                        <button class="action">Ask</button>
                    </form>
                </div>

                <div class="card">
                    <h3>📔 Notes</h3>
                    <form action="/notes" method="post">
                        <textarea name="notes"></textarea>
                        <button class="action">Save</button>
                    </form>
                </div>

            </div>

        </div>

    </body>
    </html>
    """

# =========================
# 📄 UPLOAD
# =========================
@app.route("/upload", methods=["POST"])
def upload():
    global pdf_text

    file = request.files.get("file")

    stream = io.BytesIO(file.read())
    reader = PdfReader(stream)

    pdf_text = "".join([p.extract_text() or "" for p in reader.pages])

    return "<h3>✅ Uploaded</h3><a href='/'>Back</a>"

# =========================
# 💬 ASK
# =========================
@app.route("/ask")
def ask():
    q = request.args.get("q")

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": pdf_text + "\\nQuestion: " + q,
            "stream": False
        }
    )

    answer = response.json().get("response", "No answer")

    return f"<h3>🤖 Answer:</h3><p>{answer}</p><a href='/'>Back</a>"

# =========================
# 📝 NOTES
# =========================
@app.route("/notes", methods=["POST"])
def notes():
    global notes_text
    notes_text = request.form.get("notes", "")
    return "<h3>📝 Notes Saved</h3><a href='/'>Back</a>"

# =========================
# 🚀 RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True, port=5000)