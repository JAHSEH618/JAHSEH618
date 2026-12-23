---
name: JAHSEH profile
description: A GitHub profile drawn as one screen of a 1990s pixel adventure game.
colors:
  window-indigo: "#1b2150"
  window-indigo-lit: "#2b3478"
  border-white: "#f4f1ea"
  rim-night: "#090b1c"
  text-white: "#f6f6fb"
  text-periwinkle: "#c3cbf2"
  text-quiet: "#98a2e2"
  rule-indigo: "#37428f"
  lamp-yellow: "#f6d27a"
  blossom-pale: "#f7b0c5"
  blossom: "#e8769a"
  blossom-deep: "#b13e53"
typography:
  display:
    fontFamily: "Jersey 25 (baked to bitmap)"
    fontSize: "50px"
    lineHeight: 1
  title:
    fontFamily: "Jersey 15 (baked to bitmap)"
    fontSize: "30px"
    lineHeight: 1
  body:
    fontFamily: "Departure Mono (baked to bitmap)"
    fontSize: "16px"
    lineHeight: 1.5
spacing:
  pixel: "2px"
  gutter: "24px"
  text-indent: "52px"
  line: "24px"
components:
  window:
    backgroundColor: "{colors.window-indigo}"
    textColor: "{colors.text-white}"
    padding: "18px 24px"
    width: "828px"
  plate:
    backgroundColor: "{colors.border-white}"
    textColor: "{colors.window-indigo}"
  choice-selected:
    backgroundColor: "{colors.border-white}"
    textColor: "{colors.window-indigo}"
    height: "54px"
    width: "828px"
  section-tab:
    backgroundColor: "{colors.window-indigo}"
    textColor: "{colors.text-periwinkle}"
    height: "32px"
---

# Design System: JAHSEH profile

## Overview

**Creative North Star: "The adventure-game screen"**

The page is one screen of a 1990s bishoujo adventure game. A painted scene with a heroine fills the top; a message window overlaps its lower edge and JAHSEH speaks in it; everything below is the game's own interface, where each bar is a choice the visitor can take. The scene changes with GitHub's theme, night for dark and afternoon for light, but the interface does not: the game brings its own light.

Every image is drawn on a pixel grid by `scripts/build.py` and shipped as SVG. One art pixel is two CSS pixels. Text is baked into shapes because GitHub shows these files as images.

**Key Characteristics:**
- One window skin, in both themes.
- White means "this is selected" or "this is the speaker's name", and nothing else.
- Gradients are ordered dithering, never smooth.
- Pink belongs to the cherry blossom; red, and the strip of pink dress under it, belong to the heroine.

## Colors

Deep indigo windows with a white pixel border, read against whatever ground GitHub gives the page.

### Primary
- **Window Indigo** (#1b2150): the fill of every window, tab and bar.
- **Border White** (#f4f1ea): the inner border of every window; as a fill, the name plate and the selected choice.

### Neutral
- **Rim Night** (#090b1c): the one-pixel rim outside the white border, and the frame of the scene.
- **Text White** (#f6f6fb): titles and names on a window.
- **Text Periwinkle** (#c3cbf2): running text on a window.
- **Text Quiet** (#98a2e2): tags, status, the hollow cursor.
- **Rule Indigo** (#37428f): dot leaders.

### Tertiary
- **Lamp Yellow** (#f6d27a): the advance mark in the message window, lit windows and the street lamp in the scene.
- **Blossom** (#f7b0c5, #e8769a, #b13e53): cherry blossom and petals only.

### Named Rules
**The White Rule.** A white fill marks the selected choice and the name plate. Nothing else is filled white.

**The Blossom Rule.** In the scene pink is blossom (trees, petals) and the heroine's own dress and blush; the interface has none.

## Typography

**Display Font:** Jersey 25, for the name. **Title Font:** Jersey 15, for what is spoken and what can be chosen: the message line and bar titles. **Body Font:** Departure Mono, the fixed-width text of the game. All three are rasterised once into `scripts/glyphs.json` and drawn pixel by pixel.

### Hierarchy
- **Display** (50px cap height): the name JAHSEH on its plate, once per page.
- **Title** (30px): the message line and the title of each bar.
- **Body** (16px, 24px line): descriptions, lists, tags, and the small caps on a section tab.

## Layout

A single column 828px wide, centred in GitHub's 846px content area. The scene, the selected choice and the three project bars are one paragraph, so they read as one list of choices at the small gap GitHub leaves between lines of images; the stack and the contributions are separate paragraphs. Inside a bar the cursor sits 26px from the left edge and all text starts at 52px. A section tab overlaps the top-left edge of the window it names, the way the name plate does.

On a phone the column scales down as a whole; nothing reflows.

## Elevation & Depth

Flat. No shadows. Depth comes from overlap: the message window overlaps the scene, and the name plate breaks the window's top-left corner.

## Shapes

Rectangles with a three-pixel chamfer at each corner. A window is three nested rectangles: rim, white border, fill. A plate is rim, an indigo band, then white, so it holds on GitHub's white page too. No rounded corners, no gradients inside the interface.

## Components

- **Window:** indigo fill, white border, dark rim. Holds a hollow cursor, a title, a status at the right, running text and a line of tags.
- **Name plate:** a white plate with indigo display text, overlapping the top-left corner of the message window.
- **Selected choice:** a white bar with indigo title text, a solid cursor that nudges two pixels, and an arrow at the right. One per page: the link to X.
- **Section tab:** a small window with a label in fixed-width caps, overlapping the top-left edge of the window it names. Only the contributions tab stands alone, because the graph under it is a remote image.
- **Item grid:** inside a window, a 14-pixel mark and a name per tool, four to a row. The marks are redrawn in the interface's own three text colours, not in brand colours.

## Do's and Don'ts

### Do:
- **Do** draw every new bar with `window()` and start its text at the shared indent.
- **Do** join colours with ordered dithering when a gradient is needed.
- **Do** keep motion stepped: one pixel or one letter at a time, resting in the finished state.

### Don't:
- **Don't** fill anything white except the name plate and the selected choice.
- **Don't** use pink in the interface, or add a second accent colour to it.
- **Don't** add controls that do nothing; every bar that looks pressable is a link.
