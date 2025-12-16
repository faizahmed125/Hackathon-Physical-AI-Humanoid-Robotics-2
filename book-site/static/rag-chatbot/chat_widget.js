// RAG Chatbot Widget JavaScript
// Import or reference the API client
// Note: In a real implementation, you'd use ES6 imports or script tags to include api_client.js

class RAGChatbot {
    constructor(apiUrl = 'http://localhost:8000') {
        this.isOpen = false;
        this.selectedText = '';
        this.apiClient = new RAGApiClient(apiUrl);

        this.initializeElements();
        this.bindEvents();
    }

    initializeElements() {
        this.toggleButton = document.getElementById('rag-chatbot-toggle');
        this.chatContainer = document.getElementById('rag-chatbot');
        this.closeButton = document.getElementById('rag-chatbot-close');
        this.messagesContainer = document.getElementById('rag-chatbot-messages');
        this.textarea = document.getElementById('rag-chatbot-textarea');
        this.sendButton = document.getElementById('rag-chatbot-send');
    }

    bindEvents() {
        // Toggle chatbot visibility
        this.toggleButton.addEventListener('click', () => {
            this.toggleChatbot();
        });

        // Close chatbot
        this.closeButton.addEventListener('click', () => {
            this.closeChatbot();
        });

        // Send message on button click
        this.sendButton.addEventListener('click', () => {
            this.sendMessage();
        });

        // Send message on Enter (without Shift)
        this.textarea.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Enable text selection capture
        this.enableTextSelectionCapture();
    }

    toggleChatbot() {
        if (this.isOpen) {
            this.closeChatbot();
        } else {
            this.openChatbot();
        }
    }

    openChatbot() {
        this.chatContainer.style.display = 'flex';
        this.toggleButton.style.display = 'none';
        this.isOpen = true;
        this.textarea.focus();
    }

    closeChatbot() {
        this.chatContainer.style.display = 'none';
        this.toggleButton.style.display = 'flex';
        this.isOpen = false;
    }

    async sendMessage() {
        const message = this.textarea.value.trim();
        if (!message) return;

        // Add user message to chat
        this.addMessage(message, 'user');
        this.textarea.value = '';

        // Show loading indicator
        const loadingMsg = this.addLoadingMessage();

        try {
            // Use the API client to send the query
            const data = await this.apiClient.queryBook(message, this.selectedText);

            // Remove loading indicator
            this.removeMessage(loadingMsg);

            // Add bot response to chat
            this.addMessage(data.answer, 'bot', data.citation);
        } catch (error) {
            // Remove loading indicator
            this.removeMessage(loadingMsg);

            // Add error message
            this.addMessage(`Sorry, I encountered an error: ${error.message}`, 'bot');
        }
    }

    addMessage(text, sender, citation = null) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        messageDiv.classList.add(sender === 'user' ? 'user-message' : 'bot-message');

        messageDiv.innerHTML = text;

        if (citation) {
            const citationDiv = document.createElement('div');
            citationDiv.classList.add('citation');
            citationDiv.textContent = citation;
            messageDiv.appendChild(citationDiv);
        }

        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
        return messageDiv;
    }

    addLoadingMessage() {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', 'bot-message');
        messageDiv.innerHTML = '<div class="loading"></div> Thinking...';

        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
        return messageDiv;
    }

    removeMessage(messageElement) {
        if (messageElement && messageElement.parentNode === this.messagesContainer) {
            this.messagesContainer.removeChild(messageElement);
        }
    }

    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    enableTextSelectionCapture() {
        document.addEventListener('mouseup', () => {
            const selectedText = window.getSelection().toString().trim();
            if (selectedText) {
                this.selectedText = selectedText;
                console.log('Text selected for RAG:', selectedText);

                // Optionally show a visual indicator that text has been selected
                this.showSelectionIndicator();
            }
        });
    }

    showSelectionIndicator() {
        // Create a temporary indicator that text has been selected
        const indicator = document.createElement('div');
        indicator.textContent = '✓ Text selected for RAG';
        indicator.style.position = 'fixed';
        indicator.style.top = '10px';
        indicator.style.right = '10px';
        indicator.style.backgroundColor = '#4f46e5';
        indicator.style.color = 'white';
        indicator.style.padding = '5px 10px';
        indicator.style.borderRadius = '4px';
        indicator.style.zIndex = '99999';
        indicator.style.fontSize = '14px';

        document.body.appendChild(indicator);

        // Remove the indicator after 3 seconds
        setTimeout(() => {
            if (indicator.parentNode) {
                document.body.removeChild(indicator);
            }
        }, 3000);
    }
}

// The chatbot will be initialized by the init_widget.js script
// when both the HTML elements and scripts are ready
// This prevents duplicate initialization