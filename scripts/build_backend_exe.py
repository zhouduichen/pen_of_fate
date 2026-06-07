"""Build backend into standalone executable with PyInstaller."""
import os, sys, shutil, subprocess
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
BACKEND = ROOT / "backend"
DIST_DIR = BACKEND / "dist"
SPEC_FILE = BACKEND / "pen-of-fate-backend.spec"

# Clean previous build
for d in [BACKEND / "build", DIST_DIR]:
    if d.exists():
        shutil.rmtree(d)

# Create a main entry point for PyInstaller
MAIN_FILE = BACKEND / "run_backend.py"
MAIN_FILE.write_text("""\
\"\"\"Standalone backend entry point for PyInstaller.\"\"\"
import os, sys

# Add the backend package to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    uvicorn.run(
        "pen_of_fate_core.main:app",
        host="127.0.0.1",
        port=port,
        log_level="info",
    )
""")

# Run PyInstaller
print("Building backend executable with PyInstaller...")
result = subprocess.run([
    sys.executable, "-m", "PyInstaller",
    "--onefile",
    "--name", "pen-of-fate-backend",
    "--distpath", str(DIST_DIR),
    "--workpath", str(BACKEND / "build"),
    "--specpath", str(BACKEND),
    "--add-data", f"{BACKEND / 'pen_of_fate_core'}{os.pathsep}pen_of_fate_core",
    str(MAIN_FILE),
], cwd=str(BACKEND), capture_output=True, text=True)

print(result.stdout)
if result.returncode != 0:
    print("STDERR:", result.stderr)
    sys.exit(1)

# Check result
exe_path = DIST_DIR / "pen-of-fate-backend.exe"
if exe_path.exists():
    size_mb = exe_path.stat().st_size / (1024 * 1024)
    print(f"\nBackend executable built: {exe_path} ({size_mb:.1f} MB)")
else:
    print(f"\nBuild failed: {exe_path} not found")
    sys.exit(1)

# Copy to Tauri resources
tauri_resources = ROOT / "frontend" / "src-tauri" / "resources"
tauri_resources.mkdir(parents=True, exist_ok=True)
shutil.copy2(exe_path, tauri_resources / "pen-of-fate-backend.exe")
print(f"Copied to Tauri resources: {tauri_resources / 'pen-of-fate-backend.exe'}")
