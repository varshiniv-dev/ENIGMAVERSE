"""Drawn art for the case files: suspect portraits and photo scenes.
Every image is built from a hash of its name, so the same person or photo always looks the same.
Real pictures placed in static/evidence/<EVIDENCE-ID>.jpg replace the drawn photo automatically."""
import hashlib
import os

from markupsafe import Markup, escape

SKIN = ["#f1c9a5", "#e0ac83", "#c68a5f", "#8d5b3c", "#5e3b26"]
HAIR = ["#2a2320", "#6b4a2f", "#c9a25a", "#9aa1a8", "#8b2e2e"]
BACKDROP = ["#2e3a4f", "#4a3555", "#3f5a4a", "#5a4a2e", "#2f4650"]
CLOTH = ["#2f4a6b", "#6b2f3a", "#3a6b4a", "#5a3a6b", "#6b5a2f"]


def _h(text: str) -> bytes:
    return hashlib.sha256(str(text).encode("utf-8")).digest()


def portrait_svg(name: str):
    h = _h(name)
    skin, hair, back, cloth = SKIN[h[0] % 5], HAIR[h[1] % 5], BACKDROP[h[2] % 5], CLOTH[h[5] % 5]
    style, glasses = h[3] % 3, h[4] % 3 == 0
    if style == 0:
        hair_shape = f'<path d="M34 50 Q36 22 60 22 Q84 22 86 50 Q80 38 60 36 Q40 38 34 50 Z" fill="{hair}"/>'
    elif style == 1:
        hair_shape = (f'<path d="M30 60 Q28 20 60 18 Q92 20 90 60 L92 92 Q80 84 76 70 L44 70 Q40 84 28 92 Z" fill="{hair}"/>'
                      f'<path d="M36 52 Q38 28 60 26 Q82 28 84 52 Q74 40 60 40 Q46 40 36 52 Z" fill="{hair}"/>')
    else:
        hair_shape = (f'<circle cx="60" cy="24" r="12" fill="{hair}"/>'
                      f'<path d="M35 52 Q36 26 60 25 Q84 26 85 52 Q76 40 60 40 Q44 40 35 52 Z" fill="{hair}"/>')
    glass = ""
    if glasses:
        glass = ('<rect x="43" y="54" width="14" height="10" rx="3" fill="none" stroke="#1d1d1d" stroke-width="2"/>'
                 '<rect x="63" y="54" width="14" height="10" rx="3" fill="none" stroke="#1d1d1d" stroke-width="2"/>'
                 '<line x1="57" y1="58" x2="63" y2="58" stroke="#1d1d1d" stroke-width="2"/>')
    svg = (
        f'<svg viewBox="0 0 120 120" width="100%" role="img" aria-label="Portrait">'
        f'<rect width="120" height="120" fill="{back}"/>'
        f'<path d="M14 120 Q22 88 60 84 Q98 88 106 120 Z" fill="{cloth}"/>'
        f'<rect x="52" y="78" width="16" height="12" fill="{skin}"/>'
        f'<ellipse cx="60" cy="58" rx="23" ry="27" fill="{skin}"/>'
        f'{hair_shape}'
        f'<circle cx="51" cy="60" r="2.6" fill="#1d1d1d"/><circle cx="69" cy="60" r="2.6" fill="#1d1d1d"/>'
        f'<path d="M45 49 Q51 46 56 49" stroke="{hair}" stroke-width="2.2" fill="none"/>'
        f'<path d="M64 49 Q69 46 75 49" stroke="{hair}" stroke-width="2.2" fill="none"/>'
        f'<path d="M52 72 Q60 77 68 72" stroke="#7a3b2e" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        f'{glass}</svg>'
    )
    return Markup(svg)


def photo_art(seed: str, label: str):
    h = _h(seed)
    sky = ["#243b5a", "#3b2a4a", "#4a3a2a", "#1f3d3a", "#4a2a2a"][h[0] % 5]
    dusk = ["#f4a261", "#e76f51", "#ffd6a5", "#9ad1d4", "#cdb4db"][h[1] % 5]
    kind = h[2] % 3
    if kind == 0:
        scene = ('<rect x="30" y="58" width="60" height="34" fill="#2b2b33"/>'
                 '<polygon points="26,60 60,30 94,60" fill="#4b2e2e"/>'
                 '<rect x="52" y="72" width="16" height="20" fill="#f7d774"/>')
    elif kind == 1:
        scene = ('<rect x="56" y="54" width="8" height="38" fill="#3b2b1d"/>'
                 '<circle cx="60" cy="48" r="22" fill="#2f5d3a"/>'
                 '<circle cx="48" cy="56" r="10" fill="#3b7a4a"/>')
    else:
        scene = ('<rect x="58" y="36" width="4" height="56" fill="#444"/>'
                 '<circle cx="60" cy="34" r="8" fill="#ffe08a"/>'
                 '<path d="M60 34 L20 60 L20 70 Z" fill="#ffe08a" opacity="0.25"/>')
    svg = (
        f'<svg viewBox="0 0 160 110" width="100%" role="img" aria-label="{escape(label)}">'
        f'<defs><linearGradient id="g{h[3]}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{sky}"/><stop offset="1" stop-color="{dusk}"/></linearGradient></defs>'
        f'<rect width="160" height="110" fill="url(#g{h[3]})"/>'
        f'<rect y="92" width="160" height="18" fill="#1d1d22"/>'
        f'{scene}'
        f'<rect x="0" y="0" width="160" height="110" fill="none" stroke="#000" stroke-opacity="0.25" stroke-width="4"/>'
        f'</svg>'
    )
    return Markup(svg)


def evidence_image_url(evidence_id: str):
    """Returns the static path of a real picture for this evidence, if one has been added."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        rel = f"static/evidence/{evidence_id}.{ext}"
        if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel)):
            return f"evidence/{evidence_id}.{ext}"
    return None
