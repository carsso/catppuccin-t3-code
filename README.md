# Catppuccin for T3 Code

[Catppuccin](https://catppuccin.com) themes for [T3 Code](https://t3.codes): Latte, Frappé, Macchiato and Mocha. Colors follow the Catppuccin VS Code theme: crust title bars, a mantle sidebar, surface0 selections, and mauve for icons, the send button, focus rings and the thread title.

| Latte | Frappé |
|---|---|
| ![Latte](assets/latte.png) | ![Frappé](assets/frappe.png) |
| Macchiato | Mocha |
| ![Macchiato](assets/macchiato.png) | ![Mocha](assets/mocha.png) |

## Install

1. Download a theme from [`themes/`](themes).
2. In T3 Code, open Settings → Appearance → Themes, click "Add theme" and pick the file.
3. Choose the theme. Latte goes in the light slot, the three others in the dark slot.

On the machine that runs the T3 Code server, you can also copy the files to `~/.t3/userdata/themes/`. They show up in the theme list without a restart.

## Code highlighting

T3 Code always renders code with the Shiki `pierre-dark` and `pierre-light` themes. Each theme ships CSS that swaps those colors for Catppuccin ones and adds the italics of the VS Code theme (comments, functions, types, parameters). In light mode T3 darkens the `pierre-light` colors for contrast before rendering them, so `build.py` applies the same adjustment to find the colors to replace.

## Diff viewer and file editor

The diff viewer and the file editor render inside a shadow DOM, where a theme's CSS only reaches inherited CSS variables. The background, added and removed lines, change markers (modified files are yellow, as in VS Code), selection and cursor follow the theme. Syntax colors there are inline styles set by pierre, so they stay pierre colors.

## Limitations

- Syntax colors follow Catppuccin in chat code blocks only. Diffs and the file editor keep pierre's syntax colors (see above).
- Pierre gives some scopes the same color, so Catppuccin cannot tell them apart. In type annotations, `string` and `boolean` come out yellow like class names. In Latte, parameters share the punctuation color.
- Terminal ANSI colors cannot be themed.

Tested with T3 Code 0.1.11. The CSS relies on class names and `data-` attributes from that version, so a later release can break parts of it.

## Build

The four JSON files come from `build.py`, which holds the Catppuccin palettes and the role mapping. After changing it:

```sh
python3 build.py
```

## Credits

Palettes by [Catppuccin](https://github.com/catppuccin/catppuccin). This port is not affiliated with the Catppuccin organization.
