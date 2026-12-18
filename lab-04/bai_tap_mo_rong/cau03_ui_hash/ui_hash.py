"""Câu 03 - Giao diện desktop (PyQt5) cho Bài thực hành 03 (hàm băm).

Hỗ trợ: MD5 (tự cài đặt, dùng hash/md5_hash.py), MD5 (hashlib), SHA-256,
SHA-3 (256) và BLAKE2b. Có thể băm chuỗi gõ vào hoặc một file bất kỳ.
"""
import hashlib
import os
import sys

from Crypto.Hash import SHA3_256
from PyQt5.QtWidgets import (QApplication, QComboBox, QFileDialog, QHBoxLayout,
                             QLabel, QMainWindow, QPushButton, QTextEdit,
                             QVBoxLayout, QWidget)

# Nạp md5_hash.py (tự cài đặt) từ thư mục lab-04/hash
HASH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hash")
sys.path.insert(0, os.path.abspath(HASH_DIR))
import md5_hash  # noqa: E402

ALGORITHMS = {
    "MD5 (tự cài đặt)": lambda data: md5_hash.md5(data),
    "MD5 (hashlib)": lambda data: hashlib.md5(data).hexdigest(),
    "SHA-256": lambda data: hashlib.sha256(data).hexdigest(),
    "SHA-3 (256)": lambda data: SHA3_256.new(data).hexdigest(),
    "BLAKE2b (64 byte)": lambda data: hashlib.blake2b(data, digest_size=64).hexdigest(),
}

class HashWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hash Functions: MD5 / SHA-256 / SHA-3 / BLAKE2")
        self.resize(760, 520)

        self.cmb_algo = QComboBox()
        self.cmb_algo.addItems(ALGORITHMS.keys())
        self.txt_input = QTextEdit()
        self.txt_input.setPlaceholderText("Nhập chuỗi cần băm...")
        self.txt_input.setMaximumHeight(120)
        self.btn_hash = QPushButton("Hash")
        self.btn_all = QPushButton("Hash tất cả thuật toán")
        self.btn_file = QPushButton("Hash file...")
        self.btn_clear = QPushButton("Clear")
        self.txt_output = QTextEdit()
        self.txt_output.setReadOnly(True)

        top = QHBoxLayout()
        top.addWidget(QLabel("Thuật toán:"))
        top.addWidget(self.cmb_algo, 1)
        buttons = QHBoxLayout()
        for b in (self.btn_hash, self.btn_all, self.btn_file, self.btn_clear):
            buttons.addWidget(b)
        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(QLabel("Dữ liệu đầu vào:"))
        layout.addWidget(self.txt_input)
        layout.addLayout(buttons)
        layout.addWidget(QLabel("Kết quả:"))
        layout.addWidget(self.txt_output)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.btn_hash.clicked.connect(self.hash_selected)
        self.btn_all.clicked.connect(self.hash_all)
        self.btn_file.clicked.connect(self.hash_file)
        self.btn_clear.clicked.connect(self.txt_output.clear)

    def input_bytes(self):
        return self.txt_input.toPlainText().encode("utf-8")

    def format_result(self, name, label, digest):
        return f"[{name}] {label}\n  {digest}  ({len(digest) * 4} bit)\n"

    def hash_selected(self):
        name = self.cmb_algo.currentText()
        data = self.input_bytes()
        self.txt_output.append(self.format_result(name, f"chuỗi {len(data)} byte", ALGORITHMS[name](data)))

    def hash_all(self):
        data = self.input_bytes()
        self.txt_output.append(f"--- Băm chuỗi {len(data)} byte bằng mọi thuật toán ---")
        results = {name: fn(data) for name, fn in ALGORITHMS.items()}
        for name, digest in results.items():
            self.txt_output.append(self.format_result(name, "", digest))
        same = results["MD5 (tự cài đặt)"] == results["MD5 (hashlib)"]
        self.txt_output.append("MD5 tự cài đặt " + ("KHỚP" if same else "KHÁC") + " với hashlib\n")

    def hash_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn file cần băm")
        if not path:
            return
        with open(path, "rb") as f:
            data = f.read()
        name = self.cmb_algo.currentText()
        self.txt_output.append(self.format_result(name, f"file {os.path.basename(path)} ({len(data)} byte)",
                                                  ALGORITHMS[name](data)))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HashWindow()
    window.show()
    sys.exit(app.exec_())
