import hashlib
import hmac
import socket
import struct

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes


HOST = "127.0.0.1"
PORT = 12345


def generate_client_key_pair(parameters):
    private_key = parameters.generate_private_key()
    public_key = private_key.public_key()
    return private_key, public_key


def derive_shared_secret(private_key, server_public_key):
    shared_key = private_key.exchange(server_public_key)
    return shared_key


def receive_exactly(connection, size):
    data = bytearray()
    while len(data) < size:
        chunk = connection.recv(size - len(data))
        if not chunk:
            raise ConnectionError("Server disconnected before sending all data")
        data.extend(chunk)
    return bytes(data)


def main():
    # Load server's public key
    with open("server_public_key.pem", "rb") as f:
        server_public_key = serialization.load_pem_public_key(f.read())

    parameters = server_public_key.parameters()
    private_key, client_public_key = generate_client_key_pair(parameters)

    shared_secret = derive_shared_secret(private_key, server_public_key)
    client_public_key_bytes = client_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.connect((HOST, PORT))
        client_socket.sendall(
            struct.pack("!I", len(client_public_key_bytes))
            + client_public_key_bytes
        )

        server_confirmation = receive_exactly(client_socket, 32)
        secrets_match = hmac.compare_digest(
            hashlib.sha256(shared_secret).digest(),
            server_confirmation
        )
        client_socket.sendall(b"\x01" if secrets_match else b"\x00")

    if not secrets_match:
        raise ValueError("Client and server derived different shared secrets")

    print("Shared Secret:", shared_secret.hex())
    print("Client xac nhan shared secret khop voi server")

if __name__ == "__main__":
    main()
