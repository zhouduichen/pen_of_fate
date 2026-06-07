"""Prepare embedded Python distribution for Tauri bundling."""
import os, sys, zipfile, subprocess, json, shutil, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
FRONTEND = HERE / "frontend"
TAURI = FRONTEND / "src-tauri"
EMBED_DIR = TAURI / "embed"
PYTHON_DIR = EMBED_DIR / "python"

PYTHON_VERSION = "3.11.9"
EMBED_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"
EMBED_ZIP = EMBED_DIR / f"python-{PYTHON_VERSION}-embed-amd64.zip"


def download_embed():
    """Download embedded Python if not already present."""
    if PYTHON_DIR.exists():
        print(f"Embedded Python already exists at {PYTHON_DIR}")
        return

    EMBED_DIR.mkdir(parents=True, exist_ok=True)

    if not EMBED_ZIP.exists():
        print(f"Downloading embedded Python {PYTHON_VERSION}...")
        urllib.request.urlretrieve(EMBED_URL, EMBED_ZIP)
        print("Download complete")

    print("Extracting...")
    shutil.rmtree(PYTHON_DIR, ignore_errors=True)
    with zipfile.ZipFile(EMBED_ZIP, "r") as zf:
        zf.extractall(PYTHON_DIR)

    # Fix python._pth to include our app paths
    pth_file = PYTHON_DIR / "python._pth"
    if pth_file.exists():
        content = pth_file.read_text()
        # Remove the import site restriction
        if "#import site" in content:
            content = content.replace("#import site", "import site")
        # Add our backend path and libs
        lines = content.strip().splitlines()
        lines.append("")
        lines.append("# Pen of Fate backend paths")
        lines.append("../../backend")
        lines.append("../../backend/pen_of_fate_core")
        pth_file.write_text("\n".join(lines))
        print(f"Updated {pth_file}")

    print(f"Embedded Python ready at {PYTHON_DIR}")


def install_deps():
    """Install backend dependencies into embedded Python."""
    python_exe = PYTHON_DIR / "python.exe"
    if not python_exe.exists():
        print(f"python.exe not found at {python_exe}")
        return

    # Get pip
    print("Installing pip...")
    subprocess.run(
        [str(python_exe), "-m", "ensurepip", "--upgrade"],
        check=False,
    )

    # Install packages via pip to the embedded Python
    req_file = HERE / "backend" / "requirements.txt"
    if req_file.exists():
        print("Installing backend dependencies...")
        subprocess.run(
            [str(python_exe), "-m", "pip", "install", "--no-warn-script-location",
             "-r", str(req_file)],
            check=False,
        )

    print("Dependencies installed")


def bundle_backend():
    """Copy backend source code next to embedded Python."""
    backend_src = HERE / "backend" / "pen_of_fate_core"
    backend_target = EMBED_DIR / "backend" / "pen_of_fate_core"

    if backend_target.exists():
        shutil.rmtree(backend_target)

    shutil.copytree(backend_src, backend_target)
    print(f"Backend copied to {backend_target}")


def update_tauri_config():
    """Add embedded Python to Tauri bundle resources."""
    config_path = TAURI / "tauri.conf.json"
    if not config_path.exists():
        print(f"Tauri config not found at {config_path}")
        return

    config = json.loads(config_path.read_text())

    # Add resources for the embedded Python
    resources = [
        "embed/python/**/*",
        "embed/backend/**/*",
    ]

    config["bundle"]["resources"] = resources
    config_path.write_text(json.dumps(config, indent=2))
    print("Updated Tauri config with embedded Python resources")


if __name__ == "__main__":
    download_embed()
    install_deps()
    bundle_backend()
    update_tauri_config()
    print("\nAll done! Embedded Python is ready for Tauri bundling.")
