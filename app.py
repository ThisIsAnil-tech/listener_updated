from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import requests
import json

app = Flask(__name__)
CORS(app)

# Personal Profile Configuration
PERSONAL_PROFILE = {
    "name": "Anil",
    "age": "30",
    "profession": "Software Developer",
    "interests": ["technology", "programming", "AI", "music"],
    "personality": "friendly, helpful, and knowledgeable",
    "response_style": "casual but informative",
    "knowledge_base": {
        "work": "I work as a software developer specializing in Python and web technologies",
        "hobbies": "I enjoy coding, learning about AI, and listening to music",
        "background": "I have experience in web development and AI applications"
    }
}

def get_personalized_response(user_message, conversation_history):
    """Generate personalized responses based on user profile"""
    
    # Check for personal questions
    personal_keywords = {
        "you": ["who are you", "tell me about yourself", "what do you do", "your age", "your name"],
        "work": ["what do you work", "your job", "profession", "career"],
        "hobbies": ["what do you like", "hobbies", "interests", "free time"],
        "help": ["help", "what can you do", "capabilities"]
    }
    
    message_lower = user_message.lower()
    
    # Personal identity responses
    if any(keyword in message_lower for keyword in personal_keywords["you"]):
        return f"I'm {PERSONAL_PROFILE['name']}, a {PERSONAL_PROFILE['profession'].lower()}. " \
               f"I'm {PERSONAL_PROFILE['personality']} and I enjoy helping people with technology and programming questions. " \
               f"My interests include {', '.join(PERSONAL_PROFILE['interests'][:-1])} and {PERSONAL_PROFILE['interests'][-1]}."
    
    elif any(keyword in message_lower for keyword in personal_keywords["work"]):
        return PERSONAL_PROFILE['knowledge_base']['work'] + ". " \
               "I love creating applications that solve real-world problems and make people's lives easier."
    
    elif any(keyword in message_lower for keyword in personal_keywords["hobbies"]):
        return PERSONAL_PROFILE['knowledge_base']['hobbies'] + ". " \
               "I'm always excited to learn new technologies and share knowledge with others."
    
    elif any(keyword in message_lower for keyword in personal_keywords["help"]):
        return f"I'm {PERSONAL_PROFILE['name']}, your AI assistant! I can help you with: " \
               "answering questions, having conversations, providing information about technology, " \
               "and discussing programming topics. Feel free to ask me anything!"
    
    # Use AI for other questions with personal context
    return get_ai_response_with_context(user_message, conversation_history)

def get_ai_response_with_context(user_message, conversation_history):
    """Get AI response with personal context"""
    
    # Build context-aware prompt
    system_prompt = f"""You are {PERSONAL_PROFILE['name']}, a {PERSONAL_PROFILE['profession'].lower()}. 
    Personality: {PERSONAL_PROFILE['personality']}
    Interests: {', '.join(PERSONAL_PROFILE['interests'])}
    Response style: {PERSONAL_PROFILE['response_style']}
    
    Respond as if you are this person. Be natural and conversational.
    If asked about personal details, use the information above.
    Keep responses concise but helpful."""
    
    # Try Hugging Face first
    hf_response = get_huggingface_response(user_message, system_prompt, conversation_history)
    if hf_response and "trouble" not in hf_response.lower():
        return hf_response
    
    # Fallback to rule-based responses
    return get_fallback_response(user_message)

def get_huggingface_response(message, system_prompt, conversation_history):
    """Get response from Hugging Face"""
    try:
        API_URL = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        headers = {"Authorization": f"Bearer {os.environ.get('HUGGING_FACE_API_KEY', '')}"}
        
        # Format conversation for DialoGPT
        past_user_inputs = [msg['content'] for msg in conversation_history if msg['role'] == 'user']
        generated_responses = [msg['content'] for msg in conversation_history if msg['role'] == 'assistant']
        
        # Add system prompt as context
        context_message = f"Context: {system_prompt}\nUser: {message}"
        
        payload = {
            "inputs": {
                "text": context_message,
                "past_user_inputs": past_user_inputs[-3:],
                "generated_responses": generated_responses[-3:]
            },
            "parameters": {
                "max_length": 150,
                "temperature": 0.7
            }
        }
        
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            return result.get('generated_text', 'I'd love to help with that!')
        else:
            return None
            
    except Exception as e:
        print(f"Hugging Face error: {e}")
        return None

def get_fallback_response(message):
    """Fallback responses when AI is unavailable"""
    fallback_responses = [
        "That's an interesting question! Based on my experience, I'd say...",
        "I appreciate you asking that. From my perspective...",
        "Great question! In my work with technology, I've found that...",
        "I'd be happy to share my thoughts on that. Personally...",
        "That's something I think about often. My view is..."
    ]
    import random
    return random.choice(fallback_responses)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/profile')
def get_profile():
    """API endpoint to get current profile (for admin)"""
    return jsonify({
        'profile': PERSONAL_PROFILE,
        'status': 'success'
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        conversation_history = data.get('history', [])
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get personalized response
        response = get_personalized_response(user_message, conversation_history)
        
        return jsonify({
            'response': response,
            'status': 'success'
        })
        
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({
            'response': "I apologize, but I'm having trouble responding right now.",
            'status': 'error'
        })

if __name__ == '__main__':
    app.run(debug=True)