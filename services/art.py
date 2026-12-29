"""Drawn art for the case files: suspect portraits and photo scenes.
Every image is built from a hash of its name, so the same person or photo always looks the same.
Real pictures placed in static/evidence/<EVIDENCE-ID>.jpg replace the drawn photo automatically."""
import hashlib
import os

from markupsafe import Markup, escape

SKIN = ["#f3cfb0", "#e3b089", "#c98d62", "#966240", "#653f29"]
HAIR = ["#241e1b", "#5c3d24", "#b88d48", "#8f969e", "#7d2828", "#352620"]
BACKDROP = [
    ("#222c3c", "#121821"),
    ("#3a273f", "#1a111d"),
    ("#243b33", "#101c18"),
    ("#443522", "#1e170e"),
    ("#3d2228", "#1a0e11"),
    ("#21353d", "#0e181c"),
]
CLOTH = ["#2d4563", "#642b35", "#315b42", "#4e335c", "#5e4e2a", "#323741"]
COLLAR = ["#ede6d6", "#d8cfbe", "#241f24", "#7a1c2c"]


def _h(text: str) -> bytes:
    return hashlib.sha256(str(text).encode("utf-8")).digest()


def portrait_svg(name: str):
    h = _h(name)
    gid = f"p{h[0]:02x}{h[1]:02x}{h[2]:02x}"
    skin = SKIN[h[0] % len(SKIN)]
    hair = HAIR[h[1] % len(HAIR)]
    bg_top, bg_bot = BACKDROP[h[2] % len(BACKDROP)]
    cloth = CLOTH[h[5] % len(CLOTH)]
    collar = COLLAR[h[6] % len(COLLAR)]
    style = h[3] % 6
    glasses = h[4] % 3 == 0
    facial_hair = (h[7] % 4 == 0) and style in (0, 3, 4, 5)

    if style == 0:  # Swept noir side-part
        hair_back = ""
        hair_front = (
            f'<path d="M35 53 Q34 23 60 22 Q86 23 85 53 Q77 35 58 34 Q42 35 35 53 Z" fill="{hair}"/>'
            f'<path d="M39 36 Q52 28 70 33" stroke="#ffffff" stroke-opacity="0.14" stroke-width="2" fill="none"/>'
        )
    elif style == 1:  # Long wavy bob
        hair_back = (
            f'<path d="M29 58 Q26 19 60 18 Q94 19 91 58 L93 96 Q79 88 76 72 L44 72 Q41 88 27 96 Z" fill="{hair}"/>'
        )
        hair_front = (
            f'<path d="M35 53 Q36 26 60 24 Q84 26 85 53 Q74 37 60 37 Q46 37 35 53 Z" fill="{hair}"/>'
            f'<path d="M39 38 Q56 26 78 36" stroke="#ffffff" stroke-opacity="0.12" stroke-width="2" fill="none"/>'
        )
    elif style == 2:  # High bun
        hair_back = f'<circle cx="60" cy="19" r="11" fill="{hair}"/><circle cx="57" cy="16" r="4" fill="#fff" opacity="0.12"/>'
        hair_front = (
            f'<path d="M35 52 Q36 26 60 25 Q84 26 85 52 Q75 38 60 38 Q45 38 35 52 Z" fill="{hair}"/>'
        )
    elif style == 3:  # Curly textured crop
        hair_back = ""
        hair_front = (
            f'<g fill="{hair}">'
            f'<circle cx="43" cy="36" r="9"/><circle cx="53" cy="29" r="10"/>'
            f'<circle cx="66" cy="29" r="10"/><circle cx="77" cy="36" r="9"/>'
            f'<circle cx="38" cy="46" r="7"/><circle cx="82" cy="46" r="7"/>'
            f'</g>'
        )
    elif style == 4:  # Detective fedora
        hair_back = (
            f'<path d="M36 53 Q38 34 60 34 Q82 34 84 53 Z" fill="{hair}"/>'
        )
        hair_front = (
            f'<path d="M30 39 Q34 14 60 15 Q86 14 90 39 Z" fill="#231c20"/>'
            f'<rect x="31" y="32" width="58" height="6" rx="1" fill="#7a1c2c"/>'
            f'<ellipse cx="60" cy="40" rx="40" ry="7" fill="#181317"/>'
            f'<ellipse cx="60" cy="42" rx="34" ry="4" fill="#000" opacity="0.3"/>'
        )
    else:  # Short classic crop
        hair_back = ""
        hair_front = (
            f'<path d="M36 51 Q38 25 60 24 Q82 25 84 51 Q78 39 60 37 Q42 39 36 51 Z" fill="{hair}"/>'
        )

    beard = ""
    if facial_hair:
        beard = (
            f'<path d="M39 64 Q41 85 60 86 Q79 85 81 64 Q76 74 60 76 Q44 74 39 64 Z" fill="{hair}" opacity="0.82"/>'
        )

    glass = ""
    if glasses:
        glass = (
            '<rect x="42" y="53" width="15" height="10" rx="2.5" fill="rgba(255,255,255,0.08)" stroke="#1b171b" stroke-width="2"/>'
            '<rect x="63" y="53" width="15" height="10" rx="2.5" fill="rgba(255,255,255,0.08)" stroke="#1b171b" stroke-width="2"/>'
            '<line x1="57" y1="57" x2="63" y2="57" stroke="#1b171b" stroke-width="2"/>'
            '<line x1="44" y1="55" x2="50" y2="61" stroke="#fff" stroke-opacity="0.28" stroke-width="1.2"/>'
        )

    svg = (
        f'<svg viewBox="0 0 120 120" width="100%" role="img" aria-label="Portrait">'
        f'<defs>'
        f'<radialGradient id="{gid}bg" cx="50%" cy="38%" r="70%">'
        f'<stop offset="0%" stop-color="{bg_top}"/><stop offset="100%" stop-color="{bg_bot}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid}sh" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#000" stop-opacity="0.28"/>'
        f'<stop offset="45%" stop-color="#000" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#fff" stop-opacity="0.1"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect width="120" height="120" fill="url(#{gid}bg)"/>'
        f'<circle cx="60" cy="48" r="44" fill="#fff" opacity="0.04"/>'
        f'{hair_back}'
        # Coat & lapels
        f'<path d="M10 120 Q18 88 60 84 Q102 88 110 120 Z" fill="{cloth}"/>'
        f'<path d="M46 86 L60 112 L74 86 L68 83 L60 95 L52 83 Z" fill="{collar}"/>'
        f'<path d="M41 87 L60 116 L46 120 L34 91 Z" fill="#000" opacity="0.22"/>'
        f'<path d="M79 87 L60 116 L74 120 L86 91 Z" fill="#000" opacity="0.22"/>'
        # Neck + cast shadow
        f'<rect x="51" y="75" width="18" height="14" rx="4" fill="{skin}"/>'
        f'<ellipse cx="60" cy="79" rx="10" ry="5" fill="#000" opacity="0.2"/>'
        # Ears
        f'<ellipse cx="36" cy="59" rx="4.2" ry="6.2" fill="{skin}"/>'
        f'<ellipse cx="84" cy="59" rx="4.2" ry="6.2" fill="{skin}"/>'
        # Head + directional noir shading
        f'<ellipse cx="60" cy="56" rx="23" ry="27" fill="{skin}"/>'
        f'<ellipse cx="60" cy="56" rx="23" ry="27" fill="url(#{gid}sh)"/>'
        f'{beard}'
        # Brows, eyes, iris highlights, nose, mouth
        f'<path d="M44 49 Q50 45.5 57 48.5" stroke="{hair}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        f'<path d="M63 48.5 Q70 45.5 76 49" stroke="{hair}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="50" cy="58" rx="3.4" ry="2.6" fill="#fffaf2"/>'
        f'<ellipse cx="70" cy="58" rx="3.4" ry="2.6" fill="#fffaf2"/>'
        f'<circle cx="50.5" cy="58" r="2.2" fill="#1d181a"/><circle cx="70.5" cy="58" r="2.2" fill="#1d181a"/>'
        f'<circle cx="51.3" cy="57.2" r="0.8" fill="#fff"/><circle cx="71.3" cy="57.2" r="0.8" fill="#fff"/>'
        f'<path d="M60 55 L58 65 L62 66" stroke="#000" stroke-opacity="0.22" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        f'<path d="M52 72 Q60 76.5 68 72" stroke="#6e3228" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
        f'{hair_front}'
        f'{glass}'
        # Subtle archival corner frame
        f'<path d="M5 14 L5 5 L14 5 M106 5 L115 5 L115 14 M5 106 L5 115 L14 115 M106 115 L115 115 L115 106" '
        f'stroke="#d4af37" stroke-opacity="0.45" stroke-width="1.5" fill="none"/>'
        f'</svg>'
    )
    return Markup(svg)


def photo_art(seed: str, label: str):
    h = _h(seed)
    gid = f"ph{h[0]:02x}{h[1]:02x}{h[2]:02x}"
    palettes = [
        ("#0f1b2b", "#2a4359", "#e0a96d"),
        ("#1f1526", "#42274a", "#e88b72"),
        ("#122320", "#254641", "#9ec9c3"),
        ("#1f1712", "#473322", "#e8c488"),
        ("#221218", "#4d2331", "#f0b4a0"),
    ]
    sky, mid, glow = palettes[h[0] % len(palettes)]
    kind = h[2] % 6

    if kind == 0:  # Coastal lighthouse + sweeping beam
        scene = (
            '<path d="M0 78 Q40 72 80 78 T160 76 L160 110 L0 110 Z" fill="#0d1722"/>'
            '<path d="M0 86 Q30 82 60 86 T120 85 T160 88" stroke="#9ec9c3" stroke-opacity="0.25" stroke-width="1.2" fill="none"/>'
            '<path d="M18 78 L52 66 L76 78 Z" fill="#181c22"/>'
            '<polygon points="56,30 66,30 70,74 52,74" fill="#d9d1c3"/>'
            '<rect x="54" y="42" width="14" height="6" fill="#8b1e2f"/>'
            '<rect x="53" y="56" width="16" height="6" fill="#8b1e2f"/>'
            '<rect x="55" y="24" width="12" height="7" fill="#1a1a1f"/>'
            f'<polygon points="61,27 160,10 160,44" fill="{glow}" opacity="0.26"/>'
            f'<circle cx="61" cy="27" r="4" fill="#fff3c4"/>'
        )
    elif kind == 1:  # Misty mountain lodge
        scene = (
            '<polygon points="0,78 42,32 84,78" fill="#17202e"/>'
            '<polygon points="64,78 118,22 160,74 160,78" fill="#1d2738"/>'
            '<rect x="0" y="76" width="160" height="34" fill="#141820"/>'
            '<rect x="50" y="54" width="56" height="28" fill="#3b2820"/>'
            '<polygon points="44,56 78,36 112,56" fill="#241915"/>'
            f'<rect x="60" y="62" width="10" height="10" fill="{glow}"/>'
            f'<rect x="86" y="62" width="10" height="10" fill="{glow}"/>'
            '<polygon points="24,80 31,48 38,80" fill="#13221d"/>'
            '<polygon points="122,82 130,44 138,82" fill="#13221d"/>'
            '<rect x="0" y="74" width="160" height="10" fill="#fff" opacity="0.06"/>'
        )
    elif kind == 2:  # Rain-slicked streetlamp alley
        scene = (
            '<rect x="0" y="12" width="44" height="80" fill="#14131a"/>'
            '<rect x="116" y="6" width="44" height="86" fill="#14131a"/>'
            '<rect x="0" y="84" width="160" height="26" fill="#1a191f"/>'
            '<rect x="86" y="34" width="3" height="54" fill="#2e2d35"/>'
            f'<circle cx="87.5" cy="34" r="24" fill="{glow}" opacity="0.16"/>'
            f'<circle cx="87.5" cy="34" r="6" fill="#fff1bf"/>'
            f'<ellipse cx="87.5" cy="94" rx="22" ry="4" fill="{glow}" opacity="0.22"/>'
            '<path d="M22 0 L12 84 M60 0 L50 84 M102 0 L92 84 M142 0 L132 84" stroke="#fff" stroke-opacity="0.12" stroke-width="0.9"/>'
        )
    elif kind == 3:  # Midnight train viaduct
        scene = (
            '<circle cx="128" cy="24" r="11" fill="#f3e9d2" opacity="0.85"/>'
            '<path d="M0 64 L160 64 L160 72 L0 72 Z" fill="#17161d"/>'
            '<path d="M18 72 L18 100 M52 72 L52 100 M86 72 L86 100 M120 72 L120 100" stroke="#17161d" stroke-width="8"/>'
            '<rect x="18" y="48" width="96" height="16" rx="2" fill="#231f28"/>'
            f'<rect x="26" y="53" width="9" height="6" fill="{glow}"/>'
            f'<rect x="42" y="53" width="9" height="6" fill="{glow}"/>'
            f'<rect x="58" y="53" width="9" height="6" fill="{glow}"/>'
            f'<rect x="74" y="53" width="9" height="6" fill="{glow}"/>'
            f'<rect x="90" y="53" width="9" height="6" fill="{glow}"/>'
            '<circle cx="110" cy="38" r="7" fill="#fff" opacity="0.16"/>'
            '<circle cx="96" cy="32" r="9" fill="#fff" opacity="0.12"/>'
            '<rect y="92" width="160" height="18" fill="#0d0d12"/>'
        )
    elif kind == 4:  # Observatory dome under stars
        scene = (
            '<g fill="#fff" opacity="0.7">'
            '<circle cx="18" cy="18" r="1"/><circle cx="38" cy="26" r="1.2"/><circle cx="64" cy="14" r="0.9"/>'
            '<circle cx="112" cy="20" r="1.1"/><circle cx="136" cy="14" r="1.3"/><circle cx="144" cy="36" r="0.9"/>'
            '</g>'
            '<path d="M0 86 Q80 62 160 86 L160 110 L0 110 Z" fill="#12141c"/>'
            '<rect x="54" y="54" width="52" height="30" fill="#242938"/>'
            '<path d="M52 56 A28 26 0 0 1 108 56 Z" fill="#2f3547"/>'
            '<line x1="80" y1="30" x2="96" y2="54" stroke="#0f1117" stroke-width="5"/>'
            f'<rect x="74" y="66" width="12" height="14" fill="{glow}" opacity="0.75"/>'
        )
    else:  # Archive room desk & brass lamp
        scene = (
            '<rect x="18" y="14" width="46" height="54" rx="22" fill="#1b2636" stroke="#120f12" stroke-width="3"/>'
            '<line x1="41" y1="14" x2="41" y2="68" stroke="#120f12" stroke-width="2"/>'
            '<line x1="18" y1="42" x2="64" y2="42" stroke="#120f12" stroke-width="2"/>'
            '<rect x="0" y="76" width="160" height="34" fill="#261b16"/>'
            '<rect x="108" y="58" width="22" height="4" rx="2" fill="#b8923e"/>'
            '<line x1="119" y1="58" x2="119" y2="76" stroke="#b8923e" stroke-width="2.5"/>'
            '<ellipse cx="119" cy="76" rx="10" ry="3" fill="#8f712f"/>'
            f'<polygon points="108,62 130,62 146,96 92,96" fill="{glow}" opacity="0.22"/>'
            '<rect x="78" y="74" width="22" height="10" fill="#e8e0cf"/>'
        )

    svg = (
        f'<svg viewBox="0 0 160 110" width="100%" role="img" aria-label="{escape(label)}">'
        f'<defs>'
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky}"/><stop offset="68%" stop-color="{mid}"/><stop offset="100%" stop-color="{glow}" stop-opacity="0.7"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid}v" cx="50%" cy="50%" r="65%">'
        f'<stop offset="60%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity="0.45"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect width="160" height="110" fill="url(#{gid})"/>'
        f'{scene}'
        f'<rect width="160" height="110" fill="url(#{gid}v)"/>'
        f'<rect x="3" y="3" width="154" height="104" fill="none" stroke="#f6f1e7" stroke-opacity="0.22" stroke-width="1"/>'
        f'</svg>'
    )
    return Markup(svg)


def _static_root():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


def portrait_for(name: str):
    """A real portrait if one is in static/portraits/<name-slug>.jpg, otherwise the drawn one."""
    slug = "-".join(str(name).lower().split())
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.exists(os.path.join(_static_root(), "portraits", f"{slug}.{ext}")):
            return Markup(f'<img src="/static/portraits/{escape(slug)}.{ext}" alt="Portrait of {escape(name)}" '
                          f'style="width:100%;height:100%;object-fit:cover;display:block;">')
    return portrait_svg(name)


def evidence_image_url(evidence_id: str):
    """Returns the static path of a real picture for this evidence, if one has been added."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        rel = f"static/evidence/{evidence_id}.{ext}"
        if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel)):
            return f"evidence/{evidence_id}.{ext}"
    return None
