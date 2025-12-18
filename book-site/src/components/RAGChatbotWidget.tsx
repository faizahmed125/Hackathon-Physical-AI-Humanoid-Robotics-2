import React, { useEffect } from 'react';

const RAGChatbotWidget = () => {
  useEffect(() => {
    // Load the API client script
    const apiClientScript = document.createElement('script');
    apiClientScript.src = '/rag-chatbot/api_client.js';
    apiClientScript.async = false; // Load before chat widget
    document.head.appendChild(apiClientScript);

    // Load the chat widget script after API client is loaded
    apiClientScript.onload = () => {
      const chatWidgetScript = document.createElement('script');
      chatWidgetScript.src = '/rag-chatbot/chat_widget.js';
      chatWidgetScript.async = false;
      document.head.appendChild(chatWidgetScript);

      chatWidgetScript.onload = () => {
        // Load the init widget script after chat widget is loaded
        const initScript = document.createElement('script');
        initScript.src = '/rag-chatbot/init_widget.js';
        initScript.async = false;
        document.head.appendChild(initScript);
      };
    };

    // Add styles for the chat widget
    const style = document.createElement('style');
    style.textContent = `
      #rag-chatbot {
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 350px;
        height: 500px;
        border: 1px solid #ccc;
        border-radius: 10px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        display: none;
        flex-direction: column;
        background: white;
        z-index: 10000;
        font-family: Arial, sans-serif;
      }

      #rag-chatbot-header {
        background: #4f46e5;
        color: white;
        padding: 15px;
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      #rag-chatbot-header h3 {
        margin: 0;
        font-size: 16px;
      }

      #rag-chatbot-close {
        background: none;
        border: none;
        color: white;
        font-size: 18px;
        cursor: pointer;
      }

      #rag-chatbot-messages {
        flex: 1;
        padding: 15px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }

      .message {
        max-width: 80%;
        padding: 10px 15px;
        border-radius: 18px;
        margin-bottom: 10px;
      }

      .user-message {
        align-self: flex-end;
        background-color: #4f46e5;
        color: white;
      }

      .bot-message {
        align-self: flex-start;
        background-color: #f0f0f0;
        color: #333;
      }

      #rag-chatbot-input {
        display: flex;
        padding: 15px;
        border-top: 1px solid #eee;
      }

      #rag-chatbot-input textarea {
        flex: 1;
        padding: 10px;
        border: 1px solid #ddd;
        border-radius: 18px;
        resize: none;
        height: 40px;
      }

      #rag-chatbot-send {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        margin-left: 10px;
        cursor: pointer;
      }

      #rag-chatbot-toggle {
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: #4f46e5;
        color: white;
        border: none;
        font-size: 24px;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 9999;
        display: flex;
        justify-content: center;
        align-items: center;
      }

      /* Responsive design */
      @media (max-width: 768px) {
        #rag-chatbot {
          width: 300px;
          height: 400px;
          bottom: 10px;
          right: 10px;
        }

        #rag-chatbot-header h3 {
          font-size: 14px;
        }

        .message {
          max-width: 90%;
          font-size: 14px;
        }

        #rag-chatbot-textarea {
          font-size: 14px;
        }
      }

      @media (max-width: 480px) {
        #rag-chatbot {
          width: calc(100% - 20px);
          height: 50vh;
          bottom: 10px;
          right: 10px;
          left: 10px;
        }

        #rag-chatbot-toggle {
          width: 50px;
          height: 50px;
          font-size: 20px;
        }
      }

      .citation {
        font-size: 12px;
        color: #6b7280;
        margin-top: 5px;
      }

      .loading {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(0,0,0,.1);
        border-radius: 50%;
        border-top-color: #4f46e5;
        animation: spin 1s ease-in-out infinite;
      }

      @keyframes spin {
        to { transform: rotate(360deg); }
      }
    `;
    document.head.appendChild(style);

    // Create the chatbot HTML elements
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

    // Cleanup function
    return () => {
      const existingChatbot = document.getElementById('rag-chatbot');
      const existingToggle = document.getElementById('rag-chatbot-toggle');
      const existingStyle = document.querySelector('style');

      if (existingChatbot) existingChatbot.remove();
      if (existingToggle) existingToggle.remove();
      if (existingStyle) existingStyle.remove();

      // Remove scripts
      const scripts = document.querySelectorAll('script[src*="rag-chatbot"]');
      scripts.forEach(script => script.remove());
    };
  }, []);

  return null; // This component doesn't render anything itself, it just adds the chat widget to the DOM
};

export default RAGChatbotWidget;