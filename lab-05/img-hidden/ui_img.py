"""Câu 01: Giao diện desktop (PyQt5) cho Bài thực hành 04 - giấu tin trong ảnh (LSB).

Cách chạy:  python ui_img.py
    - Khung trên: chọn ảnh gốc, nhập thông điệp, nhấn "Giấu tin" -> tạo encoded_image.png (như encrypt.py).
    - Khung dưới: chọn ảnh PNG đã giấu tin, nhấn "Giải mã" (như decrypt.py).

Ghi chú: giao diện dùng lại đúng hàm encode_image / decode_image của encrypt.py và decrypt.py.
decode_image của giáo trình tìm ký tự '\\0' nên sau thông điệp có thể dính vài ký tự rác bắt đầu bằng "ÿþ"
(chính là dấu kết thúc 1111111111111110). Giao diện cắt bỏ phần từ "ÿþ" trở đi cho đẹp.
Thông điệp chỉ nên gồm ký tự không dấu (ASCII), vì mỗi ký tự được lưu bằng đúng 8 bit.
"""
import sys

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (QApplication, QFileDialog, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                             QMainWindow, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

from decrypt import decode_image
from encrypt import encode_image

OUTPUT_IMAGE = "encoded_image.png"  # encode_image luôn lưu ra tên này


class ImageHiddenWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Giấu tin trong ảnh (LSB)")
        self.resize(640, 660)

        # ----- Khung giấu tin -----
        self.txt_source = QLineEdit("image.jpg")
        btn_browse_src = QPushButton("Chọn ảnh...")
        btn_browse_src.clicked.connect(lambda: self.browse(self.txt_source))
        self.txt_message = QPlainTextEdit()
        self.txt_message.setPlaceholderText("Nhập thông điệp cần giấu (không dấu)...")
        self.txt_message.setFixedHeight(80)
        btn_encode = QPushButton("Giấu tin")
        btn_encode.clicked.connect(self.encode)
        self.lbl_encode = QLabel("")

        enc_layout = QVBoxLayout()
        row = QHBoxLayout()
        row.addWidget(QLabel("Ảnh gốc:"))
        row.addWidget(self.txt_source)
        row.addWidget(btn_browse_src)
        enc_layout.addLayout(row)
        enc_layout.addWidget(self.txt_message)
        enc_layout.addWidget(btn_encode)
        enc_layout.addWidget(self.lbl_encode)
        group_enc = QGroupBox("1. Giấu tin vào ảnh")
        group_enc.setLayout(enc_layout)

        # ----- Khung giải mã -----
        self.txt_encoded = QLineEdit(OUTPUT_IMAGE)
        btn_browse_enc = QPushButton("Chọn ảnh...")
        btn_browse_enc.clicked.connect(lambda: self.browse(self.txt_encoded))
        btn_decode = QPushButton("Giải mã")
        btn_decode.clicked.connect(self.decode)
        self.txt_result = QPlainTextEdit()
        self.txt_result.setReadOnly(True)
        self.txt_result.setFixedHeight(80)

        dec_layout = QVBoxLayout()
        row = QHBoxLayout()
        row.addWidget(QLabel("Ảnh đã giấu tin:"))
        row.addWidget(self.txt_encoded)
        row.addWidget(btn_browse_enc)
        row.addWidget(btn_decode)
        dec_layout.addLayout(row)
        dec_layout.addWidget(QLabel("Thông điệp đọc được:"))
        dec_layout.addWidget(self.txt_result)
        group_dec = QGroupBox("2. Giải mã thông điệp")
        group_dec.setLayout(dec_layout)

        # ----- Xem trước ảnh -----
        self.lbl_preview = QLabel("(ảnh xem trước)")
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setMinimumHeight(240)

        layout = QVBoxLayout()
        layout.addWidget(group_enc)
        layout.addWidget(group_dec)
        layout.addWidget(self.lbl_preview, 1)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    def browse(self, line_edit):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh", "", "Ảnh (*.png *.jpg *.jpeg *.bmp)")
        if path:
            line_edit.setText(path)
            self.show_preview(path)

    def show_preview(self, path):
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            self.lbl_preview.setPixmap(pixmap.scaled(560, 240, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def encode(self):
        message = self.txt_message.toPlainText()
        if not message:
            self.lbl_encode.setText("Hãy nhập thông điệp cần giấu.")
            return
        if any(ord(ch) > 255 for ch in message):
            self.lbl_encode.setText("Lỗi: chỉ giấu được ký tự không dấu (mỗi ký tự 8 bit).")
            return
        try:
            encode_image(self.txt_source.text(), message)
        except OSError as e:
            self.lbl_encode.setText(f"Lỗi: {e}")
            return
        self.lbl_encode.setText(f"✔ Đã giấu tin, ảnh lưu thành {OUTPUT_IMAGE}")
        self.txt_encoded.setText(OUTPUT_IMAGE)
        self.show_preview(OUTPUT_IMAGE)

    def decode(self):
        try:
            text = decode_image(self.txt_encoded.text())
        except OSError as e:
            self.txt_result.setPlainText(f"Lỗi: {e}")
            return
        self.txt_result.setPlainText(text.split("ÿþ")[0])  # bỏ phần rác sau dấu kết thúc
        self.show_preview(self.txt_encoded.text())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageHiddenWindow()
    window.show()
    sys.exit(app.exec_())
