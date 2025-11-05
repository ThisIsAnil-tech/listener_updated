from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import requests
import json

app = Flask(__name__)
CORS(app)

# Free AI API - using Hugging Face Inference API
HUGGING_FACE_API_KEY = os.environ.get('HUGGING_FACE_API_KEY', 'your_hugging_face_key_here')
HUGGING_FACE_API_URL = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"

# Alternative: OpenAI-style API (using free alternatives)
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY', '')

def get_ai_response_huggingface(message, conversation_history):
    """Get response using Hugging Face API"""
    headers = {"Authorization": f"Bearer {HUGGING_FACE_API_KEY}"}
    
    # Format conversation history for DialoGPT
    past_user_inputs = [msg['content'] for msg in conversation_history if msg['role'] == 'user']
    generated_responses = [msg['content'] for msg in conversation_history if msg['role'] == 'assistant']
    
    payload = {
        "inputs": {
            "text": message,
            "past_user_inputs": past_user_inputs[-5:],  # Last 5 user messages
            "generated_responses": generated_responses[-5:]  # Last 5 assistant responses
        }
    }
    
    try:
        response = requests.post(HUGGING_FACE_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        return result.get('generated_text', 'I apologize, but I had trouble processing that.')
    except Exception as e:
        print(f"Hugging Face API error: {e}")
        return "I'm having trouble connecting right now. Please try again."

def get_ai_response_openrouter(message, conversation_history):
    """Get response using OpenRouter (free alternative)"""
    if not OPENROUTER_API_KEY:
        return "API key not configured."
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Build conversation context
    messages = [
        {
            "role": "system",
            "content": """You are a friendly, empathetic AI assistant. Respond in a natural, 
            human-like way. Be conversational, show understanding, and keep responses 
            concise but meaningful. Use appropriate emojis occasionally to make the 
            conversation more engaging."""
        }
    ]
    
    # Add conversation history
    for msg in conversation_history[-10:]:  # Last 10 messages for context
        messages.append(msg)
    
    # Add current message
    messages.append({"role": "user", "content": message})
    
    payload = {
        "model": "google/gemini-pro",  # Free model option
        "messages": messages,
        "max_tokens": 150
    }
    
    try:
        response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        print(f"OpenRouter API error: {e}")
        return get_fallback_response(message)

def get_fallback_response(message):
    """Fallback responses when APIs are unavailable"""
    fallback_responses = [
        "That's an interesting point! Could you tell me more about that?",
        "I understand what you're saying. What are your thoughts on this?",
        "That's a great question! I'd love to discuss this more with you.",
        "I appreciate you sharing that. How does that make you feel?",
        "Interesting perspective! What led you to think about this?"
    ]
    import random
    return random.choice(fallback_responses)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        conversation_history = data.get('history', [])
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Try Hugging Face first, then fallback
        ai_response = get_ai_response_huggingface(user_message, conversation_history)
        
        # If Hugging Face fails, use fallback
        if not ai_response or "trouble" in ai_response.lower():
            ai_response = get_fallback_response(user_message)
        
        return jsonify({
            'response': ai_response,
            'status': 'success'
        })
        
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({
            'response': get_fallback_response(''),
            'status': 'error'
        })

if __name__ == '__main__':
    app.run(debug=True)