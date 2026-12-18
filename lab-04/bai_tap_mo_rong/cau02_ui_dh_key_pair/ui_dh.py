"""Câu 02 - Giao diện desktop (PyQt5) cho Bài thực hành 02 (Diffie-Hellman).

Bước 1 (Server): sinh tham số DH + cặp khoá, lưu public key vào server_public_key.pem
Bước 2 (Client): đọc server_public_key.pem, sinh cặp khoá client, tính shared secret.
Nếu khoá server còn trong bộ nhớ (vừa làm Bước 1 trong cùng phiên), UI tính thêm
shared secret phía server để đối chiếu hai bên có giống nhau hay không.
"""
import os
import sys
import warnings

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel,
                             QLineEdit, QMainWindow, QPushButton, QTextEdit,
                             QVBoxLayout, QWidget)

warnings.filterwarnings("ignore", message=".*Diffie-Hellman over finite fields.*")

PEM_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_public_key.pem")

class ServerKeyWorker(QThread):
    """Sinh tham số DH rất chậm nên chạy trong luồng riêng để UI không bị đơ."""
    done = pyqtSignal(object, object)     # private_key, public_key
    error = pyqtSignal(str)

    def __init__(self, key_size):
        super().__init__()
        self.key_size = key_size

    def run(self):
        try:
            parameters = dh.generate_parameters(generator=2, key_size=self.key_size)
            private_key = parameters.generate_private_key()
            self.done.emit(private_key, private_key.public_key())
        except Exception as e:
            self.error.emit(str(e))

class DHWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Diffie-Hellman Key Exchange")
        self.resize(720, 520)
        self.server_private_key = None
        self.worker = None

        self.cmb_size = QComboBox()
        self.cmb_size.addItems(["1024", "2048"])
        self.cmb_size.setCurrentText("2048")
        self.txt_path = QLineEdit(PEM_PATH)
        self.btn_server = QPushButton("1. Server: tạo tham số + khoá, lưu PEM")
        self.btn_client = QPushButton("2. Client: đọc PEM và tính Shared Secret")
        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)
        self.lbl_status = QLabel("Sẵn sàng")

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Key size (bit):"))
        row1.addWidget(self.cmb_size)
        row1.addWidget(QLabel("File PEM:"))
        row1.addWidget(self.txt_path, 1)
        row2 = QHBoxLayout()
        row2.addWidget(self.btn_server)
        row2.addWidget(self.btn_client)
        layout = QVBoxLayout()
        layout.addLayout(row1)
        layout.addLayout(row2)
        layout.addWidget(self.txt_log)
        layout.addWidget(self.lbl_status)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.btn_server.clicked.connect(self.run_server)
        self.btn_client.clicked.connect(self.run_client)

    def log(self, text):
        self.txt_log.append(text)

    def run_server(self):
        self.btn_server.setEnabled(False)
        self.lbl_status.setText("Server đang sinh tham số DH (có thể mất vài giây)...")
        self.worker = ServerKeyWorker(int(self.cmb_size.currentText()))
        self.worker.done.connect(self.on_server_done)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_server_done(self, private_key, public_key):
        self.server_private_key = private_key
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo)
        with open(self.txt_path.text(), "wb") as f:
            f.write(pem)
        self.log("=== SERVER ===")
        self.log(f"Đã lưu public key vào: {self.txt_path.text()}")
        self.log(pem.decode())
        self.lbl_status.setText("Server đã tạo xong khoá")
        self.btn_server.setEnabled(True)

    def on_error(self, text):
        self.log(f"Lỗi: {text}")
        self.lbl_status.setText("Lỗi")
        self.btn_server.setEnabled(True)

    def run_client(self):
        try:
            with open(self.txt_path.text(), "rb") as f:
                server_public_key = serialization.load_pem_public_key(f.read())
        except OSError as e:
            self.log(f"Không đọc được file PEM ({e}). Hãy chạy Bước 1 trước.")
            return
        parameters = server_public_key.parameters()
        client_private = parameters.generate_private_key()
        client_public = client_private.public_key()
        shared_secret = client_private.exchange(server_public_key)

        self.log("=== CLIENT ===")
        self.log(f"Key size của tham số: {server_public_key.key_size} bit")
        self.log("Shared Secret (client): " + shared_secret.hex())
        if self.server_private_key is not None:
            try:
                server_secret = self.server_private_key.exchange(client_public)
                self.log("Shared Secret (server): " + server_secret.hex())
                self.log("=> HAI BÊN GIỐNG NHAU" if server_secret == shared_secret
                         else "=> HAI BÊN KHÁC NHAU (khoá server trong bộ nhớ không khớp file PEM)")
            except ValueError:
                self.log("(Khoá server trong bộ nhớ dùng tham số khác file PEM nên không đối chiếu được)")
        else:
            self.log("(Chưa có khoá server trong bộ nhớ - chỉ hiển thị phía client)")
        self.lbl_status.setText("Đã tính Shared Secret")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DHWindow()
    window.show()
    sys.exit(app.exec_())
