---
name: "Saveetha Buddy Pro — Design System"
description: "Multilingual, multimodal RAG campus support design system featuring frosted-glass elevation over SIMATS Engineering architectural photography in light and dark modes."
---

## Overview

Saveetha Buddy Pro is a calm, academic, and trustworthy multilingual campus support and RAG helpdesk web application for Saveetha University students, parents, and visitors ("Your Campus. Your Language. Your Buddy.").

The visual language pairs **Frosted-Glass Elevation** with **High-Clarity Architectural Photography** of the iconic circular white diamond-lattice SIMATS Engineering building (royal-blue entrance canopy, lush palm trees, and manicured circular roundabout lawn). Translucent glass surfaces let the campus architecture remain recognizable and grounded in both daylight (Light Mode) and blue-hour twilight (Dark Mode) while preserving effortless WCAG AA readability for Latin, Tamil, Telugu, and Devanagari scripts.

## Colors

The palette is anchored by **SIMATS Royal Blue** (`#1D4ED8` / `#0037B0`), drawn directly from the engineering building's entrance canopy, paired with **Academic Teal** (`#006A63`) for verified campus services and **Warm Amber** (`#D97707` / `#6B3700`) for prototype notices and demo badges.

- **Primary:** Royal Blue anchors primary actions, active navigation pills, citation badges, and user message bubbles.
- **Secondary:** Academic Teal denotes verified knowledge sources, RAG grounding indicators, and campus map locations.
- **Tertiary:** Warm Amber highlights prototype disclaimers, "Demo Data" / "Demo Department" labels, and pending ticket confirmations.
- **Surfaces & Frosted Glass:** Light mode uses cool-ivory frosted surfaces (`#F8F9FF` / `#FFFFFF` at 78%–90% opacity) over the daylight campus photograph. Dark mode uses deep twilight navy (`#031427` / `#0B1C30` at 76%–88% opacity) over the blue-hour uplighted campus photograph—never pure `#000000`.

```yaml
colors:
  brand-royal: "#1D4ED8"
  brand-teal: "#0F766E"
  brand-amber: "#D97707"
  success: "#15803D"
  warning: "#B45309"
  light:
    primary: "#0037B0"
    on-primary: "#FFFFFF"
    primary-container: "#1D4ED8"
    on-primary-container: "#FFFFFF"
    secondary: "#006A63"
    on-secondary: "#FFFFFF"
    secondary-container: "#99EFE5"
    on-secondary-container: "#003733"
    tertiary: "#6B3700"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FFEDE3"
    on-tertiary-container: "#4D2600"
    error: "#BF0715"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000B"
    background: "#F8F9FF"
    on-background: "#0B1C30"
    surface: "#F8F9FF"
    surface-dim: "#CBDBF5"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#EFF4FF"
    surface-container: "#E5EEFF"
    surface-container-high: "#DCE9FF"
    surface-container-highest: "#D3E4FE"
    on-surface: "#0B1C30"
    surface-variant: "#E0E1F4"
    on-surface-variant: "#434655"
    outline: "#747686"
    outline-variant: "#C4C5D7"
    inverse-surface: "#213145"
    inverse-on-surface: "#EAF1FF"
    inverse-primary: "#B7C4FF"
  dark:
    primary: "#B7C4FF"
    on-primary: "#002682"
    primary-container: "#1D4ED8"
    on-primary-container: "#FFFFFF"
    secondary: "#80D5CB"
    on-secondary: "#003733"
    secondary-container: "#00504A"
    on-secondary-container: "#9AF0E5"
    tertiary: "#FFB77D"
    on-tertiary: "#4D2600"
    tertiary-container: "#6E3900"
    on-tertiary-container: "#FFDCC3"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000B"
    on-error-container: "#FFDAD6"
    background: "#031427"
    on-background: "#D3E4FE"
    surface: "#031427"
    surface-dim: "#031427"
    surface-bright: "#2A3A4F"
    surface-container-lowest: "#000F21"
    surface-container-low: "#0B1C30"
    surface-container: "#102034"
    surface-container-high: "#1B2B3F"
    surface-container-highest: "#26364A"
    on-surface: "#D3E4FE"
    surface-variant: "#434655"
    on-surface-variant: "#C4C5D7"
    outline: "#8E90A0"
    outline-variant: "#434655"
    inverse-surface: "#D3E4FE"
    inverse-on-surface: "#213145"
    inverse-primary: "#2151DA"
```

## Typography

The type system pairs **Afacad Flux** for geometric academic headlines with **Instrument Sans** for crisp, wide-aperture body copy and **Source Code Pro** for document hashes, ticket IDs, and tabular metrics.

### Indic-Script Typography Guidance (Latin + Tamil + Telugu + Devanagari)
Because Saveetha Buddy Pro serves multilingual queries across **English**, **தமிழ் (Tamil)**, **తెలుగు (Telugu)**, and **हिन्दी (Hindi)**, all screens load `Noto Sans Tamil`, `Noto Sans Telugu`, and `Noto Sans Devanagari` as script-specific fallbacks in the font stack.
- Maintain a minimum `lineHeight` of `1.5` for body copy so Tamil loops, Telugu vowel signs, and Devanagari matras never clip vertically.
- Keep `letter-spacing` at `0` for Indic scripts; avoid negative tracking on non-Latin headings.
- Use `tabular-nums` on all ticket IDs, page numbers, retrieval dates, and analytics metrics.

```yaml
typography:
  display-lg:
    fontFamily: "Afacad Flux"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 52px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Afacad Flux"
    fontSize: 30px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Afacad Flux"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 40px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Afacad Flux"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Instrument Sans"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: 0px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.2px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop layouts (`1440x900`) use a structured 3-zone shell: a collapsible frosted-glass left sidebar (`280px`), a generous central workspace (`1fr`) with an open architectural sightline to the SIMATS Engineering building in the background, and an optional right slide-over Source Evidence Drawer (`380px`). Mobile (`390x844`) collapses the sidebar into a menu toggle and docks a thumb-friendly multimodal composer at the bottom. Spacing follows a strict `4px` / `8px` grid.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Elevation is achieved through **Frosted-Glass Layering** over the full-bleed campus backdrop:
- **Layer 0 (Architectural Backdrop):** Full-bleed daylight or twilight SIMATS Engineering aerial photograph with a subtle directional scrim (`15%–25%`) so the building remains crisp and recognizable.
- **Layer 1 (Glass Shell — Sidebar & Top Bar):** `backdrop-blur-xl` with `surface-container-lowest/80` (light) or `surface-container-low/80` (dark) and a `1px` specular `outline-variant/40` border.
- **Layer 2 (Interactive Cards & Composer):** `backdrop-blur-2xl` with `surface-container-lowest/90` (light) or `surface-container/88` (dark), soft ambient shadow, and `1px` top-edge highlight.
- **Contrast Rule:** Never place text directly over the raw campus photograph without a frosted-glass container or a minimum `75%` opacity scrim behind it.

## Shapes

Friendly academic geometry: `12px` (`md`) for buttons, chips, and inputs; `16px` (`lg`) for prompt cards, ticket confirmation cards, and evidence drawers; `24px` (`xl`) for the docked multimodal composer and hero glass panels; `9999px` (`full`) for language pills, citation badges, and status indicators.

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Transitions are calm, crisp, and purposeful. Interactive pills, buttons, and cards respond within `120ms`; drawers and voice sheets enter with a decelerating `240ms` slide. Only `transform`, `opacity`, and color properties are animated.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Warm, clear, academic, and transparent. Never overstate authority.
- **Prototype & Demo Honesty:** Every screen prominently displays `"Independent Prototype — Not an official university service"`. Any simulated departments or analytics charts are explicitly labeled `"Demo Department"` or `"Demo Data"`.
- **Action Labels:** Use clear verb-first labels (`Confirm & Create Ticket`, `Open Official Source`, `Reindex`, `Review or edit before sending`).
- **Multilingual Parity:** Language selector always offers `"Auto"`, `"English"`, `"தமிழ்"`, `"తెలుగు"`, `"हिन्दी"`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
