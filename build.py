#!/usr/bin/env python3
"""Generate the Catppuccin themes for T3 Code into themes/."""
import json
from pathlib import Path

# https://catppuccin.com/palette
PALETTES = {
    "latte": {
        "name": "Latte", "appearance": "light",
        "rosewater": "#dc8a78", "flamingo": "#dd7878", "pink": "#ea76cb", "mauve": "#8839ef",
        "red": "#d20f39", "maroon": "#e64553", "peach": "#fe640b", "yellow": "#df8e1d",
        "green": "#40a02b", "teal": "#179299", "sky": "#04a5e5", "sapphire": "#209fb5",
        "blue": "#1e66f5", "lavender": "#7287fd", "text": "#4c4f69", "subtext1": "#5c5f77",
        "subtext0": "#6c6f85", "overlay2": "#7c7f93", "overlay1": "#8c8fa1", "overlay0": "#9ca0b0",
        "surface2": "#acb0be", "surface1": "#bcc0cc", "surface0": "#ccd0da", "base": "#eff1f5",
        "mantle": "#e6e9ef", "crust": "#dce0e8",
        # VS Code Catppuccin: button.hoverBackground, findMatch, findMatchHighlight
        "buttonHover": "#9c5af2", "findMatch": "#e6adbd", "findMatchHighlight": "#a9daf0",
    },
    "frappe": {
        "name": "Frappé", "appearance": "dark",
        "rosewater": "#f2d5cf", "flamingo": "#eebebe", "pink": "#f4b8e4", "mauve": "#ca9ee6",
        "red": "#e78284", "maroon": "#ea999c", "peach": "#ef9f76", "yellow": "#e5c890",
        "green": "#a6d189", "teal": "#81c8be", "sky": "#99d1db", "sapphire": "#85c1dc",
        "blue": "#8caaee", "lavender": "#babbf1", "text": "#c6d0f5", "subtext1": "#b5bfe2",
        "subtext0": "#a5adce", "overlay2": "#949cbb", "overlay1": "#838ba7", "overlay0": "#737994",
        "surface2": "#626880", "surface1": "#51576d", "surface0": "#414559", "base": "#303446",
        "mantle": "#292c3c", "crust": "#232634",
        "buttonHover": "#d9baed", "findMatch": "#674b59", "findMatchHighlight": "#506373",
    },
    "macchiato": {
        "name": "Macchiato", "appearance": "dark",
        "rosewater": "#f4dbd6", "flamingo": "#f0c6c6", "pink": "#f5bde6", "mauve": "#c6a0f6",
        "red": "#ed8796", "maroon": "#ee99a0", "peach": "#f5a97f", "yellow": "#eed49f",
        "green": "#a6da95", "teal": "#8bd5ca", "sky": "#91d7e3", "sapphire": "#7dc4e4",
        "blue": "#8aadf4", "lavender": "#b7bdf8", "text": "#cad3f5", "subtext1": "#b8c0e0",
        "subtext0": "#a5adcb", "overlay2": "#939ab7", "overlay1": "#8087a2", "overlay0": "#6e738d",
        "surface2": "#5b6078", "surface1": "#494d64", "surface0": "#363a4f", "base": "#24273a",
        "mantle": "#1e2030", "crust": "#181926",
        "buttonHover": "#dac1f9", "findMatch": "#604456", "findMatchHighlight": "#455c6d",
    },
    "mocha": {
        "name": "Mocha", "appearance": "dark",
        "rosewater": "#f5e0dc", "flamingo": "#f2cdcd", "pink": "#f5c2e7", "mauve": "#cba6f7",
        "red": "#f38ba8", "maroon": "#eba0ac", "peach": "#fab387", "yellow": "#f9e2af",
        "green": "#a6e3a1", "teal": "#94e2d5", "sky": "#89dceb", "sapphire": "#74c7ec",
        "blue": "#89b4fa", "lavender": "#b4befe", "text": "#cdd6f4", "subtext1": "#bac2de",
        "subtext0": "#a6adc8", "overlay2": "#9399b2", "overlay1": "#7f849c", "overlay0": "#6c7086",
        "surface2": "#585b70", "surface1": "#45475a", "surface0": "#313244", "base": "#1e1e2e",
        "mantle": "#181825", "crust": "#11111b",
        "buttonHover": "#dec7fa", "findMatch": "#5e3f53", "findMatchHighlight": "#3e5767",
    },
}

# T3 Code renders code with Shiki pierre-dark / pierre-light; each entry maps
# (pierre-dark color, pierre-light color) to a Catppuccin color and font style.
# In light mode T3 darkens pierre-light colors first, see t3_light().
SYNTAX = [
    ("#737373", "#737373", "overlay2", "italic"),   # comments
    ("#5ecc71", "#199f43", "green", "normal"),      # strings
    ("#68cdf2", "#1ca1c7", "peach", "normal"),      # numbers
    ("#ffd452", "#d5a910", "peach", "normal"),      # constants
    ("#ffab16", "#d5901c", "red", "normal"),        # this, namespaces
    ("#ff678d", "#d32a61", "mauve", "normal"),      # keywords
    ("#ffa359", "#d47628", "text", "normal"),       # variables
    ("#a3a3a3", None, "maroon", "italic"),          # parameters (same as punctuation in pierre-light)
    ("#9d6afb", "#693acf", "blue", "italic"),       # functions
    ("#d568ea", "#a631be", "yellow", "italic"),     # types, classes
    ("#636363", "#636363", "overlay2", "normal"),   # punctuation
    ("#08c0ef", "#08c0ef", "teal", "normal"),       # operators
    ("#69b1ff", "#1a85d4", "peach", "normal"),      # decorators
    ("#ff855e", "#d5512f", "red", "normal"),        # tags
    ("#fafafa", "#0a0a0a", "text", "normal"),       # plain text
    ("#60d199", "#18a46c", "yellow", "normal"),     # attributes
    ("#64d1db", "#17a5af", "green", "normal"),      # regexp
    ("#61d5c0", "#16a994", "pink", "normal"),       # escapes
]


def t3_light(hex_color):
    """T3 Code darkens pierre-light colors for contrast (diffRendering: Ut/Kt, theme t3-light)."""
    def lum(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    def ratio(v):
        r, g, b = map(lum, v)
        return 0.74 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05)

    target = 6 if hex_color in ("#1ca1c7", "#636363", "#1a85d4") else 4.5
    v = list(rgb(hex_color))
    while ratio(v) < target:
        v = [int(x * 0.96) for x in v]
    return "#" + "".join(f"{x:02x}" for x in v)


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(top, bottom, alpha):
    """Composite `top` at `alpha` over opaque `bottom`."""
    t, b = rgb(top), rgb(bottom)
    return "#" + "".join(f"{round(b[i] + (t[i] - b[i]) * alpha):02x}" for i in range(3))


def colors(p):
    return {
        "canvas": p["base"],
        "chrome": p["crust"],
        "toolbar": p["crust"],
        "toolbarForeground": p["text"],
        "toolbarBorder": p["crust"],
        "toolbarControl": p["crust"],
        "toolbarControlForeground": p["text"],
        "toolbarControlHover": p["surface0"],
        "surface": p["base"],
        "surfaceRaised": p["surface0"],
        "surfaceOverlay": p["mantle"],
        "text": p["text"],
        "textMuted": p["subtext0"],
        "border": p["surface0"],
        "input": p["surface1"],
        "focus": p["mauve"],
        "accent": p["mauve"],
        "accentForeground": p["crust"],
        "secondary": p["surface2"],
        "secondaryForeground": p["text"],
        "muted": p["surface0"],
        "mutedForeground": p["subtext0"],
        "placeholder": p["overlay0"],
        "secondaryLabel": p["subtext1"],
        "iconMuted": p["mauve"],
        "error": p["red"],
        "errorForeground": p["red"],
        "errorSurface": mix(p["red"], p["base"], 0.15),
        "warning": p["yellow"],
        "warningForeground": p["yellow"],
        "warningSurface": mix(p["yellow"], p["base"], 0.15),
        "update": p["blue"],
        "updateForeground": p["blue"],
        "updateSurface": mix(p["blue"], p["base"], 0.15),
        "accentSurface": p["surface0"],
        "accentSurfaceForeground": p["text"],
        "messageSurface": p["surface0"],
        "messageForeground": p["text"],
        "messageAction": p["mauve"],
        "messageActionForeground": p["crust"],
        "messageActionHover": p["buttonHover"],
        "codeBackground": p["mantle"],
        "codeForeground": p["text"],
        "searchMatchBackground": p["findMatchHighlight"],
        "searchMatchForeground": p["text"],
        "searchMatchActiveBackground": p["findMatch"],
        "searchMatchActiveForeground": p["text"],
        "sidebar": p["mantle"],
        "sidebarForeground": p["text"],
        "sidebarMutedForeground": p["subtext0"],
        "sidebarControlSurface": p["surface0"],
        "sidebarRowHover": mix(p["surface0"], p["mantle"], 128 / 255),
        "sidebarRowActive": p["surface0"],
        "sidebarRowSelected": p["surface0"],
        "sidebarBorder": p["crust"],
        "terminalBackground": p["base"],
        "terminalForeground": p["text"],
        "terminalCursor": p["rosewater"],
        "terminalSelection": p["surface2"],
        "terminalScrollbar": p["surface2"] + "80",
        "terminalScrollbarHover": p["overlay0"],
    }


def css(p):
    s = ".dark " if p["appearance"] == "dark" else ":root:not(.dark) "
    root = ":root.dark" if p["appearance"] == "dark" else ":root:not(.dark)"
    r, g, b = rgb(p["mauve"])
    light = p["appearance"] == "light"
    pierre = "pierre-light" if light else "pierre-dark"
    lines = [
        f"{s}::selection {{ background: rgba({r},{g},{b},.3); color: inherit; }}",
        f"{s}.chat-markdown a {{ color: {p['blue']}; }}",
        f"{s}.chat-markdown a:hover {{ color: {p['sky']}; }}",
        f"{s}.chat-markdown :not(pre) > code {{ color: {p['text']}; background: {p['surface0']}; }}",
        f"{s}::-webkit-scrollbar-thumb {{ background: {p['surface2']}80; }}",
        f"{s}::-webkit-scrollbar-thumb:hover {{ background: {p['overlay0']}; }}",
        f"{s}[data-slot=\"scroll-area-thumb\"] {{ background: {p['surface2']}80; }}",
        "",
        "/* VS Code Catppuccin: icon.foreground, tab.activeForeground and sideBarTitle are mauve. */",
        f"{s}:is([data-chat-header], [data-thread-details-card], [data-chat-composer-form], "
        f".chat-markdown-codeblock-header, [data-timeline-row-kind], [data-slot=\"sidebar\"]) "
        f":is(button, a):not([class*=\"bg-primary\"]):not([class*=\"bg-message-action\"])"
        f":not([class*=\"bg-destructive\"]) svg.lucide {{ color: {p['mauve']}; }}",
        f"{s}[data-thread-details-card] svg.lucide {{ color: {p['mauve']}; }}",
        f"{s}[data-chat-header] h2 {{ color: {p['mauve']}; }}",
        f"{s}[data-slot=\"sidebar\"] a[href=\"/\"] {{ color: {p['mauve']}; }}",
        f"{s}[data-settings-page-scroll] h2, {s}nav[aria-label=\"Settings sections\"] h3 "
        f"{{ color: {p['mauve']}; }}",
        "",
        "/* Status and diff colors: T3 sets these outside the theme roles. Modified is yellow as in VS Code. */",
        f"{root} {{ --success: {p['green']}; --success-foreground: {p['green']}; "
        f"--info: {p['blue']}; --info-foreground: {p['blue']}; "
        f"--diff-addition: {p['green']}; --diff-addition-foreground: {p['green']}; "
        f"--diff-added-icon: {p['green']}; --diff-deletion: {p['red']}; "
        f"--diff-deletion-foreground: {p['red']}; --diff-modified-icon: {p['yellow']}; "
        f"--diffs-addition-color-override: {p['green']}; "
        f"--diffs-deletion-color-override: {p['red']}; --diffs-modified-color: {p['yellow']}; }}",
        "/* Diff viewer and file editor (shadow DOM): only inherited variables get through. */",
        f"{s}diffs-container {{ --diffs-editor-selection-bg: {p['overlay2']}{'4d' if light else '40'}; "
        f"--diffs-editor-cursor-fg: {p['rosewater']}; }}",
        "",
        f"/* Syntax: T3 always renders code with {pierre}; remap its colors to "
        f"Catppuccin {p['name']}. */",
    ]
    for dark_c, light_c, role, style in SYNTAX:
        src = t3_light(light_c) if light and light_c else dark_c
        if light and light_c is None:
            continue
        lines.append(
            f"{s}pre span[style*=\"color:{src}\" i]"
            f"{{color:{p[role]}!important;font-style:{style}!important}}"
        )
    return "\n".join(lines) + "\n"


def theme(p):
    return {
        "version": 1,
        "name": f"Catppuccin {p['name']}",
        "appearance": p["appearance"],
        "canvas": p["base"],
        "accent": p["mauve"],
        "colors": colors(p),
        "css": css(p),
    }


def main():
    out = Path(__file__).parent / "themes"
    out.mkdir(exist_ok=True)
    for flavor, palette in PALETTES.items():
        path = out / f"catppuccin-{flavor}.json"
        path.write_text(json.dumps(theme(palette), indent=2, ensure_ascii=False) + "\n")
        print(path)


if __name__ == "__main__":
    main()
