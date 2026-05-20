import os
import re

from flask import Flask, jsonify, render_template_string, request


try:
    from azure.ai.textanalytics import TextAnalyticsClient
    from azure.core.credentials import AzureKeyCredential
except Exception:
    TextAnalyticsClient = None
    AzureKeyCredential = None


app = Flask(__name__)

POSITIVE = {"great", "excellent", "fast", "happy", "love", "improved", "good", "resolved"}
NEGATIVE = {"bad", "slow", "issue", "delay", "angry", "poor", "problem", "failed"}

PAGE = """
<!doctype html>
<html>
<head>
  <title>Azure Text Analytics</title>
  <style>
    body {font-family: Segoe UI, sans-serif; background: #f6f8fb; margin: 36px;}
    main {max-width: 920px; margin: auto;}
    textarea {width: 100%; height: 180px; padding: 12px;}
    button {padding: 10px 16px; margin-top: 12px; background: #2563eb; color: white; border: 0; border-radius: 6px;}
    section {background: white; padding: 20px; border: 1px solid #dbe3ef; border-radius: 8px; margin-top: 18px;}
  </style>
</head>
<body>
<main>
  <h1>Azure Text Analytics Workflow</h1>
  <p>Flask app with Azure Text Analytics integration when credentials are present, and a local NLP fallback for demo mode.</p>
  <form method="post">
    <textarea name="text">{{ text }}</textarea>
    <button>Analyze Text</button>
  </form>
  {% if result %}
  <section>
    <h2>Result</h2>
    <pre>{{ result }}</pre>
  </section>
  {% endif %}
</main>
</body>
</html>
"""


def azure_client():
    endpoint = os.getenv("AZURE_TEXT_ENDPOINT")
    key = os.getenv("AZURE_TEXT_KEY")
    if TextAnalyticsClient and endpoint and key:
        return TextAnalyticsClient(endpoint=endpoint, credential=AzureKeyCredential(key))
    return None


def local_analyze(text):
    words = re.findall(r"[A-Za-z]+", text.lower())
    score = sum(w in POSITIVE for w in words) - sum(w in NEGATIVE for w in words)
    sentiment = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    entities = sorted(set(re.findall(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b", text)))
    return {"mode": "local_fallback", "sentiment": sentiment, "entities": entities[:10], "language": "en"}


def analyze(text):
    client = azure_client()
    if not client:
        return local_analyze(text)
    sentiment = client.analyze_sentiment([text])[0]
    entities = client.recognize_entities([text])[0]
    language = client.detect_language([text])[0]
    return {
        "mode": "azure",
        "sentiment": sentiment.sentiment,
        "confidence_scores": sentiment.confidence_scores._asdict(),
        "entities": [{"text": e.text, "category": e.category, "confidence": e.confidence_score} for e in entities.entities],
        "language": language.primary_language.iso6391_name,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    text = request.form.get("text", "The Azure migration was excellent, but Toronto support had a slow response on Monday.")
    result = analyze(text) if request.method == "POST" else None
    return render_template_string(PAGE, text=text, result=result)


@app.post("/analyze")
def analyze_api():
    payload = request.get_json(force=True)
    return jsonify(analyze(payload.get("text", "")))


if __name__ == "__main__":
    app.run(debug=True)
