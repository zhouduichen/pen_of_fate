---
name: "Pen of Fate / 缘之笔"
description: "AI-assisted Galgame creation platform"
colors:
  surface-base: "#fef6fb"
  surface-elevated: "#ffffff"
  surface-glass: "rgba(255, 255, 255, 0.65)"
  primary: "#f06292"
  primary-deep: "#ec407a"
  primary-soft: "#f8bbd0"
  secondary: "#ce93d8"
  accent-gold: "#ffb74d"
  text-primary: "#4a3048"
  text-secondary: "#9e8a9b"
  text-on-primary: "#ffffff"
  border-light: "rgba(224, 176, 208, 0.35)"
  border-glass: "rgba(255, 255, 255, 0.5)"
  success: "#66bb6a"
  warning: "#ffa726"
  error: "#ef5350"
typography:
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei', 'Noto Sans SC', sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.7
    letterSpacing: "0.02em"
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei', 'Noto Sans SC', sans-serif"
    fontSize: "13px"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0.03em"
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei', 'Noto Sans SC', sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.4
  heading:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei', 'Noto Sans SC', sans-serif"
    fontSize: "22px"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0.02em"
rounded:
  sm: "6px"
  md: "12px"
  lg: "16px"
  xl: "24px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.text-on-primary}"
    rounded: "{rounded.xl}"
    padding: "8px 24px"
    typography: "{typography.label}"
    boxShadow: "0 4px 16px rgba(240, 98, 146, 0.3)"
  button-primary-hover:
    backgroundColor: "{colors.primary-deep}"
    boxShadow: "0 6px 24px rgba(240, 98, 146, 0.4)"
  button-ghost:
    backgroundColor: "rgba(240, 98, 146, 0.08)"
    textColor: "{colors.primary}"
    rounded: "{rounded.xl}"
    padding: "8px 24px"
    typography: "{typography.label}"
  button-ghost-hover:
    backgroundColor: "rgba(240, 98, 146, 0.15)"
  card-glass:
    backgroundColor: "{colors.surface-glass}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
    backdropFilter: "blur(12px)"
    border: "1px solid {colors.border-glass}"
  card-solid:
    backgroundColor: "{colors.surface-elevated}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
    border: "1px solid {colors.border-light}"
    boxShadow: "0 2px 12px rgba(160, 80, 140, 0.08)"
  input-field:
    backgroundColor: "{colors.surface-glass}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.md}"
    padding: "10px 16px"
    border: "1px solid {colors.border-light}"
    backdropFilter: "blur(8px)"
  input-field-focus:
    borderColor: "{colors.primary}"
    boxShadow: "0 0 0 3px rgba(240, 98, 146, 0.15)"
  nav-item:
    textColor: "{colors.text-secondary}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
  nav-item-active:
    textColor: "{colors.primary}"
    backgroundColor: "rgba(240, 98, 146, 0.1)"
  nav-item-hover:
    textColor: "{colors.text-primary}"
    backgroundColor: "rgba(240, 98, 146, 0.05)"
---

# Design System: Pen of Fate / 缘之笔

## 1. Overview

**Creative North Star: "The Glass Atelier"**

A light, airy interface with the warmth of an otome game title screen. Pink and rose quartz tones float over translucent glass surfaces, layered with soft shadows and gentle blur. This is a creative space that feels like stepping into a romance visual novel's UI — approachable, emotional, and meticulously crafted. Every surface carries a delicate materiality: frosted glass panels, luminous pink glows, and warm golden highlights for moments of emphasis.

The density is product-appropriate — this is still a tool — but the atmosphere is unapologetically romantic. Writers crafting their love stories deserve an environment that matches the warmth of their material.

**Key Characteristics:**
- Light pink-white base with warm rose undertones, never clinical white
- Glass surfaces with `backdrop-filter: blur()` as the primary card treatment
- Pink/magenta primary with a soft, luminous quality — not flat, not neon
- Gold reserved for emotional highlights and completion states
- Rounded corners throughout (12–24px), generous and soft
- Shadows are warm-tinted and diffused, not cool gray
- Chinese-first typography with careful Western fallback

## 2. Colors: The Rose Quartz Palette

The palette is built on a warm pink-white base with rose and lavender accents. The strategy is **Committed**: pink carries 30% of interactive surfaces and defines the personality.

### Primary (Surface)
- **Rose Base** (`#fef6fb` / oklch(0.97 0.008 350)): Main content background. Warm pink-tinted white, like cream with a drop of rose.
- **White Glass** (`rgba(255, 255, 255, 0.65)`): Card and panel surfaces. Translucent, letting the rose base show through.
- **Pure White** (`#ffffff`): Elevated surfaces and solid cards.

### Accent
- **Pink Blossom** (`#f06292` / oklch(0.65 0.20 355)): Primary buttons, active links, progress indicators, selected states. A warm, romantic pink with a soft glow.
- **Deep Rose** (`#ec407a` / oklch(0.58 0.22 350)): Hover states. Slightly deeper and more saturated.
- **Petal Soft** (`#f8bbd0` / oklch(0.78 0.10 355)): Background fills, badges, decorative elements. The lightest accent.
- **Lavender Mist** (`#ce93d8` / oklch(0.68 0.14 320)): Secondary accent. Used for categories, secondary tags, and variety.

### Gold (Emotional)
- **Warm Gold** (`#ffb74d` / oklch(0.78 0.15 65)): Character names in dialogue, completion badges, special highlights.
- **Gold Halo** (`rgba(255, 183, 77, 0.2)`): Background glow for gold-highlighted elements.

### Neutral
- **Deep Mauve** (`#4a3048` / oklch(0.32 0.04 340)): Primary text. Dark but warm, never black.
- **Muted Lilac** (`#9e8a9b` / oklch(0.62 0.03 335)): Secondary text. Clearly readable, softly recedes.
- **Rose Border** (`rgba(224, 176, 208, 0.35)`): Card borders, dividers. Pink-tinted enough that it never reads as gray.

### Semantic
- **Soft Green** (`#66bb6a`), **Warm Orange** (`#ffa726`), **Soft Red** (`#ef5350`): Semantic palette, used for status only.

### Named Rules
**The Glass, Not Flat Rule.** Surfaces should feel translucent and layered, not solid and opaque. Every card and panel should use either `backdrop-filter: blur()` or a semi-transparent background that lets the rose base breathe through.

**The Warm Shadow Rule.** Drop shadows must be tinted warm (pink or amber undertones). A cool gray shadow on a rose-toned surface breaks the illusion. Use `rgba(160, 80, 140, X)` for shadow color, never `rgba(0, 0, 0, X)`.

## 3. Typography

**Body/Label Font:** `-apple-system, BlinkMacSystemFont, "Microsoft YaHei", "Noto Sans SC", sans-serif`

A single font stack optimized for Chinese and mixed CJK-Latin readability. No display fonts; the otome atmosphere is carried by color, glass texture, and composition, not ornamental type.

**Character:** Soft, warm, unfussy. The system font stack guarantees native rendering on every platform. Slightly generous line spacing (1.7 for body) gives a relaxed, editorial reading feel consistent with the visual novel medium.

### Hierarchy
- **Heading** (700, 22px, 1.3): Page titles. One per page. Gentle bottom margin for breathing room.
- **Title** (600, 16px, 1.4): Card titles, section headings. The primary organizational typography.
- **Body** (400, 14px, 1.7, letter-spacing 0.02em): Reading text. Line length capped at 70ch.
- **Label** (500, 13px, 1.4, letter-spacing 0.03em): Buttons, menu items, tags, table headers.
- **Small** (400, 12px, 1.4): Timestamps, metadata, helper text.

### Named Rules
**The One Family Rule.** No display/body pairing. The otome atmosphere is built through color, glass texture, and composition, not through font swaps. A single system-optimized stack carries everything.

## 4. Elevation

The system uses **soft shadow elevation** on a translucent glass foundation. Depth is conveyed through shadow warmth and blur intensity, not through darkness.

- **Base** (no shadow): Content backdrop. Warm rose tinted white.
- **Card/Glass** (`0 2px 12px rgba(160, 80, 140, 0.08)`, `backdrop-filter: blur(12px)`): Standard card and panel elevation. Soft, warm shadow + frosted glass effect.
- **Elevated** (`0 4px 20px rgba(160, 80, 140, 0.12)`, `backdrop-filter: blur(16px)`): Hovered cards, dropdowns, popovers. More pronounced blur and shadow.
- **Modal** (`0 8px 32px rgba(160, 80, 140, 0.18)`, `backdrop-filter: blur(20px)`): Modal dialogs. The highest surface.
- **Modal Backdrop** (`rgba(240, 98, 146, 0.08)`): Warm pink dimmer, not dark. Keeps the rose atmosphere alive behind overlays.

The glass effect uses `backdrop-filter: blur()` to create frosted glass over the rose base. This is the primary material expression of the system.

### Named Rules
**The Warm Shadow Rule.** Every `box-shadow` in the system uses pink/rose-tinted rgba, never neutral black. The shadow color `rgba(160, 80, 140, X)` ensures shadows feel like the surface is casting a warm glow, not a dark void.

## 5. Components

### Buttons
- **Shape:** Fully rounded (24px pill shape). Generous, soft, approachable.
- **Primary:** Pink gradient (`#f06292` → `#ec407a`). White text. Warm pink glow shadow (`0 4px 16px rgba(240, 98, 146, 0.3)`).
- **Hover:** Deeper pink (`#ec407a`). Glow intensifies (`0 6px 24px rgba(240, 98, 146, 0.4)`). 200ms ease-out.
- **Ghost:** Transparent with pink-ghost background (`rgba(240, 98, 146, 0.08)`). Pink text. Hover: background deepens to 0.15.
- **Disabled:** Opacity 0.4. No glow. No hover.

### Cards / Containers
- **Standard (Glass):** Translucent white (`rgba(255,255,255,0.65)`), frosted blur (12px), rounded (16px), warm shadow. The default card.
- **Solid:** White background, rose-tinted border, rounded (16px), warm shadow. Used when glass would introduce too much visual noise (data-heavy surfaces).
- **Never** nest cards. Use spacing and section headers to create hierarchy.
- **Internal Padding:** 16px (compact), 24px (standard).

### Inputs / Fields
- **Style:** Frosted glass background (`rgba(255,255,255,0.65)`, `backdrop-filter: blur(8px)`), rose border, rounded (12px).
- **Focus:** Border shifts to pink + 3px soft pink glow (`box-shadow: 0 0 0 3px rgba(240, 98, 146, 0.15)`). 200ms ease-out.
- **Text:** Deep mauve primary text. Placeholder: muted lilac at 0.6 opacity.
- **Error:** Soft red border with matching glow. Error message below.
- **Disabled:** Opacity 0.4. No focus treatment.

### Tags / Chips
- **Style:** Petal soft background (pink/lavender variants), rounded (6px), compact padding (2px 10px).
- **Dismissible:** Small close icon on right side, same color as text at 0.6 opacity.
- **Active/Selected:** Pink Blossom background, white text.

### Navigation (Sidebar)
- **Style:** Vertical menu on rose base background. No left-border active indicator.
- **Default:** Muted lilac text, label typography, 8px padding, rounded (8px).
- **Hover:** Deep mauve text, pink-ghost background at 0.05 opacity.
- **Active:** Pink Blossom text, pink-ghost background at 0.10 opacity. No stripe, no underline, no icon color change.

### Modals
- **Background:** Glass card (white at 0.65, blur 20px, warm shadow). Rounded (16px).
- **Backdrop:** Warm pink dimmer (`rgba(240, 98, 146, 0.08)`). Not dark.
- **Header:** Close icon top-right (muted lilac, hover: deep mauve).
- **Footer:** Right-aligned action buttons. No border above footer.
- **Animation:** Scale + fade, 200ms ease-out.

### Steps / Progress
- **Style:** Vertical step indicator. Completed steps show pink checkmark with petal-soft background. Current step shows pink dot with pink-glow background. Future steps show muted lilac numbers.
- **Optional Decoration:** Subtle connecting line between steps in rose border color.

## 6. Do's and Don'ts

### Do:
- **Do** use the warm rose base (`#fef6fb`) as the primary backdrop. It should never read as white or gray.
- **Do** use frosted glass cards (`backdrop-filter: blur(12px)`) as the default container. The glass effect is the signature material.
- **Do** use pink (`#f06292`) for primary actions and active states. Pair with warm glow shadow.
- **Do** use warm-tinted shadows (`rgba(160, 80, 140, X)`) throughout. Cool gray shadows break the atmosphere.
- **Do** use fully rounded buttons (24px) for primary actions. The pill shape is part of the otome aesthetic.
- **Do** use gold (`#ffb74d`) for character names in dialogue and completion states. Use sparingly.
- **Do** use the single system font stack. CJK readability is paramount.
- **Do** treat empty, loading, and error states as part of the atmosphere. A frosted glass skeleton state with pink accent maintains the mood.

### Don't:
- **Don't** use enterprise blue, dark navies, or gray backdrops. The palette is warm, rose-toned, and luminous.
- **Don't** use cool gray shadows. Every shadow must have pink/rose undertones.
- **Don't** use flat, opaque white cards against the rose base. Glass is the default; solid white is the exception.
- **Don't** use side-stripe borders (thick `border-left` as accent). Use full border coloring or background tint.
- **Don't** use gradient text or decorative `background-clip: text` effects.
- **Don't** use em dashes in UI copy. Commas, colons, and periods carry the same weight without the typographic clutter.
- **Don't** use display fonts on buttons, labels, or body text. The single system stack is sufficient.
- **Don't** open a modal as the first response. Inline editing, slide-in panels, and progressive disclosure come first.
- **Don't** use neon or high-saturation colors. The palette is soft, warm, and deliberately low-chroma for most surfaces.
