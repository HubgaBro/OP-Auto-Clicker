import sys
import time
import threading
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QComboBox
)
from PySide6.QtCore import Qt, QTimer
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Listener, Key, KeyCode


class AutoClicker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OP Auto Clicker     1.0")
        
        self.setFixedSize(500, 300)
        
        self.is_running = False
        self.interval_ms = 50
        self.mouse = MouseController()
        
        self.click_button = Button.left
        self.stop_event = threading.Event()
        
        self.start_key = 'h'
        self.stop_key = 'h'
        
        self.init_ui()
        self.start_keyboard_listener()
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_status)
        self.timer.start(150)

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        v_box1 = QVBoxLayout()
        v_box1.addWidget(QLabel("間隔 (ms):"))
        self.edit_interval = QLineEdit("50")
        v_box1.addWidget(self.edit_interval)
        
        btn_apply = QPushButton("套用間隔")
        btn_apply.clicked.connect(self.apply_interval)
        v_box1.addWidget(btn_apply)
        layout.addLayout(v_box1)

        v_box2 = QVBoxLayout()
        v_box2.addWidget(QLabel("點擊按鈕:"))
        self.combo_button = QComboBox()
        self.combo_button.addItems(["左鍵", "右鍵"])
        self.combo_button.currentIndexChanged.connect(self.update_click_button)
        v_box2.addWidget(self.combo_button)
        layout.addLayout(v_box2)

        v_box3 = QVBoxLayout()
        v_box3.addWidget(QLabel("熱鍵 (預設 H):"))
        self.edit_hotkey = QLineEdit("h")
        v_box3.addWidget(self.edit_hotkey)
        
        btn_apply_keys = QPushButton("套用熱鍵")
        btn_apply_keys.clicked.connect(self.apply_hotkeys)
        v_box3.addWidget(btn_apply_keys)
        layout.addLayout(v_box3)

        self.label_status = QLabel("狀態：已停止")
        self.label_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_status.setStyleSheet("font-weight:bold; color:#444;")
        layout.addWidget(self.label_status)

        layout.addStretch()

    def update_click_button(self):
        if self.combo_button.currentIndex() == 0:
            self.click_button = Button.left
        else:
            self.click_button = Button.right

    def apply_interval(self):
        try:
            val = int(self.edit_interval.text())
            if 1 <= val <= 5000:
                self.interval_ms = val
                QMessageBox.information(self, "成功", f"間隔: {val} ms")
            else:
                raise ValueError
        except:
            QMessageBox.warning(self, "錯誤", "請輸入 1～5000")

    def apply_hotkeys(self):
        key_text = self.edit_hotkey.text().strip().lower()
        if len(key_text) != 1:
            QMessageBox.warning(self, "錯誤", "請輸入單一字母")
            return
        self.start_key = key_text
        self.stop_key = key_text
        QMessageBox.information(self, "成功", f"熱鍵已設為: {key_text.upper()}")

    def update_status(self):
        if self.is_running:
            text = "正在點擊..."
            color = "#2e7d32"
        else:
            text = "已停止"
            color = "#c62828"
            
        self.label_status.setText(f"狀態：{text}")
        self.label_status.setStyleSheet(f"font-weight:bold; color:{color};")

    def toggle_clicking(self):
        self.is_running = not self.is_running
        
        if self.is_running:
            self.stop_event.clear()
            threading.Thread(target=self.clicking_loop, daemon=True).start()
        else:
            self.stop_event.set()

    def clicking_loop(self):
        while not self.stop_event.is_set():
            if self.is_running:
                self.mouse.click(self.click_button)
                time.sleep(self.interval_ms / 1000.0)
            else:
                break

    def on_press(self, key):
        try:
            char = None
            if hasattr(key, 'char') and key.char:
                char = key.char.lower()
            
            if char:
                if char == self.start_key:
                    self.toggle_clicking()
        except Exception:
            pass

    def start_keyboard_listener(self):
        def run_listener():
            with Listener(on_press=self.on_press) as listener:
                listener.join()

        threading.Thread(target=run_listener, daemon=True).start()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AutoClicker()
    window.show()
    sys.exit(app.exec())