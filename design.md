# Design Document — Lenny Growth Assistant

## Overview

This document explains the UI/UX decisions behind the Lenny Growth Assistant frontend — a ChatGPT-style conversational interface with a live Artifact Viewer.

---

## Design Philosophy

### 1. Focused Productivity Over Feature Overload

The interface is designed around a single primary action: **having a conversation**. Everything else (model switching, artifact viewing, session history) is surfaced contextually and never competes with the chat window.

### 2. Familiar Mental Model

Power users immediately recognize the three-column pattern: sidebar → chat → artifact panel. This mirrors Claude.ai, ChatGPT, and Cursor — reducing the learning curve to zero.

### 3. Dark Mode as Default

AI developer tools are used in low-light environments and for extended sessions. Dark mode is the default to reduce eye strain and to emphasize content over chrome.

---

## Color System

```
Background:     #0f0f13  (near-black, warm undertone)
Surface:        #1a1a24  (card backgrounds)
Surface Hover:  #22222f  (sidebar item hover)
Border:         #2e2e42  (subtle dividers)
Accent:         #7c6af7  (Lenny brand purple)
Accent Hover:   #9585f9
Text Primary:   #f0effe
Text Secondary: #9491b4
Success:        #4ade80
Warning:        #fbbf24
Error:          #f87171
```

The purple accent (`#7c6af7`) is derived from Lenny's Newsletter branding, making the tool feel native to the Lenny ecosystem.

---

## Typography

| Usage | Font | Weight | Size |
|---|---|---|---|
| Body | Inter | 400 | 14px |
| Code | JetBrains Mono | 400 | 13px |
| Heading | Inter | 600 | 16–24px |
| Caption | Inter | 400 | 12px |

Google Fonts: Inter and JetBrains Mono are loaded via `<link>` in `index.html`.

---

## Layout

### Three-Column Layout (Desktop)

```
┌──────────────┬────────────────────────────┬───────────────────┐
│   Sidebar    │      Chat Panel            │  Artifact Viewer  │
│   240px      │     flex: 1 (min 400px)    │   400px (slide)   │
│              │                            │                   │
│  New Chat    │  ┌────────────────────┐    │  [Preview|Code]   │
│  ─────────   │  │   Message Bubbles  │    │                   │
│  Session 1   │  │                    │    │  <iframe> or      │
│  Session 2   │  └────────────────────┘    │  <ReactMarkdown>  │
│  Session 3   │  [─ Input ─] [Send]        │                   │
└──────────────┴────────────────────────────┴───────────────────┘
```

The Artifact Viewer slides in from the right when an artifact is generated — it does not push the chat panel; it overlays it on mobile or opens alongside it on desktop.

### Mobile (< 768px)

The sidebar collapses to a hamburger menu. The artifact viewer becomes a bottom sheet. The chat panel takes the full viewport.

---

## Chat Interface

### Message Bubbles

| Role | Alignment | Background |
|---|---|---|
| User | Right | Accent purple, white text |
| Assistant | Left | Surface card, secondary text |
| System | Center | Muted banner |

### Streaming Animation

During streaming, a blinking cursor (`▋`) is appended to the last token. The chat panel auto-scrolls to follow new tokens. The Send button becomes a Stop button during generation.

### Markdown Rendering

Assistant messages are rendered with `react-markdown` + `remark-gfm`:
- `**bold**` → bold
- `` `code` `` → inline code with syntax highlight
- Code fences → `react-syntax-highlighter` with dark theme
- Tables → styled with Tailwind

---

## Artifact Viewer

The Artifact Viewer is the most unique UI component.

### Tab Bar

```
[  Preview  |  Source  ]
```

### HTML Artifacts

Rendered inside a sandboxed `<iframe>`:
```html
<iframe
  sandbox="allow-scripts"
  srcDoc={artifact.content}
  title="artifact-preview"
/>
```

The `sandbox` attribute blocks network access and top navigation for security. `allow-scripts` enables interactive HTML artifacts.

### Markdown Artifacts

Rendered with `react-markdown` inside the preview panel using the same styles as chat messages.

### Source Tab

The raw content is displayed in a Monaco Editor instance (read-only by default, with a "Copy" button). On click, the content copies to clipboard with a visual confirmation flash.

---

## Sidebar

- **New Chat** button always visible at the top with a `+` icon
- Sessions sorted by `created_at DESC`
- Active session highlighted with accent border
- Session title derived from the first user message (truncated to 40 characters)
- Hover reveals a delete icon (trash)

---

## Model Selector

A small dropdown in the sidebar footer:

```
Provider:  [Ollama ▼]
Model:     [llama3.2:3b ▼]
```

Changes are persisted via `POST /config/model`. A brief toast notification confirms the switch.

---

## Animations

| Event | Animation |
|---|---|
| New message appears | Fade-in + slide-up (150ms ease) |
| Artifact panel opens | Slide-in from right (200ms ease-out) |
| Session switch | Fade crossfade (100ms) |
| Button hover | Scale 1.02 (80ms) |
| Streaming cursor | Blink 1s infinite |

All animations respect `prefers-reduced-motion`.

---

## Responsiveness

| Breakpoint | Behaviour |
|---|---|
| < 640px | Sidebar hidden (drawer), artifact = bottom sheet |
| 640–1024px | Sidebar visible, no artifact panel (opens modal) |
| > 1024px | Full three-column layout |

---

## Accessibility

- All interactive elements have `aria-label`
- Color contrast ≥ 4.5:1 (WCAG AA)
- Keyboard navigation: Tab through messages, Enter to send
- Focus ring visible on all focusable elements
- Screen-reader-friendly role attributes on the message list
