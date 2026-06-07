"""ComfyUI 进程管理器 — 后端启动时自动拉起 ComfyUI。

行为：
1. 检查 http://127.0.0.1:8188/ 是否可连
2. 不可连时从 COMFYUI_ROOT 启动 ComfyUI 子进程
3. 轮询等待 ComfyUI 就绪（最多 120 秒）
4. 后端关闭时杀掉 ComfyUI 进程
"""
from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

logger = logging.getLogger("pen_of_fate.comfyui_manager")

COMFYUI_API_URL = os.environ.get("COMFYUI_API_URL", "http://127.0.0.1:8188").rstrip("/")
COMFYUI_ROOT = os.environ.get("COMFYUI_ROOT", r"D:\ComfyUI")
COMFYUI_PYTHON = os.environ.get("COMFYUI_PYTHON", "")
COMFYUI_EXTRA_ARGS = os.environ.get("COMFYUI_EXTRA_ARGS", "")
START_TIMEOUT = int(os.environ.get("COMFYUI_START_TIMEOUT", "120"))


class ComfyUIManager:
    """管理 ComfyUI 进程的生命周期。"""

    def __init__(self) -> None:
        self._process: subprocess.Popen[str] | None = None
        self._started: bool = False

    @property
    def is_running(self) -> bool:
        return self._check_health()

    @property
    def was_started_by_us(self) -> bool:
        return self._started

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def ensure_running(self) -> str:
        """检查 ComfyUI 状态，如未运行则尝试启动。

        Returns:
            状态消息："already_running" / "started" / "not_found" / "timeout" / "error:..."
        """
        if self._check_health():
            logger.info("comfyui_already_running", extra={"url": COMFYUI_API_URL})
            return "already_running"

        root = Path(COMFYUI_ROOT)
        main_py = root / "main.py"
        if not main_py.is_file():
            msg = f"ComfyUI not found: {main_py} (set COMFYUI_ROOT)"
            logger.warning("comfyui_not_found", extra={"root": COMFYUI_ROOT})
            return "not_found"

        try:
            return self._launch(main_py)
        except Exception as exc:
            logger.error("comfyui_launch_failed", extra={"error": str(exc)})
            return f"error:{exc}"

    def shutdown(self) -> None:
        """关闭由本管理器启动的 ComfyUI 进程。"""
        if self._process and self._process.poll() is None:
            logger.info("comfyui_terminating")
            self._process.terminate()
            try:
                self._process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                logger.warning("comfyui_kill_force")
                self._process.kill()
                self._process.wait(timeout=5)
            self._process = None
            self._started = False
            logger.info("comfyui_terminated")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _check_health() -> bool:
        try:
            resp = httpx.get(f"{COMFYUI_API_URL}/prompt", timeout=3)
            return resp.status_code < 500
        except (httpx.ConnectError, httpx.TimeoutException, httpx.RequestError):
            return False

    def _launch(self, main_py: Path) -> str:
        python_exe = self._resolve_python(main_py.parent)
        args = [str(python_exe), str(main_py), "--listen", "127.0.0.1", "--port", "8188"]
        if COMFYUI_EXTRA_ARGS:
            args.extend(COMFYUI_EXTRA_ARGS.split())

        logger.info("comfyui_launching", extra={"cwd": str(main_py.parent), "cmd": " ".join(args)})

        self._process = subprocess.Popen(
            args,
            cwd=str(main_py.parent),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )

        deadline = time.time() + START_TIMEOUT
        while time.time() < deadline:
            if self._check_health():
                self._started = True
                elapsed = int(time.time() - (deadline - START_TIMEOUT))
                logger.info("comfyui_ready", extra={"elapsed_seconds": elapsed})
                return "started"
            if self._process.poll() is not None:
                logger.error("comfyui_process_exited", extra={"returncode": self._process.returncode})
                self._process = None
                return "error:process_exited"
            time.sleep(1.5)

        logger.error("comfyui_timeout", extra={"timeout": START_TIMEOUT})
        self.shutdown()
        return "timeout"

    @staticmethod
    def _resolve_python(comfyui_dir: Path) -> Path:
        """确定用于启动 ComfyUI 的 Python 可执行文件路径。

        优先级：COMFYUI_PYTHON 环境变量 > 同目录下的 venv/Scripts/python.exe > 系统 python
        """
        if COMFYUI_PYTHON:
            exe = Path(COMFYUI_PYTHON).resolve()
            if exe.is_file():
                return exe

        # ComfyUI 官方 Windows 包通常在 main.py 同层有 venv
        candidates = [
            comfyui_dir / "venv" / "Scripts" / "python.exe",
            comfyui_dir / ".venv" / "Scripts" / "python.exe",
            comfyui_dir / "python_embeded" / "python.exe",
        ]
        for cand in candidates:
            if cand.is_file():
                return cand

        return Path(sys.executable)


# 模块级单例
_manager: ComfyUIManager | None = None


def get_manager() -> ComfyUIManager:
    global _manager
    if _manager is None:
        _manager = ComfyUIManager()
    return _manager
