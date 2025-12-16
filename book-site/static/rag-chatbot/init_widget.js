// Initialize RAG Chatbot Widget HTML elements
function initializeRAGChatbot() {
    // Check if elements already exist to avoid duplicates
    if (document.getElementById('rag-chatbot')) {
        return;
    }

    // Create the chatbot container
    const chatbotDiv = document.createElement('div');
    chatbotDiv.id = 'rag-chatbot';
    chatbotDiv.innerHTML = `
        <div id="rag-chatbot-header">
            <h3>RAG Chatbot</h3>
            <button id="rag-chatbot-close">×</button>
        </div>
        <div id="rag-chatbot-messages">
            <div class="message bot-message">
                Hello! I'm your RAG Chatbot for Physical AI & Humanoid Robotics. Ask me anything about the book content.
                <div class="citation">Powered by RAG technology</div>
            </div>
        </div>
        <div id="rag-chatbot-input">
            <textarea id="rag-chatbot-textarea" placeholder="Ask a question about Physical AI & Robotics..."></textarea>
            <button id="rag-chatbot-send">➤</button>
        </div>
    `;
    document.body.appendChild(chatbotDiv);

    // Create the toggle button
    const toggleButton = document.createElement('button');
    toggleButton.id = 'rag-chatbot-toggle';
    toggleButton.textContent = '💬';
    document.body.appendChild(toggleButton);

    // Initialize the chatbot if the RAGChatbot class is available
    if (typeof window.RAGApiClient !== 'undefined' && typeof window.RAGChatbot !== 'undefined') {
        if (!window.RAGChatbotInitialized) {
            // Use the backend API URL - in production, this might need to be updated
            new window.RAGChatbot('http://localhost:8000'); // Backend API URL
            window.RAGChatbotInitialized = true;
        }
    } else {
        console.error('RAG Chatbot scripts not loaded properly');
    }
}

// Wait for DOM to be fully loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeRAGChatbot);
} else {
    // DOM is already loaded, initialize immediately
    initializeRAGChatbot();
}