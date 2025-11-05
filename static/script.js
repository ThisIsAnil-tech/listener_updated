class ConversationApp {
    constructor() {
        this.conversationHistory = [];
        this.initializeElements();
        this.initializeEventListeners();
    }

    initializeElements() {
        this.chatMessages = document.getElementById('chat-messages');
        this.userInput = document.getElementById('user-input');
        this.sendBtn = document.getElementById('send-btn');
        this.clearBtn = document.getElementById('clear-btn');
        this.profileBtn = document.getElementById('profile-btn');
        this.status = document.getElementById('status');
        this.modal = document.getElementById('profile-modal');
        this.closeBtn = document.querySelector('.close');
        this.profileInfo = document.getElementById('profile-info');
    }

    initializeEventListeners() {
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        this.clearBtn.addEventListener('click', () => this.clearChat());
        this.profileBtn.addEventListener('click', () => this.showProfile());
        this.closeBtn.addEventListener('click', () => this.closeModal());
        
        // Close modal when clicking outside
        window.addEventListener('click', (e) => {
            if (e.target === this.modal) {
                this.closeModal();
            }
        });
    }

    async sendMessage() {
        const message = this.userInput.value.trim();
        if (!message) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        this.userInput.value = '';
        this.updateStatus('Thinking...');

        try {
            const response = await this.getAIResponse(message);
            this.addMessage(response, 'bot');
            this.updateStatus('Ready to chat!');
        } catch (error) {
            console.error('Error:', error);
            this.addMessage('Sorry, I encountered an error. Please try again.', 'bot');
            this.updateStatus('Error occurred');
        }
    }

    async getAIResponse(message) {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                history: this.conversationHistory
            })
        });

        const data = await response.json();
        
        if (data.status === 'success') {
            // Update conversation history
            this.conversationHistory.push(
                { role: 'user', content: message },
                { role: 'assistant', content: data.response }
            );
            
            // Keep only last 10 messages to manage context size
            if (this.conversationHistory.length > 10) {
                this.conversationHistory = this.conversationHistory.slice(-10);
            }
            
            return data.response;
        } else {
            throw new Error('API error');
        }
    }

    addMessage(content, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;
        
        messageDiv.appendChild(contentDiv);
        this.chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        
        // Add typing indicator for bot messages
        if (sender === 'user') {
            this.showTypingIndicator();
        }
    }

    showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message';
        typingDiv.id = 'typing-indicator';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content typing';
        contentDiv.textContent = 'Thinking';
        
        typingDiv.appendChild(contentDiv);
        this.chatMessages.appendChild(typingDiv);
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    removeTypingIndicator() {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    async showProfile() {
        try {
            const response = await fetch('/api/profile');
            const data = await response.json();
            
            if (data.status === 'success') {
                this.displayProfileInfo(data.profile);
                this.modal.style.display = 'block';
            }
        } catch (error) {
            console.error('Error fetching profile:', error);
        }
    }

    displayProfileInfo(profile) {
        this.profileInfo.innerHTML = `
            <div class="profile-item">
                <strong>Name:</strong> ${profile.name}
            </div>
            <div class="profile-item">
                <strong>Profession:</strong> ${profile.profession}
            </div>
            <div class="profile-item">
                <strong>Interests:</strong> ${profile.interests.join(', ')}
            </div>
            <div class="profile-item">
                <strong>Personality:</strong> ${profile.personality}
            </div>
            <div class="profile-item">
                <strong>Response Style:</strong> ${profile.response_style}
            </div>
        `;
    }

    closeModal() {
        this.modal.style.display = 'none';
    }

    clearChat() {
        this.chatMessages.innerHTML = `
            <div class="message bot-message">
                <div class="message-content">
                    👋 Hi there! I'm Anil, your AI assistant. I can help answer questions, 
                    have conversations, or share insights from my experience as a software developer. 
                    What would you like to talk about?
                </div>
            </div>
        `;
        this.conversationHistory = [];
        this.updateStatus('Chat cleared!');
    }

    updateStatus(message) {
        this.status.textContent = message;
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ConversationApp();
});