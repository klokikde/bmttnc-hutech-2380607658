from functools import wraps
from flask import Flask, request, jsonify
from cipher.caesar import CaesarCipher
from cipher.vigenere import VigenereCipher
from cipher.railfence import RailFenceCipher
from cipher.playfair import PlayFairCipher
from cipher.transposition import TranspositionCipher

app = Flask(__name__)


def handle_errors(func):
    """Trả về lỗi 400 dạng JSON khi thiếu trường dữ liệu hoặc dữ liệu không hợp lệ."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError as e:
            return jsonify({'error': f'Thiếu trường dữ liệu: {e.args[0]}'}), 400
        except (ValueError, TypeError) as e:
            return jsonify({'error': str(e)}), 400
    return wrapper


def body():
    data = request.get_json(silent=True)
    if data is None:
        raise ValueError('Body phải là JSON hợp lệ')
    return data


# CAESAR CIPHER ALGORITHM
caesar_cipher = CaesarCipher()


@app.route("/api/caesar/encrypt", methods=["POST"])
@handle_errors
def caesar_encrypt():
    data = body()
    plain_text = data['plain_text']
    key = int(data['key'])
    encrypted_text = caesar_cipher.encrypt_text(plain_text, key)
    return jsonify({'encrypted_message': encrypted_text})


@app.route("/api/caesar/decrypt", methods=["POST"])
@handle_errors
def caesar_decrypt():
    data = body()
    cipher_text = data['cipher_text']
    key = int(data['key'])
    decrypted_text = caesar_cipher.decrypt_text(cipher_text, key)
    return jsonify({'decrypted_message': decrypted_text})


# VIGENERE CIPHER ALGORITHM
vigenere_cipher = VigenereCipher()


@app.route('/api/vigenere/encrypt', methods=['POST'])
@handle_errors
def vigenere_encrypt():
    data = body()
    plain_text = data['plain_text']
    key = data['key']
    encrypted_text = vigenere_cipher.vigenere_encrypt(plain_text, key)
    return jsonify({'encrypted_text': encrypted_text})


@app.route('/api/vigenere/decrypt', methods=['POST'])
@handle_errors
def vigenere_decrypt():
    data = body()
    cipher_text = data['cipher_text']
    key = data['key']
    decrypted_text = vigenere_cipher.vigenere_decrypt(cipher_text, key)
    return jsonify({'decrypted_text': decrypted_text})


# RAILFENCE CIPHER ALGORITHM
railfence_cipher = RailFenceCipher()


@app.route('/api/railfence/encrypt', methods=['POST'])
@handle_errors
def railfence_encrypt():
    data = body()
    plain_text = data['plain_text']
    key = int(data['key'])
    encrypted_text = railfence_cipher.rail_fence_encrypt(plain_text, key)
    return jsonify({'encrypted_text': encrypted_text})


@app.route('/api/railfence/decrypt', methods=['POST'])
@handle_errors
def railfence_decrypt():
    data = body()
    cipher_text = data['cipher_text']
    key = int(data['key'])
    decrypted_text = railfence_cipher.rail_fence_decrypt(cipher_text, key)
    return jsonify({'decrypted_text': decrypted_text})


# PLAYFAIR CIPHER ALGORITHM
playfair_cipher = PlayFairCipher()


@app.route('/api/playfair/creatematrix', methods=['POST'])
@handle_errors
def playfair_creatematrix():
    data = body()
    key = data['key']
    playfair_matrix = playfair_cipher.create_playfair_matrix(key)
    return jsonify({"playfair_matrix": playfair_matrix})


@app.route('/api/playfair/encrypt', methods=['POST'])
@handle_errors
def playfair_encrypt():
    data = body()
    plain_text = data['plain_text']
    key = data['key']
    playfair_matrix = playfair_cipher.create_playfair_matrix(key)
    encrypted_text = playfair_cipher.playfair_encrypt(plain_text, playfair_matrix)
    return jsonify({'encrypted_text': encrypted_text})


@app.route('/api/playfair/decrypt', methods=['POST'])
@handle_errors
def playfair_decrypt():
    data = body()
    cipher_text = data['cipher_text']
    key = data['key']
    playfair_matrix = playfair_cipher.create_playfair_matrix(key)
    decrypted_text = playfair_cipher.playfair_decrypt(cipher_text, playfair_matrix)
    return jsonify({'decrypted_text': decrypted_text})


# TRANSPOSITION CIPHER ALGORITHM
transposition_cipher = TranspositionCipher()


@app.route('/api/transposition/encrypt', methods=['POST'])
@handle_errors
def transposition_encrypt():
    data = body()
    plain_text = data['plain_text']
    key = int(data['key'])
    encrypted_text = transposition_cipher.encrypt(plain_text, key)
    return jsonify({'encrypted_text': encrypted_text})


@app.route('/api/transposition/decrypt', methods=['POST'])
@handle_errors
def transposition_decrypt():
    data = body()
    cipher_text = data['cipher_text']
    key = int(data['key'])
    decrypted_text = transposition_cipher.decrypt(cipher_text, key)
    return jsonify({'decrypted_text': decrypted_text})


# main function
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
