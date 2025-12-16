import http.server
import socketserver
import os
import sys
from functools import partial

# Add the project root directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class CORSEnabledHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, **kwargs):
        if directory is None:
            directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontend')
        super().__init__(*args, directory=directory, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def serve_frontend(port=8080):
    print(f"Starting frontend server on port {port}")
    print(f"Serving files from: {os.path.join(os.getcwd(), 'frontend')}")
    print(f"Frontend will be available at: http://localhost:{port}/chat_widget.html")
    print(f"The frontend will connect to backend at: http://localhost:8000")

    with socketserver.TCPServer(("", port), CORSEnabledHTTPRequestHandler) as httpd:
        print(f"Server running at http://localhost:{port}/")
        httpd.serve_forever()

if __name__ == "__main__":
    serve_frontend()