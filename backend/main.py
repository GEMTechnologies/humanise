from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
# from api.routes import router as api_router  # Disabled - conflicts with main endpoint

from pydantic import BaseModel
from core.humanizer import AIHumanizer

app = FastAPI(title="AI Humanizer API", version="0.1.0")

# Setup Humanizer
humanizer = AIHumanizer()

class HumanizeRequest(BaseModel):
    text: str
    mode: str = "Basic"

# CORS setup to allow frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.include_router(api_router, prefix="/api")  # Disabled - using main endpoint instead

@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Humanizer Backend is running"}

@app.post("/api/humanize")
async def humanize_endpoint(request: HumanizeRequest):
    """Generate single humanized variant"""
    import time
    start_time = time.time()
    
    print(f"\n{'='*60}")
    print(f"📥 Received request:")
    print(f"   Mode: {request.mode}")
    print(f"   Text length: {len(request.text)} chars")
    print(f"   First 50 chars: {request.text[:50]}...")
    
    try:
        result = humanizer.humanize(request.text, request.mode)
        elapsed = time.time() - start_time
        
        print(f"✅ Response ready:")
        print(f"   Processing time: {elapsed:.2f}s")
        print(f"   Output length: {len(result)} chars")
        print(f"{'='*60}\n")
        
        return {"humanized_text": result}
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"{'='*60}\n")
        return {"humanized_text": f"[Error] {str(e)}"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
