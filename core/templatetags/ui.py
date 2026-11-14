"""
Template helpers. Load them in a template with {% load ui %}, then:

    {% icon "play" %}            -> an SVG icon (also schematic symbols: "resistor", "diode"…)
    {{ course.icon|glyph }}      -> the course's symbol (or emoji)
    {{ course.pk|code }}         -> U07  (circuit-board style label)
    {{ course.price|taka }}      -> ৳1,500   (or "Free")
    {{ minutes|duration }}       -> 1h 35m
"""
from django import template
from django.contrib.humanize.templatetags.humanize import intcomma
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

# Simple line icons (24×24, stroke-based, in the style of Lucide icons).
ICONS = {
    "play": '<polygon points="6 3 20 12 6 21 6 3"/>',
    "play-circle": '<circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21v-1a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v1"/><path d="M16 3.1a4 4 0 0 1 0 7.8M22 21v-1a6 6 0 0 0-4-5.6"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "arrow-left": '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
    "arrow-up-right": '<path d="M7 17 17 7"/><path d="M7 7h10v10"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
    "zap": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/>',
    "smartphone": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "timer": '<path d="M10 2h4M12 14l3-3"/><circle cx="12" cy="14" r="8"/>',
    "copy": '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    "alert": '<circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    "log-out": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"/>',
    "receipt": '<path d="M4 2v20l3-2 3 2 3-2 3 2 3-2 1 .67V2l-1 .67L16 1l-3 2-3-2-3 2-3-1.33Z"/><path d="M8 7h8M8 11h8M8 15h5"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "sparkles": '<path d="M9.94 14.06 8 20l-1.94-5.94L0 12l6.06-1.94L8 4l1.94 6.06L16 12Z" transform="translate(2 -1) scale(.9)"/><path d="M19 2v4M17 4h4M19 16v4M17 18h4"/>',
    "monitor": '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "rotate": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
}

# Electrical schematic symbols — used for categories and course covers.
SYMBOLS = {
    "resistor": '<path d="M1 12h4l1.5-4 2.5 8 2.5-8 2.5 8 2.5-8 1.5 4h5"/>',
    "capacitor": '<path d="M1 12h9M14 12h9M10 5v14M14 5v14"/>',
    "battery": '<path d="M1 12h8M15 12h8M9 6v12M12 9v6M15 6v12"/><path d="M18 4h3M19.5 2.5v3" stroke-width="1.5"/>',
    "diode": '<path d="M1 12h7M16 12h7M16 6v12"/><path d="M8 6v12l8-6z"/>',
    "led": '<path d="M1 14h6M15 14h8M15 8v12"/><path d="M7 8v12l8-6z"/><path d="m14 5 3-3M17.5 6.5l3-3M17 2h0M15 2h2v2M18.5 3.5h2v2"/>',
    "inductor": '<path d="M1 14h3c0-5 4-5 4 0 0-5 4-5 4 0 0-5 4-5 4 0 0-5 4-5 4 0h4"/>',
    "ground": '<path d="M12 2v10M4 12h16M7.5 16h9M10.5 20h3"/>',
    "transistor": '<circle cx="13" cy="12" r="9"/><path d="M2 12h7M9 7v10M9 10l6-4.5V2M9 14l6 4.5V22"/><path d="m13 18.6 2 .2-.3-2"/>',
    "chip": '<rect x="6" y="4" width="12" height="16" rx="1.5"/><path d="M2 8h4M2 12h4M2 16h4M18 8h4M18 12h4M18 16h4M10 4a2 2 0 0 0 4 0"/>',
    "wave": '<path d="M1 12c2.2-7.5 5.8-7.5 8 0s5.8 7.5 8 0 3.5-5.5 6-5"/>',
    "ac": '<circle cx="12" cy="12" r="9"/><path d="M6.5 12c1.4-3.5 4.1-3.5 5.5 0s4.1 3.5 5.5 0"/>',
    "opamp": '<path d="M5 3v18l16-9z"/><path d="M1 8h4M1 16h4M21 12h2M7.5 8h3M9 6.5v3M7.5 16h3"/>',
    "switch": '<path d="M1 15h5M18 15h5M7 14.5 16.5 8"/><circle cx="6.5" cy="15" r="1.3"/><circle cx="17.5" cy="15" r="1.3"/>',
    "lamp": '<circle cx="12" cy="12" r="7"/><path d="m7 7 10 10M17 7 7 17M1 12h4M19 12h4"/>',
    "motor": '<circle cx="12" cy="12" r="8"/><path d="M8.5 15.5v-7l3.5 4.5 3.5-4.5v7M1 12h3M20 12h3"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "sigma": '<path d="M18 5H6l6.5 7L6 19h12"/>',
    "atom": '<circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="10" ry="3.8"/><ellipse cx="12" cy="12" rx="10" ry="3.8" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="3.8" transform="rotate(120 12 12)"/>',
    "antenna": '<path d="M12 10v12M8 22h8M12 10 7 3M12 10l5-7M7 3h10"/><path d="M4.5 8.5a8 8 0 0 1 0-7M19.5 8.5a8 8 0 0 0 0-7"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    "shield-lock": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><rect x="9" y="11" width="6" height="5" rx="1"/><path d="M10 11V9.5a2 2 0 0 1 4 0V11"/>',
}
ICONS.update(SYMBOLS)


@register.simple_tag
def icon(name, extra_class=""):
    paths = ICONS.get(name, ICONS["info"])
    return format_html(
        '<svg class="icon {}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>',
        extra_class, mark_safe(paths),  # paths are our own constants above, never user input
    )


@register.filter
def taka(value):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
    return "Free" if value == 0 else f"৳{intcomma(value)}"


@register.filter
def duration(minutes):
    try:
        minutes = int(minutes)
    except (TypeError, ValueError):
        return ""
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"{hours}h {mins}m"
    return f"{hours}h" if hours else f"{mins}m"


@register.filter
def glyph(value):
    """A course/category icon: a schematic symbol if it's a known name, else the text (e.g. an emoji)."""
    value = (value or "").strip()
    if value in SYMBOLS:
        return icon(value, "glyph")
    return value


@register.filter
def code(value, prefix="U"):
    """A circuit-board style designator, e.g. 7 -> U07."""
    try:
        return f"{prefix}{int(value):02d}"
    except (TypeError, ValueError):
        return prefix


# Reference letters used on real circuit boards: R for resistors, U for chips…
DESIGNATOR_LETTERS = {
    "resistor": "R", "capacitor": "C", "diode": "D", "led": "D", "inductor": "L",
    "transistor": "Q", "chip": "U", "opamp": "U", "battery": "BT", "switch": "SW",
    "lamp": "LP", "motor": "M", "antenna": "ANT", "ac": "V", "ground": "GND",
}


@register.filter
def designator(icon_name, number):
    """{{ category.icon|designator:forloop.counter }} -> R1, U2, X3…"""
    return f"{DESIGNATOR_LETTERS.get((icon_name or '').strip(), 'U')}{number}"
