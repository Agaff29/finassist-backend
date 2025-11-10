from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

@app.route('/')
def home():
    return "Cognitive BFSI Chatbot Backend (FinAssist) is running!"

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get("message", "").strip()

        if not user_message:
            return jsonify({"reply": "Please enter a message to continue."})

        # 🤖 System Prompt: Smart behavior for FinAssist
        system_prompt = f"""
        You are **FinAssist**, a professional digital banking assistant for Kotak 811 Bank.  
        You must respond politely, clearly, and briefly in bullet points or steps.

        🧠 Rules:
        - If you understand the user query → reply with relevant info.
        - If the query is unrelated to banking, too complex, or unclear → politely say you're sorry and offer to connect to a human agent.
        - Do not repeat introductions every time.
        - Use emojis (💳🏦📱) to make replies friendly.
        - Keep it short, factual, and customer-service-like.

        Example Fallback:
        "I’m sorry 😔, I may not have enough information to solve this.  
        Let me connect you to one of our human support agents for better assistance 👨‍💼."

        Now reply to this customer query:
        "{user_message}"
        """

        # Call Gemini AI
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(system_prompt)

        bot_reply = response.text.strip()

        # 🧩 Fallback check: if the reply is too short or too generic
        generic_phrases = [
            "I'm not sure",
            "I don't know",
            "cannot answer",
            "AI language model",
            "sorry",
            "not able to understand",
            "please clarify"
        ]

        # Detect low-confidence or irrelevant replies
        if (
            len(bot_reply) < 25
            or any(phrase in bot_reply.lower() for phrase in generic_phrases)
        ):
            bot_reply = (
                "I'm really sorry 😔, I may not have enough information to solve this right now. "
                "Let me connect you to one of our human support agents 👨‍💼 for better assistance. "
                "Meanwhile, can you please briefly describe your issue again?"
            )

        return jsonify({"reply": bot_reply})

    except Exception as e:
        return jsonify({"reply": f"⚠️ Error: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)



32












