"""Hàm AES dùng chung cho server và client (AES-128-CBC, padding PKCS7).

Khoá bí mật được hai bên thống nhất trước. Mặc định là khoá demo bên dưới,
có thể đổi bằng biến môi trường LAB04_AES_KEY (32 ký tự hex = 16 byte).
"""
import base64
import os

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

DEFAULT_KEY_HEX = "00112233445566778899aabbccddeeff"
AES_KEY = bytes.fromhex(os.environ.get("LAB04_AES_KEY", DEFAULT_KEY_HEX))

def encrypt_message(key, message):
    """Trả về chuỗi base64 của (iv + ciphertext)."""
    iv = get_random_bytes(AES.block_size)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return base64.b64encode(iv + ciphertext).decode("ascii")

def decrypt_message(key, token):
    raw = base64.b64decode(token)
    iv, ciphertext = raw[:AES.block_size], raw[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(ciphertext), AES.block_size).decode("utf-8")
