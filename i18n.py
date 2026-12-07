"""무료 배포용 다국어 지원 모듈 (한국어, English, 日本語, 中文)"""

LANGUAGES = {
    "ko": "한국어",
    "en": "English",
    "ja": "日本語",
    "zh": "中文",
}

STRINGS = {
    "ko": {
        "app_title": "캡처 도구",
        "title_fmt": "캡처 도구 (단축키: {hk})",
        "new_capture": "＋ 새 캡처",
        "new_capture_tip": "드래그 후 즉시 캡처 (Ctrl+N)",
        "precision_menu": "특수캡처",
        "precision_adjust": "📐 영역 이동·크기 조절 후 확정 캡처",
        "precision_dropdown": "🖱 우클릭·좌클릭 메뉴 캡처 (3초 지연)",
        "precision_scroll": "📜 긴 인터넷 페이지 스크롤 캡처",
        "mode_rect": "▭ 사각형 모드",
        "mode_scroll": "📜 스크롤 캡처",
        "mode_window": "🗔 창 모드",
        "mode_fullscreen": "🖥 전체 화면 모드",
        "mode_freeform": "✎ 자유형 모드",
        "delay_0": "⏱ 지연 없음",
        "delay_3": "⏱ 3초 지연",
        "delay_5": "⏱ 5초 지연",
        "delay_10": "⏱ 10초 지연",
        "pen": "✒ 볼펜",
        "highlighter": "🖍 형광펜",
        "eraser": "⌫ 지우개",
        "clear_all_ink": "모든 잉크 지우기",
        "shape": "⬡ 도형",
        "crop": "✂ 자르기",
        "ocr": "📄 텍스트 작업",
        "paint": "🎨 그림판",
        "save": "💾 저장",
        "copy": "📋 복사",
        "help": "❓ 도움말",
        "design_label": "설명 도구:",
        "stamp": "① 번호표",
        "text_btn": "💬 버튼/메모",
        "spotlight": "🔦 스포트라이트",
        "mosaic": "▦ 모자이크",
        "measure": "📐 크기 측정",
        "color_picker": "🎨 색상 선택",
        "padding": "⬜ 여백 늘리기",
        "ai_prompt": "📝 AI 요청서",
        "menu_zoom": "🔍 확대/축소",
        "zoom_in": "확대 (Ctrl++)",
        "zoom_out": "축소 (Ctrl+-)",
        "zoom_100": "실제 크기 100% (Ctrl+0)",
        "zoom_fit": "창에 맞추기",
        "menu_ruler": "📏 눈금자 표시 (Ctrl+R)",
        "menu_theme": "🎨 테마 변경",
        "menu_lang": "🌐 언어 (Language)",
        "menu_open": "📂 파일 열기 (Ctrl+O)",
        "menu_folder": "📁 스크린샷 폴더 열기",
        "menu_print": "🖨 인쇄 미리 보기 (Ctrl+P)",
        "menu_settings": "⚙ 설정",
        "welcome_photo": "빠른 캡처는 <b>[＋ 새 캡처]</b>, 메뉴·정밀 캡처는 <b>{hk}</b> 또는 <b>[🎯 정밀·메뉴 캡처]</b>를 누르세요.",
        "welcome_video": "화면 녹화를 시작하려면 <b>[＋ 새 캡처]</b>를 눌러 녹화할 영역을 선택하세요.",
        "welcome_sub": "캡처 후 볼펜·도형·자르기·번호표·버튼 메모·글자 추출(OCR)을 바로 사용할 수 있습니다.",
        "ai_panel_title": "📝 AI 수정 요청서",
        "ai_panel_desc": "화면에 ① 번호표를 찍으면 아래에 항목이 자동으로 생깁니다.",
        "ai_copy_text": "📋 요청 글 전체 복사",
        "ai_copy_img": "🖼 편집된 이미지 복사",
        "settings_title": "캡처 도구 설정",
        "set_auto_copy": "캡처 시 자동으로 클립보드에 복사",
        "set_auto_save": "캡처 시 자동으로 스크린샷 폴더에 저장",
        "set_save_dir": "저장 폴더:",
        "set_hotkey": "전역 캡처 단축키 (메뉴 캡처용):",
        "set_theme": "화면 테마:",
        "set_lang": "표시 언어:",
        "set_fps": "녹화 프레임:",
        "set_cursor": "화면 녹화 시 마우스 커서 포함",
        "ready": "준비됨",
        "help_title": "캡처 도구 사용 설명서",
        "close": "닫기",
    },
    "en": {
        "app_title": "Capture Tool",
        "title_fmt": "Capture Tool (Hotkey: {hk})",
        "new_capture": "＋ New Snip",
        "new_capture_tip": "Drag to capture immediately (Ctrl+N)",
        "precision_menu": "Special",
        "precision_adjust": "📐 Adjust & Resize Before Capture",
        "precision_dropdown": "🖱 Capture Right/Left-Click Menu (3s Delay)",
        "precision_scroll": "📜 Scrolling Long Page Capture",
        "mode_rect": "▭ Rectangle",
        "mode_scroll": "📜 Scroll Capture",
        "mode_window": "🗔 Window",
        "mode_fullscreen": "🖥 Fullscreen",
        "mode_freeform": "✎ Freeform",
        "delay_0": "⏱ No Delay",
        "delay_3": "⏱ 3s Delay",
        "delay_5": "⏱ 5s Delay",
        "delay_10": "⏱ 10s Delay",
        "pen": "✒ Pen",
        "highlighter": "🖍 Highlighter",
        "eraser": "⌫ Eraser",
        "clear_all_ink": "Erase All Ink",
        "shape": "⬡ Shapes",
        "crop": "✂ Crop",
        "ocr": "📄 Text Actions",
        "paint": "🎨 Paint",
        "save": "💾 Save",
        "copy": "📋 Copy",
        "help": "❓ Help",
        "design_label": "Annotate:",
        "stamp": "① Step Stamp",
        "text_btn": "💬 Button/Note",
        "spotlight": "🔦 Spotlight",
        "mosaic": "▦ Mosaic",
        "measure": "📐 Measure",
        "color_picker": "🎨 Color Picker",
        "padding": "⬜ Add Margin",
        "ai_prompt": "📝 AI Notes",
        "menu_zoom": "🔍 Zoom",
        "zoom_in": "Zoom In (Ctrl++)",
        "zoom_out": "Zoom Out (Ctrl+-)",
        "zoom_100": "Actual Size 100% (Ctrl+0)",
        "zoom_fit": "Fit to Window",
        "menu_ruler": "📏 Show Ruler (Ctrl+R)",
        "menu_theme": "🎨 Theme",
        "menu_lang": "🌐 Language",
        "menu_open": "📂 Open File (Ctrl+O)",
        "menu_folder": "📁 Open Screenshots Folder",
        "menu_print": "🖨 Print Preview (Ctrl+P)",
        "menu_settings": "⚙ Settings",
        "welcome_photo": "Click <b>[＋ New Snip]</b> for instant capture, or press <b>{hk}</b> / <b>[🎯 Precision & Menu]</b> for menus & resize.",
        "welcome_video": "Click <b>[＋ New Snip]</b> to select a region and start screen recording.",
        "welcome_sub": "Annotate with pens, shapes, step stamps, inline notes, mosaic, OCR, and AI prompt notes.",
        "ai_panel_title": "📝 AI Request Notes",
        "ai_panel_desc": "Place ① Step Stamps on the image to auto-create numbered instructions below.",
        "ai_copy_text": "📋 Copy All Notes",
        "ai_copy_img": "🖼 Copy Edited Image",
        "settings_title": "Capture Tool Settings",
        "set_auto_copy": "Automatically copy to clipboard after capture",
        "set_auto_save": "Automatically save screenshots to folder",
        "set_save_dir": "Save Folder:",
        "set_hotkey": "Global Capture Hotkey:",
        "set_theme": "Theme:",
        "set_lang": "Language:",
        "set_fps": "Recording FPS:",
        "set_cursor": "Include mouse cursor in recording",
        "ready": "Ready",
        "help_title": "Capture Tool User Guide",
        "close": "Close",
    },
    "ja": {
        "app_title": "キャプチャツール",
        "title_fmt": "キャプチャツール (ショートカット: {hk})",
        "new_capture": "＋ 新規キャプチャ",
        "new_capture_tip": "ドラッグして即座にキャプチャ (Ctrl+N)",
        "precision_menu": "特殊撮影",
        "precision_adjust": "📐 範囲の移動・サイズ調整後に確定",
        "precision_dropdown": "🖱 右/左クリックメニュー撮影 (3秒遅延)",
        "precision_scroll": "📜 長いページのスクロール撮影",
        "mode_rect": "▭ 四角形モード",
        "mode_scroll": "📜 スクロール撮影",
        "mode_window": "🗔 ウィンドウモード",
        "mode_fullscreen": "🖥 全画面モード",
        "mode_freeform": "✎ フリーフォーム",
        "delay_0": "⏱ 遅延なし",
        "delay_3": "⏱ 3秒遅延",
        "delay_5": "⏱ 5秒遅延",
        "delay_10": "⏱ 10秒遅延",
        "pen": "✒ ペン",
        "highlighter": "🖍 蛍光ペン",
        "eraser": "⌫ 消しゴム",
        "clear_all_ink": "すべてのインクを消去",
        "shape": "⬡ 図形",
        "crop": "✂ トリミング",
        "ocr": "📄 テキスト抽出",
        "paint": "🎨 ペイント",
        "save": "💾 保存",
        "copy": "📋 コピー",
        "help": "❓ ヘルプ",
        "design_label": "説明ツール:",
        "stamp": "① 番号スタンプ",
        "text_btn": "💬 ボタン/メモ",
        "spotlight": "🔦 スポットライト",
        "mosaic": "▦ モザイク",
        "measure": "📐 サイズ計測",
        "color_picker": "🎨 色選択",
        "padding": "⬜ 余白を追加",
        "ai_prompt": "📝 AI依頼メモ",
        "menu_zoom": "🔍 拡大/縮小",
        "zoom_in": "拡大 (Ctrl++)",
        "zoom_out": "縮小 (Ctrl+-)",
        "zoom_100": "実寸 100% (Ctrl+0)",
        "zoom_fit": "ウィンドウに合わせる",
        "menu_ruler": "📏 定規を表示 (Ctrl+R)",
        "menu_theme": "🎨 テーマ変更",
        "menu_lang": "🌐 言語 (Language)",
        "menu_open": "📂 ファイルを開く (Ctrl+O)",
        "menu_folder": "📁 保存フォルダを開く",
        "menu_print": "🖨 印刷プレビュー (Ctrl+P)",
        "menu_settings": "⚙ 設定",
        "welcome_photo": "すぐ撮るには <b>[＋ 新規キャプチャ]</b>、メニューや精密調整は <b>{hk}</b> または <b>[🎯 精密・メニュー]</b> を押してください。",
        "welcome_video": "画面録画を開始するには <b>[＋ 新規キャプチャ]</b> を押して範囲を選択してください。",
        "welcome_sub": "撮影後すぐにペン・図形・番号スタンプ・メモ・モザイク・OCRが使えます。",
        "ai_panel_title": "📝 AI修正依頼メモ",
        "ai_panel_desc": "画面に ① 番号スタンプを押すと、自動で下のリストに追加されます。",
        "ai_copy_text": "📋 依頼テキストをコピー",
        "ai_copy_img": "🖼 編集画像をコピー",
        "settings_title": "キャプチャツール設定",
        "set_auto_copy": "撮影時に自動でクリップボードへコピー",
        "set_auto_save": "撮影時に自動でフォルダへ保存",
        "set_save_dir": "保存先フォルダ:",
        "set_hotkey": "グローバル撮影キー:",
        "set_theme": "テーマ:",
        "set_lang": "表示言語:",
        "set_fps": "録画FPS:",
        "set_cursor": "録画にマウスカーソルを含める",
        "ready": "準備完了",
        "help_title": "キャプチャツール ガイド",
        "close": "閉じる",
    },
    "zh": {
        "app_title": "截图工具",
        "title_fmt": "截图工具 (快捷键: {hk})",
        "new_capture": "＋ 新建截图",
        "new_capture_tip": "拖动后立即截图 (Ctrl+N)",
        "precision_menu": "特殊截图",
        "precision_adjust": "📐 调整区域位置和大小后确认",
        "precision_dropdown": "🖱 截取右键/下拉菜单 (延迟3秒)",
        "precision_scroll": "📜 长网页滚动截图",
        "mode_rect": "▭ 矩形模式",
        "mode_scroll": "📜 滚动截图",
        "mode_window": "🗔 窗口模式",
        "mode_fullscreen": "🖥 全屏模式",
        "mode_freeform": "✎ 任意形状",
        "delay_0": "⏱ 无延迟",
        "delay_3": "⏱ 延迟3秒",
        "delay_5": "⏱ 延迟5秒",
        "delay_10": "⏱ 延迟10秒",
        "pen": "✒ 画笔",
        "highlighter": "🖍 荧光笔",
        "eraser": "⌫ 橡皮擦",
        "clear_all_ink": "清除所有笔迹",
        "shape": "⬡ 形状",
        "crop": "✂ 裁剪",
        "ocr": "📄 提取文字",
        "paint": "🎨 画图打开",
        "save": "💾 保存",
        "copy": "📋 复制",
        "help": "❓ 帮助",
        "design_label": "标注工具:",
        "stamp": "① 序号标记",
        "text_btn": "💬 按钮/文字",
        "spotlight": "🔦 聚光灯",
        "mosaic": "▦ 马赛克",
        "measure": "📐 尺寸测量",
        "color_picker": "🎨 颜色选择",
        "padding": "⬜ 扩展白边",
        "ai_prompt": "📝 AI需求单",
        "menu_zoom": "🔍 缩放",
        "zoom_in": "放大 (Ctrl++)",
        "zoom_out": "缩小 (Ctrl+-)",
        "zoom_100": "实际大小 100% (Ctrl+0)",
        "zoom_fit": "适应窗口",
        "menu_ruler": "📏 显示标尺 (Ctrl+R)",
        "menu_theme": "🎨 切换主题",
        "menu_lang": "🌐 语言 (Language)",
        "menu_open": "📂 打开图片 (Ctrl+O)",
        "menu_folder": "📁 打开截图文件夹",
        "menu_print": "🖨 打印预览 (Ctrl+P)",
        "menu_settings": "⚙ 设置",
        "welcome_photo": "快速截图请点 <b>[＋ 新建截图]</b>，截取菜单或微调请按 <b>{hk}</b> 或 <b>[🎯 精准·菜单截图]</b>。",
        "welcome_video": "点击 <b>[＋ 新建截图]</b> 框选区域即可开始录屏。",
        "welcome_sub": "支持画笔、形状、序号标记、行内文字按钮、马赛克、文字识别(OCR)与AI需求单。",
        "ai_panel_title": "📝 AI修改需求单",
        "ai_panel_desc": "在图片上点击添加 ① 序号后，下方会自动生成对应的需求输入框。",
        "ai_copy_text": "📋 复制全部需求文字",
        "ai_copy_img": "🖼 复制编辑后的图片",
        "settings_title": "截图工具设置",
        "set_auto_copy": "截图后自动复制到剪贴板",
        "set_auto_save": "截图后自动保存到文件夹",
        "set_save_dir": "保存文件夹:",
        "set_hotkey": "全局截图快捷键:",
        "set_theme": "界面主题:",
        "set_lang": "显示语言:",
        "set_fps": "录屏帧率:",
        "set_cursor": "录屏时包含鼠标指针",
        "ready": "就绪",
        "help_title": "截图工具使用说明",
        "close": "关闭",
    },
}


def tr(lang: str, key: str, **kwargs) -> str:
    table = STRINGS.get(lang, STRINGS["ko"])
    text = table.get(key, STRINGS["ko"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def get_help_html(lang: str, hotkey: str = "F9") -> str:
    if lang == "en":
        return f"""
        <h2 style="color:#0078D4; margin-top:0;">📸 Capture Tool User Guide</h2>
        <p>Windows 11 Snipping Tool features + AI &amp; UI annotation tools.</p><hr>
        <h3>1. Instant Snip vs. Precision &amp; Menu Capture</h3>
        <ul>
            <li><b>[＋ New Snip]</b>: Drag and release to capture immediately.</li>
            <li><b>[🎯 Precision &amp; Menu]</b>: Resize/move the box with 8 handles, then confirm with <b>Right-Click</b> or <b>Enter</b>.</li>
            <li><b>Dropdown / Context Menus</b>: Open any right-click or dropdown menu, then press <b>{hotkey}</b> to freeze the screen without closing the menu.</li>
        </ul>
        <h3>2. Long Web Page (📜 Scroll Capture)</h3>
        <ul>
            <li>Select <b>Scrolling Long Page Capture</b>, choose the region, and it auto-scrolls &amp; stitches into one long image.</li>
        </ul>
        <h3>3. UI &amp; AI Communication Tools</h3>
        <ul>
            <li><b>① Step Stamp + 📝 AI Notes</b>: Click to place 1, 2, 3 markers and type instructions in the right panel, then copy all notes &amp; image.</li>
            <li><b>💬 Button/Note</b>: Choose Rounded/Square button, Callout, or Plain text and type directly on the canvas (Enter to confirm, Shift+Enter for newline).</li>
            <li><b>🔦 Spotlight / ▦ Mosaic / 📐 Measure / 🎨 Color Picker / ⬜ Add Margin</b></li>
        </ul>
        <h3>4. Shortcuts</h3>
        <p><b>{hotkey}</b> Instant Freeze &nbsp;|&nbsp; <b>Ctrl+C / S</b> Copy / Save &nbsp;|&nbsp; <b>Ctrl+Z / Y</b> Undo / Redo &nbsp;|&nbsp; <b>Ctrl+R</b> Ruler &nbsp;|&nbsp; <b>Ctrl+P</b> Print Preview &nbsp;|&nbsp; <b>F1</b> Help</p>
        """
    if lang == "ja":
        return f"""
        <h2 style="color:#0078D4; margin-top:0;">📸 キャプチャツール 使い方ガイド</h2>
        <p>Windows 11 標準機能に加え、UI・AI指示に便利な注釈ツールを搭載しています。</p><hr>
        <h3>1. 即時キャプチャ と 精密・メニュー撮影</h3>
        <ul>
            <li><b>[＋ 新規キャプチャ]</b>: ドラッグして離すだけで即座に撮影できます。</li>
            <li><b>[🎯 精密・メニュー]</b>: 枠を移動・リサイズしたあと、<b>右クリック</b> または <b>Enter</b> で確定します。</li>
            <li><b>右クリック/プルダウンメニュー撮影</b>: メニューを開いたまま <b>{hotkey}</b> を押すと、メニューを閉じずに画面を固定して撮影できます。</li>
        </ul>
        <h3>2. 長いページ (📜 スクロール撮影)</h3>
        <ul>
            <li>範囲を選択すると自動で下にスクロールし、1枚の長い画像につなげます。</li>
        </ul>
        <h3>3. 説明・デザイン注釈ツール</h3>
        <ul>
            <li><b>① 番号スタンプ + 📝 AI依頼メモ</b>: 番号を押すと右側にメモ欄が自動生成されます。</li>
            <li><b>💬 ボタン/メモ</b>: 角丸ボタン・四角ボタン・吹き出しを選び、画面上で直接文字を入力できます。</li>
            <li><b>🔦 スポットライト / ▦ モザイク / 📐 サイズ計測 / 🎨 色選択 / ⬜ 余白追加</b></li>
        </ul>
        <h3>4. ショートカット</h3>
        <p><b>{hotkey}</b> 即時固定 &nbsp;|&nbsp; <b>Ctrl+C / S</b> コピー/保存 &nbsp;|&nbsp; <b>Ctrl+Z / Y</b> 元に戻す/やり直し &nbsp;|&nbsp; <b>Ctrl+R</b> 定規 &nbsp;|&nbsp; <b>Ctrl+P</b> 印刷プレビュー &nbsp;|&nbsp; <b>F1</b> ヘルプ</p>
        """
    if lang == "zh":
        return f"""
        <h2 style="color:#0078D4; margin-top:0;">📸 截图工具使用说明</h2>
        <p>完整兼容 Windows 11 截图功能，并内置 AI 与界面设计沟通标注工具。</p><hr>
        <h3>1. 快速截图 与 精准·菜单截图</h3>
        <ul>
            <li><b>[＋ 新建截图]</b>: 鼠标框选松手后立即完成截图。</li>
            <li><b>[🎯 精准·菜单截图]</b>: 可拖动移动和微调大小，确认时按 <b>鼠标右键</b> 或 <b>Enter</b>。</li>
            <li><b>右键/下拉菜单截图</b>: 打开菜单后直接按 <b>{hotkey}</b>，即可在菜单不关闭的情况下定格屏幕截图。</li>
        </ul>
        <h3>2. 长网页滚动截图 (📜)</h3>
        <ul>
            <li>框选区域后自动向下滚动并无缝拼接成长图，可随时点击 <b>[■ 完成]</b> 结束。</li>
        </ul>
        <h3>3. 设计沟通标注工具</h3>
        <ul>
            <li><b>① 序号标记 + 📝 AI需求单</b>: 点击添加 1、2、3 序号，右侧自动生成需求列表并支持一键复制。</li>
            <li><b>💬 按钮/文字</b>: 支持圆角按钮、方形按钮、气泡和纯文字，直接在画面点击输入 (Enter 确认，Shift+Enter 换行)。</li>
            <li><b>🔦 聚光灯 / ▦ 马赛克 / 📐 尺寸测量 / 🎨 颜色选择 / ⬜ 扩展白边</b></li>
        </ul>
        <h3>4. 常用快捷键</h3>
        <p><b>{hotkey}</b> 立即定格 &nbsp;|&nbsp; <b>Ctrl+C / S</b> 复制/保存 &nbsp;|&nbsp; <b>Ctrl+Z / Y</b> 撤销/重做 &nbsp;|&nbsp; <b>Ctrl+R</b> 标尺 &nbsp;|&nbsp; <b>Ctrl+P</b> 打印预览 &nbsp;|&nbsp; <b>F1</b> 帮助</p>
        """
    return f"""
    <h2 style="color:#0078D4; margin-top:0;">📸 캡처 도구 쉬운 사용 설명서</h2>
    <p>윈도우 11 기본 캡처 기능에 <b>AI·디자인 설명용 도구</b>와 <b>다국어·테마</b>를 더한 프로그램입니다.</p><hr>
    <h3>1. 빠른 캡처 vs 정밀·메뉴 캡처</h3>
    <ul>
        <li><b>[＋ 새 캡처]</b>: 마우스로 드래그하고 손을 떼면 <b>즉시 캡처</b>됩니다.</li>
        <li><b>[🎯 정밀·메뉴 캡처]</b>: 네모를 그린 뒤 모서리로 크기를 천천히 맞추고 <b>우클릭</b> 또는 <b>Enter</b>로 확정합니다.</li>
        <li><b>우클릭 · 좌클릭 풀다운 메뉴 찍기</b>: 메뉴를 펼쳐 둔 채 키보드 <b>{hotkey}</b>를 한 번 누르면 메뉴가 닫히지 않고 화면이 고정됩니다.</li>
    </ul>
    <h3>2. 한 화면을 초과하는 긴 인터넷 페이지 (📜 스크롤 캡처)</h3>
    <ul>
        <li><b>[🎯 정밀·메뉴 캡처] → [📜 긴 인터넷 페이지 스크롤 캡처]</b>로 영역을 잡으면 자동으로 스크롤하며 한 장의 긴 이미지로 이어 붙입니다.</li>
    </ul>
    <h3>3. 디자인·구도 설명 도구 (AI 소통용)</h3>
    <ul>
        <li><b>① 번호표 + 📝 AI 수정 요청서</b>: 번호를 찍으면 오른쪽 요청서에 항목이 자동 생성됩니다.</li>
        <li><b>💬 버튼/메모</b>: 둥근 버튼·사각 버튼·말풍선·글자만 중 선택 후 화면을 클릭하면 <b>그 자리에서 바로 입력</b>됩니다. (Enter 확정 / Shift+Enter 줄바꿈)</li>
        <li><b>🔦 스포트라이트 / ▦ 모자이크 / 📐 크기 측정 / 🎨 색상 선택 / ⬜ 여백 늘리기</b></li>
    </ul>
    <h3>4. 자주 쓰는 단축키</h3>
    <p><b>{hotkey}</b> 메뉴 즉시 고정 &nbsp;|&nbsp; <b>Ctrl+C / S</b> 복사/저장 &nbsp;|&nbsp; <b>Ctrl+Z / Y</b> 실행취소/다시실행 &nbsp;|&nbsp; <b>Ctrl+R</b> 눈금자 &nbsp;|&nbsp; <b>Ctrl+P</b> 인쇄 미리 보기 &nbsp;|&nbsp; <b>F1</b> 도움말</p>
    """
