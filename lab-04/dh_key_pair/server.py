import hashlib
import hmac
import socket
import struct

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization


HOST = "127.0.0.1"
PORT = 12345


def generate_dh_parameters():
    parameters = dh.generate_parameters(generator=2, key_size=2048)
    return parameters


def generate_server_key_pair(parameters):
    private_key = parameters.generate_private_key()
    public_key = private_key.public_key()
    return private_key, public_key


def receive_exactly(connection, size):
    data = bytearray()
    while len(data) < size:
        chunk = connection.recv(size - len(data))
        if not chunk:
            raise ConnectionError("Client disconnected before sending all data")
        data.extend(chunk)
    return bytes(data)


def main():
    parameters = generate_dh_parameters()
    private_key, public_key = generate_server_key_pair(parameters)

    with open("server_public_key.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    print("Da tao server_public_key.pem")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)
        print(f"Dang cho client ket noi tai {HOST}:{PORT}...")

        connection, client_address = server_socket.accept()
        with connection:
            print(f"Client da ket noi: {client_address}")

            key_size = struct.unpack("!I", receive_exactly(connection, 4))[0]
            client_public_key = serialization.load_pem_public_key(
                receive_exactly(connection, key_size)
            )
            shared_secret = private_key.exchange(client_public_key)
            confirmation = hashlib.sha256(shared_secret).digest()
            connection.sendall(confirmation)

            client_confirmed = receive_exactly(connection, 1) == b"\x01"
            print("Shared Secret:", shared_secret.hex())
            if client_confirmed:
                print("Client xac nhan hai shared secret giong nhau")
            else:
                print("Client xac nhan shared secret khong khop")


if __name__ == "__main__":
    main()
