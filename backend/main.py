from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import asyncio

# from api.routes import router as api_router  # Disabled - conflicts with main endpoint

from pydantic import BaseModel
from core.humanizer import AIHumanizer
from core.cache import cache_manager
import sys
import traceback

print("[STARTUP] Starting FastAPI app initialization...", file=sys.stderr)

app = FastAPI(title="AI Humanizer API", version="0.1.0")

# FORCE RELOAD TRIGGER: Log startup to ensure new code is running (Temps Update)
@app.on_event("startup")
async def startup_event():
    print("🚀 " + "="*50, file=sys.stderr)
    print("🚀 RULE-BASED THESIS MODE ACTIVE - NO AI FOR ACADEMIC", file=sys.stderr)
    print("🚀 " + "="*50, file=sys.stderr)

# Setup Humanizer
print("[STARTUP] Initializing AIHumanizer...", file=sys.stderr)
try:
    humanizer = AIHumanizer()
    print("[STARTUP] ✅ AIHumanizer initialized successfully", file=sys.stderr)
except Exception as e:
    print(f"[STARTUP] ❌ Failed to initialize AIHumanizer: {e}", file=sys.stderr)
    traceback.print_exc(file=sys.stderr)
    raise

class HumanizeRequest(BaseModel):
    text: str
    mode: str = "Basic"
    tone: str = "neutral"  # academic|professional|casual|neutral
    academic: bool = False  # Use ultra-conservative thesis-appropriate mode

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
    print(f"   Tone: {request.tone}")
    if request.academic:
        print(f"   🎓 ACADEMIC THESIS MODE (0% detection + high quality)")
    print(f"   Text length: {len(request.text)} chars")
    print(f"   First 50 chars: {request.text[:50]}...")
    
    try:
        print(f"[DEBUG] About to call humanizer.humanize()")
        result = await humanizer.humanize(request.text, request.mode, tone=request.tone, academic=request.academic)
        print(f"[DEBUG] humanizer.humanize() returned successfully")
        elapsed = time.time() - start_time
        
        print(f"✅ Response ready:")
        print(f"   Processing time: {elapsed:.2f}s")
        print(f"   Output length: {len(result)} chars")
        print(f"   First 200 chars of OUTPUT: {result[:200]}...")
        print(f"{'='*60}\n")
        
        return {"humanized_text": result}
    except asyncio.CancelledError:
        print(f"[DEBUG] Task was cancelled")
        raise
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"❌ Error after {elapsed:.2f}s: {type(e).__name__}: {e}")
        traceback.print_exc(file=sys.stderr)
        print(f"{'='*60}\n")
        return {"humanized_text": f"[Error] {str(e)}"}

@app.get("/health")
def health_check():
    """Health check including cache status"""
    print("[DEBUG] Health check called")
    return {
        "status": "healthy",
        "message": "Backend is running"
    }

@app.get("/cache/stats")
def cache_stats():
    """Get cache statistics"""
    return {
        "enabled": cache_manager.enabled,
        "statistics": cache_manager.stats()
    }

@app.post("/cache/clear")
def cache_clear(pattern: str = "*"):
    """Clear cache by pattern"""
    deleted = cache_manager.clear(pattern)
    return {
        "cleared": deleted,
        "pattern": pattern
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
