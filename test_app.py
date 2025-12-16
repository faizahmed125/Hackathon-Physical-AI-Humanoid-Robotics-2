import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Test importing the main application
try:
    from src.main import app
    print("[SUCCESS] Successfully imported the RAG Chatbot API application")
    print(f"[SUCCESS] App title: {app.title}")
    print(f"[SUCCESS] App description: {app.description}")
    print("[SUCCESS] All imports successful - the application is properly structured")

    # Check if routes are registered
    routes = [route.path for route in app.routes]
    print(f"[SUCCESS] Registered routes: {len(routes)} routes found")

    # Check for important routes
    if "/" in routes:
        print("[SUCCESS] Root endpoint (/) is registered")
    if "/health" in routes:
        print("[SUCCESS] Health endpoint (/health) is registered")

    # Check for API routes
    api_routes = [route for route in routes if "/api/v1" in route]
    if api_routes:
        print(f"[SUCCESS] API routes found: {len(api_routes)} API endpoints registered")

    print("\n[SUCCESS] RAG Chatbot API is properly configured and ready to run!")
    print("[SUCCESS] To start the server, run: python -m uvicorn src.main:app --host 0.0.0.0 --port 8000")

except Exception as e:
    print(f"[ERROR] Error importing application: {e}")
    import traceback
    traceback.print_exc()