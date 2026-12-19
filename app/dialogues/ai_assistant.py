from flask import Blueprint, request, jsonify
from app.run import socketio
from openai import OpenAI
import os

bot_bp = Blueprint('bot', __name__, url_prefix='/api/bot')

_client = None


def get_client():
    global _client
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return None
    if _client is None:
        _client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    return _client


@bot_bp.route('/ask', methods=['POST'])
def ask_bot():
    data = request.get_json()
    question = data.get('question', '').strip()

    if not question:
        return jsonify({'answer': 'Пожалуйста, напишите вопрос.'}), 400

    client = get_client()
    if client is None:
        return jsonify({'answer': 'Ассистент временно недоступен.'}), 503

    try:
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Ты — опытный ботаник и садовод. Отвечай на русском языке. "
                        "Помогай пользователям с вопросами о растениях, уходе, болезнях."
                        "Отвечай четко, без воды, не большим сообщением."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            temperature=0.7,
            max_tokens=800
        )

        print(f"Использовано токенов: {response.usage.total_tokens}")

        print(f"Входящие: {response.usage.prompt_tokens}")
        print(f"Исходящие: {response.usage.completion_tokens}")

        return jsonify({
            'answer': response.choices[0].message.content,
            'model': response.model
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500