# ONGI Capture Tool

> **English** | [한국어 (Korean)](./README.ko.md)

### Built for **Vibe Coding & Live Coding** — Stop Explaining UI Bugs in Paragraphs. Show It in 3 Seconds.

> **Multilingual UI & Built-in Help (`F1`)**: **English · 한국어 · 日本語 · 中文** *(4 languages, instant live switching)*  
> **100% Free & Ad-Free** for Windows 10 / 11

**ONGI Capture Tool** is a free, ad-free Windows 11 screen capture & visual communication tool crafted for **AI Vibe Coding (Cursor, Claude, Antigravity, ChatGPT)** and **Live Coding demos**.  
It combines everyday speed with scrolling capture, multi-capture stitching, one-click right/left-click menu capture, unwanted section removal, inline text editing, and auto-numbered AI request notes.

> **Pairs seamlessly with [ONGI Image Viewer](https://github.com/joohaongi-source/ongi-image-viewer)** — capture, annotate, and inspect in one clean ad-free suite.

---

## ✨ What's New in v1.2.1 (Unified Editing, Bug Fixes & Windows Installer)

- **🪟 Windows Installer (`Setup.exe`)**: Registers **ONGI Capture Tool** cleanly in the Windows Start Menu and **Settings > Apps > Installed apps** for easy search and management. *(Standalone `Portable.exe` is also included.)*
- **📐 Unified Resize, Move & Confirm Workflow** *(Rect · Circle · Line · Arrow · Spotlight · Mosaic · Measure)*:
  - Newly drawn shapes and regions stay in an interactive edit state with **resize handles, drag-anywhere moving, and a floating `[ ✓ Done ]` button**.
  - Clicking outside confirms the current shape cleanly without accidentally creating an unwanted extra shape. Handles and confirm buttons never appear in saved, copied, or printed images.
- **🔤 Inline Text Tool (`T Text`) Polish**: Added a dedicated **`[ ✓ Done ]` button** to the floating format bar and fixed placeholder text clipping at larger font sizes.
- **📝 AI Request Notes Auto-Wrap & Clean Session Reset**:
  - Input fields now wrap automatically and expand vertically to match wrapped line count so you can read your entire note at a glance.
  - Starting a new capture, stitching, opening a new file, or deleting a stamp cleanly resets previous notes and closes any open inline text editors. Text shortcuts (`Ctrl+C`, `Ctrl+Z`, `Ctrl+Y`) now properly apply inside text boxes.

---

## ✨ What's New in v1.2.0 (New Features & Improvements)

### 🆕 New Features
- **🖱 One-Click Right/Left-Click Menu Capture (`F9`)**: Click the dedicated **Mouse Menu** icon, then right-click or left-click anywhere to open a context/dropdown menu — the screen freezes automatically the instant the menu opens! *(Or press `F9` anytime.)*
- **📜 Scroll Capture with Exact Count (`▲▼` Default 2 + `Until End`)**: Select a region, pick the exact number of scrolls (`▲▼`, default `2`) or click **`Until End`** for full-page auto-stitching, and stop anytime with `Space` / `ESC`.
- **➕ Multi-Capture Stitch (`Capture + Capture`)**: Collect useful sections from **multiple windows or different parts of a page** in sequence (`1st → 2nd → 3rd...`) and merge them into a single clean image.
- **🗑 Cut & Remove Unwanted Sections (`Crop → Delete Section`)**: Drag across any unwanted middle/top/bottom strip (like ads or blank gaps after scrolling capture) to delete it cleanly and stitch the remaining parts together — with full `Ctrl+Z` Undo.
- **🔤 Inline Text Tool (`T Text`)**: Click anywhere on the canvas to type directly with a sleek floating mini toolbar (**Font Size · Color · `B` Bold · `I` Italic · `U` Underline**).
- **🎨 Dedicated Sky-Blue App Icon**: Brand-new viewfinder icon so ONGI Capture Tool stands out instantly from ONGI Image Viewer on your Desktop and Taskbar.

### ⚡ Usability Improvements
- **Streamlined, Pixel-Aligned Toolbar (`36px` Unified Height)**: Removed nested pulldown clutter in favor of standalone icons (`New Snip`, `Scroll`, `Stitch`, `Mouse Menu`). `New Snip` always stays locked to fast rectangle drag capture.
- **No Accidental Pen Strokes After Capture**: Starts in neutral pointer mode (`none`) after every capture so clicking won't accidentally scribble lines.
- **1-Click Pen & Highlighter Color/Width Dropdown (`∨`)**: Dedicated `∨` button opens color and stroke width options immediately.
- **Auto-Wrapping AI Request Notes**: Long instructions in the right-hand **AI Request Notes** panel now automatically wrap lines and expand vertically for effortless reading.

---

## Why Vibe Coders & Live Coders Love ONGI Capture Tool

- **Cut AI Communication Errors to Zero**: Place **`① ② ③` Step Stamps** directly on your UI screenshot — the right-hand **AI Request Notes** panel automatically generates numbered, auto-wrapping fields (`1.`, `2.`, `3.`). Copy the structured prompt + annotated image straight into your AI chat.
- **Clean Inline Text & Visual Callouts**: Add styled text (`Size / Color / B / I / U`), Spotlight, Mosaic Blur, Pixel Measure (`W × H px`), Color Picker (`#HEX` auto-copy), and Canvas Margin Expansion.
- **Long Pages & Multi-Window Comparison**: Auto-scroll with exact count or stitch captures from multiple windows into one image, then cut out unwanted strips in seconds.

---

## Full Feature List

- **Core Capture**: Instant Rectangle (`Ctrl+N`), Window / Fullscreen / Freeform modes, 0/3/5/10s delay timer, **Scroll Capture (`▲▼` count / Until End)**, **Multi-Capture Stitch**, **Right/Left-Click Menu Capture (`🖱` / `F9`)**, MP4 Screen Recording *(uses system `ffmpeg`)*.
- **Editing & Annotation**: Pen & Highlighter (`∨` quick color/width), Eraser, Shapes (Rect / Circle / Line / Arrow), Crop & **Delete Unwanted Strip**, Undo/Redo, Ruler (`Ctrl+R`), Print Preview (`Ctrl+P`), Offline Windows OCR + **Auto-Redact Sensitive Info**.
- **AI & Design Bar**: Step Stamps (`① ② ③`) + Auto-Wrap AI Request Panel, Inline `T Text` tool, Spotlight, Mosaic, Pixel Measure, Color Picker, Add Margin.
- **4 Themes & 4 Languages**: Gray, Black, Soft Blue, Warm Cream · English, 한국어, 日本語, 中文 *(UI + built-in `F1` Help Guide)*.
- **Companion Integration**: Open captured images directly in **[ONGI Image Viewer](https://github.com/joohaongi-source/ongi-image-viewer)** or MS Paint via `⋯ → Settings`.

---

## Download & Run (Windows 10 / 11)

### Option 1: Windows Installer (Recommended — Start Menu & Installed Apps)
1. Go to [**Releases**](https://github.com/joohaongi-source/ongi-capture-tool/releases) and download **`ONGI-Capture-Tool-v1.2.1-Setup.exe`**.
2. Run the installer to register ONGI Capture Tool in the Windows Start Menu and **Settings > Apps > Installed apps**.

### Option 2: Portable Standalone `.exe` (No Installation Required)
1. Download **`ONGI-Capture-Tool-v1.2.1-Portable.exe`** from [**Releases**](https://github.com/joohaongi-source/ongi-capture-tool/releases).
2. Double-click to run immediately.

### Option 3: Run from Source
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
| **`Ctrl + N`** | Instant rectangle drag capture |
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
