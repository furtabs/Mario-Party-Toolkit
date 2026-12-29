# ============================================
# Mario Party Toolkit
# Author: Tabitha Hanegan (tabitha@tabs.gay)
# Date: 09/30/2025
# License: MIT
# ============================================

from pathlib import Path
import sys
import requests
import webbrowser
import os
import threading
import json
import subprocess

# PyQt5 imports for the new dialog function
try:
    from PyQt5.QtWidgets import QFileDialog, QMessageBox, QApplication
    from PyQt5.QtCore import QTimer
    PYQT5_AVAILABLE = True
except ImportError:
    PYQT5_AVAILABLE = False

# QFluentWidgets imports for fluent design modals
try:
    from qfluentwidgets import InfoBar, InfoBarPosition, FluentIcon
    QFLUENT_AVAILABLE = True
except ImportError:
    QFLUENT_AVAILABLE = False

# Create functions for file selection
def _file_dialog_filter(filetypes):
    return ";;".join(f"{label} ({patterns})" for label, patterns in (filetypes or [])) or "All Files (*.*)"

def askopenfilename(parent=None, title="Open File", initialdir="", filetypes=None, **kwargs):
    filename, _ = QFileDialog.getOpenFileName(
        parent or QApplication.instance().activeWindow(),
        title,
        initialdir,
        _file_dialog_filter(filetypes),
    )
    return filename

def asksaveasfilename(parent=None, title="Save File", initialdir="", initialfile="", filetypes=None, defaultextension=None, **kwargs):
    filename, _ = QFileDialog.getSaveFileName(
        parent or QApplication.instance().activeWindow(),
        title,
        str(Path(initialdir) / initialfile) if initialfile else initialdir,
        _file_dialog_filter(filetypes),
    )
    if filename and defaultextension and not Path(filename).suffix:
        filename += defaultextension
    return filename

def select_file(file_label):
    filename = askopenfilename(filetypes=[("Z64 Files", "*.z64"), ("ISO Files", "*.iso"), ("WBFS Files", "*.wbfs"), ("RVZ Files", "*.rvz"), ("All Files", "*.*")])
    file_label.configure(text=filename)

def fetchResource(resource_path: Path) -> Path:
    try:  # Running as *.exe; fetch resource from temp directory
        base_path = Path(sys._MEIPASS)
    except AttributeError:  # Running as script; return unmodified path
        return resource_path
    else:   # Return temp resource path
        return base_path.joinpath(resource_path)

def darken_color(r,g,b, factor):
    return [r*factor, g*factor, b*factor]

def is_file_greater_than_4gb(file_path):
    # Get the size of the file in bytes
    file_size_bytes = os.path.getsize(file_path)
    
    # Convert bytes to gigabytes
    file_size_gb = file_size_bytes / (1024**3)  # 1 GB = 1024**3 bytes
    
    # Check if the file size is greater than 4 GB
    return file_size_gb > 4

def get_capsule_value(capsule):
        try:
            return capsule.get()
        except:
            return 0
        
def find_lowest_integer(*args):
    if not args:
        return None  # Return None if no arguments are provided
    lowest = float('inf')  # Initialize lowest with positive infinity
    for num in args:  # Iterate over arguments
        if num != 0 and num < lowest:
            lowest = num
    if lowest == float('inf'):
        return None  # If no non-zero integers were found, return None
    return lowest

def findLowestIntegerWithZero(*args):
    if not args:
        return None  # Return None if no arguments are provided
    lowest = float('inf')  # Initialize lowest with positive infinity
    for num in args:  # Iterate over arguments
        if num < lowest:
            lowest = num
    if lowest == float('inf'):
        return None  # If no non-zero integers were found, return None
    return lowest
    
def is_file_less_than_100mb(file_path):
    # Get the size of the file in bytes
    file_size_bytes = os.path.getsize(file_path)
    
    # Convert bytes to megabytes
    file_size_mb = file_size_bytes / (1024**2)  # 1 MB = 1024**2 bytes
    
    # Check if the file size is less than 100 MB
    return file_size_mb < 100

def _dialog_parent():
    app = QApplication.instance() if PYQT5_AVAILABLE else None
    if app is None:
        return None
    main_window = app.activeWindow()
    if main_window is None:
        for widget in app.topLevelWidgets():
            if widget.isVisible():
                return widget
    return main_window


def createDialog(windowTitle, warn, info, buttonTxt=None):
    """Show a success, error, or info message."""
    title_map = {
        "Operation Sucessful": "Success",
        "Operation Successful": "Success",
        "Sucess": "Success",
    }
    windowTitle = title_map.get(windowTitle, windowTitle)
    if isinstance(info, str):
        info = info.replace("!.", ".").rstrip("!")

    parent = _dialog_parent()

    if QFLUENT_AVAILABLE and parent is not None:
        if warn == "success":
            info_bar = InfoBar.success(
                title=windowTitle,
                content=info,
                orient=0,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=parent
            )
        elif warn == "error":
            info_bar = InfoBar.error(
                title=windowTitle,
                content=info,
                orient=0,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=4000,
                parent=parent
            )
        else:
            info_bar = InfoBar.info(
                title=windowTitle,
                content=info,
                orient=0,
                isClosable=True,
                position=InfoBarPosition.TOP_RIGHT,
                duration=3000,
                parent=parent
            )
        info_bar.show()
        return

    if PYQT5_AVAILABLE:
        if warn == "error":
            QMessageBox.critical(parent, windowTitle, info)
        else:
            QMessageBox.information(parent, windowTitle, info)
        return

    print(f"{windowTitle}: {info}")
    
def pick_color():
    pick_color = AskColor()
    color = pick_color.get()
    # Save the color to a JSON file
    with open('settings.json', 'w') as json_file:
        json.dump({"color": color}, json_file)
    createDialog("Success", "success", "Color preset saved. Restart the toolkit to apply it.", None)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    
    # Convert hexadecimal to integer
    rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    return rgb

def system_color():
    if sys.platform == "darwin":
        try:
            sysColor = subprocess.run(["defaults", "read", "-g", "AppleAccentColor"], capture_output=True, text=True)
            sysColor = sysColor.stdout.strip()
        except:
            sysColor = "7"
        if sysColor == "6":
            sysColor = "#f74f9e" # Pink
            sysColorAlt = "#c42b66"
        elif sysColor == "5":
            sysColor = "#a550a7" # Purple
            sysColorAlt = "#863b7f"
        elif sysColor == "4" or sysColor == "7":
            sysColor = "#007aff" # Blue
            sysColorAlt = "#0054b3"
        elif sysColor == "3":
            sysColor = "#62ba46" # Green
            sysColorAlt = "#4f9e37"
        elif sysColor == "2":
            sysColor = "#ffc600" # Yellow
            sysColorAlt = "#cc9200"
        elif sysColor == "1": 
            sysColor = "#f7821b" # Orange
            sysColorAlt = "#ae5b14"
        elif sysColor == "0": 
            sysColor = "#ff5257" # Red
            sysColorAlt = "#cc2c30"
        elif sysColor == "-1":
            sysColor = "#8c8c8c" # Graphite
            sysColorAlt = "#5c5c5c"
        return sysColor, sysColorAlt
    elif sys.platform == "win32":
        sysColor = get_windows_system_color()[4]
        sysColor1 = get_windows_system_color()[0]
        sysColor2 = get_windows_system_color()[1]
        sysColor3 = get_windows_system_color()[2]
        sysColorAlt = darken_color(sysColor1, sysColor2, sysColor3, 0.75)
        sysColorAlt = "#{0:02x}{1:02x}{2:02x}".format(int(sysColorAlt[0]), int(sysColorAlt[1]), int(sysColorAlt[2]))
        return sysColor, sysColorAlt

def pick_color_system():
    with open("settings.json", 'r') as json_file:
        data = json.load(json_file)
    sysColor, sysColorAlt = system_color()
    data['color'] = sysColor
    with open("settings.json", 'w') as json_file:
        json.dump(data, json_file)
    createDialog("Success", "success", "Color preset reset. Restart the toolkit to apply it.", None)
