// Initialize RAG Chatbot Widget HTML elements
function initializeRAGChatbot() {
    // Wait a bit to ensure all elements are created by React component
    setTimeout(() => {
        // Check if elements already exist to avoid duplicates
        // In Docusaurus with React component, the elements may already be created
        if (document.getElementById('rag-chatbot') && document.getElementById('rag-chatbot-toggle')) {
            // Elements exist, just initialize the chatbot functionality
            if (typeof window.RAGApiClient !== 'undefined' && typeof window.RAGChatbot !== 'undefined') {
                if (!window.RAGChatbotInitialized) {
                    new window.RAGChatbot('http://localhost:8001'); // Backend API URL
                    window.RAGChatbotInitialized = true;
                    console.log('RAG Chatbot initialized successfully');
                }
            } else {
                console.error('RAG Chatbot classes not loaded properly');
            }
        } else {
            console.warn('RAG Chatbot elements not found - they should be created by React component');
        }
    }, 500); // Delay to ensure React has time to create elements
}

// Wait for DOM to be fully loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeRAGChatbot);
} else {
    // DOM is already loaded, initialize after a short delay to ensure React components are mounted
    setTimeout(initializeRAGChatbot, 300);
}