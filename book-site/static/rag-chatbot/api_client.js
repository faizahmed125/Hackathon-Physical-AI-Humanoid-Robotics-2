// API Client for RAG Chatbot

class RAGApiClient {
    constructor(apiUrl = 'http://localhost:8000') {
        this.apiUrl = apiUrl;
    }

    async queryBook(query, selectedText = '', bookId = null, maxResults = 5) {
        const payload = {
            query: query,
            selected_text: selectedText,
            book_id: bookId,
            max_results: maxResults
        };

        try {
            const response = await fetch(`${this.apiUrl}/api/v1/query`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error(`API request failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    async indexBook(file, title = null, author = null) {
        const formData = new FormData();
        formData.append('file', file);

        if (title) formData.append('title', title);
        if (author) formData.append('author', author);

        try {
            const response = await fetch(`${this.apiUrl}/api/v1/index`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`Indexing request failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Book indexing failed:', error);
            throw error;
        }
    }

    async getBookIndexStatus(bookId) {
        try {
            const response = await fetch(`${this.apiUrl}/api/v1/index-status/${bookId}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error(`Status request failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Getting book index status failed:', error);
            throw error;
        }
    }

    async checkHealth() {
        try {
            const response = await fetch(`${this.apiUrl}/health`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error(`Health check failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Health check failed:', error);
            throw error;
        }
    }
}