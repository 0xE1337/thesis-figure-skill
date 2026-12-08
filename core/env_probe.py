"""Cross-platform OS font, browser, and runtime dependency probing."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
from pathlib import Path
from typing import Any


def _has_python_module(mod: str) -> bool:
    try:
        __import__(mod)
        return True
    except Exception:
        return False


def detect_os_fonts(truetype_only: bool = False) -> dict[str, list[str]]:
    """Scan standard OS font dirs for known high-quality static sans fonts.

    When truetype_only=True (for matplotlib pdf.fonttype=42), skip .otf CFF and -VF variable fonts.
    """
    sys_name = platform.system()
    font_dirs: list[Path] = []
    if sys_name == "Windows":
        windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        local = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
        font_dirs = [windir, local]
    elif sys_name == "Darwin":
        font_dirs = [
            Path("/System/Library/Fonts"),
            Path("/Library/Fonts"),
            Path.home() / "Library" / "Fonts",
        ]
    else:
        font_dirs = [
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local" / "share" / "fonts",
            Path.home() / ".fonts",
        ]

    allowed_exts = {".ttf", ".ttc"} if truetype_only else {".ttf", ".otf", ".ttc"}
    names_lower: set[str] = set()
    for d in font_dirs:
        if not d.exists():
            continue
        try:
            for p in d.rglob("*"):
                if p.suffix.lower() in allowed_exts:
                    stem = p.stem.lower()
                    if truetype_only and ("-vf" in stem or stem.endswith("vf")):
                        continue
                    names_lower.add(stem)
        except OSError:
            pass

    cjk_rules = [
        ("PingFang SC", ("pingfang",)),
        ("Source Han Sans SC", ("sourcehansanssc", "sourcehansanscn")),
        ("Microsoft YaHei", ("msyh",)),
        ("DengXian", ("deng",)),
        ("Noto Sans CJK SC", ("notosanscjk",)),
        ("HarmonyOS Sans SC", ("harmonyos_sans_sc", "harmonyossanssc")),
        ("WenQuanYi Micro Hei", ("wqy-microhei",)),
        ("SimHei", ("simhei",)),
    ]
    latin_rules = [
        ("Helvetica Neue", ("helveticaneue",)),
        ("Arial", ("arial",)),
        ("Liberation Sans", ("liberationsans",)),
        ("DejaVu Sans", ("dejavusans",)),
    ]

    found_cjk = [
        label for label, keys in cjk_rules
        if any(any(k in fn for k in keys) for fn in names_lower)
    ]
    found_latin = [
        label for label, keys in latin_rules
        if any(any(k in fn for k in keys) for fn in names_lower)
    ]
    return {"cjk_sans": found_cjk, "latin_sans": found_latin}


def _find_headless_browser() -> str | None:
    """Locate local Microsoft Edge or Google Chrome / Chromium executable for headless SVG rendering."""
    sys_name = platform.system()
    candidates: list[str] = []
    if sys_name == "Windows":
        for name in ("msedge", "chrome"):
            found = shutil.which(name)
            if found:
                return found
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        local = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(pf86, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local, "Microsoft", "Edge", "Application", "msedge.exe"),
        ]
    elif sys_name == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                return found
    for p in candidates:
        if p and os.path.isfile(p):
            return p
    return None


def probe_env(mode: str = "tikz") -> tuple[bool, dict[str, Any]]:
    """Probe environment dependencies tailored to mode: 'tikz' | 'drawio' | 'review'."""
    fonts = detect_os_fonts()
    info: dict[str, Any] = {
        "os": platform.system(),
        "python": platform.python_version(),
        "mode": mode,
        "fonts": fonts,
    }
    if mode == "tikz":
        info["xelatex"] = shutil.which("xelatex")
        info["pymupdf"] = _has_python_module("pymupdf") or _has_python_module("fitz")
        info["pillow"] = _has_python_module("PIL")
        ok = bool(info["xelatex"] and info["pymupdf"])
    elif mode == "drawio":
        browser = _find_headless_browser()
        drawio_cli = shutil.which("drawio")
        info["browser"] = browser
        info["drawio"] = drawio_cli
        info["drawio_render_ready"] = bool(browser or drawio_cli)
        info["pillow"] = _has_python_module("PIL")
        ok = True  # XML check runs on stdlib; browser/drawio CLI enables --render
    elif mode == "review":
        info["pymupdf"] = _has_python_module("pymupdf") or _has_python_module("fitz")
        info["pillow"] = _has_python_module("PIL")
        info["browser"] = _find_headless_browser()
        ok = bool(info["pymupdf"] or info["pillow"])
    else:
        ok = True
    info["ready"] = ok
    return ok, info


def print_env_report(mode: str, as_json: bool = False) -> int:
    ok, info = probe_env(mode)
    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if ok else 2

    print(f"OS: {info['os']} | Python: {info['python']}")
    if mode == "tikz":
        print(f"xelatex:  {'OK ' + str(info['xelatex']) if info['xelatex'] else 'MISSING (install TeX Live / MiKTeX)'}")
        print(f"pymupdf:  {'OK' if info['pymupdf'] else 'MISSING (pip install pymupdf)'}")
        print(f"pillow:   {'OK' if info['pillow'] else 'optional (for diff)'}")
    elif mode == "drawio":
        print(f"browser:  {'OK ' + str(info['browser']) if info['browser'] else 'MISSING (install Edge/Chrome for --render)'}")
        if info.get("drawio"):
            print(f"drawio:   OK {info['drawio']}")
        print(f"pillow:   {'OK' if info['pillow'] else 'optional (for diff)'}")
        print("latex:    not required (zero-LaTeX draw.io workflow)")
    elif mode == "review":
        print(f"pymupdf:  {'OK' if info['pymupdf'] else 'MISSING (pip install pymupdf for PDF auditing)'}")
        print(f"pillow:   {'OK' if info['pillow'] else 'MISSING (pip install pillow for PNG/diff auditing)'}")
        print(f"browser:  {'OK ' + str(info['browser']) if info.get('browser') else 'optional (for --render on .drawio)'}")
        print("latex:    not required (zero-LaTeX figure review workflow)")
    print(f"CJK sans: {', '.join(info['fonts']['cjk_sans']) or '(none detected)'}")
    print(f"Latin:    {', '.join(info['fonts']['latin_sans']) or '(none detected)'}")
    return 0 if ok else 2


def cmd_env_mode(mode: str):
    def _cmd(args: argparse.Namespace) -> int:
        return print_env_report(mode, as_json=getattr(args, "json", False))
    return _cmd
