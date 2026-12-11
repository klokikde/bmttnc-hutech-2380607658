import os
import ecdsa

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEYS_DIR = os.path.join(BASE_DIR, 'keys')
os.makedirs(KEYS_DIR, exist_ok=True)


class ECCCipher:
    def __init__(self):
        pass

    def generate_keys(self):
        os.makedirs(KEYS_DIR, exist_ok=True)
        sk = ecdsa.SigningKey.generate()    # Tạo khóa riêng tư
        vk = sk.get_verifying_key()         # Lấy khóa công khai từ khóa riêng tư

        with open(os.path.join(KEYS_DIR, 'privateKey.pem'), 'wb') as p:
            p.write(sk.to_pem())

        with open(os.path.join(KEYS_DIR, 'publicKey.pem'), 'wb') as p:
            p.write(vk.to_pem())

    def load_keys(self):
        with open(os.path.join(KEYS_DIR, 'privateKey.pem'), 'rb') as p:
            sk = ecdsa.SigningKey.from_pem(p.read())

        with open(os.path.join(KEYS_DIR, 'publicKey.pem'), 'rb') as p:
            vk = ecdsa.VerifyingKey.from_pem(p.read())

        return sk, vk

    def sign(self, message, key):
        # Ký dữ liệu bằng khóa riêng tư
        return key.sign(message.encode('utf-8'))

    def verify(self, message, signature, key):
        vk = key if key is not None else self.load_keys()[1]
        try:
            return vk.verify(signature, message.encode('utf-8'))
        except ecdsa.BadSignatureError:
            return False
