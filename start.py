#!/usr/bin/env python
"""
🚀 AI HUMANIZER STARTUP SCRIPT
Start all services with one command: python start.py

Services Started:
  1. Redis (optional caching) - localhost:6379
  2. FastAPI Backend - http://localhost:8000
  3. Next.js Frontend - http://localhost:3000

Works on: Windows, macOS, Linux
"""

import os
import sys
import subprocess
import time
import platform
import webbrowser
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

REPO_ROOT = Path(__file__).parent
BACKEND_DIR = REPO_ROOT / "backend"
FRONTEND_DIR = REPO_ROOT / "frontend"

IS_WINDOWS = platform.system() == "Windows"
IS_MACOS = platform.system() == "Darwin"
IS_LINUX = platform.system() == "Linux"

# Colors for output (Windows-safe)
if IS_WINDOWS:
    RESET = ""
    GREEN = ""
    YELLOW = ""
    RED = ""
    BLUE = ""
else:
    RESET = "\033[0m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"

# ============================================================================
# UTILITIES
# ============================================================================

def print_header(text):
    """Print a formatted header"""
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}{text.center(70)}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")

def print_success(text):
    """Print success message"""
    print(f"{GREEN}✓{RESET} {text}")

def print_warning(text):
    """Print warning message"""
    print(f"{YELLOW}⚠{RESET} {text}")

def print_error(text):
    """Print error message"""
    print(f"{RED}✗{RESET} {text}")

def print_info(text):
    """Print info message"""
    print(f"{BLUE}ℹ{RESET} {text}")

# ============================================================================
# PRE-FLIGHT CHECKS
# ============================================================================

def check_python_version():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print_error(f"Python 3.8+ required, you have {sys.version_info.major}.{sys.version_info.minor}")
        return False
    print_success(f"Python {sys.version_info.major}.{sys.version_info.minor}")
    return True

def check_directory_structure():
    """Check if directories exist"""
    if not BACKEND_DIR.exists():
        print_error(f"Backend directory not found: {BACKEND_DIR}")
        return False
    if not FRONTEND_DIR.exists():
        print_error(f"Frontend directory not found: {FRONTEND_DIR}")
        return False
    
    print_success("Directory structure verified")
    return True

def check_dependencies():
    """Check if required Python packages are installed"""
    required = ["fastapi", "uvicorn", "aiohttp"]
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print_warning(f"Missing Python packages: {', '.join(missing)}")
        print_info("Run: cd backend && pip install -r requirements.txt")
        return False
    
    print_success("Python dependencies installed")
    return True

def check_env_file():
    """Check if .env file exists"""
    env_file = BACKEND_DIR / ".env"
    if not env_file.exists():
        print_warning("Backend .env file not found")
        print_info("Create it with: DEEPSEEK_API_KEY=sk-...")
        return False
    
    print_success(".env file found")
    return True

def check_redis_available():
    """Check if Redis is available (Docker)"""
    if IS_WINDOWS:
        # Try to check if Docker is available
        try:
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                timeout=2
            )
            if result.returncode == 0:
                print_success("Docker available")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
    
    print_warning("Docker/Redis not detected (caching disabled)")
    return False

# ============================================================================
# SERVICE STARTUP
# ============================================================================

def check_windows_terminal():
    """Check if Windows Terminal is available"""
    if not IS_WINDOWS:
        return False
    
    try:
        result = subprocess.run(
            ["where", "wt"],
            capture_output=True,
            timeout=2
        )
        return result.returncode == 0
    except Exception:
        return False

def start_services_in_tabs():
    """Start all services in Windows Terminal tabs"""
    print_info("Starting services in Windows Terminal tabs...")
    
    try:
        # Use Windows Terminal to open two tabs with the services
        # This approach: start wt with explicit commands
        
        # Create a simple batch file for each service and launch via wt
        backend_batch = REPO_ROOT / "run_backend.bat"
        frontend_batch = REPO_ROOT / "run_frontend.bat"
        
        # Write temporary batch files
        backend_batch.write_text(f'@echo off\ncd /d "{BACKEND_DIR}"\npython main.py\npause\n')
        frontend_batch.write_text(f'@echo off\ncd /d "{FRONTEND_DIR}"\nnpm run dev\npause\n')
        
        # Launch in Windows Terminal tabs
        subprocess.Popen(
            f'wt -p "Command Prompt" "{backend_batch}" ; new-tab -p "Command Prompt" "{frontend_batch}"',
            shell=True
        )
        
        return True
    except Exception as e:
        print_warning(f"Failed to start in tabs: {e}")
        return False

def start_redis():
    """Start Redis in Docker"""
    print_info("Checking Redis container...")
    
    if IS_WINDOWS:
        # Check if Redis container is already running
        try:
            result = subprocess.run(
                ["docker", "ps", "-q", "-f", "name=redis-humanizer"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.stdout.strip():
                print_success("Redis already running")
                return True
        except Exception:
            pass
        
        # Try to start Redis
        try:
            print_info("Starting Redis container...")
            subprocess.Popen(
                [
                    "docker", "run", "-d",
                    "-p", "6379:6379",
                    "--name", "redis-humanizer",
                    "redis:latest"
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(2)
            print_success("Redis started")
            return True
        except Exception as e:
            print_warning(f"Could not start Redis: {e}")
            print_info("Set REDIS_ENABLED = False in backend/config.py")
            return False
    
    return False

def start_backend():
    """Start FastAPI backend"""
    print_info("Starting FastAPI backend...")
    
    if IS_WINDOWS:
        # Windows: Use subprocess with shell
        process = subprocess.Popen(
            "python main.py",
            cwd=str(BACKEND_DIR),
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
    else:
        # Unix: Direct execution
        process = subprocess.Popen(
            ["python", "main.py"],
            cwd=str(BACKEND_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
    
    # Wait for backend to start
    time.sleep(4)
    
    if process.poll() is not None:
        print_error("Backend failed to start")
        return None
    
    print_success("Backend started (http://localhost:8000)")
    return process

def start_frontend():
    """Start Next.js frontend"""
    print_info("Starting Next.js frontend...")
    
    if IS_WINDOWS:
        # Windows: Check if node_modules exists
        if not (FRONTEND_DIR / "node_modules").exists():
            print_info("Installing npm dependencies...")
            subprocess.run(
                "npm install",
                cwd=str(FRONTEND_DIR),
                shell=True,
                capture_output=True
            )
        
        # Start frontend
        process = subprocess.Popen(
            "npm run dev",
            cwd=str(FRONTEND_DIR),
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
    else:
        # Unix
        if not (FRONTEND_DIR / "node_modules").exists():
            print_info("Installing npm dependencies...")
            subprocess.run(
                ["npm", "install"],
                cwd=str(FRONTEND_DIR),
                capture_output=True
            )
        
        process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=str(FRONTEND_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
    
    # Wait for frontend to start
    time.sleep(3)
    
    if process.poll() is not None:
        print_error("Frontend failed to start")
        return None
    
    print_success("Frontend started (http://localhost:3000)")
    return process

# ============================================================================
# MAIN STARTUP
# ============================================================================

def main():
    """Main startup function"""
    
    print_header("🚀 AI HUMANIZER STARTUP")
    
    print_info("Running pre-flight checks...")
    print()
    
    # Checks
    if not check_python_version():
        return 1
    
    if not check_directory_structure():
        return 1
    
    if not check_dependencies():
        print_warning("Skipping dependency check (install manually if needed)")
    
    if not check_env_file():
        print_warning("Continue anyway? (Ctrl+C to cancel)")
        try:
            time.sleep(2)
        except KeyboardInterrupt:
            print_error("Startup cancelled")
            return 1
    
    redis_available = check_redis_available()
    
    print()
    
    # Check for Windows Terminal on Windows
    use_tabs = False
    if IS_WINDOWS:
        if check_windows_terminal():
            print_success("Windows Terminal detected")
            use_tabs = True
        else:
            print_info("Windows Terminal not available (use 'wt' command to install)")
    
    print()
    print_header("STARTING SERVICES")
    
    # If Windows Terminal available, use tabs
    if use_tabs:
        if start_services_in_tabs():
            print()
            print_header("✅ SERVICES RUNNING IN TABS")
            print()
            print(f"  {GREEN}✓{RESET} Backend tab    → http://localhost:8000")
            print(f"  {GREEN}✓{RESET} Frontend tab   → http://localhost:3000")
            if redis_available:
                print(f"  {GREEN}✓{RESET} Redis Cache    → localhost:6379")
            else:
                print(f"  {YELLOW}⚠{RESET} Redis Cache    → Disabled")
            print()
            
            print_info("Opening browser...")
            try:
                webbrowser.open("http://localhost:3000")
            except Exception:
                print_info("Please open http://localhost:3000 in your browser")
            
            print()
            print(f"{BLUE}Services are running in Windows Terminal tabs{RESET}")
            print()
            
            # Keep this process alive
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print_info("Startup script closing (services will continue running)")
                return 0
        else:
            print_warning("Falling back to regular startup...")
            use_tabs = False
    
    # Regular (non-tab) startup
    if not use_tabs:
        processes = []
        
        # Start Redis (optional)
        if redis_available:
            if not start_redis():
                print_warning("Redis will be skipped (caching disabled)")
            print()
        else:
            print_warning("Redis will be skipped (Docker required for Redis on Windows)")
            print()
        
        # Start Backend
        backend_process = start_backend()
        if not backend_process:
            print_error("Failed to start backend. Check backend/.env for DEEPSEEK_API_KEY")
            return 1
        processes.append(backend_process)
        print()
        
        # Start Frontend
        frontend_process = start_frontend()
        if not frontend_process:
            print_error("Failed to start frontend")
            # Backend is still running, don't exit yet
        else:
            processes.append(frontend_process)
        print()
        
        # Summary
        print_header("✅ SERVICES RUNNING")
        print()
        print(f"  {GREEN}✓{RESET} FastAPI Backend    → http://localhost:8000")
        print(f"  {GREEN}✓{RESET} Next.js Frontend   → http://localhost:3000")
        if redis_available:
            print(f"  {GREEN}✓{RESET} Redis Cache        → localhost:6379")
        else:
            print(f"  {YELLOW}⚠{RESET} Redis Cache        → Disabled")
        print()
        
        # Open browser
        print_info("Opening browser...")
        try:
            webbrowser.open("http://localhost:3000")
        except Exception:
            print_info("Please open http://localhost:3000 in your browser")
        
        print()
        print(f"{BLUE}Press Ctrl+C to stop all services{RESET}")
        print()
        
        # Wait for processes
        try:
            while True:
                # Check if processes are still running
                for p in processes:
                    if p and p.poll() is not None:
                        print_error("A service has stopped")
                        return 1
                time.sleep(1)
        
        except KeyboardInterrupt:
            print()
            print_info("Shutting down...")
            
            for p in processes:
                if p:
                    try:
                        p.terminate()
                        p.wait(timeout=5)
                    except Exception:
                        p.kill()
            
            print_success("All services stopped")
            return 0

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
