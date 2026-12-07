# ONGI Capture Tool

> **English** | [한국어 (Korean)](./README.ko.md)

### Built for **Vibe Coding & Live Coding** — Stop Explaining UI Bugs in Paragraphs. Show It in 3 Seconds.

> **Multilingual UI & Built-in Help (`F1`)**: **English · 한국어 · 日本語 · 中文** *(4 languages, instant live switching)*  
> **100% Free & Ad-Free** for Windows 10 / 11

**ONGI Capture Tool** is a free, ad-free Windows 11 screen capture & visual communication tool crafted for **AI Vibe Coding (Cursor, Claude, Antigravity, ChatGPT)** and **Live Coding demos**.  
It includes every familiar Windows 11 Snipping Tool feature — plus precision pixel capture, dropdown/right-click menu freezing (`F9`), scrolling web page capture, auto-numbered AI request notes, and instant on-canvas button mockups.

> **Pairs seamlessly with [ONGI Image Viewer](https://github.com/joohaongi-source/ongi-image-viewer)** — capture, annotate, and inspect in one clean ad-free suite.

---

## Why Vibe Coders & Live Coders Love ONGI Capture Tool

- **Cut AI Communication Errors to Zero**: Place **`① ② ③` Step Stamps** directly on your UI screenshot — the right-hand **AI Request Notes** panel automatically generates numbered fields (`1.`, `2.`, `3.`). Type your edits, copy the structured prompt + annotated image, and paste straight into your AI coding assistant.
- **Sketch UI Changes Right on the Screen**: Click anywhere on the capture to type **Rounded Buttons, Square Buttons, or Callout Notes** directly on the canvas — no annoying modal popups.
- **Capture Tricky Right-Click & Dropdown Menus (`F9`)**: Press **`F9`** while any context menu or dropdown is open to freeze the screen instantly without closing the menu.
- **Capture Long Web Pages in One Shot**: Use **Scrolling Capture** to auto-scroll and stitch long web pages into a single seamless image.
- **Pixel-Perfect Precision (`Special Capture`)**: Fine-tune small icons, logos, or layout borders with 8 resize handles and keyboard arrow keys (`1px` / `Shift+Arrow 10px`).

---

## Full Feature List

- **Windows 11 Core Features**: Instant drag capture (`+ New Snip`), Rectangle / Freeform / Window / Fullscreen modes, 0/3/5/10s delay timer, Pen, Highlighter, Eraser, Shapes (Rect / Circle / Line / Arrow), Crop, Undo/Redo, Ruler (`Ctrl+R`), Print Preview (`Ctrl+P`), Offline Windows OCR + **Auto-Redact Sensitive Info**, MP4 Screen Recording *(uses system `ffmpeg`)*.
- **Design & AI Annotation Bar**: Step Stamps (`① ② ③`) + AI Request Panel, On-Canvas Button/Note Editor, Spotlight, Mosaic Blur, Pixel Measure (`W × H px`), Color Picker (`#HEX` auto-copy), Canvas Margin Expansion.
- **4 Clean Themes**: Gray, Black, Soft Blue, Warm Cream.
- **4 Languages**: English, 한국어, 日本語, 中文 *(UI + built-in `F1` Help Guide)*.
- **Companion App Integration**: Open captured images directly in **[ONGI Image Viewer](https://github.com/joohaongi-source/ongi-image-viewer)** or MS Paint via `⋯ → Settings`.

---

## Download & Run (Windows 10 / 11)

### Option 1: Standalone `.exe` (No Python Required)
1. Go to [**Releases**](https://github.com/joohaongi-source/ongi-capture-tool/releases) and download **`ONGI-Capture-Tool.exe`**.
2. Double-click to run immediately.

### Option 2: Run from Source
```bash
git clone https://github.com/joohaongi-source/ongi-capture-tool.git
cd ongi-capture-tool
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python main.py
```

---

## Essential Shortcuts

| Shortcut | Action |
| :--- | :--- |
| **`F9`** *(customizable)* | Instant screen freeze *(ideal for right-click & dropdown menus)* |
| **`Ctrl + N`** | Instant drag capture |
| **`Ctrl + C` / `Ctrl + S`** | Copy edited image / Save file |
| **`Ctrl + Z` / `Ctrl + Y`** | Undo / Redo |
| **`Ctrl + R`** | Interactive ruler overlay |
| **`Ctrl + P`** | Print preview |
| **`Ctrl + Mouse Wheel`** | Zoom in / out (`Ctrl + 0` for 100%) |
| **`F1`** | Built-in User Guide |

---

## Companion Suite

- **[ONGI Image Viewer](https://github.com/joohaongi-source/ongi-image-viewer)** — Fast, ad-free, **18-language** Windows image viewer & photo editor designed to work hand-in-hand with ONGI Capture Tool.

---

## License

Free for personal, educational, public agency, and commercial use (reselling the software itself is prohibited).  
See [ONGI-LICENSE.txt](./ONGI-LICENSE.txt) and [THIRD_PARTY_LICENSES.txt](./THIRD_PARTY_LICENSES.txt).  
© 2026 ONGI
