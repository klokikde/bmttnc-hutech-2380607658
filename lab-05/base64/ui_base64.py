"""Câu 01: Giao diện desktop (PyQt5) cho Bài thực hành 01 - Base64.

Cách chạy:  python ui_base64.py
Lưu ý: Base64 chỉ là cách ĐỔI ĐỊNH DẠNG dữ liệu, ai cũng giải ngược được, nó không phải mã hóa bảo mật.
"""
import base64
import sys

from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
                             QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

DATA_FILE = "data.txt"


class Base64Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Base64 - mã hóa và giải mã")
        self.resize(560, 460)

        self.txt_plain = QPlainTextEdit()
        self.txt_plain.setPlaceholderText("Nhập văn bản gốc (có thể gõ tiếng Việt)...")
        self.txt_encoded = QPlainTextEdit()
        self.txt_encoded.setPlaceholderText("Chuỗi Base64...")
        self.lbl_status = QLabel("")

        btn_encode = QPushButton("Mã hóa ↓")
        btn_decode = QPushButton("Giải mã ↑")
        btn_save = QPushButton("Lưu vào data.txt")
        btn_load = QPushButton("Đọc từ data.txt")
        btn_encode.clicked.connect(self.encode)
        btn_decode.clicked.connect(self.decode)
        btn_save.clicked.connect(self.save_file)
        btn_load.clicked.connect(self.load_file)

        row1 = QHBoxLayout()
        row1.addWidget(btn_encode)
        row1.addWidget(btn_decode)
        row2 = QHBoxLayout()
        row2.addWidget(btn_save)
        row2.addWidget(btn_load)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Văn bản gốc:"))
        layout.addWidget(self.txt_plain)
        layout.addLayout(row1)
        layout.addWidget(QLabel("Chuỗi Base64:"))
        layout.addWidget(self.txt_encoded)
        layout.addLayout(row2)
        layout.addWidget(self.lbl_status)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    def encode(self):
        encoded_bytes = base64.b64encode(self.txt_plain.toPlainText().encode("utf-8"))
        self.txt_encoded.setPlainText(encoded_bytes.decode("utf-8"))
        self.lbl_status.setText("Đã mã hóa.")

    def decode(self):
        try:
            decoded_bytes = base64.b64decode(self.txt_encoded.toPlainText().strip())
            self.txt_plain.setPlainText(decoded_bytes.decode("utf-8"))
            self.lbl_status.setText("Đã giải mã.")
        except Exception as e:  # chuỗi Base64 sai định dạng
            QMessageBox.warning(self, "Lỗi", f"Không giải mã được: {e}")

    def save_file(self):
        with open(DATA_FILE, "w") as f:
            f.write(self.txt_encoded.toPlainText())
        self.lbl_status.setText(f"Đã ghi vào {DATA_FILE}")

    def load_file(self):
        try:
            with open(DATA_FILE, "r") as f:
                self.txt_encoded.setPlainText(f.read().strip())
            self.lbl_status.setText(f"Đã đọc từ {DATA_FILE}")
        except OSError as e:
            QMessageBox.warning(self, "Lỗi", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Base64Window()
    window.show()
    sys.exit(app.exec_())
