import os
import shutil
import subprocess
import sys
import winreg
import zipfile
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

APP_NAME = "ONGI Capture Tool"
APP_DISPLAY_NAME = "ONGI Capture Tool (온기 캡처 도구)"
APP_VERSION = "1.2.1"
PUBLISHER = "ONGI"
EXE_NAME = "ONGI-Capture-Tool.exe"
BUNDLE_ZIP_NAME = "app_bundle.zip"
ICON_NAME = "ongi-capture-icon.ico"
UNINSTALL_REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\ONGI-Capture-Tool"


def resource_path(filename: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)


def get_real_desktop_dir() -> str:
    """OneDrive 바탕화면을 포함한 Windows 실제 바탕화면 경로를 정확히 조회합니다."""
    for subkey in (
        r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
        r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders",
    ):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, subkey) as key:
                val, _ = winreg.QueryValueEx(key, "Desktop")
                expanded = os.path.expandvars(str(val))
                if expanded and os.path.isdir(expanded):
                    return expanded
        except OSError:
            pass
    return os.path.join(os.path.expanduser("~"), "Desktop")


def default_install_dir() -> str:
    prog_files = os.environ.get("ProgramFiles") or r"C:\Program Files"
    return os.path.join(prog_files, PUBLISHER, APP_NAME)


def create_shortcut(lnk_path: str, target_path: str, icon_path: str, description: str):
    os.makedirs(os.path.dirname(lnk_path), exist_ok=True)
    ps_script = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$sc = $ws.CreateShortcut('{lnk_path.replace(chr(39), chr(39)*2)}'); "
        f"$sc.TargetPath = '{target_path.replace(chr(39), chr(39)*2)}'; "
        f"$sc.WorkingDirectory = '{os.path.dirname(target_path).replace(chr(39), chr(39)*2)}'; "
        f"$sc.IconLocation = '{icon_path.replace(chr(39), chr(39)*2)},0'; "
        f"$sc.Description = '{description.replace(chr(39), chr(39)*2)}'; "
        f"$sc.Save()"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def write_uninstaller_script(install_dir: str) -> str:
    uninst_ps1 = os.path.join(install_dir, "uninstall.ps1")
    uninst_cmd = os.path.join(install_dir, "uninstall.cmd")
    start_menu_lnk = os.path.join(
        os.environ.get("APPDATA", ""),
        "Microsoft",
        "Windows",
        "Start Menu",
        "Programs",
        f"{APP_NAME}.lnk",
    )
    desktop_lnk = os.path.join(get_real_desktop_dir(), f"{APP_NAME}.lnk")

    ps_content = f"""Add-Type -AssemblyName System.Windows.Forms
$res = [System.Windows.Forms.MessageBox]::Show(
    "ONGI Capture Tool (온기 캡처 도구)을(를) 제거하시겠습니까?",
    "ONGI Capture Tool 제거",
    [System.Windows.Forms.MessageBoxButtons]::YesNo,
    [System.Windows.Forms.MessageBoxIcon]::Question
)
if ($res -ne [System.Windows.Forms.DialogResult]::Yes) {{ exit 0 }}

Get-Process -Name "ONGI-Capture-Tool","ONGI-Capture" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 400

Remove-Item -LiteralPath "{start_menu_lnk}" -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath "{desktop_lnk}" -Force -ErrorAction SilentlyContinue
Remove-Item -Path "HKCU:\\{UNINSTALL_REG_KEY}" -Recurse -Force -ErrorAction SilentlyContinue

$targetDir = "{install_dir}"
Start-Process -FilePath "cmd.exe" -ArgumentList "/c ping 127.0.0.1 -n 2 >nul & rmdir /s /q `"$targetDir`"" -WindowStyle Hidden
[System.Windows.Forms.MessageBox]::Show(
    "ONGI Capture Tool 제거가 완료되었습니다.",
    "ONGI Capture Tool 제거",
    [System.Windows.Forms.MessageBoxButtons]::OK,
    [System.Windows.Forms.MessageBoxIcon]::Information
)
"""
    with open(uninst_ps1, "w", encoding="utf-8-sig") as f:
        f.write(ps_content)

    cmd_content = (
        '@echo off\r\n'
        'powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command '
        '"Start-Process powershell -Verb RunAs -WindowStyle Hidden -ArgumentList '
        '\'-NoProfile -ExecutionPolicy Bypass -File \\\"%~dp0uninstall.ps1\\\"\'"\r\n'
    )
    with open(uninst_cmd, "w", encoding="ascii") as f:
        f.write(cmd_content)

    return uninst_cmd


def register_uninstall_entry(install_dir: str, exe_path: str, uninst_cmd: str):
    size_kb = max(1, os.path.getsize(exe_path) // 1024)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, UNINSTALL_REG_KEY) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_DISPLAY_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, f"{exe_path},0")
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninst_cmd}"')
        winreg.SetValueEx(key, "EstimatedSize", 0, winreg.REG_DWORD, size_kb)
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)


class InstallerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} 설치 마법사 (v{APP_VERSION})")
        self.setFixedSize(500, 365)
        icon_file = resource_path(ICON_NAME)
        if os.path.exists(icon_file):
            self.setWindowIcon(QIcon(icon_file))

        self.setStyleSheet(
            """
            QWidget { background-color: #FFFFFF; color: #1F2328; font-family: 'Malgun Gothic', 'Segoe UI'; font-size: 13px; }
            QLineEdit { border: 1px solid #C8CFD6; border-radius: 6px; padding: 6px 8px; }
            QPushButton { border: 1px solid #C8CFD6; border-radius: 6px; padding: 7px 14px; background: #F6F8FA; }
            QPushButton:hover { background: #EAECEF; }
            QPushButton#PrimaryBtn { background: #0078D4; color: #FFFFFF; border: none; font-weight: bold; }
            QPushButton#PrimaryBtn:hover { background: #0066B4; }
            """
        )

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(12)

        title = QLabel(f"ONGI Capture Tool v{APP_VERSION} 설치")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #0078D4;")
        lay.addWidget(title)

        desc = QLabel(
            "Windows 시작 메뉴와 [설정 > 앱 > 설치된 앱]에 정식 등록되어\n"
            "검색·실행·관리를 간편하게 할 수 있도록 설치합니다."
        )
        desc.setStyleSheet("color: #4B5563; font-size: 12px;")
        lay.addWidget(desc)

        dir_lbl = QLabel("설치 위치:")
        dir_lbl.setStyleSheet("font-weight: bold; margin-top: 4px;")
        lay.addWidget(dir_lbl)

        dir_row = QHBoxLayout()
        self.edit_dir = QLineEdit(default_install_dir())
        btn_browse = QPushButton("변경...")
        btn_browse.clicked.connect(self._browse)
        dir_row.addWidget(self.edit_dir, 1)
        dir_row.addWidget(btn_browse)
        lay.addLayout(dir_row)

        self.chk_desktop = QCheckBox("바탕화면에 바로가기 만들기")
        self.chk_desktop.setChecked(True)
        lay.addWidget(self.chk_desktop)

        self.chk_launch = QCheckBox("설치 완료 후 바로 실행")
        self.chk_launch.setChecked(True)
        lay.addWidget(self.chk_launch)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(18)
        self.progress.setVisible(False)
        lay.addWidget(self.progress)

        lay.addStretch(1)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.btn_cancel = QPushButton("취소")
        self.btn_cancel.setMinimumHeight(34)
        self.btn_cancel.clicked.connect(self.close)
        self.btn_install = QPushButton("설치 시작")
        self.btn_install.setObjectName("PrimaryBtn")
        self.btn_install.setMinimumHeight(34)
        self.btn_install.clicked.connect(self._do_install)
        btn_row.addWidget(self.btn_cancel)
        btn_row.addWidget(self.btn_install)
        lay.addLayout(btn_row)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "설치할 폴더 선택", self.edit_dir.text())
        if d:
            self.edit_dir.setText(os.path.join(d, APP_NAME) if os.path.basename(d) != APP_NAME else d)

    def _do_install(self):
        install_dir = self.edit_dir.text().strip()
        if not install_dir:
            QMessageBox.warning(self, "경로 오류", "설치할 폴더를 지정해 주세요.")
            return

        src_zip = resource_path(BUNDLE_ZIP_NAME)
        src_ico = resource_path(ICON_NAME)
        if not os.path.exists(src_zip):
            QMessageBox.critical(self, "파일 오류", "내장된 설치 번들을 찾을 수 없습니다.")
            return

        self.btn_install.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setValue(15)
        QApplication.processEvents()

        try:
            # 기존 실행 중인 온기 캡처 도구 종료
            subprocess.run(
                ["taskkill", "/F", "/IM", EXE_NAME],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            subprocess.run(
                ["taskkill", "/F", "/IM", "ONGI-Capture.exe"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

            os.makedirs(install_dir, exist_ok=True)
            dst_exe = os.path.join(install_dir, EXE_NAME)
            dst_ico = os.path.join(install_dir, ICON_NAME)

            self.progress.setValue(35)
            QApplication.processEvents()
            # 초고속 --onedir 번들 압축 해제 (실행 시 임시 폴더 압축 해제 0초!)
            with zipfile.ZipFile(src_zip, "r") as zf:
                zf.extractall(install_dir)
            if os.path.exists(src_ico):
                shutil.copy2(src_ico, dst_ico)

            self.progress.setValue(70)
            QApplication.processEvents()

            icon_target = dst_ico if os.path.exists(dst_ico) else dst_exe

            # 시작 메뉴 바로가기 등록 (Windows 앱 목록에서 검색 가능)
            start_menu_lnk = os.path.join(
                os.environ.get("APPDATA", ""),
                "Microsoft",
                "Windows",
                "Start Menu",
                "Programs",
                f"{APP_NAME}.lnk",
            )
            create_shortcut(start_menu_lnk, dst_exe, icon_target, APP_DISPLAY_NAME)

            # 바탕화면 바로가기 (선택 시)
            if self.chk_desktop.isChecked():
                desktop_lnk = os.path.join(get_real_desktop_dir(), f"{APP_NAME}.lnk")
                create_shortcut(desktop_lnk, dst_exe, icon_target, APP_DISPLAY_NAME)

            # 제거 스크립트 및 Windows '설치된 앱' 레지스트리 등록
            uninst_cmd = write_uninstaller_script(install_dir)
            register_uninstall_entry(install_dir, dst_exe, uninst_cmd)

            self.progress.setValue(100)
            QApplication.processEvents()

            QMessageBox.information(
                self,
                "설치 완료",
                f"{APP_DISPLAY_NAME} 설치가 완료되었습니다!\n\n"
                f"이제 Windows 시작 메뉴나 [설정 > 앱 > 설치된 앱]에서\n"
                f"'ONGI Capture Tool'을 바로 찾고 관리하실 수 있습니다.",
            )

            if self.chk_launch.isChecked():
                subprocess.Popen([dst_exe], cwd=install_dir)
            self.close()
        except Exception as exc:
            self.btn_install.setEnabled(True)
            QMessageBox.critical(self, "설치 실패", f"설치 중 오류가 발생했습니다:\n{exc}")


def main():
    app = QApplication(sys.argv)
    win = InstallerWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
