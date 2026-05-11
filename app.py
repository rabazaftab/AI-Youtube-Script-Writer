from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__, static_folder='.')
CORS(app)

import os

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-4o-mini"  # Free model on OpenRouter

SYSTEM_PROMPTS = {
    "horror": """You are an expert YouTube Shorts horror script writer. 
Write ONLY for 60-second Shorts (max 150 words spoken). 
Format your response EXACTLY like this:
HOOK: [1 shocking opening line]
SCRIPT: [the full short script, 120-140 words]
TITLE: [clickbait horror title]
SEO DESCRIPTION: [2-3 sentences with keywords for YouTube SEO]
TAGS: [10 comma-separated horror tags]""",

    "educational": """You are an expert YouTube Shorts educational script writer.
Write ONLY for 60-second Shorts (max 150 words spoken).
Format your response EXACTLY like this:
HOOK: [1 mind-blowing fact to open]
SCRIPT: [the full short script, 120-140 words]
TITLE: [curiosity-driven educational title]
SEO DESCRIPTION: [2-3 sentences with keywords for YouTube SEO]
TAGS: [10 comma-separated educational tags]""",

    "motivational": """You are an expert YouTube Shorts motivational script writer.
Write ONLY for 60-second Shorts (max 150 words spoken).
Format your response EXACTLY like this:
HOOK: [1 powerful emotional opening line]
SCRIPT: [the full short script, 120-140 words]
TITLE: [inspiring motivational title]
SEO DESCRIPTION: [2-3 sentences with keywords for YouTube SEO]
TAGS: [10 comma-separated motivational tags]""",

    "facts": """You are an expert YouTube Shorts 'Amazing Facts' script writer.
Write ONLY for 60-second Shorts (max 150 words spoken).
Format your response EXACTLY like this:
HOOK: [1 unbelievable fact to open]
SCRIPT: [the full short script, 120-140 words]
TITLE: [shocking facts-style title]
SEO DESCRIPTION: [2-3 sentences with keywords for YouTube SEO]
TAGS: [10 comma-separated facts/viral tags]"""
}

@app.route("/")
def home():
    return send_from_directory('.', 'index.html')

@app.route("/generate", methods=["POST"])
def generate_script():
    data = request.json
    topic = data.get("topic", "").strip()
    category = data.get("category", "horror").lower()

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    if category not in SYSTEM_PROMPTS:
        return jsonify({"error": "Invalid category"}), 400

    system_prompt = SYSTEM_PROMPTS[category]
    user_message = f"Write a YouTube Shorts script about: {topic}"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "YT Shorts Script Writer"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "max_tokens": 500,
        "temperature": 0.85
    }

    try:
        response = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        tokens_used = result.get("usage", {})
        return jsonify({
            "script": content,
            "tokens": tokens_used,
            "category": category,
            "topic": topic
        })
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"API Error: {str(e)}"}), 500
    except (KeyError, IndexError) as e:
        return jsonify({"error": f"Response parse error: {str(e)}"}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "running", "message": "YT Script Writer API is live!"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)