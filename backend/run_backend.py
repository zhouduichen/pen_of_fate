"""Standalone backend entry point for PyInstaller."""
import os, sys

# Add the backend package to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    uvicorn.run(
        "pen_of_fate_core.main:app",
        host="127.0.0.1",
        port=port,
        log_level="info",
    )
