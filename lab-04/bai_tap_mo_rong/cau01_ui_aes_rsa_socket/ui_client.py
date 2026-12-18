"""Câu 01 - Giao diện desktop (PyQt5) cho Bài thực hành 01.

Chạy server trước:   python ../../aes_rsa_socket/server.py
Sau đó chạy UI:      python ui_client.py   (có thể mở nhiều cửa sổ)

Giao thức giống hệt aes_rsa_socket/client.py:
  server gửi public key -> client gửi public key -> server gửi khoá AES
  (đã mã hoá bằng RSA-OAEP) -> hai bên chat bằng AES-CBC (iv + ciphertext).
"""
import socket
import sys

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import pad, unpad
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit,
                             QMainWindow, QPushButton, QSpinBox, QTextEdit,
                             QVBoxLayout, QWidget)

def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode(), AES.block_size))
    return cipher.iv + ciphertext

def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode()

class ChatWorker(QThread):
    """Luồng kết nối: bắt tay RSA/AES rồi liên tục nhận tin từ server."""
    connected = pyqtSignal(str)
    message_received = pyqtSignal(str)
    error = pyqtSignal(str)
    disconnected = pyqtSignal()

    def __init__(self, host, port):
        super().__init__()
        self.host, self.port = host, port
        self.sock = None
        self.aes_key = None
        self._closing = False

    def run(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((self.host, self.port))

            client_key = RSA.generate(2048)
            RSA.import_key(self.sock.recv(2048))                      # public key của server
            self.sock.send(client_key.publickey().export_key(format='PEM'))
            encrypted_aes_key = self.sock.recv(2048)
            self.aes_key = PKCS1_OAEP.new(client_key).decrypt(encrypted_aes_key)
            self.sock.settimeout(None)
            self.connected.emit(f"Đã kết nối {self.host}:{self.port} - đã nhận khoá AES qua RSA")

            while True:
                data = self.sock.recv(1024)
                if not data:
                    break
                self.message_received.emit(decrypt_message(self.aes_key, data))
        except Exception as e:
            if not self._closing:
                self.error.emit(f"Lỗi: {e}")
        finally:
            if self.sock:
                self.sock.close()
            self.disconnected.emit()

    def send_message(self, text):
        self.sock.send(encrypt_message(self.aes_key, text))

    def close_connection(self):
        self._closing = True
        try:
            if self.sock and self.aes_key:
                self.sock.send(encrypt_message(self.aes_key, "exit"))
            if self.sock:
                self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

class ChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AES + RSA Socket Chat")
        self.resize(520, 480)
        self.worker = None

        self.txt_host = QLineEdit("localhost")
        self.spin_port = QSpinBox()
        self.spin_port.setRange(1, 65535)
        self.spin_port.setValue(12345)
        self.btn_connect = QPushButton("Connect")
        self.txt_chat = QTextEdit()
        self.txt_chat.setReadOnly(True)
        self.txt_message = QLineEdit()
        self.txt_message.setPlaceholderText("Nhập tin nhắn rồi nhấn Enter...")
        self.txt_message.setEnabled(False)
        self.btn_send = QPushButton("Send")
        self.btn_send.setEnabled(False)
        self.lbl_status = QLabel("Chưa kết nối")

        top = QHBoxLayout()
        top.addWidget(QLabel("Host:"))
        top.addWidget(self.txt_host)
        top.addWidget(QLabel("Port:"))
        top.addWidget(self.spin_port)
        top.addWidget(self.btn_connect)
        bottom = QHBoxLayout()
        bottom.addWidget(self.txt_message)
        bottom.addWidget(self.btn_send)
        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.txt_chat)
        layout.addLayout(bottom)
        layout.addWidget(self.lbl_status)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.btn_connect.clicked.connect(self.toggle_connection)
        self.btn_send.clicked.connect(self.send_message)
        self.txt_message.returnPressed.connect(self.send_message)

    def toggle_connection(self):
        if self.worker and self.worker.isRunning():
            self.worker.close_connection()
            return
        self.worker = ChatWorker(self.txt_host.text().strip(), self.spin_port.value())
        self.worker.connected.connect(self.on_connected)
        self.worker.message_received.connect(lambda m: self.txt_chat.append(f"Người khác: {m}"))
        self.worker.error.connect(self.on_error)
        self.worker.disconnected.connect(self.on_disconnected)
        self.lbl_status.setText("Đang kết nối (đang sinh khoá RSA 2048)...")
        self.btn_connect.setEnabled(False)
        self.worker.start()

    def on_connected(self, text):
        self.lbl_status.setText(text)
        self.btn_connect.setText("Disconnect")
        self.btn_connect.setEnabled(True)
        self.txt_message.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.txt_message.setFocus()

    def on_error(self, text):
        self.lbl_status.setText(text)
        self.txt_chat.append(f"[{text}]")

    def on_disconnected(self):
        self.btn_connect.setText("Connect")
        self.btn_connect.setEnabled(True)
        self.txt_message.setEnabled(False)
        self.btn_send.setEnabled(False)
        if not self.lbl_status.text().startswith("Lỗi"):
            self.lbl_status.setText("Đã ngắt kết nối")

    def send_message(self):
        text = self.txt_message.text().strip()
        if not text or not self.worker:
            return
        try:
            self.worker.send_message(text)
            self.txt_chat.append(f"Tôi: {text}")
            self.txt_message.clear()
        except OSError as e:
            self.on_error(f"Lỗi gửi: {e}")

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.close_connection()
            self.worker.wait(2000)
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatWindow()
    window.show()
    sys.exit(app.exec_())
