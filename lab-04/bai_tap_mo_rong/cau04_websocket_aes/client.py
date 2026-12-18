"""Câu 04 - Client WebSocket (Tornado): gõ thông điệp, gửi lên server,
nhận bản mã AES từ server và in ra (đồng thời giải mã lại để đối chiếu)."""
import tornado.ioloop
import tornado.websocket

from aes_common import AES_KEY, decrypt_message

URL = "ws://localhost:8889/websocket/"

async def main():
    connection = await tornado.websocket.websocket_connect(URL)
    print(f"Connected to {URL}")
    loop = tornado.ioloop.IOLoop.current()

    while True:
        try:
            message = await loop.run_in_executor(None, input, "Enter message ('exit' to quit): ")
        except EOFError:
            break
        if message == "exit":
            break

        await connection.write_message(message)
        encrypted = await connection.read_message()
        if encrypted is None:
            print("Server closed the connection.")
            break

        print("Ciphertext (base64):", encrypted)
        print("Decrypted check    :", decrypt_message(AES_KEY, encrypted))

    connection.close()

if __name__ == "__main__":
    tornado.ioloop.IOLoop.current().run_sync(main)
