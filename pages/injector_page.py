# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 09/30/2025
# License: MIT
# ============================================

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QSizePolicy, QFileDialog, QMessageBox
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from qfluentwidgets import SubtitleLabel, BodyLabel, LineEdit, PushButton, TextEdit, CardWidget, ScrollArea, MessageBox
from functions import createDialog, fetchResource
from utils.code_validation import code_targets, validate_code_target
from utils.rom_identity import inspect_n64
import os
import sys
import subprocess
import shutil
import tempfile
from pathlib import Path


class InjectionWorker(QThread):
    """Worker thread for code injection to prevent UI freezing"""
    finished = pyqtSignal(bool, str)
    save_file_requested = pyqtSignal(str, str, str)  # extension, initial_name, file_types
    
    def __init__(self, file_path, codes_text, parent_widget):
        super().__init__()
        self.file_path = file_path
        self.codes_text = codes_text
        self.parent_widget = parent_widget
        self.save_file_path = None
    
    def run(self):
        self.temp_dir = tempfile.TemporaryDirectory(prefix="mpt-inject-")
        work = Path(self.temp_dir.name)
        try:
            # Write codes to file
            codes_path = work / "codes.txt"
            with codes_path.open("w") as file:
                file.write("$MPToolkit\n" + self.codes_text)
            
            iso_path = self.file_path
            gameName = os.path.basename(iso_path)
            extension = Path(gameName).suffix.lower()
            stem = Path(gameName).stem

            if extension == ".rvz":
                output, save_ext, save_name, save_filter = self.handle_rvz(
                    iso_path, gameName, work, codes_path
                )
            elif (extension == ".iso" and self.is_file_greater_than_4gb(iso_path)) or extension == ".wbfs":
                output = self.handle_wbfs_iso(iso_path, gameName, work, codes_path)
                save_ext, save_name, save_filter = ".wbfs", stem + " (Modded).wbfs", "WBFS Files (*.wbfs)"
            elif extension == ".z64":
                output = self.handle_n64_rom(iso_path, gameName, work, codes_path)
                save_ext, save_name, save_filter = ".z64", stem + " (Modded).z64", "Z64 Files (*.z64)"
            else:  # Regular GameCube ISO
                output = self.handle_regular_iso(iso_path, gameName, work, codes_path)
                save_ext, save_name, save_filter = ".iso", stem + " (Modded).iso", "ISO Files (*.iso)"

            self.save_output(output, save_ext, save_name, save_filter)
            self.finished.emit(True, "Code injection completed successfully!")

        except Exception as e:
            self.finished.emit(False, f"Error during injection: {str(e)}")
        finally:
            self.temp_dir.cleanup()

    def platform_dir(self):
        if sys.platform == "win32":
            return "win32"
        if sys.platform == "darwin":
            return "macOS"
        return "linux"

    def tool(self, name):
        """Resolve a bundled helper and report a useful setup error."""
        suffix = ".exe" if sys.platform == "win32" else ""
        path = Path(fetchResource(f"dependencies/{self.platform_dir()}/{name}{suffix}"))
        if not path.is_file():
            raise FileNotFoundError(
                f"Required injection tool is not installed: {path}. "
                "Install the injection dependencies before using this file type."
            )
        return str(path)

    def dolphin_tool(self):
        """Find Dolphin's converter for RVZ images."""
        suffix = ".exe" if sys.platform == "win32" else ""
        bundled_names = ["DolphinTool", "dolphin-tool"] if sys.platform == "win32" else ["dolphin-tool", "DolphinTool"]
        candidates = []
        for name in bundled_names:
            candidates.append(Path(fetchResource(f"dependencies/{self.platform_dir()}/{name}{suffix}")))
            which = shutil.which(name)
            if which:
                candidates.append(Path(which))
        if sys.platform == "darwin":
            candidates.extend([
                Path("/Applications/Dolphin.app/Contents/Helpers/dolphin-tool"),
                Path.home() / "Applications/Dolphin.app/Contents/Helpers/dolphin-tool",
            ])
        elif sys.platform == "win32":
            program_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            local_app = Path(os.environ.get("LOCALAPPDATA", ""))
            candidates.extend([
                program_files / "Dolphin" / "DolphinTool.exe",
                program_files / "Dolphin-x64" / "DolphinTool.exe",
                local_app / "Dolphin" / "DolphinTool.exe",
            ])
        for candidate in candidates:
            if candidate and Path(candidate).is_file():
                return str(candidate)
        raise FileNotFoundError(
            "RVZ injection needs Dolphin's dolphin-tool. Install Dolphin, "
            "or place dolphin-tool in the toolkit dependencies folder."
        )

    def convert_disc(self, source, destination, image_format, work):
        user_dir = work / "dolphin-user"
        user_dir.mkdir(exist_ok=True)
        command = [
            self.dolphin_tool(),
            "convert",
            "-u", str(user_dir),
            "-i", str(source),
            "-o", str(destination),
            "-f", image_format,
        ]
        if image_format == "rvz":
            command.extend(["-b", "131072", "-c", "zstd", "-l", "5"])
        subprocess.run(command, check=True)
        if not Path(destination).is_file():
            raise FileNotFoundError(f"Disc conversion did not create {destination}")

    def save_output(self, output, extension, initial_name, file_types):
        self.save_file_requested.emit(extension, initial_name, file_types)
        while self.save_file_path is None:
            self.msleep(100)
        if self.save_file_path:
            shutil.move(str(output), self.save_file_path)
    
    def is_file_greater_than_4gb(self, file_path):
        file_size_bytes = os.path.getsize(file_path)
        file_size_gb = file_size_bytes / (1024**3)
        return file_size_gb > 4
    
    def is_file_less_than_100mb(self, file_path):
        file_size_bytes = os.path.getsize(file_path)
        file_size_mb = file_size_bytes / (1024**2)
        return file_size_mb < 100
    
    def handle_wbfs_iso(self, iso_path, gameName, work, codes_path):
        rom_dir = work / "tmpROM"
        subprocess.run([self.tool("wit"), "extract", iso_path, f"{rom_dir}/"], check=True)
        
        folders = [item for item in rom_dir.iterdir() if item.is_dir()]
        folder_name = folders[0]
        folder_path = rom_dir / folder_name.name / "sys" / "main.dol"
        folder_path_raw = rom_dir / folder_name.name
        dol_dir = work / "tmpDOL"

        subprocess.run([self.tool("GeckoLoader"), "--hooktype=GX", "--optimize", str(folder_path), str(codes_path), "--dest=" + str(dol_dir)], check=True)
        
        folder_path.unlink()
        shutil.move(str(dol_dir / "main.dol"), str(folder_path))
        
        output = work / "game.wbfs"
        subprocess.run([self.tool("wit"), "copy", str(folder_path_raw), "--dest=" + str(output)], check=True)
        return output

    def handle_n64_rom(self, iso_path, gameName, work, codes_path):
        identity = inspect_n64(iso_path)
        targets = code_targets(self.codes_text)
        if len(targets) == 1:
            valid, message = validate_code_target(self.codes_text, next(iter(targets)))
            if not valid:
                raise ValueError(message)
            if identity.pp64_game and identity.pp64_game != next(iter(targets)):
                raise ValueError(
                    f"ROM hash identifies {identity.pp64_game.upper()}, but the codes target "
                    f"{next(iter(targets)).upper()}."
                )
        output = work / "game.z64"
        subprocess.run([self.tool("GSInject"), str(codes_path), iso_path, str(output)], check=True)
        return output

    def handle_regular_iso(self, iso_path, gameName, work, codes_path):
        rom_dir = work / "tmpROM"
        subprocess.run([self.tool("pyisotools"), iso_path, "E", f"--dest={rom_dir}/"], check=True)
        
        folders = [item for item in rom_dir.iterdir() if item.is_dir()]
        folder_name = folders[0]
        folder_path = rom_dir / folder_name.name / "sys" / "main.dol"
        folder_path_raw = rom_dir / folder_name.name
        dol_dir = work / "tmpDOL"
        
        subprocess.run([self.tool("GeckoLoader"), "--hooktype=GX", str(folder_path), str(codes_path), "--dest=" + str(dol_dir)], check=True)
        
        folder_path.unlink()
        shutil.move(str(dol_dir / "main.dol"), str(folder_path))
        
        output = work / "game.iso"
        subprocess.run([self.tool("pyisotools"), str(folder_path_raw), "B", "--dest=" + str(output)], check=True)
        return output

    def handle_rvz(self, rvz_path, gameName, work, codes_path):
        iso_path = work / "source.iso"
        self.convert_disc(rvz_path, iso_path, "iso", work)

        if self.is_file_greater_than_4gb(iso_path):
            rebuilt_iso = self.rebuild_wii_iso(str(iso_path), work, codes_path)
        else:
            rebuilt_iso = self.handle_regular_iso(str(iso_path), "source.iso", work, codes_path)

        output = work / "game.rvz"
        self.convert_disc(rebuilt_iso, output, "rvz", work)
        stem = Path(gameName).stem
        return output, ".rvz", stem + " (Modded).rvz", "RVZ Files (*.rvz)"

    def rebuild_wii_iso(self, iso_path, work, codes_path):
        rom_dir = work / "tmpROM"
        subprocess.run([self.tool("wit"), "extract", iso_path, f"{rom_dir}/"], check=True)

        folders = [item for item in rom_dir.iterdir() if item.is_dir()]
        folder_name = folders[0]
        folder_path = rom_dir / folder_name.name / "sys" / "main.dol"
        folder_path_raw = rom_dir / folder_name.name
        dol_dir = work / "tmpDOL"

        subprocess.run([self.tool("GeckoLoader"), "--hooktype=GX", "--optimize", str(folder_path), str(codes_path), "--dest=" + str(dol_dir)], check=True)

        folder_path.unlink()
        shutil.move(str(dol_dir / "main.dol"), str(folder_path))

        output = work / "game.iso"
        subprocess.run([self.tool("wit"), "copy", str(folder_path_raw), "--iso", "--dest=" + str(output)], check=True)
        return output


class InjectorPage(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_file_path = ""
        self.setup_ui()

    def setup_ui(self):
        """Set up the injector page UI"""
        self.setObjectName("injectorPage")
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = SubtitleLabel("Code Injector")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Description
        desc = BodyLabel("Inject generated codes into a Mario Party game.")
        desc.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(desc)
        
        # File selection card
        file_card = CardWidget()
        file_layout = QVBoxLayout(file_card)
        file_layout.setSpacing(12)
        
        file_title = BodyLabel("Select ROM or disc image")
        file_layout.addWidget(file_title)
        
        # File selection row
        file_row = QHBoxLayout()
        self.file_path_edit = LineEdit()
        self.file_path_edit.setPlaceholderText("No file selected")
        self.file_path_edit.setReadOnly(True)
        file_row.addWidget(self.file_path_edit)
        
        self.select_file_btn = PushButton("Browse")
        self.select_file_btn.clicked.connect(self.select_file)
        file_row.addWidget(self.select_file_btn)
        
        file_layout.addLayout(file_row)
        main_layout.addWidget(file_card)
        
        # Codes input card
        codes_card = CardWidget()
        codes_layout = QVBoxLayout(codes_card)
        codes_layout.setSpacing(12)
        
        codes_title = BodyLabel("Enter Codes")
        codes_layout.addWidget(codes_title)
        
        codes_desc = BodyLabel("Paste generated codes, one per line.")
        codes_layout.addWidget(codes_desc)
        
        self.codes_text_edit = TextEdit()
        self.codes_text_edit.setPlaceholderText("Paste your codes here...")
        self.codes_text_edit.setMaximumHeight(200)
        self.codes_text_edit.setStyleSheet("TextEdit { color: palette(text); }")
        self.codes_text_edit.textChanged.connect(self.on_codes_changed)
        codes_layout.addWidget(self.codes_text_edit)
        
        main_layout.addWidget(codes_card)
        
        # Inject button
        self.inject_btn = PushButton("Inject Codes")
        self.inject_btn.clicked.connect(self.inject_codes)
        self.inject_btn.setEnabled(False)
        main_layout.addWidget(self.inject_btn)
        
        # Add stretch to push everything to the top
        main_layout.addStretch()
    
    def select_file(self):
        """Open file dialog to select ROM/ISO file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select ROM or disc image",
            "",
            "Game Files (*.z64 *.iso *.wbfs *.rvz);;Z64 Files (*.z64);;ISO Files (*.iso);;WBFS Files (*.wbfs);;RVZ Files (*.rvz);;All Files (*.*)"
        )
        
        if file_path:
            self.selected_file_path = file_path
            self.file_path_edit.setText(file_path)
            self.update_inject_button_state()
    
    def on_codes_changed(self):
        """Handle text changes in codes text edit"""
        self.update_inject_button_state()
    
    def update_inject_button_state(self):
        """Update the inject button enabled state based on file selection and codes"""
        has_file = bool(self.selected_file_path)
        has_codes = bool(self.codes_text_edit.toPlainText().strip())
        self.inject_btn.setEnabled(has_file and has_codes)
    
    def inject_codes(self):
        """Start the code injection process"""
        if not self.selected_file_path:
            createDialog("Error", "error", "Please select a ROM or disc image first.", None)
            return
        
        codes_text = self.codes_text_edit.toPlainText().strip()
        if not codes_text:
            createDialog("Error", "error", "Please enter codes to inject.", None)
            return
        
        if not os.path.exists(self.selected_file_path):
            createDialog("Error", "error", "Selected file does not exist.", None)
            return
        
        # Disable button during injection
        self.inject_btn.setEnabled(False)
        self.inject_btn.setText("Injecting...")
        
        # Start injection worker thread
        self.injection_worker = InjectionWorker(self.selected_file_path, codes_text, self)
        self.injection_worker.finished.connect(self.on_injection_finished)
        self.injection_worker.save_file_requested.connect(self.handle_save_file_request)
        self.injection_worker.start()
    
    def handle_save_file_request(self, extension, initial_name, file_types):
        """Handle save file request from worker thread"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Modified Game File",
            initial_name,
            f"{file_types};;All Files (*.*)"
        )
        
        # Set the result back to the worker thread
        if file_path:
            self.injection_worker.save_file_path = file_path
        else:
            self.injection_worker.save_file_path = ""  # User cancelled
    
    def on_injection_finished(self, success, message):
        """Handle injection completion"""
        # Re-enable button
        self.inject_btn.setEnabled(True)
        self.inject_btn.setText("Inject Codes")
        
        if success:
            createDialog("Success", "success", message, None)
        else:
            createDialog("Error", "error", message, None)
