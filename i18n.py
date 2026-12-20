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
        "new_capture": "새 캡처",
        "new_capture_tip": "새 캡처 (Ctrl+N)",
        "scroll_btn_tip": "스크롤 캡처",
        "stitch_btn_tip": "캡처+캡처 합치기",
        "mouse_menu_tip": "우/좌클릭({hk})",
        "precision_menu": "특수캡처",
        "precision_menu_tip": "특수캡처 메뉴 (정밀 모서리 조절 · 메뉴 3초 지연 · 긴 페이지 스크롤)\n💡 꿀팁: 우클릭·풀다운 메뉴는 펼쳐 둔 채 키보드 {hk}를 누르면 바로 화면이 멈춥니다!",
        "precision_adjust": "📐 영역 이동·크기 조절 후 확정 캡처",
        "precision_adjust_tip": "작은 아이콘이나 모서리를 1픽셀 단위로 딱 맞게 찍을 때 사용합니다.\n• 네모 그리기 → 안쪽 이동(방향키 ↑↓←→ 1px / Shift+방향키 10px) · 모서리 크기 조절\n• 확정: 마우스 우클릭 / Enter / 파란 ✓ 버튼 (실수 시 ESC 1번: 다시 그리기)",
        "precision_dropdown": "🖱 우클릭·좌클릭 메뉴 캡처 (3초 지연)",
        "precision_dropdown_tip": "클릭 후 3초 안에 우클릭 메뉴나 풀다운 메뉴를 펼쳐 두세요.\n3초 뒤 메뉴가 닫히지 않고 열린 그대로 화면이 멈춥니다.\n💡 더 빠른 방법: 메뉴를 열어 둔 채 키보드 {hk} 한 번 누르기!",
        "precision_scroll": "📜 긴 인터넷 페이지 스크롤 캡처",
        "precision_scroll_tip": "한 화면을 넘는 긴 웹페이지·문서를 한 장으로 이어 붙입니다.\n• 영역을 잡고 확정하면 자동으로 아래로 내려가며 촬영합니다.\n• 중간에 멈추기: 확정 자리 바로 옆 [■ 여기서 완료] 클릭 또는 Space / ESC",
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
        "text_btn": "텍스트",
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
        "welcome_photo": "빠른 캡처는 <b>[새 캡처 아이콘]</b>, 우클릭·풀다운 메뉴는 <b>{hk}</b>, 긴 페이지는 <b>[스크롤 캡처]</b>를 누르세요.",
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
        "new_capture": "New Snip",
        "new_capture_tip": "New Snip (Ctrl+N)",
        "scroll_btn_tip": "Scroll Capture",
        "stitch_btn_tip": "Stitch Capture+Capture",
        "mouse_menu_tip": "Right/Left-Click Menu Capture ({hk})",
        "precision_menu": "Special",
        "precision_menu_tip": "Special Capture (Pixel-perfect resize · 3s menu capture · Long page scroll)\nTip: Open any right-click/dropdown menu and press {hk} to freeze instantly!",
        "precision_adjust": "📐 Adjust & Resize Before Capture",
        "precision_adjust_tip": "Ideal for small icons and exact borders.\n• Draw a box → drag inside to move (Arrow keys 1px / Shift+Arrow 10px) or drag 8 handles to resize\n• Confirm: Right-Click / Enter / Blue ✓ button (ESC once to redraw)",
        "precision_dropdown": "🖱 Capture Right/Left-Click Menu (3s Delay)",
        "precision_dropdown_tip": "Open any right-click or dropdown menu within 3 seconds.\nThe screen freezes with the menu still open.\nFaster tip: Open the menu and press {hk}!",
        "precision_scroll": "📜 Scrolling Long Page Capture",
        "precision_scroll_tip": "Auto-scrolls and stitches long web pages into a single image.\n• Select region & confirm to start scrolling.\n• Stop anytime: Click [■ Stop] right next to the box, or press Space / ESC.",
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
        "text_btn": "Text",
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
        "welcome_photo": "Click <b>[New Snip]</b> for instant capture, press <b>{hk}</b> for menus, or use <b>[Scroll / Stitch]</b> for long pages.",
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
        "new_capture": "新規キャプチャ",
        "new_capture_tip": "新規キャプチャ (Ctrl+N)",
        "scroll_btn_tip": "スクロール撮影",
        "stitch_btn_tip": "連続キャプチャ結合",
        "mouse_menu_tip": "右/左クリックメニュー撮影 ({hk})",
        "precision_menu": "特殊撮影",
        "precision_menu_tip": "特殊撮影メニュー (精密調整・メニュー3秒遅延・スクロール撮影)\nヒント: メニューを開いたまま {hk} を押すと即座に画面が固定されます！",
        "precision_adjust": "📐 範囲の移動・サイズ調整後に確定",
        "precision_adjust_tip": "小さなアイコンや枠を1px単位で正確に撮る時に便利です。\n• 枠を描く → 内側ドラッグや矢印キー(1px / Shift+矢印 10px)で微調整\n• 確定: 右クリック / Enter / 青い ✓ ボタン (やり直しは ESC)",
        "precision_dropdown": "🖱 右/左クリックメニュー撮影 (3秒遅延)",
        "precision_dropdown_tip": "押してから3秒以内に右クリックやプルダウンメニューを開いてください。\nメニューを閉じずに画面が固定されます。(さらに速い方法: メニューを開いて {hk})",
        "precision_scroll": "📜 長いページのスクロール撮影",
        "precision_scroll_tip": "1画面を超える長いWebページを自動でつなげて1枚にします。\n• 途中終了: 確定ボタンのすぐ下に表示される [■ 完了] または Space / ESC",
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
        "text_btn": "テキスト",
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
        "welcome_photo": "すぐ撮るには <b>[新規キャプチャ]</b>、メニューは <b>{hk}</b>、長いページは <b>[スクロール撮影]</b> を押してください。",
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
        "new_capture": "新建截图",
        "new_capture_tip": "新建截图 (Ctrl+N)",
        "scroll_btn_tip": "滚动截图",
        "stitch_btn_tip": "多图拼接截图",
        "mouse_menu_tip": "右键/左键菜单截图 ({hk})",
        "precision_menu": "特殊截图",
        "precision_menu_tip": "特殊截图菜单 (精准微调 · 菜单3秒延迟 · 长网页滚动截图)\n提示: 打开右键或下拉菜单后直接按 {hk} 即可立刻定格画面！",
        "precision_adjust": "📐 调整区域位置和大小后确认",
        "precision_adjust_tip": "适合精确截取小图标或边框。\n• 框选后可拖动内部移动(方向键1px / Shift+方向键10px)或拖动8个控制点调大小\n• 确认: 鼠标右键 / Enter / 蓝色 ✓ 按钮 (按 ESC 重画)",
        "precision_dropdown": "🖱 截取右键/下拉菜单 (延迟3秒)",
        "precision_dropdown_tip": "点击后3秒内展开右键菜单或下拉菜单，画面会在菜单不关闭的情况下定格。\n更快方法: 展开菜单后直接按 {hk}！",
        "precision_scroll": "📜 长网页滚动截图",
        "precision_scroll_tip": "自动向下滚动并将长网页无缝拼接成一张长图。\n• 随时结束: 点击框选下方紧邻的 [■ 结束] 按钮，或按 Space / ESC。",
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
        "text_btn": "文字",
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
        "welcome_photo": "快速截图请点 <b>[新建截图]</b>，截取右键/下拉菜单请按 <b>{hk}</b>，长网页请点 <b>[滚动截图]</b>。",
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
    base_css = """
    <style>
        body { line-height: 1.55; color: #1F2328; }
        h2 { color: #0078D4; margin-top: 0; margin-bottom: 6px; }
        h3 { color: #0F4C81; margin-top: 16px; margin-bottom: 6px; border-bottom: 1px solid #E5E7EB; padding-bottom: 4px; }
        table { border-collapse: collapse; width: 100%; margin: 8px 0 12px 0; font-size: 12.5px; }
        th, td { border: 1px solid #D0D7DE; padding: 6px 8px; text-align: left; vertical-align: top; }
        th { background-color: #F3F6FA; color: #1F2328; font-weight: bold; }
        .tip { background-color: #F0F7FF; border-left: 4px solid #0078D4; padding: 8px 10px; margin: 8px 0; border-radius: 4px; }
        ul, ol { margin-top: 4px; margin-bottom: 8px; padding-left: 22px; }
        li { margin-bottom: 4px; }
        code { background-color: #F3F4F6; padding: 1px 5px; border-radius: 4px; font-weight: bold; }
    </style>
    """
    if lang == "en":
        return f"""{base_css}
        <h2>📸 ONGI Capture Tool — Easy User Guide</h2>
        <p>Every Windows 11 Snipping Tool feature + <b>Vibe Coding / Live Coding annotation tools</b>, 4 languages &amp; 4 themes.</p>

        <h3>1. Quick Choice Guide (Which Button to Click?)</h3>
        <table>
            <tr><th>What I want to do</th><th>Button / Key</th><th>How it works</th></tr>
            <tr><td><b>1. Fast everyday capture</b></td><td><code>＋ New Snip</code></td><td>Drag and release to capture immediately.</td></tr>
            <tr><td><b>2. Pixel-perfect icons &amp; borders</b></td><td><code>Special</code> → <code>📐 Adjust &amp; Resize</code></td><td>Draw a box, fine-tune with 8 handles or arrow keys, then confirm with <b>Enter / Right-Click / ✓</b>.</td></tr>
            <tr><td><b>3. Right-click or dropdown menus</b></td><td>Open menu + <code>{hotkey}</code><br>(or <code>Special</code> → <code>3s Delay</code>)</td><td>Freezes the screen immediately without closing the open menu.</td></tr>
            <tr><td><b>4. Long scrolling web pages</b></td><td><code>Special</code> → <code>📜 Scrolling Capture</code></td><td>Select region &amp; confirm — auto-scrolls and stitches into one seamless image.</td></tr>
        </table>

        <h3>2. Step-by-Step: Pixel-Perfect &amp; Menu Capture</h3>
        <ol>
            <li>Click <b>[Special] → [📐 Adjust &amp; Resize Before Capture]</b> (or open a menu and press <code>{hotkey}</code>).</li>
            <li>Roughly drag a rectangle and release — <b>8 white handles</b> stay visible.</li>
            <li>Fine-tune calmly:
                <ul>
                    <li><b>Move</b>: Drag inside the box, or press keyboard arrows <code>↑↓←→</code> (<b>1px</b>) / <code>Shift+Arrow</code> (<b>10px</b>).</li>
                    <li><b>Resize</b>: Drag any of the 8 white corner/edge handles.</li>
                </ul>
            </li>
            <li>Confirm using any of 3 ways: <b>Right-Click</b>, <b>Enter</b>, or click the blue <b>✓ Confirm</b> button.</li>
        </ol>
        <div class="tip"><b>Made a mistake?</b> Press <code>ESC</code> once (or click <b>↺ Redraw</b>) to draw again. Press <code>ESC</code> a second time to cancel completely.</div>

        <h3>3. Step-by-Step: Long Page Scrolling Capture (📜)</h3>
        <ol>
            <li>Click <b>[Special] → [📜 Scrolling Long Page Capture]</b>, select the scrolling area, and confirm.</li>
            <li>The page automatically scrolls downward and stitches frames together.</li>
            <li><b>Stop anytime</b>: Click <b>[■ Stop (Space)]</b> right next to where you confirmed — or press <code>Space</code> / <code>ESC</code> on your keyboard!</li>
        </ol>

        <h3>4. Vibe Coding &amp; UI Communication Tools</h3>
        <ul>
            <li><b>① Step Stamp + 📝 AI Request Notes</b>: Click on the image to place <code>① ② ③</code> markers. Numbered fields appear automatically in the right panel — type your requests, then copy both the notes and edited image straight into your AI chat.</li>
            <li><b>💬 Button / Note</b>: Pick Rounded Button, Square Button, Callout, or Plain Text, then click the image to type directly on the canvas (<code>Enter</code> confirm / <code>Shift+Enter</code> new line).</li>
            <li><b>🔦 Spotlight</b> (highlight area) &nbsp;|&nbsp; <b>▦ Mosaic</b> (blur sensitive info) &nbsp;|&nbsp; <b>📐 Measure</b> (W×H px) &nbsp;|&nbsp; <b>🎨 Color Picker</b> (auto-copy <code>#HEX</code>) &nbsp;|&nbsp; <b>⬜ Add Margin</b></li>
        </ul>

        <h3>5. Extra Tools &amp; Settings</h3>
        <ul>
            <li><b>📄 Text Actions (OCR)</b>: Extract text offline via Windows OCR, or click <b>Auto-Redact</b> to blur emails/phone numbers automatically.</li>
            <li><b>External Viewer / Theme / Language / Hotkey</b>: Click <code>⋯ → Settings</code> to link <b>ONGI Image Viewer</b> or MS Paint, switch 4 themes, 4 languages, or change the global <code>{hotkey}</code> hotkey.</li>
        </ul>

        <h3>6. Essential Shortcuts</h3>
        <table>
            <tr><th>Shortcut</th><th>Action</th><th>Shortcut</th><th>Action</th></tr>
            <tr><td><code>{hotkey}</code></td><td>Instant freeze (menus)</td><td><code>Ctrl + N</code></td><td>Instant new snip</td></tr>
            <tr><td><code>Ctrl + C / S</code></td><td>Copy / Save</td><td><code>Ctrl + Z / Y</code></td><td>Undo / Redo</td></tr>
            <tr><td><code>Ctrl + R</code></td><td>Ruler overlay</td><td><code>Ctrl + P</code></td><td>A4 Print Preview</td></tr>
            <tr><td><code>Ctrl + Wheel</code></td><td>Zoom in / out (<code>Ctrl+0</code> 100%)</td><td><code>F1</code></td><td>Open this guide</td></tr>
        </table>
        """

    if lang == "ja":
        return f"""{base_css}
        <h2>📸 ONGI キャプチャツール かんたん使い方ガイド</h2>
        <p>Windows 11 標準機能に加え、<b>バイブコーディング・UI説明ツール</b>、4言語・4テーマを搭載しています。</p>

        <h3>1. やりたいこと別クイック早見表</h3>
        <table>
            <tr><th>やりたいこと</th><th>押すボタン / キー</th><th>説明</th></tr>
            <tr><td><b>1. 普段どおり素早く撮る</b></td><td><code>＋ 新規キャプチャ</code></td><td>ドラッグして離すと即座にキャプチャされます。</td></tr>
            <tr><td><b>2. アイコンや枠を1px単位で正確に撮る</b></td><td><code>特殊撮影</code> → <code>📐 範囲の移動・サイズ調整</code></td><td>枠を描いた後、8つのハンドルや矢印キーで微調整し、<b>Enter / 右クリック / ✓</b> で確定。</td></tr>
            <tr><td><b>3. 右クリック・プルダウンメニューを撮る</b></td><td>メニューを開いたまま <code>{hotkey}</code><br>(または <code>特殊撮影</code> → <code>3秒遅延</code>)</td><td>メニューを閉じずに開いたまま画面を固定して撮影します。</td></tr>
            <tr><td><b>4. 長いWebページを1枚で撮る</b></td><td><code>特殊撮影</code> → <code>📜 スクロール撮影</code></td><td>範囲を確定すると自動で下にスクロールして1枚につなげます。</td></tr>
        </table>

        <h3>2. 手順①：精密に範囲を合わせて撮る</h3>
        <ol>
            <li><b>[特殊撮影] → [📐 範囲の移動・サイズ調整後に確定]</b> をクリックします（メニュー撮影時は開いたまま <code>{hotkey}</code>）。</li>
            <li>大まかに枠を描いて手を離すと、白い調整点8個が付いた枠が残ります。</li>
            <li>ゆっくり位置合わせ：
                <ul>
                    <li><b>移動</b>：枠の内側をドラッグ、または矢印キー <code>↑↓←→</code>（<b>1px</b>）/ <code>Shift+矢印</code>（<b>10px</b>）。</li>
                    <li><b>サイズ調整</b>：四隅・辺の白いハンドルをドラッグ。</li>
                </ul>
            </li>
            <li>確定は3通り：<b>右クリック</b> ／ <b>Enter</b> ／ 青い <b>✓ 確定</b> ボタン。</li>
        </ol>
        <div class="tip"><b>やり直したい時</b>：<code>ESC</code> を1回（または <b>↺ やり直し</b>）で枠を描き直せます。もう1回 <code>ESC</code> で終了します。</div>

        <h3>3. 手順②：長いページのスクロール撮影 (📜)</h3>
        <ol>
            <li><b>[特殊撮影] → [📜 長いページのスクロール撮影]</b> で範囲を確定すると自動スクロールが始まります。</li>
            <li><b>途中で止めたい時</b>：確定したすぐ下に表示される <b>[■ ここで完了 (Space)]</b> をクリック、またはキーボードの <code>Space</code> / <code>ESC</code> で即終了できます。</li>
        </ol>

        <h3>4. 説明・デザイン注釈ツール (AI指示に最適)</h3>
        <ul>
            <li><b>① 番号スタンプ + 📝 AI依頼メモ</b>：画面に <code>① ② ③</code> を押すと右側のメモ欄が自動生成され、画像＋テキストをすぐAIへ貼り付けできます。</li>
            <li><b>💬 ボタン/メモ</b>：角丸・四角ボタン・吹き出し・文字のみを選び、画面上で直接入力（<code>Enter</code> 確定 / <code>Shift+Enter</code> 改行）。</li>
            <li><b>🔦 スポットライト</b> / <b>▦ モザイク</b> / <b>📐 サイズ計測</b> / <b>🎨 色選択(#HEX)</b> / <b>⬜ 余白追加</b></li>
        </ul>

        <h3>5. 便利機能・ショートカット</h3>
        <ul>
            <li><b>📄 テキスト抽出(OCR)</b>：文字の抽出や個人情報（メール・電話番号）の自動モザイクに対応。</li>
            <li><b>外部ビューア・テーマ・言語・キー変更</b>：右上の <code>⋯ → 設定</code> から <b>ONGI Image Viewer</b> 連携や4テーマ・4言語を変更できます。</li>
        </ul>
        <table>
            <tr><th>キー</th><th>機能</th><th>キー</th><th>機能</th></tr>
            <tr><td><code>{hotkey}</code></td><td>メニュー即時固定</td><td><code>Ctrl + N</code></td><td>即座に新規キャプチャ</td></tr>
            <tr><td><code>Ctrl + C / S</code></td><td>コピー / 保存</td><td><code>Ctrl + Z / Y</code></td><td>元に戻す / やり直し</td></tr>
            <tr><td><code>Ctrl + R</code></td><td>定規表示</td><td><code>Ctrl + P</code></td><td>印刷プレビュー</td></tr>
            <tr><td><code>Ctrl + ホイール</code></td><td>拡大・縮小 (<code>Ctrl+0</code> 100%)</td><td><code>F1</code></td><td>ガイドを開く</td></tr>
        </table>
        """

    if lang == "zh":
        return f"""{base_css}
        <h2>📸 ONGI 截图工具 简易使用说明</h2>
        <p>完整兼容 Windows 11 截图功能，并内置 <b>Vibe Coding / UI 标注工具</b>、4种语言与4套主题。</p>

        <h3>1. 按场景快速选择（该点哪个按钮？）</h3>
        <table>
            <tr><th>我想做什么</th><th>按钮 / 快捷键</th><th>说明</th></tr>
            <tr><td><b>1. 平时快速截图</b></td><td><code>＋ 新建截图</code></td><td>鼠标拖动松手即立刻完成截图。</td></tr>
            <tr><td><b>2. 精准截取小图标或边框</b></td><td><code>特殊截图</code> → <code>📐 调整区域位置和大小</code></td><td>框选后用8个控制点或方向键微调，按 <b>Enter / 右键 / ✓</b> 确认。</td></tr>
            <tr><td><b>3. 截取右键菜单 / 下拉菜单</b></td><td>展开菜单后按 <code>{hotkey}</code><br>(或 <code>特殊截图</code> → <code>延迟3秒</code>)</td><td>菜单不会关闭，保持展开状态直接定格屏幕截图。</td></tr>
            <tr><td><b>4. 截取超长网页</b></td><td><code>特殊截图</code> → <code>📜 长网页滚动截图</code></td><td>框选并确认后自动向下滚动，无缝拼接成一张长图。</td></tr>
        </table>

        <h3>2. 分步指南①：精准微调截图</h3>
        <ol>
            <li>点击 <b>[特殊截图] → [📐 调整区域位置和大小后确认]</b>（截菜单时展开菜单按 <code>{hotkey}</code>）。</li>
            <li>先大致框选松手，屏幕会保留带 <b>8个白色控制点</b> 的选框。</li>
            <li>精细调整：
                <ul>
                    <li><b>移动位置</b>：拖动选框内部，或用键盘方向键 <code>↑↓←→</code>（<b>1px</b>）/ <code>Shift+方向键</code>（<b>10px</b>）。</li>
                    <li><b>调整大小</b>：拖动四周8个白色控制点。</li>
                </ul>
            </li>
            <li>3种确认方式任选其一：<b>鼠标右键</b> ／ <b>Enter</b> ／ 点击蓝色 <b>✓ 确认</b> 按钮。</li>
        </ol>
        <div class="tip"><b>画错了怎么办？</b> 按一次 <code>ESC</code>（或点 <b>↺ 重画</b>）重新框选；再按一次 <code>ESC</code> 退出截图。</div>

        <h3>3. 分步指南②：长网页滚动截图 (📜)</h3>
        <ol>
            <li>点击 <b>[特殊截图] → [📜 长网页滚动截图]</b>，框选滚动区域并确认即开始自动滚动。</li>
            <li><b>中途随时停止</b>：点击确认按钮正下方紧邻的 <b>[■ 到此完成 (Space)]</b>，或直接按键盘 <code>Space</code> / <code>ESC</code> 立即拼接完成！</li>
        </ol>

        <h3>4. AI 沟通与界面标注工具</h3>
        <ul>
            <li><b>① 序号标记 + 📝 AI需求单</b>：在图上点击添加 <code>① ② ③</code>，右侧自动生成编号需求框，一键复制文字和图片发给 AI。</li>
            <li><b>💬 按钮/文字</b>：选择圆角按钮、方形按钮、气泡或纯文字，直接在画布上点击输入（<code>Enter</code> 确认 / <code>Shift+Enter</code> 换行）。</li>
            <li><b>🔦 聚光灯</b> / <b>▦ 马赛克</b> / <b>📐 尺寸测量</b> / <b>🎨 颜色选择(#HEX)</b> / <b>⬜ 扩展白边</b></li>
        </ul>

        <h3>5. 实用功能与快捷键</h3>
        <ul>
            <li><b>📄 提取文字 (OCR)</b>：离线识别图中文字，并支持一键自动遮盖邮箱/手机号等敏感信息。</li>
            <li><b>外部看图器 / 主题 / 语言 / 快捷键</b>：点击右上角 <code>⋯ → 设置</code> 可关联 <b>ONGI Image Viewer</b> 或切换4套主题、4种语言。</li>
        </ul>
        <table>
            <tr><th>快捷键</th><th>功能</th><th>快捷键</th><th>功能</th></tr>
            <tr><td><code>{hotkey}</code></td><td>立即定格屏幕(截菜单)</td><td><code>Ctrl + N</code></td><td>立即新建截图</td></tr>
            <tr><td><code>Ctrl + C / S</code></td><td>复制 / 保存</td><td><code>Ctrl + Z / Y</code></td><td>撤销 / 重做</td></tr>
            <tr><td><code>Ctrl + R</code></td><td>显示/隐藏标尺</td><td><code>Ctrl + P</code></td><td>打印预览</td></tr>
            <tr><td><code>Ctrl + 滚轮</code></td><td>缩放 (<code>Ctrl+0</code> 100%)</td><td><code>F1</code></td><td>打开使用说明</td></tr>
        </table>
        """

    return f"""{base_css}
    <h2>📸 ONGI 캡처 도구 쉬운 사용 설명서</h2>
    <p>윈도우 11 기본 캡처 기능에 <b>바이브 코딩·AI 설명 도구</b>, <b>4개국어</b>, <b>4가지 테마</b>를 더한 무료 캡처 프로그램입니다.</p>

        <h3>1. 한눈에 보는 상황별 선택표</h3>
    <table>
        <tr><th>내가 하고 싶은 일</th><th>눌러야 할 아이콘 / 키</th><th>설명</th></tr>
        <tr><td><b>1. 빠른 일반 캡처</b></td><td><code>새 캡처</code> (<code>Ctrl+N</code>)</td><td>드래그하고 손을 떼면 즉시 캡처됩니다.</td></tr>
        <tr><td><b>2. 긴 페이지 스크롤 캡처</b></td><td><code>스크롤 (▲▼)</code></td><td>영역을 잡은 뒤 <b>▲▼ 버튼으로 횟수(기본 2회)</b>를 맞추고 <b>[▶ 시작]</b> 클릭!</td></tr>
        <tr><td><b>3. 캡처 + 캡처 하나로 합치기</b></td><td><code>캡처+캡처 합치기</code></td><td><b>여러 창이나 한 페이지에서 필요한 부분만 골라 캡처</b>해 한 이미지로 모아 봅니다.</td></tr>
        <tr><td><b>4. 우클릭 · 좌클릭 메뉴 찍기</b></td><td><code>마우스 메뉴 캡처</code> 또는 <code>{hotkey}</code></td><td>버튼을 누른 뒤 원하는 곳에서 우/좌클릭하면 메뉴가 열린 채 자동 정지·캡처됩니다.</td></tr>
        <tr><td><b>5. 필요 없는 구간 잘라 버리기</b></td><td><code>✂ 자르기</code> → <code>🗑 필요없는 구간 삭제</code></td><td>버릴 구간만 드래그해 삭제하고 위·아래 남은 부분을 딱 이어 붙입니다.</td></tr>
    </table>

    <h3>2. 우클릭·좌클릭 메뉴 찍기</h3>
    <ol>
        <li><b>방법 A (마우스 아이콘)</b>: 상단 <b>[🖱 우/좌클릭 메뉴 캡처]</b> 클릭 → 원하는 곳에서 우클릭(또는 좌클릭으로 메뉴 펼치기) → 메뉴가 펼쳐진 직후 화면이 자동으로 멈추면 드래그해서 캡처!</li>
        <li><b>방법 B (단축키 {hotkey})</b>: 메뉴를 펼쳐 둔 채 키보드 <code>{hotkey}</code> 한 번 → 드래그해서 캡처!</li>
    </ol>

    <h3>3. 스크롤 캡처 &amp; 캡처+캡처 합치기</h3>
    <ol>
        <li><b>스크롤 캡처 (▲▼ 아이콘)</b>: 영역 드래그 → 바로 아래 바에서 <b>▲▼ 버튼으로 스크롤 횟수(기본 2회, 0=끝까지 자동)</b> 지정 → <b>[▶ 시작]</b> 클릭! *(중간 중단: <b>[■ 여기서 완료]</b> 또는 <code>Space</code> / <code>ESC</code>)*</li>
        <li><b>캡처 + 캡처 합치기 (모아 보기)</b>: 여러 창이나 한 페이지의 필요한 부분만 골라 한 이미지에서 보고 싶을 때 사용합니다.
            <ul>
                <li>아이콘 클릭 → <b>1번 영역 캡처</b> → 화면 상단 바에서 <b>[➕ 2번 캡처 찍기]</b> 클릭(다른 창으로 이동·스크롤 가능) → <b>2번 영역 캡처</b>!</li>
                <li>필요한 만큼 계속 추가한 뒤 <b>[✓ 합치기 완료]</b>를 누르면 한 이미지로 깔끔하게 합쳐집니다.</li>
            </ul>
        </li>
        <li><b>불필요한 구간 삭제</b>: <b>[✂ 자르기] → [🗑 필요없는 구간 삭제]</b> 선택 → 버릴 구간 드래그 → <b>[🗑 삭제 적용]</b>!</li>
    </ol>

    <h3>4. 알캡처 스타일 글쓰기 &amp; AI 설명 도구</h3>
    <ul>
        <li><b>T 텍스트 (알캡처 스타일 글쓰기)</b>: 화면을 클릭하면 글쓰기 상자 바로 위에 <b>미니 서식 바(크기 · 색상 · B · I · U)</b>가 뜹니다. <code>Enter</code>로 줄바꿈, 바깥 클릭 또는 <code>Ctrl+Enter</code>로 확정, 더블클릭으로 언제든 재수정!</li>
        <li><b>① 번호표 + 📝 AI 수정 요청서</b>: 수정할 위치에 <code>① ② ③</code> 번호를 찍으면 오른쪽 <b>AI 수정 요청서</b>에 항목이 자동 생성됩니다.</li>
        <li><b>🔦 스포트라이트</b>(강조) &nbsp;|&nbsp; <b>▦ 모자이크</b>(가리기) &nbsp;|&nbsp; <b>📐 크기 측정</b> &nbsp;|&nbsp; <b>🎨 색상 선택</b>(<code>#HEX</code>) &nbsp;|&nbsp; <b>⬜ 여백 늘리기</b></li>
    </ul>

    <h3>6. 편의 기능 &amp; 설정 안내</h3>
    <ul>
        <li><b>📄 텍스트 작업 (OCR)</b>: 캡처한 이미지에서 글자를 복사하거나, <b>민감정보 자동 가리기</b>로 이메일·전화번호를 한 번에 가릴 수 있습니다.</li>
        <li><b>온기 이미지 뷰어 연동 · 테마 · 언어 · 단축키 변경</b>: 오른쪽 위 <code>⋯ → 설정</code>에서 <b>ONGI 이미지 뷰어</b>를 외부 연결 프로그램으로 지정하거나, 4가지 테마·4개국어·전역 단축키(<code>{hotkey}</code>)를 바꿀 수 있습니다.</li>
    </ul>

    <h3>7. 자주 쓰는 단축키 전체 모음</h3>
    <table>
        <tr><th>단축키</th><th>기능</th><th>단축키</th><th>기능</th></tr>
        <tr><td><code>{hotkey}</code></td><td>어디서나 즉시 화면 고정 (메뉴 캡처)</td><td><code>Ctrl + N</code></td><td>즉시 새 캡처 시작</td></tr>
        <tr><td><code>Ctrl + C / S</code></td><td>편집된 이미지 복사 / 저장</td><td><code>Ctrl + Z / Y</code></td><td>실행 취소 / 다시 실행</td></tr>
        <tr><td><code>Ctrl + R</code></td><td>눈금자 표시 / 숨기기</td><td><code>Ctrl + P</code></td><td>A4 인쇄 미리 보기</td></tr>
        <tr><td><code>Ctrl + 마우스 휠</code></td><td>확대 / 축소 (<code>Ctrl+0</code> 실제 크기 100%)</td><td><code>F1</code></td><td>이 사용 설명서 열기</td></tr>
    </table>
    """
