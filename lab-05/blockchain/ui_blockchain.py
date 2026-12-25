"""Câu 01: Giao diện desktop (PyQt5) cho Bài thực hành 03 - Blockchain.

Các bước demo:
    1. Nhập người gửi, người nhận, số tiền rồi nhấn "Thêm giao dịch" (giao dịch nằm trong hàng chờ).
    2. Nhấn "Đào khối mới" để chạy proof of work và đưa các giao dịch chờ vào một khối mới.
    3. Nhấn "Kiểm tra chuỗi" để xem chuỗi còn hợp lệ không.
    4. Nhấn "Giả mạo dữ liệu" để sửa trộm một giao dịch, rồi kiểm tra lại: chuỗi sẽ báo không hợp lệ.

Cách chạy:  python ui_blockchain.py
"""
import sys
import time

from PyQt5.QtWidgets import (QApplication, QDoubleSpinBox, QHBoxLayout, QLabel, QLineEdit,
                             QMainWindow, QPushButton, QTextEdit, QVBoxLayout, QWidget)

from blockchain import Blockchain


class BlockchainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mô phỏng Blockchain")
        self.resize(760, 620)
        self.bc = Blockchain()

        self.txt_sender = QLineEdit("Alice")
        self.txt_receiver = QLineEdit("Bob")
        self.spin_amount = QDoubleSpinBox()
        self.spin_amount.setRange(0, 1_000_000)
        self.spin_amount.setValue(10)
        btn_add = QPushButton("Thêm giao dịch")
        btn_add.clicked.connect(self.add_transaction)
        form = QHBoxLayout()
        for text, widget in [("Người gửi:", self.txt_sender), ("Người nhận:", self.txt_receiver),
                             ("Số tiền:", self.spin_amount)]:
            form.addWidget(QLabel(text))
            form.addWidget(widget)
        form.addWidget(btn_add)

        btn_mine = QPushButton("Đào khối mới")
        btn_validate = QPushButton("Kiểm tra chuỗi")
        btn_tamper = QPushButton("Giả mạo dữ liệu (khối #2)")
        btn_mine.clicked.connect(self.mine_block)
        btn_validate.clicked.connect(self.validate)
        btn_tamper.clicked.connect(self.tamper)
        buttons = QHBoxLayout()
        buttons.addWidget(btn_mine)
        buttons.addWidget(btn_validate)
        buttons.addWidget(btn_tamper)

        self.lbl_pending = QLabel("")
        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("font-weight: bold;")
        self.txt_chain = QTextEdit()
        self.txt_chain.setReadOnly(True)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(self.lbl_pending)
        layout.addLayout(buttons)
        layout.addWidget(self.lbl_status)
        layout.addWidget(self.txt_chain)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)
        self.refresh()

    def add_transaction(self):
        sender, receiver = self.txt_sender.text().strip(), self.txt_receiver.text().strip()
        if not sender or not receiver:
            self.lbl_status.setText("Hãy nhập người gửi và người nhận.")
            return
        self.bc.add_transaction(sender, receiver, self.spin_amount.value())
        self.lbl_status.setText("Đã thêm giao dịch vào hàng chờ.")
        self.refresh()

    def mine_block(self):
        self.lbl_status.setText("Đang đào khối (proof of work)...")
        QApplication.processEvents()
        start = time.time()
        previous_block = self.bc.get_previous_block()
        proof = self.bc.proof_of_work(previous_block.proof)
        self.bc.add_transaction('Genesis', 'Miner', 1)  # phần thưởng cho người đào, như code mẫu
        block = self.bc.create_block(proof, previous_block.hash)
        self.lbl_status.setText(f"Đã đào xong khối #{block.index} (proof = {proof}, {time.time() - start:.2f} giây).")
        self.refresh()

    def validate(self):
        # is_chain_valid (code của giáo trình) kiểm tra liên kết hash và proof of work.
        # Giao diện kiểm tra thêm: tính lại hash từ nội dung từng khối để phát hiện dữ liệu bị sửa trộm.
        ok = self.bc.is_chain_valid(self.bc.chain) and all(b.hash == b.calculate_hash() for b in self.bc.chain)
        self.lbl_status.setText("✔ Chuỗi hợp lệ" if ok else "✘ Chuỗi KHÔNG hợp lệ (dữ liệu đã bị sửa)")
        self.lbl_status.setStyleSheet("font-weight: bold; color: " + ("#1b7f3b" if ok else "#b3261e"))

    def tamper(self):
        if len(self.bc.chain) < 2 or not self.bc.chain[1].transactions:
            self.lbl_status.setText("Cần có khối #2 chứa ít nhất một giao dịch (hãy thêm giao dịch rồi đào khối).")
            return
        self.bc.chain[1].transactions[0]['amount'] = 1_000_000
        self.lbl_status.setText("Đã sửa trộm số tiền của giao dịch đầu tiên trong khối #2. Hãy bấm 'Kiểm tra chuỗi'.")
        self.refresh()

    def refresh(self):
        self.lbl_pending.setText(f"Giao dịch đang chờ đưa vào khối: {len(self.bc.current_transactions)}")
        lines = []
        for b in self.bc.chain:
            lines.append(f"Block #{b.index}")
            lines.append(f"  Timestamp: {b.timestamp}")
            lines.append(f"  Transactions: {b.transactions}")
            lines.append(f"  Proof: {b.proof}")
            lines.append(f"  Previous Hash: {b.previous_hash}")
            lines.append(f"  Hash: {b.hash}")
            lines.append("-" * 60)
        self.txt_chain.setPlainText("\n".join(lines))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BlockchainWindow()
    window.show()
    sys.exit(app.exec_())
