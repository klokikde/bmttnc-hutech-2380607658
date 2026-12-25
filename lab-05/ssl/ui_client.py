"""Câu 01: Giao diện desktop (PyQt5) cho Bài thực hành 02 - chat qua SSL.

Cách chạy:
    1. Tạo chứng chỉ (một lần): vào thư mục certificates, chạy make-cert.bat
    2. Terminal 1:  python server.py
    3. Terminal 2:  python ui_client.py   (mở thêm vài cửa sổ để chat với nhau)

Giao diện này kết nối giống client.py: có mã hóa đường truyền SSL nhưng không kiểm tra chứng chỉ của server (CERT_NONE).
"""
import socket
import ssl
import sys
import threading

from PyQt5.QtCore import pyqtSignal, QObject
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
                             QPushButton, QTextEdit, QVBoxLayout, QWidget)

server_address = ('localhost', 12345)


def connect_to_server():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False   # phải đặt dòng này TRƯỚC khi đặt CERT_NONE
    context.verify_mode = ssl.CERT_NONE
    ssl_socket = context.wrap_socket(client_socket, server_hostname='localhost')
    ssl_socket.connect(server_address)
    return ssl_socket


class Signals(QObject):
    message = pyqtSignal(str)
    disconnected = pyqtSignal()


class SslChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chat qua SSL/TLS")
        self.resize(500, 460)
        self.ssl_socket = None
        self.signals = Signals()
        self.signals.message.connect(lambda t: self.txt_log.append(t))
        self.signals.disconnected.connect(self.on_disconnected)

        self.btn_connect = QPushButton("Kết nối")
        self.btn_connect.clicked.connect(self.connect_server)
        self.lbl_info = QLabel("")
        top = QHBoxLayout()
        top.addWidget(self.btn_connect)
        top.addWidget(self.lbl_info, 1)

        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)

        self.txt_message = QLineEdit()
        self.txt_message.setPlaceholderText("Nhập tin nhắn rồi nhấn Enter...")
        self.txt_message.setEnabled(False)
        self.txt_message.returnPressed.connect(self.send_message)
        self.btn_send = QPushButton("Gửi")
        self.btn_send.setEnabled(False)
        self.btn_send.clicked.connect(self.send_message)
        bottom = QHBoxLayout()
        bottom.addWidget(self.txt_message)
        bottom.addWidget(self.btn_send)

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.txt_log)
        layout.addLayout(bottom)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    def connect_server(self):
        try:
            self.ssl_socket = connect_to_server()
        except Exception as e:  # server chưa chạy, v.v.
            self.txt_log.append(f"Không kết nối được: {e}")
            return
        self.lbl_info.setText(f"Giao thức: {self.ssl_socket.version()}")
        self.txt_log.append("Đã kết nối tới server qua SSL.")
        self.btn_connect.setEnabled(False)
        self.txt_message.setEnabled(True)
        self.btn_send.setEnabled(True)
        threading.Thread(target=self.receive_loop, daemon=True).start()

    def receive_loop(self):
        sock = self.ssl_socket
        try:
            while True:
                data = sock.recv(1024)
                if not data:
                    break
                self.signals.message.emit("Nhận: " + data.decode('utf-8'))
        except OSError:
            pass
        self.signals.disconnected.emit()

    def send_message(self):
        text = self.txt_message.text()
        if not text or self.ssl_socket is None:
            return
        try:
            self.ssl_socket.send(text.encode('utf-8'))
        except OSError as e:
            self.txt_log.append(f"Gửi thất bại: {e}")
            return
        self.txt_log.append("Bạn: " + text)
        self.txt_message.clear()

    def on_disconnected(self):
        self.txt_log.append("Đã ngắt kết nối.")
        self.btn_connect.setEnabled(True)
        self.txt_message.setEnabled(False)
        self.btn_send.setEnabled(False)

    def closeEvent(self, event):
        if self.ssl_socket is not None:
            try:
                self.ssl_socket.close()
            except OSError:
                pass
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SslChatWindow()
    window.show()
    sys.exit(app.exec_())
