"""Câu 04 - Server WebSocket (Tornado): nhận thông điệp từ client,
mã hoá bằng AES rồi gửi kết quả (base64) về lại đúng client đó."""
import tornado.ioloop
import tornado.web
import tornado.websocket

from aes_common import AES_KEY, encrypt_message

class AESWebSocketServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        AESWebSocketServer.clients.add(self)
        print(f"Client connected. Total: {len(self.clients)}")

    def on_close(self):
        AESWebSocketServer.clients.discard(self)
        print(f"Client disconnected. Total: {len(self.clients)}")

    def on_message(self, message):
        encrypted = encrypt_message(AES_KEY, message)
        print(f"Received '{message}' -> encrypted: {encrypted}")
        self.write_message(encrypted)

def main():
    app = tornado.web.Application(
        [(r"/websocket/", AESWebSocketServer)],
        websocket_ping_interval=10,
        websocket_ping_timeout=10,
    )
    app.listen(8889)
    print("AES WebSocket server listening on ws://localhost:8889/websocket/")
    tornado.ioloop.IOLoop.current().start()

if __name__ == "__main__":
    main()
