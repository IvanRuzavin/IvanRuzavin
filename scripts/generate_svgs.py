#!/usr/bin/env python3
"""Generate the animated profile SVGs (dark + light) in ../assets.

Vendor, architecture and MCU numbers are read from a MikroE core_packages
checkout using `git ls-tree`, so a blobless clone is enough:

    git clone --filter=blob:none --no-checkout --depth 1 \
        https://github.com/MikroElektronika/core_packages.git /tmp/core_packages
    python scripts/generate_svgs.py --core-packages /tmp/core_packages

Everything else (timeline, skills, commit count) is hand-written config below.
No third-party packages needed. Animations are SMIL + CSS only, which GitHub
renders inside README images (JavaScript and external fonts are not allowed).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import math
import os
import random
import struct
import subprocess
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

# --------------------------------------------------------------------------
# Hand-edited config
# --------------------------------------------------------------------------
NAME = "IVAN RUZAVIN"
ROLE = "Embedded Software Engineer @ MikroE"
TAGLINE = "Multi-vendor MCU bring-up  ·  SDK infrastructure  ·  C / Rust"
CAREER_START = dt.date(2022, 8, 1)   # professional start (4+ years as of 2026)
COMMITS_LABEL = "3.5k+"              # across MikroE + personal repos (git log, Dec 2026)

TIMELINE = [  # (marker, title, subtitle, bullet lines)
    ("01", "mikroSDK v2", "mikroBUS peripherals", ["GPIO · UART · SPI · I2C", "ADC · PWM across vendors"]),
    ("02", "mikroSDK v2", "Complex peripherals", ["USB (TinyUSB) · Ethernet (CycloneTCP)", "CAN · DMA"]),
    ("03", "CORE packages", "System support", ["startup · linker scripts · clocks", "system libraries per vendor"]),
    ("04", "The whole stack", "Wrapping it all up", ["automations & CI · Rust", "new arches, compilers & vendors"]),
]

# Vendors whose logo is only a symbol get their name printed next to it;
# the others are wordmarks and are shown alone. Logos live in assets/logos/<key>.png.
LOGO_WITH_NAME = {"cmsemicon", "espressif", "geehy", "holtek", "microchip", "mindmotion", "nordic", "renesas", "stm", "ti"}
LOGO_HEIGHT = {"gigadevice": 32, "adi": 26}  # px inside the 34 px pill; default 24 (22 with a name)

PINOUT_LEFT = [  # (pin name, description) - peripherals
    ("GPIO", "ports & pin muxing"),
    ("UART", "async serial"),
    ("SPI", "master / slave"),
    ("I2C", "bus + bit-bang"),
    ("ADC", "sampling & scaling"),
    ("PWM", "timers & capture"),
    ("CAN", "multi-architecture"),
    ("USB", "TinyUSB device stack"),
    ("ETH", "CycloneTCP"),
    ("DMA", "zero-copy transfers"),
]
PINOUT_RIGHT = [  # platform / tooling
    ("BOOT", "startup & linker scripts"),
    ("SYS", "system libs & clocks"),
    ("CMAKE", "cross toolchains"),
    ("CI", "GitHub Actions pipelines"),
    ("SQL", "MCU database queries"),
    ("RTOS", "FreeRTOS & bare-metal"),
    ("LINUX", "embedded Linux"),
    ("C/C++", "daily driver"),
    ("RUST", "embedded Rust SDK"),
    ("PYTHON", "tooling & automation"),
]

# core_packages folder name -> display name, accent color (approximate brand hue)
VENDORS = {
    "stm": ("STMicro", "#3CB4E6"),
    "renesas": ("Renesas", "#5B5BD6"),
    "microchip": ("Microchip", "#EE2223"),
    "nxp": ("NXP", "#F9B500"),
    "infineon": ("Infineon", "#1BA39C"),
    "silabs": ("Silicon Labs", "#D91E2A"),
    "gigadevice": ("GigaDevice", "#1E7FD8"),
    "nuvoton": ("Nuvoton", "#2EA043"),
    "toshiba": ("Toshiba", "#E60012"),
    "holtek": ("Holtek", "#F28C28"),
    "arterytek": ("Artery", "#0F9D58"),
    "abov": ("ABOV", "#4285F4"),
    "mindmotion": ("MindMotion", "#7E57C2"),
    "geehy": ("Geehy", "#00A3E0"),
    "hdsc": ("HDSC", "#C2185B"),
    "ti": ("TI", "#CC0000"),
    "cmsemicon": ("CMSemicon", "#26A69A"),
    "sonix": ("Sonix", "#FF7043"),
    "nordic": ("Nordic", "#00A9CE"),
    "espressif": ("Espressif", "#E7352C"),
    "adi": ("ADI", "#3E64FF"),
    "hpmicro": ("HPMicro", "#8E24AA"),
}
VENDOR_ALIASES = {"pic32": "microchip", "sam": "microchip"}

# top-level folder -> (architecture label, vendor that owns every MCU in it)
ARCHES = {
    "ARM": ("Arm Cortex-M", None),
    "RISCV": ("RISC-V", None),
    "PIC": ("PIC 8-bit", "microchip"),
    "dsPIC": ("dsPIC · PIC24", "microchip"),
    "PIC32": ("PIC32 MIPS", "microchip"),
    "AVR": ("AVR", "microchip"),
    "RX": ("Renesas RX", "renesas"),
    "RL78": ("RL78", "renesas"),
}
VENDOR_COMPILER = {"ARM": "gcc_clang", "RISCV": "gcc_clang"}
RISCV_ROOT_PREFIX = {"ESP": "espressif", "GD": "gigadevice", "HPM": "hpmicro"}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

PALETTES = {
    "dark": dict(
        fg="#E6EDF3", muted="#8B949E", faint="#30363D", panel="#0D1117", panel2="#161B22",
        border="#30363D", accent="#CCEF00", accent_text="#CCEF00", accent2="#22D3EE",
        accent3="#A78BFA", chip="#1C2128", chip2="#0B0F14", pin="#C9D1D9", on_accent="#0D1117",
        stars=True, back_opacity=0.45,
    ),
    "light": dict(
        fg="#1F2328", muted="#656D76", faint="#D0D7DE", panel="#FFFFFF", panel2="#F6F8FA",
        border="#D0D7DE", accent="#9BC400", accent_text="#5C7400", accent2="#0E7490",
        accent3="#7C3AED", chip="#2D333B", chip2="#1C2128", pin="#8C959F", on_accent="#1F2328",
        stars=False, back_opacity=0.7,
    ),
}


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def stem(name: str) -> str:
    return name.split(".")[0].upper()


def collect(core: Path) -> dict:
    out = subprocess.run(
        ["git", "-C", str(core), "ls-tree", "-r", "--name-only", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    mcus: dict[str, set] = defaultdict(set)
    arches: set[str] = set()
    for path in out:
        parts = path.split("/")
        if len(parts) < 4 or parts[2] != "def" or parts[0] not in ARCHES:
            continue
        top, compiler, entry = parts[0], parts[1], parts[3]
        owner = ARCHES[top][1]
        if owner:
            arches.add(top)
            mcus[owner].add(f"{top}:{stem(entry)}")
            continue
        if compiler != VENDOR_COMPILER.get(top):
            continue
        arches.add(top)
        if len(parts) >= 6:  # def/<vendor>/<MCU>/file
            vendor = VENDOR_ALIASES.get(entry, entry)
            mcus[vendor].add(f"{top}:{parts[4].upper()}")
        elif top == "RISCV":
            for prefix, vendor in RISCV_ROOT_PREFIX.items():
                if entry.upper().startswith(prefix):
                    mcus[vendor].add(f"{top}:{stem(entry)}")
    vendors = sorted(mcus, key=lambda v: (-len(mcus[v]), v))
    return {
        "vendors": [(v, len(mcus[v])) for v in vendors],
        "arches": [a for a in ARCHES if a in arches],
        "mcus": sum(len(s) for s in mcus.values()),
    }


def vendor_info(key: str) -> tuple[str, str]:
    return VENDORS.get(key, (key.replace("_", " ").title(), "#8B949E"))


LOGO_DIR = Path(__file__).resolve().parent.parent / "assets" / "logos"


def load_logos() -> dict[str, tuple[int, int, str]]:
    """key -> (width, height, base64 PNG). Embedded because GitHub blocks images an SVG links to."""
    logos = {}
    for png in sorted(LOGO_DIR.glob("*.png")):
        raw = png.read_bytes()
        w, h = struct.unpack(">II", raw[16:24])  # PNG IHDR
        logos[png.stem] = (w, h, base64.b64encode(raw).decode())
    return logos


def kfmt(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def years_label() -> str:
    today = dt.date.today()
    months = (today.year - CAREER_START.year) * 12 + today.month - CAREER_START.month
    return f"{months // 12}+"  # whole years: 4+, 5+ ...


# --------------------------------------------------------------------------
# SVG helpers
# --------------------------------------------------------------------------
def svg(w: int, h: int, body: str, title: str, css: str = "") -> str:
    reduce = "text{white-space:pre}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
        f"<style>{css}{reduce}</style>\n{body}\n</svg>\n"
    )


def text(x, y, s, size=13, fill="#fff", family=SANS, weight=400, anchor="start", extra=""):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'
    )


def mono_w(s: str, size: float) -> float:
    return len(s) * size * 0.6


# --------------------------------------------------------------------------
# 1. MCU planet
# --------------------------------------------------------------------------
def orbit(data: dict, P: dict) -> str:
    W, H, cx, cy, K = 1240, 470, 620, 222, 0.3
    vendors = [(v, vendor_info(v)[0], vendor_info(v)[1]) for v, _ in data["vendors"]]
    arch_items = [(a, ARCHES[a][0], P["accent"]) for a in data["arches"]]
    logos = load_logos()
    logo_defs = "".join(
        f'<image id="lg-{k}" width="{w}" height="{h}" href="data:image/png;base64,{b64}"/>'
        for k, (w, h, b64) in logos.items()
    )
    split = min(10, len(vendors) // 2)
    rings = [
        dict(r=240, items=arch_items, dur=55, dir=1, stroke=P["accent"], kind="arch"),
        dict(r=395, items=vendors[:split], dur=95, dir=-1, stroke=P["accent2"], kind="vendor"),
        dict(r=545, items=vendors[split:], dur=140, dir=1, stroke=P["accent3"], kind="vendor"),
    ]

    def pill(key, label, color, ring):
        size = 13
        if ring["kind"] == "arch":
            w = mono_w(label, size) + 24
            return (
                f'<rect x="{-w/2:.1f}" y="-13" width="{w:.1f}" height="26" rx="13" fill="{P["panel2"]}" '
                f'stroke="{P["accent"]}" stroke-width="1.5"/>'
                + text(0, 4.5, label, size, P["accent_text"], MONO, 600, "middle")
            )
        # Vendor pills are dark in both themes: the logos are drawn for a dark background.
        frame = lambda w: (
            f'<rect x="{-w/2:.1f}" y="-17" width="{w:.1f}" height="34" rx="17" fill="#161B22" '
            f'stroke="{ring["stroke"]}" stroke-opacity="0.85" stroke-width="1.3"/>'
        )
        if key in logos:
            lw, lh, _ = logos[key]
            h = 22 if key in LOGO_WITH_NAME else LOGO_HEIGHT.get(key, 24)
            w = lw * h / lh
            if w > 104:
                w, h = 104, lh * 104 / lw
            if key in LOGO_WITH_NAME:
                total = w + 7 + mono_w(label, size)
                x0 = -total / 2
                return (
                    frame(total + 26)
                    + f'<use href="#lg-{key}" transform="translate({x0:.1f},{-h/2:.1f}) scale({h/lh:.4f})"/>'
                    + text(x0 + w + 7, 4.5, label, size, "#E6EDF3", MONO, 600)
                )
            return frame(w + 28) + f'<use href="#lg-{key}" transform="translate({-w/2:.1f},{-h/2:.1f}) scale({h/lh:.4f})"/>'
        w = mono_w(label, size) + 38
        x0 = -w / 2
        return (
            frame(w)
            + f'<circle cx="{x0 + 14:.1f}" cy="0" r="4.5" fill="{color}"/>'
            + text(x0 + 25, 4.5, label, size, "#E6EDF3", MONO, 600)
        )

    def layer() -> str:
        g = []
        for ring in rings:
            r, n = ring["r"], len(ring["items"])
            g.append(
                f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r*K:.1f}" fill="none" stroke="{ring["stroke"]}" '
                f'stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3 7"/>'
            )
            if not n:
                continue
            spin = 360 * ring["dir"]
            nodes = []
            for i, (key, label, color) in enumerate(ring["items"]):
                phi = 2 * math.pi * i / n + (0.3 if ring["kind"] == "arch" else 0.0) * ring["dir"]
                x, y = r * math.cos(phi), r * math.sin(phi)
                nodes.append(
                    f'<g transform="translate({x:.1f},{y:.1f})"><g>'
                    f'<animateTransform attributeName="transform" type="rotate" from="0" to="{-spin}" '
                    f'dur="{ring["dur"]}s" repeatCount="indefinite"/>'
                    f'<g transform="scale(1,{1/K:.4f})">{pill(key, label, color, ring)}</g></g></g>'
                )
            g.append(
                f'<g transform="translate({cx},{cy}) scale(1,{K})"><g>'
                f'<animateTransform attributeName="transform" type="rotate" from="0" to="{spin}" '
                f'dur="{ring["dur"]}s" repeatCount="indefinite"/>{"".join(nodes)}</g></g>'
            )
        return "".join(g)

    ring_svg = layer()
    defs = f"""<defs>
<linearGradient id="gBack" gradientUnits="userSpaceOnUse" x1="0" y1="{cy-14}" x2="0" y2="{cy+14}">
<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="gFront" gradientUnits="userSpaceOnUse" x1="0" y1="{cy-14}" x2="0" y2="{cy+14}">
<stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="mBack" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#gBack)"/></mask>
<mask id="mFront" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#gFront)"/></mask>
<radialGradient id="halo"><stop offset="0" stop-color="{P['accent']}" stop-opacity="0.35"/>
<stop offset="0.6" stop-color="{P['accent']}" stop-opacity="0.08"/><stop offset="1" stop-color="{P['accent']}" stop-opacity="0"/></radialGradient>
<linearGradient id="chipG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P['chip']}"/><stop offset="1" stop-color="{P['chip2']}"/></linearGradient>
{logo_defs}
</defs>"""

    stars = ""
    if P["stars"]:
        rnd = random.Random(7)
        for _ in range(70):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.5, 1.4)
            d, b = rnd.uniform(2.5, 6), rnd.uniform(0, 5)
            stars += (
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{P["fg"]}" opacity="0.4">'
                f'<animate attributeName="opacity" values="0.1;0.6;0.1" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>'
            )

    chip = chip_svg(cx, cy, 82, P, "IVAN", "RUZAVIN", "MIKROE · SDK CORE")
    total = sum(n for _, n in data["vendors"])
    caption = text(
        cx, H - 14,
        f"INNER: {len(data['arches'])} ARCHITECTURES   ·   OUTER: {len(data['vendors'])} MCU VENDORS   ·   {kfmt(total)} MCUs IN THE PACKAGES I MAINTAIN",
        11, P["muted"], MONO, 500, "middle", 'letter-spacing="1"',
    )
    body = (
        defs + stars
        + f'<g mask="url(#mBack)" opacity="{P["back_opacity"]}">{ring_svg}</g>'
        + chip
        + f'<g mask="url(#mFront)">{ring_svg}</g>'
        + caption
    )
    return svg(W, H, body, "MCU planet: architectures and vendors I work with")


def chip_svg(cx, cy, half, P, line1, line2, marking) -> str:
    pins, pin_len, pin_w = 12, 13, 6
    span = 2 * half - 32
    out = [
        f'<circle cx="{cx}" cy="{cy}" r="{half*1.7:.0f}" fill="url(#halo)">'
        f'<animate attributeName="r" values="{half*1.55:.0f};{half*1.85:.0f};{half*1.55:.0f}" dur="4s" repeatCount="indefinite"/></circle>'
    ]
    rnd = random.Random(3)
    for side in range(4):
        for i in range(pins):
            t = -span / 2 + span * i / (pins - 1)
            if side == 0:
                x, y, w, h = cx + t - pin_w / 2, cy - half - pin_len, pin_w, pin_len
            elif side == 1:
                x, y, w, h = cx + half, cy + t - pin_w / 2, pin_len, pin_w
            elif side == 2:
                x, y, w, h = cx + t - pin_w / 2, cy + half, pin_w, pin_len
            else:
                x, y, w, h = cx - half - pin_len, cy + t - pin_w / 2, pin_len, pin_w
            anim = ""
            if rnd.random() < 0.35:
                anim = (
                    f'<animate attributeName="fill" values="{P["pin"]};{P["accent"]};{P["pin"]}" '
                    f'dur="{rnd.uniform(1.5, 3.5):.1f}s" begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/>'
                )
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="1.5" fill="{P["pin"]}">{anim}</rect>')
    out.append(
        f'<rect x="{cx-half}" y="{cy-half}" width="{2*half}" height="{2*half}" rx="12" fill="url(#chipG)" '
        f'stroke="{P["accent"]}" stroke-opacity="0.5" stroke-width="1.5"/>'
    )
    d = half * 0.62
    out.append(
        f'<rect x="{cx-d}" y="{cy-d}" width="{2*d}" height="{2*d}" rx="6" fill="none" stroke="{P["accent"]}" '
        f'stroke-width="1" stroke-dasharray="4 3"><animate attributeName="stroke-opacity" values="0.25;0.9;0.25" dur="3s" repeatCount="indefinite"/></rect>'
    )
    out.append(f'<circle cx="{cx-half+14}" cy="{cy-half+14}" r="4" fill="{P["accent"]}"/>')
    out.append(text(cx, cy + 2, line1, 28, "#F0F6FC", SANS, 800, "middle", 'letter-spacing="3"'))
    out.append(text(cx, cy + 22, line2, 11, "#C9D1D9", MONO, 600, "middle", 'letter-spacing="3"'))
    out.append(text(cx, cy + half - 12, marking, 8, "#8B949E", MONO, 500, "middle", 'letter-spacing="1"'))
    return "".join(out)


# --------------------------------------------------------------------------
# 2. Number row
# --------------------------------------------------------------------------
def numbers(data: dict, P: dict) -> str:
    W, H = 1240, 130
    items = [
        (str(len(data["vendors"])), "MCU vendors"),
        (str(len(data["arches"])), "architectures"),
        (kfmt(data["mcus"]), "MCUs supported"),
        (COMMITS_LABEL, "commits"),
        (years_label(), "years in embedded"),
    ]
    gap, n = 16, len(items)
    cw = (W - gap * (n - 1)) / n
    body = []
    for i, (num, label) in enumerate(items):
        x = i * (cw + gap)
        # SMIL fade-in; renderers without animation simply show the final state
        fade = (
            f'<animate attributeName="opacity" values="0;1" dur="0.8s" begin="{0.15*i:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 10;0 0" dur="0.8s" '
            f'begin="{0.15*i:.2f}s" fill="freeze"/>'
        )
        body.append(
            f'<g>{fade}<rect x="{x:.1f}" y="8" width="{cw:.1f}" height="{H-16}" rx="12" '
            f'fill="{P["panel2"]}" stroke="{P["border"]}"/>'
            f'<rect x="{x+20:.1f}" y="8" width="36" height="3" rx="1.5" fill="{P["accent"]}"/>'
            + text(x + cw / 2, 70, num, 40, P["accent_text"], SANS, 800, "middle")
            + text(x + cw / 2, 98, label.upper(), 11, P["muted"], MONO, 600, "middle", 'letter-spacing="1.5"')
            + "</g>"
        )
    return svg(W, H, "".join(body), "Profile numbers")


# --------------------------------------------------------------------------
# 3. Skills pinout
# --------------------------------------------------------------------------
def pinout(P: dict) -> str:
    W, H = 1240, 430
    cx0, cx1, cy0, cy1 = 500, 740, 40, 390
    n = max(len(PINOUT_LEFT), len(PINOUT_RIGHT))
    step = (cy1 - cy0) / (n + 1)
    out = [f"""<defs><linearGradient id="chipG" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{P['chip']}"/><stop offset="1" stop-color="{P['chip2']}"/></linearGradient></defs>"""]
    out.append(text(250, 26, "PERIPHERALS", 11, P["muted"], MONO, 700, "middle", 'letter-spacing="3"'))
    out.append(text(990, 26, "PLATFORM & TOOLING", 11, P["muted"], MONO, 700, "middle", 'letter-spacing="3"'))
    pin_no = 1
    for side, items in (("L", PINOUT_LEFT), ("R", PINOUT_RIGHT)):
        for i, (name, desc) in enumerate(items):
            y = cy0 + step * (i + 1)
            if side == "L":
                xa, xb = cx0, cx0 - 120
                lab_in = text(cx0 + 12, y + 4.5, name, 13, "#F0F6FC", MONO, 700)
                lab_out = text(xb - 12, y + 4.5, desc, 14, P["fg"], SANS, 500, "end")
                num = text(cx0 - 8, y - 6, str(pin_no), 9, P["muted"], MONO, 500, "end")
            else:
                xa, xb = cx1, cx1 + 120
                lab_in = text(cx1 - 12, y + 4.5, name, 13, "#F0F6FC", MONO, 700, "end")
                lab_out = text(xb + 12, y + 4.5, desc, 14, P["fg"], SANS, 500)
                num = text(cx1 + 8, y - 6, str(pin_no), 9, P["muted"], MONO, 500)
            pin_no += 1
            out.append(
                f'<line x1="{xa}" y1="{y:.1f}" x2="{xb}" y2="{y:.1f}" stroke="{P["pin"]}" stroke-width="5" stroke-linecap="square"/>'
                f'<circle cx="{xb}" cy="{y:.1f}" r="4" fill="{P["panel"]}" stroke="{P["accent"]}" stroke-width="2"/>'
            )
            begin = (i * 0.37 + (0.2 if side == "R" else 0)) % 3
            out.append(
                f'<line x1="{xa}" y1="{y:.1f}" x2="{xb}" y2="{y:.1f}" stroke="{P["accent"]}" stroke-width="5" '
                f'stroke-dasharray="14 400" stroke-dashoffset="0">'
                f'<animate attributeName="stroke-dashoffset" values="0;-130" dur="1.6s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.7;1" dur="1.6s" begin="{begin:.2f}s" repeatCount="indefinite"/></line>'
            )
            out += [num, lab_out]
            out.append(f"<!--in-->{lab_in}")
    # chip body drawn last so inner labels sit on top
    labels_in = [s for s in out if s.startswith("<!--in-->")]
    out = [s for s in out if not s.startswith("<!--in-->")]
    out.append(
        f'<rect x="{cx0}" y="{cy0}" width="{cx1-cx0}" height="{cy1-cy0}" rx="14" fill="url(#chipG)" '
        f'stroke="{P["accent"]}" stroke-opacity="0.55" stroke-width="1.5"/>'
        f'<circle cx="{cx0+20}" cy="{cy0+20}" r="5" fill="{P["accent"]}"/>'
        f'<path d="M{(cx0+cx1)/2-18} {cy0} a18 18 0 0 0 36 0" fill="{P["panel"]}" stroke="{P["accent"]}" stroke-opacity="0.55"/>'
    )
    out += [s.replace("<!--in-->", "") for s in labels_in]
    mx, my = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    out.append(text(mx, my + 2, "SKILLS", 28, "#F0F6FC", SANS, 800, "middle", 'letter-spacing="3"'))
    out.append(text(mx, my + 24, "MCU PINOUT", 11, "#C9D1D9", MONO, 600, "middle", 'letter-spacing="3"'))
    return svg(W, H, "".join(out), "Skills pinout")


# --------------------------------------------------------------------------
# 4. Terminal
# --------------------------------------------------------------------------
def terminal(data: dict, P: dict) -> str:
    W = 1240
    lines = [
        ("cmd", "cmake --preset ra8p1 -B build && ninja -C build"),
        ("out", "[100%] Linking C executable app.elf      text 41.2 KiB   data 1.1 KiB   bss 6.3 KiB"),
        ("cmd", "JLinkExe -device R7KA8P1 -if SWD -speed 4000 -CommandFile flash.jlink"),
        ("ok", "Programming flash ......................................... 100%   Verify: O.K."),
        ("cmd", "picocom -b 115200 /dev/ttyACM0"),
        ("log", "[boot] RA8P1 · Cortex-M85 @ 1 GHz · mikroSDK v2"),
        ("log", "[can ] CAN0 bus-on @ 500 kbit/s          [usb ] TinyUSB CDC enumerated"),
        ("log", "[eth ] CycloneTCP link up 100M · 192.168.1.42"),
        ("ok", f"[done] {len(data['vendors'])} vendors · {kfmt(data['mcus'])} MCUs · one SDK"),
    ]
    lh, top = 26, 64
    H = top + lh * len(lines) + 30
    cycle = 16.0
    body = [
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{"#0D1117" if P is PALETTES["dark"] else "#161B22"}" stroke="{P["border"]}"/>',
        f'<rect x="1" y="1" width="{W-2}" height="34" rx="12" fill="{"#161B22" if P is PALETTES["dark"] else "#22272E"}"/>',
        f'<rect x="1" y="24" width="{W-2}" height="11" fill="{"#161B22" if P is PALETTES["dark"] else "#22272E"}"/>',
    ]
    for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        body.append(f'<circle cx="{24 + i*20}" cy="18" r="6" fill="{c}"/>')
    body.append(text(W / 2, 22, "ivan@bench: ~/core_packages", 12, "#8B949E", MONO, 500, "middle"))
    colors = {"cmd": "#E6EDF3", "out": "#8B949E", "ok": "#CCEF00", "log": "#7EE787"}
    t = 0.6
    def reveal(at: float) -> str:
        a = at / cycle
        return (
            f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.3f};{a+0.008:.3f};0.94;1" '
            f'dur="{cycle}s" repeatCount="indefinite"/>'
        )

    for i, (kind, s) in enumerate(lines):
        y = top + lh * i
        anim = reveal(t)
        if kind == "cmd":
            row = (
                text(24, y, "❯", 15, "#CCEF00", MONO, 700)
                + text(46, y, s, 15, colors[kind], MONO, 500)
            )
            t += 1.2
        else:
            row = text(46, y, s, 15, colors[kind], MONO, 400)
            t += 0.7
        body.append(f"<g>{anim}{row}</g>")
    y = top + lh * len(lines)
    body.append(
        f'<g>{reveal(t)}{text(24, y, "❯", 15, "#CCEF00", MONO, 700)}'
        f'<rect x="46" y="{y-14}" width="9" height="18" fill="#CCEF00">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect></g>'
    )
    return svg(W, H, "".join(body), "Terminal: build, flash, run")


# --------------------------------------------------------------------------
# 5. Timeline
# --------------------------------------------------------------------------
def timeline(P: dict) -> str:
    W, H, y0 = 1240, 250, 64
    n = len(TIMELINE)
    xs = [W / (2 * n) * (2 * i + 1) for i in range(n)]
    body = [
        f'<line x1="40" y1="{y0}" x2="{W-40}" y2="{y0}" stroke="{P["faint"]}" stroke-width="3" stroke-linecap="round"/>',
        f'<line x1="40" y1="{y0}" x2="{W-40}" y2="{y0}" stroke="{P["accent"]}" stroke-width="3" stroke-linecap="round" '
        f'stroke-dasharray="{W-80}" stroke-dashoffset="{W-80}">'
        f'<animate attributeName="stroke-dashoffset" values="{W-80};0;0" keyTimes="0;0.6;1" dur="6s" repeatCount="indefinite"/></line>',
        f'<circle r="5" cy="{y0}" fill="{P["accent"]}"><animate attributeName="cx" values="40;{W-40};{W-40}" keyTimes="0;0.6;1" dur="6s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;0.6;0.65" dur="6s" repeatCount="indefinite"/></circle>',
    ]
    for i, (marker, head, sub, bullets) in enumerate(TIMELINE):
        x = xs[i]
        last = i == n - 1
        body.append(text(x, y0 - 22, marker, 22, P["accent_text"] if last else P["fg"], SANS, 800, "middle"))
        if last:
            body.append(
                f'<circle cx="{x:.1f}" cy="{y0}" r="10" fill="none" stroke="{P["accent"]}" stroke-width="2">'
                f'<animate attributeName="r" values="9;20;9" dur="2s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.9;0;0.9" dur="2s" repeatCount="indefinite"/></circle>'
            )
        body.append(
            f'<circle cx="{x:.1f}" cy="{y0}" r="9" fill="{P["panel"]}" stroke="{P["accent"]}" stroke-width="3"/>'
            f'<circle cx="{x:.1f}" cy="{y0}" r="3.5" fill="{P["accent"]}"/>'
        )
        cw = W / n - 30
        body.append(
            f'<rect x="{x - cw/2:.1f}" y="{y0+26}" width="{cw:.1f}" height="{H - y0 - 34}" rx="10" '
            f'fill="{P["panel2"]}" stroke="{P["border"]}"/>'
        )
        body.append(text(x, y0 + 54, head, 15, P["fg"], SANS, 700, "middle"))
        body.append(text(x, y0 + 76, sub.upper(), 11, P["accent_text"], MONO, 700, "middle", 'letter-spacing="1.5"'))
        for j, b in enumerate(bullets):
            body.append(text(x, y0 + 106 + 22 * j, b, 13, P["muted"], SANS, 400, "middle"))
    return svg(W, H, "".join(body), "Career timeline")


# --------------------------------------------------------------------------
# 6. Header
# --------------------------------------------------------------------------
def header(P: dict) -> str:
    W, H = 1240, 210
    sx, sy, sw, sh = 820, 22, 400, 166
    body = [
        text(10, 82, NAME, 54, P["fg"], SANS, 800, extra='letter-spacing="4"'),
        text(12, 122, ROLE, 22, P["accent_text"], SANS, 600),
        text(12, 156, TAGLINE, 16, P["muted"], MONO, 500),
        f'<rect x="12" y="176" width="90" height="4" rx="2" fill="{P["accent"]}">'
        f'<animate attributeName="width" values="40;140;40" dur="5s" repeatCount="indefinite"/></rect>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="12" fill="#0B0F14" stroke="{P["border"]}"/>',
    ]
    for i in range(1, 10):
        x = sx + sw * i / 10
        body.append(f'<line x1="{x:.0f}" y1="{sy+6}" x2="{x:.0f}" y2="{sy+sh-6}" stroke="#1F2A1A" stroke-width="1"/>')
    for i in range(1, 6):
        y = sy + sh * i / 6
        body.append(f'<line x1="{sx+6}" y1="{y:.0f}" x2="{sx+sw-6}" y2="{y:.0f}" stroke="#1F2A1A" stroke-width="1"/>')
    # CH1: UART-ish square wave, CH2: damped sine
    mid1, mid2 = sy + 52, sy + 118
    bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1]
    bw = (sw - 20) / len(bits)
    d1 = f"M{sx+10} {mid1 - 18 * bits[0]}"
    for i, b in enumerate(bits):
        x = sx + 10 + bw * i
        d1 += f" V{mid1 - 18 * b} H{x + bw:.1f}"
    pts = []
    for i in range(0, 381):
        x = sx + 10 + i
        a = 26 * math.exp(-i / 160)
        pts.append(f"{x:.0f},{mid2 - a * math.sin(i / 9):.1f}")
    d2 = "M" + " L".join(pts)
    for d, color, dur in ((d1, "#CCEF00", 3), (d2, "#22D3EE", 4)):
        body.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="1400" stroke-dashoffset="1400">'
            f'<animate attributeName="stroke-dashoffset" values="1400;0;0" keyTimes="0;0.7;1" dur="{dur}s" repeatCount="indefinite"/></path>'
        )
    body.append(text(sx + 14, sy + 20, "CH1 UART 115200", 10, "#CCEF00", MONO, 600))
    body.append(text(sx + 14, sy + 92, "CH2 3.3V  1ms/div", 10, "#22D3EE", MONO, 600))
    body.append(text(sx + sw - 14, sy + 20, "● RUN", 10, "#27C93F", MONO, 700, "end"))
    return svg(W, H, "".join(body), f"{NAME} — {ROLE}")


# --------------------------------------------------------------------------
# 7. UART divider ("IVAN", 8N1, LSB first)
# --------------------------------------------------------------------------
def divider(P: dict) -> str:
    W, H = 1240, 64
    word = "IVAN"
    bw, gap = 13, 26
    frame_w = 10 * bw
    total = len(word) * frame_w + (len(word) - 1) * gap
    x = (W - total) / 2
    hi, lo = 26, 50
    d = f"M0 {hi} H{x:.1f}"
    labels = []
    for ci, ch in enumerate(word):
        code = ord(ch)
        bits = [0] + [(code >> k) & 1 for k in range(8)] + [1]
        fx = x
        for b in bits:
            d += f" V{hi if b else lo} H{x + bw:.1f}"
            x += bw
        labels.append(text(fx + frame_w / 2, 13, f"0x{code:02X} '{ch}'", 10, P["muted"], MONO, 600, "middle"))
        labels.append(
            f'<rect x="{fx:.1f}" y="{hi-4}" width="{frame_w}" height="{lo-hi+8}" rx="3" fill="{P["accent"]}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.12;0" dur="4s" begin="{ci*0.5:.1f}s" repeatCount="indefinite"/></rect>'
        )
        if ci < len(word) - 1:
            d += f" H{x + gap:.1f}"
            x += gap
    d += f" H{W}"
    body = labels + [
        f'<path d="{d}" fill="none" stroke="{P["faint"]}" stroke-width="2"/>',
        f'<path d="{d}" fill="none" stroke="{P["accent"]}" stroke-width="2" stroke-dasharray="120 2600">'
        f'<animate attributeName="stroke-dashoffset" values="0;-2720" dur="6s" repeatCount="indefinite"/></path>',
    ]
    return svg(W, H, "".join(body), "UART divider: IVAN")


# --------------------------------------------------------------------------
# 8. GitHub data (contribution calendar + star counts), Action only
# --------------------------------------------------------------------------
GITHUB_USER = "IvanRuzavin"

# Featured repo cards. {vendors}/{mcus} are filled from core_packages data.
FEATURED = [
    dict(key="mikrosdk", slug="MikroElektronika/mikrosdk_v2", title="mikroSDK v2", icon="layers",
         lang=("C", "#555555"), tags=["HAL", "drivers", "middleware"], stars=82, forks=49,
         desc="Cross-vendor SDK behind NECTO Studio. One HAL and driver layer for every MikroE "
              "board, with TinyUSB, CycloneTCP, CAN and DMA support."),
    dict(key="core", slug="MikroElektronika/core_packages", title="CORE packages", icon="chip",
         lang=("C", "#555555"), tags=["startup", "linker", "CMake"], stars=4, forks=2,
         desc="Startup code, linker scripts, system libraries and CMake toolchains for {mcus} MCUs "
              "from {vendors} vendors. Built first in every NECTO project."),
    dict(key="digiframe", slug="IvanRuzavin/SoVa_DigiFrame", title="SoVa DigiFrame", icon="matrix",
         lang=("C", "#555555"), tags=["Zephyr", "RA8D2", "dual-core"], stars=0, forks=0,
         desc="64x64 LED matrix clock on a dual-core Renesas RA8D2: display on the Cortex-M85, Wi-Fi "
              "on the Cortex-M33. Controlled from Telegram and my Android app."),
    dict(key="voice", slug="IvanRuzavin/VoiceCommander", title="VoiceCommander", icon="wave",
         lang=("C", "#555555"), tags=["RA8M1", "Helium", "keyword CNN"], stars=0, forks=0,
         desc="Offline Russian voice assistant on a Renesas RA8M1: a small neural network listens on "
              "the Cortex-M85, answers aloud and controls the DigiFrame."),
    dict(key="zephyr", slug="IvanRuzavin/Clickable_Zephyr", title="Clickable Zephyr", icon="socket",
         lang=("C", "#555555"), tags=["Zephyr", "mikroSDK", "devicetree"], stars=0, forks=0,
         desc="Runs unmodified mikroSDK Click board libraries on Zephyr RTOS through a thin "
              "compatibility layer, with board definitions generated from mikroSDK."),
    dict(key="sova", slug="IvanRuzavin/SoVa_Mobile_App", title="SoVa App", icon="phone",
         lang=("Kotlin", "#A97BFF"), tags=["Compose", "Firebase", "Health Connect"], stars=0, forks=0,
         desc="Android app for two: chat, a shared shopping list, sport and nutrition tracking, and "
              "a remote control for the DigiFrame."),
    dict(key="vision", slug="IvanRuzavin/Computer_Vision", title="Computer Vision", icon="eye",
         lang=("Jupyter Notebook", "#DA5B0B"), tags=["Jetson", "YOLO11", "depth"], stars=0, forks=0,
         desc="Live object detection with distance estimation from one USB camera on a Jetson "
              "Orin Nano: Depth Anything V2 against pinhole geometry."),
    dict(key="graphics", slug="IvanRuzavin/Computer_Graphics", title="Computer Graphics", icon="cube",
         lang=("Java", "#B07219"), tags=["OpenGL", "JOGL", "3D"], stars=0, forks=0,
         desc="3D OpenGL model of the UNI-DS board with MCU cards, TFT displays and Click boards, "
              "built from pure geometry with no textures."),
]


def github_fetch(token: str) -> dict:
    """Contribution calendar of GITHUB_USER and star/fork counts of FEATURED repos (GraphQL)."""
    import json
    import urllib.request

    repos = "".join(
        f'r{i}: repository(owner: "{r["slug"].split("/")[0]}", name: "{r["slug"].split("/")[1]}")'
        "{ stargazerCount forkCount }"
        for i, r in enumerate(FEATURED)
    )
    query = (
        f'{{ user(login: "{GITHUB_USER}") {{ contributionsCollection {{ contributionCalendar {{'
        f" totalContributions weeks {{ contributionDays {{ date contributionCount }} }} }} }} }} {repos} }}"
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-svg-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    d = payload["data"]
    cal = d["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(x["date"], x["contributionCount"]) for w in cal["weeks"] for x in w["contributionDays"]]
    # complete weeks only, so the chart does not end in a fake dip for the current week
    weeks = [
        (w["contributionDays"][0]["date"], sum(x["contributionCount"] for x in w["contributionDays"]))
        for w in cal["weeks"] if len(w["contributionDays"]) == 7
    ]
    stars = {
        r["key"]: (d[f"r{i}"]["stargazerCount"], d[f"r{i}"]["forkCount"])
        for i, r in enumerate(FEATURED) if d.get(f"r{i}")
    }
    return {"days": days, "weeks": weeks, "total": cal["totalContributions"], "stars": stars}


def activity(gh: dict, P: dict) -> str:
    W, H = 1240, 300
    days = gh["days"]
    counts = [c for _, c in days]
    # streaks (today may still be empty: the current streak then counts up to yesterday)
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    best_date, best = max(days, key=lambda x: x[1])
    week_dates = [d for d, _ in gh["weeks"]]
    weeks = [c for _, c in gh["weeks"]]

    stats = [
        (f"{gh['total']:,}", "contributions this year"),
        (str(current), "day current streak"),
        (str(longest), "day longest streak"),
        (str(best), f"best day · {dt.date.fromisoformat(best_date):%d %b}"),
    ]
    out = []
    sw = W / len(stats)
    for k, (num, label) in enumerate(stats):
        x = sw * k + sw / 2
        out.append(text(x, 44, num, 30, P["accent_text"], SANS, 800, "middle"))
        out.append(text(x, 66, label.upper(), 10.5, P["muted"], MONO, 600, "middle", 'letter-spacing="1.2"'))

    x0, x1, y0, y1 = 40, W - 20, 100, H - 34
    top = max(weeks) or 1
    for g in range(4):  # grid
        y = y1 - (y1 - y0) * g / 3
        out.append(f'<line x1="{x0}" y1="{y:.0f}" x2="{x1}" y2="{y:.0f}" stroke="{P["faint"]}" stroke-dasharray="2 6"/>')
        out.append(text(x0 - 8, y + 4, str(round(top * g / 3)), 10, P["muted"], MONO, 500, "end"))
    n = len(weeks)
    pts = [(x0 + (x1 - x0) * k / max(n - 1, 1), y1 - (y1 - y0) * v / top) for k, v in enumerate(weeks)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f},{y1} L{pts[0][0]:.1f},{y1} Z"
    length = int(sum(math.dist(pts[k], pts[k + 1]) for k in range(n - 1))) + 10
    out.insert(0, f"""<defs><linearGradient id="fillG" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{P['accent']}" stop-opacity="0.35"/><stop offset="1" stop-color="{P['accent']}" stop-opacity="0"/></linearGradient></defs>""")
    out.append(
        f'<path d="{area}" fill="url(#fillG)" opacity="0"><animate attributeName="opacity" values="0;1" '
        f'begin="1.2s" dur="1s" fill="freeze"/></path>'
    )
    out.append(
        f'<path d="{line}" fill="none" stroke="{P["accent"]}" stroke-width="2.5" stroke-linejoin="round" '
        f'stroke-dasharray="{length}" stroke-dashoffset="{length}"><animate attributeName="stroke-dashoffset" '
        f'values="{length};0" dur="2s" fill="freeze"/></path>'
    )
    lx, ly = pts[-1]
    out.append(
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{P["accent"]}"/>'
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="none" stroke="{P["accent"]}" stroke-width="2">'
        f'<animate attributeName="r" values="4;14" dur="1.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0" dur="1.8s" repeatCount="indefinite"/></circle>'
    )
    last_month = dt.date.fromisoformat(week_dates[0]).month
    for k, ds in enumerate(week_dates):
        d = dt.date.fromisoformat(ds)
        if d.month != last_month:  # label each month at its first full week
            last_month = d.month
            out.append(text(pts[k][0], H - 12, f"{d:%b}".upper(), 10, P["muted"], MONO, 600, "middle"))
    return svg(W, H, "".join(out), "GitHub activity over the last year")


def wrap(s: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if len(trial) * size * 0.54 > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur] if cur else lines


def card_icon(kind: str, x: float, y: float, P: dict) -> str:
    a = P["accent"]
    if kind == "layers":
        return "".join(
            f'<path d="M{x} {y+k*9-10} l18 -9 l18 9 l-18 9 z" transform="translate(-18 0)" fill="none" stroke="{a}" '
            f'stroke-width="1.8" stroke-linejoin="round"><animate attributeName="opacity" values="0.35;1;0.35" '
            f'dur="2.4s" begin="{k*0.4}s" repeatCount="indefinite"/></path>'
            for k in range(3)
        )
    if kind == "chip":
        pins = "".join(
            f'<line x1="{x-10+k*10}" y1="{y-20}" x2="{x-10+k*10}" y2="{y-14}" stroke="{a}" stroke-width="2"/>'
            f'<line x1="{x-10+k*10}" y1="{y+14}" x2="{x-10+k*10}" y2="{y+20}" stroke="{a}" stroke-width="2"/>'
            f'<line x1="{x-20}" y1="{y-10+k*10}" x2="{x-14}" y2="{y-10+k*10}" stroke="{a}" stroke-width="2"/>'
            f'<line x1="{x+14}" y1="{y-10+k*10}" x2="{x+20}" y2="{y-10+k*10}" stroke="{a}" stroke-width="2"/>'
            for k in range(3)
        )
        return pins + (
            f'<rect x="{x-14}" y="{y-14}" width="28" height="28" rx="4" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="2" fill="{a}">'
            f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2s" repeatCount="indefinite"/></rect>'
        )
    if kind == "eye":
        return (
            f'<path d="M{x-22} {y} Q{x} {y-20} {x+22} {y} Q{x} {y+20} {x-22} {y} z" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="6" fill="{a}"><animate attributeName="cx" '
            f'values="{x-7};{x+7};{x-7}" dur="3s" repeatCount="indefinite"/></circle>'
        )
    if kind == "matrix":
        return "".join(
            f'<circle cx="{x-15+c*10}" cy="{y-15+r*10}" r="3.4" fill="{a}"><animate attributeName="opacity" '
            f'values="0.2;1;0.2" dur="2.4s" begin="{(r+c)*0.2:.1f}s" repeatCount="indefinite"/></circle>'
            for r in range(4) for c in range(4)
        )
    if kind == "wave":
        return "".join(
            f'<line x1="{x-18+k*9}" x2="{x-18+k*9}" y1="{y-h}" y2="{y+h}" stroke="{a}" stroke-width="3" stroke-linecap="round">'
            f'<animate attributeName="y1" values="{y-h};{y-4};{y-h}" dur="1.2s" begin="{k*0.15:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{y+h};{y+4};{y+h}" dur="1.2s" begin="{k*0.15:.2f}s" repeatCount="indefinite"/></line>'
            for k, h in enumerate((8, 15, 20, 13, 7))
        )
    if kind == "socket":        # two rows of mikroBUS pins
        return (
            f'<rect x="{x-16}" y="{y-20}" width="32" height="40" rx="4" fill="none" stroke="{a}" stroke-width="2"/>'
            + "".join(
                f'<rect x="{x+side}" y="{y-15+k*8}" width="5" height="5" fill="{a}"><animate attributeName="opacity" '
                f'values="0.3;1;0.3" dur="2s" begin="{k*0.25}s" repeatCount="indefinite"/></rect>'
                for side in (-11, 6) for k in range(4)
            )
        )
    if kind == "phone":
        return (
            f'<rect x="{x-12}" y="{y-21}" width="24" height="42" rx="5" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<line x1="{x-3}" y1="{y+16}" x2="{x+3}" y2="{y+16}" stroke="{a}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M{x} {y+4} l-6 -6 a3.6 3.6 0 0 1 6 -4 a3.6 3.6 0 0 1 6 4 z" fill="{a}"><animate attributeName="opacity" '
            f'values="0.4;1;0.4" dur="1.6s" repeatCount="indefinite"/></path>'
        )
    # cube
    return (
        f'<g fill="none" stroke="{a}" stroke-width="2" stroke-linejoin="round">'
        f'<path d="M{x} {y-20} L{x+18} {y-10} L{x+18} {y+10} L{x} {y+20} L{x-18} {y+10} L{x-18} {y-10} Z"/>'
        f'<path d="M{x-18} {y-10} L{x} {y} L{x+18} {y-10} M{x} {y} L{x} {y+20}"/>'
        f'<animateTransform attributeName="transform" type="rotate" values="0 {x} {y};-8 {x} {y};8 {x} {y};0 {x} {y}" '
        f'dur="5s" repeatCount="indefinite"/></g>'
    )


def repo_card(spec: dict, data: dict, stars: dict, P: dict) -> str:
    W, H = 600, 200
    owner, name = spec["slug"].split("/")
    desc = spec["desc"].format(vendors=len(data["vendors"]), mcus=kfmt(data["mcus"]))
    star, fork = stars.get(spec["key"], (spec["stars"], spec["forks"]))
    out = [
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{P["panel2"]}" stroke="{P["border"]}"/>',
        f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="{P["accent"]}" '
        f'stroke-width="1.5" stroke-dasharray="90 {2*(W+H)}" opacity="0.8">'
        f'<animate attributeName="stroke-dashoffset" values="0;-{2*(W+H)}" dur="9s" repeatCount="indefinite"/></rect>',
        f'<rect x="24" y="1" width="44" height="3" rx="1.5" fill="{P["accent"]}"/>',
        text(26, 38, f"{owner} /", 13, P["muted"], MONO, 500),
        text(26, 64, spec["title"], 22, P["fg"], SANS, 800),
        card_icon(spec["icon"], W - 52, 50, P),
    ]
    for k, line in enumerate(wrap(desc, 14, W - 60)[:3]):
        out.append(text(26, 96 + 21 * k, line, 14, P["muted"], SANS, 400))
    y = H - 26
    lang, color = spec["lang"]
    out.append(f'<circle cx="32" cy="{y-4}" r="6" fill="{color}"/>')
    out.append(text(44, y, lang, 12.5, P["fg"], SANS, 500))
    x = 44 + len(lang) * 12.5 * 0.55 + 18
    for tag in spec["tags"]:
        w = mono_w(tag, 11) + 16
        out.append(
            f'<rect x="{x:.1f}" y="{y-16}" width="{w:.1f}" height="21" rx="10.5" fill="none" stroke="{P["border"]}"/>'
            + text(x + w / 2, y - 1.5, tag, 11, P["muted"], MONO, 500, "middle")
        )
        x += w + 6
    if star or fork:
        out.append(text(W - 26, y, f"★ {star}   ⑂ {fork}", 13, P["muted"], MONO, 600, "end"))
    return svg(W, H, "".join(out), f"{owner}/{name}: {desc}")


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--core-packages", required=True, type=Path, help="path to a core_packages git checkout")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "assets")
    args = ap.parse_args()

    data = collect(args.core_packages)
    args.out.mkdir(parents=True, exist_ok=True)

    # GitHub data needs a token (the Action passes GITHUB_TOKEN). Without one the
    # activity SVG is left as it is and cards use the fallback star counts above.
    token = os.environ.get("GITHUB_TOKEN")
    gh = github_fetch(token) if token else None
    if not gh:
        print("GITHUB_TOKEN not set: activity SVG skipped, cards use fallback star counts")

    for theme, P in PALETTES.items():
        for spec in FEATURED:
            card = repo_card(spec, data, gh["stars"] if gh else {}, P)
            (args.out / f"repo_{spec['key']}_{theme}.svg").write_text(card, encoding="utf-8")
        if gh:
            (args.out / f"activity_{theme}.svg").write_text(activity(gh, P), encoding="utf-8")
        files = {
            "header": header(P),
            "orbit": orbit(data, P),
            "numbers": numbers(data, P),
            "pinout": pinout(P),
            "terminal": terminal(data, P),
            "timeline": timeline(P),
            "divider": divider(P),
        }
        for name, content in files.items():
            (args.out / f"{name}_{theme}.svg").write_text(content, encoding="utf-8")

    print(f"{len(data['vendors'])} vendors, {len(data['arches'])} arches, {data['mcus']} MCUs")
    for v, n in data["vendors"]:
        print(f"  {vendor_info(v)[0]:<14} {n}")


if __name__ == "__main__":
    main()
