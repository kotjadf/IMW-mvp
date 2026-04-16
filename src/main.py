"""
Entry point for running the IWM Goal Assistant MVP server.

Usage:
    python main.py

The server will start on http://localhost:8000
API documentation available at http://localhost:8000/docs
"""

import uvicorn
import config

if __name__ == "__main__":
    print(f"""
    ╔════════════════════════════════════════════════════════════════╗
    ║       IWM Goal Assistant MVP - FastAPI Server                 ║
    ╚════════════════════════════════════════════════════════════════╝
    
    Database: {config.DATABASE_URL}
    Host:     {config.HOST}
    Port:     {config.PORT}
    Debug:    {config.DEBUG}
    
    → API Docs:  http://{config.HOST}:{config.PORT}/docs
    → Redoc:     http://{config.HOST}:{config.PORT}/redoc
    """)
    
    uvicorn.run(
        "app:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level="info",
    )
