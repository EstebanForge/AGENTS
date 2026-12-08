#!/usr/bin/env python3
"""Browser driver for the audit scripts.

Backend order: agent-browser CLI, then Playwright through pw_bridge.mjs (Node).
Force one with --backend or A11Y_AUDIT_BACKEND. Standard library only.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
JS_DIR = HERE / "js"
AXE_PATH = HERE / "vendor" / "axe.min.js"
DEFAULT_HOSTS = {"localhost", "127.0.0.1", "::1"}
DEFAULT_SUFFIXES = ()
BASE_VIEWPORT = (1280, 800)


class BrowserError(RuntimeError):
    pass


def load_js(name: str) -> str:
    return (JS_DIR / name).read_text(encoding="utf-8")


def probe(name: str) -> str:
    """Wraps a js/ probe expression with the shared helpers (sel, uidOf, visible, snippet, settle, colorParse, disabledOf)."""
    return "(() => {\n" + load_js("_common.js") + "\nreturn " + load_js(name).strip() + ";\n})()"


class Driver:
    name = "base"

    def open(self, url: str) -> None: raise NotImplementedError
    def eval(self, js: str) -> Any: raise NotImplementedError
    def press(self, key: str) -> None: raise NotImplementedError
    def press_probe(self, key: str, js: str) -> Any:
        self.press(key)
        return self.eval(js)
    def set_viewport(self, width: int, height: int) -> None: raise NotImplementedError
    def set_media(self, scheme: str = "light", reduced_motion: bool = False) -> None: raise NotImplementedError
    def close(self) -> None: raise NotImplementedError

    def __enter__(self) -> "Driver":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()


class AgentBrowserDriver(Driver):
    name = "agent-browser"

    def __init__(self, session: Optional[str] = None) -> None:
        self.bin = shutil.which("agent-browser") or ""
        if not self.bin:
            raise BrowserError("agent-browser not found")
        self.owned = session is None
        self.session = session or f"a11y-audit-{os.getpid()}"

    def _run(self, args: List[str], stdin: Optional[str] = None) -> Dict[str, Any]:
        try:
            proc = subprocess.run(
                [self.bin, "--session", self.session, "--ignore-https-errors", "--json", *args],
                input=stdin, capture_output=True, text=True, timeout=180,
            )
        except subprocess.TimeoutExpired as exc:
            raise BrowserError(f"agent-browser {args[0]} timed out") from exc
        except OSError as exc:
            raise BrowserError(f"agent-browser {args[0]} failed to run: {exc}") from exc
        payload: Dict[str, Any] = {}
        for candidate in (proc.stdout, proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""):
            try:
                parsed = json.loads(candidate)
            except (json.JSONDecodeError, ValueError):
                continue
            if isinstance(parsed, dict) and "success" in parsed:
                payload = parsed
                break
        if proc.returncode != 0 or not payload.get("success", False):
            err = payload.get("error") or proc.stderr.strip()[:300] or "unknown error"
            raise BrowserError(f"agent-browser {args[0]} failed: {err}")
        return payload.get("data") or {}

    def open(self, url: str) -> None:
        self._run(["open", url])
        self._run(["wait", "--load", "load"])

    def eval(self, js: str) -> Any:
        return self._run(["eval", "--stdin"], stdin=js).get("result")

    def press(self, key: str) -> None:
        self._run(["press", key])

    def set_viewport(self, width: int, height: int) -> None:
        self._run(["set", "viewport", str(width), str(height)])

    def set_media(self, scheme: str = "light", reduced_motion: bool = False) -> None:
        args = ["set", "media", scheme]
        if reduced_motion:
            args.append("reduced-motion")
        self._run(args)

    def close(self) -> None:
        if not self.owned:
            return
        try:
            self._run(["close"])
        except BrowserError:
            pass


class PlaywrightDriver(Driver):
    name = "playwright"

    def __init__(self) -> None:
        node = shutil.which("node")
        if not node:
            raise BrowserError("node not found, cannot run Playwright fallback")
        self.stderr_file = tempfile.TemporaryFile()
        self.proc = subprocess.Popen(
            [node, str(HERE / "pw_bridge.mjs")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.stderr_file, text=True,
        )
        try:
            self._call("ping")
        except BrowserError:
            self.close()
            raise

    def _call(self, op: str, **kw: Any) -> Any:
        assert self.proc.stdin and self.proc.stdout
        try:
            self.proc.stdin.write(json.dumps({"op": op, **kw}) + "\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise BrowserError(f"playwright bridge died: {self._stderr()}") from exc
        line = self.proc.stdout.readline()
        if not line:
            raise BrowserError(f"playwright bridge died: {self._stderr()}")
        try:
            reply = json.loads(line)
        except json.JSONDecodeError as exc:
            raise BrowserError(f"playwright bridge sent invalid JSON: {self._stderr()}") from exc
        if not reply.get("ok"):
            raise BrowserError(f"playwright {op} failed: {reply.get('error')}")
        return reply.get("result")

    def _stderr(self) -> str:
        try:
            self.stderr_file.seek(0)
            return self.stderr_file.read().decode(errors="replace")[:400]
        except (OSError, ValueError):
            return ""

    def open(self, url: str) -> None: self._call("open", url=url)
    def eval(self, js: str) -> Any: return self._call("eval", js=js)
    def press(self, key: str) -> None: self._call("press", key=key)
    def press_probe(self, key: str, js: str) -> Any: return self._call("press_probe", key=key, js=js)
    def set_viewport(self, width: int, height: int) -> None: self._call("viewport", width=width, height=height)

    def set_media(self, scheme: str = "light", reduced_motion: bool = False) -> None:
        self._call("media", scheme=scheme, reducedMotion=reduced_motion)

    def close(self) -> None:
        try:
            if self.proc.poll() is None:
                self._call("close")
                self.proc.wait(timeout=10)
        except (BrowserError, subprocess.TimeoutExpired):
            self.proc.kill()
        self.stderr_file.close()


def detect_backend() -> str:
    return "agent-browser" if shutil.which("agent-browser") else "playwright"


def make_driver(backend: Optional[str] = None, session: Optional[str] = None) -> Driver:
    choice = backend or os.environ.get("A11Y_AUDIT_BACKEND") or "auto"
    if choice not in ("auto", "agent-browser", "playwright"):
        raise BrowserError(f"unknown backend: {choice}")
    if choice == "playwright" and session:
        raise BrowserError("--session needs the agent-browser backend; Playwright has no named sessions here")
    if choice in ("auto", "agent-browser") and shutil.which("agent-browser"):
        try:
            d = AgentBrowserDriver(session=session)
            d.open("about:blank")
            return d
        except BrowserError:
            if choice == "agent-browser":
                raise
            if session:
                raise BrowserError("--session needs a working agent-browser; probe open failed")
    return PlaywrightDriver()


def validate_url(url: str, extra_hosts: Optional[List[str]] = None) -> str:
    parsed = urlparse(url)
    if parsed.scheme == "file":
        return url
    if parsed.scheme not in ("http", "https"):
        raise BrowserError("URL must start with http://, https:// or file://")
    host = (parsed.hostname or "").lower()
    allowed = DEFAULT_HOSTS | {h.lower().lstrip(".") for h in (extra_hosts or [])}
    allowed_suffixes = DEFAULT_SUFFIXES + tuple("." + h.lower().lstrip("*").lstrip(".") for h in (extra_hosts or []) if h.startswith("*."))
    if host in allowed or any(host.endswith(s) for s in allowed_suffixes):
        return url
    raise BrowserError(f"host {host!r} is not local or allow-listed. Allowed: {sorted(allowed)} "
                       f"or *suffix hosts via --allow-host.")


def inject_axe(driver: Driver) -> None:
    """Idempotent. Pages with a strict CSP may block this in the agent-browser backend."""
    if driver.eval("typeof window.axe !== 'undefined'"):
        return
    driver.eval("(() => { " + AXE_PATH.read_text(encoding="utf-8") + "\nreturn typeof window.axe !== 'undefined'; })()")
    if not driver.eval("typeof window.axe !== 'undefined'"):
        raise BrowserError("axe-core injection failed (CSP?)")
