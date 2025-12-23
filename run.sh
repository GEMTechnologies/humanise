#!/bin/bash

echo "🚀 Launching AI Humanizer Services..."

# Check for gnome-terminal (Standard Ubuntu/Debian)
if command -v gnome-terminal &> /dev/null; then
    echo "Opening Backend in new tab..."
    gnome-terminal --tab --title="AI Backend" -- bash -c "cd backend && ./start.sh; exec bash"
    
    echo "Opening Frontend in new tab..."
    gnome-terminal --tab --title="AI Frontend" -- bash -c "cd frontend && npm run dev; exec bash"
    
    echo "✅ Services launched in separate tabs!"
    exit 0
fi

# Fallback for other terminals
if command -v x-terminal-emulator &> /dev/null; then
    x-terminal-emulator -e "bash -c 'cd backend && ./start.sh; exec bash'" &
    x-terminal-emulator -e "bash -c 'cd frontend && npm run dev; exec bash'" &
    echo "✅ Services launched in separate windows!"
    exit 0
fi

echo "⚠️ Could not auto-launch terminals."
echo "Please run manually in two separate tabs:"
echo "  Tab 1: cd backend && ./start.sh"
echo "  Tab 2: cd frontend && npm run dev"
