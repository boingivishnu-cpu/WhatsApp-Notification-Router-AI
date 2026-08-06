import uvicorn
try:
    from backend.config import HOST, PORT
except ImportError:
    HOST = "127.0.0.1"
    PORT = 8000

if __name__ == "__main__":
    print(f"Starting WhatsApp Notification Router on http://{HOST}:{PORT}")
    uvicorn.run("backend.app:app", host=HOST, port=PORT, reload=True)
