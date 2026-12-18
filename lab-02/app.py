from flask import Flask, render_template, request
from cipher.caesar import CaesarCipher
from cipher.vigenere import VigenereCipher
from cipher.railfence import RailFenceCipher
from cipher.playfair import PlayFairCipher
from cipher.transposition import TranspositionCipher

app = Flask(__name__)


def render_result(title, back_url, rows=None, error=None):
    return render_template("result.html", title=title, back_url=back_url, rows=rows or [], error=error)


# router routes for home page
@app.route("/")
def home():
    return render_template("index.html")


# router routes for caesar cipher
@app.route("/caesar")
def caesar():
    return render_template("caesar.html")


@app.route("/encrypt", methods=["POST"])
def caesar_encrypt():
    text = request.form["inputPlainText"]
    try:
        key = int(request.form["inputKeyPlain"])
        Caesar = CaesarCipher()
        encrypted_text = Caesar.encrypt_text(text, key)
        return render_result("Caesar Cipher", "/caesar", [("text", text), ("key", key), ("encrypted text", encrypted_text)])
    except ValueError as e:
        return render_result("Caesar Cipher", "/caesar", error=str(e))


@app.route("/decrypt", methods=["POST"])
def caesar_decrypt():
    text = request.form["inputCipherText"]
    try:
        key = int(request.form["inputKeyCipher"])
        Caesar = CaesarCipher()
        decrypted_text = Caesar.decrypt_text(text, key)
        return render_result("Caesar Cipher", "/caesar", [("text", text), ("key", key), ("decrypted text", decrypted_text)])
    except ValueError as e:
        return render_result("Caesar Cipher", "/caesar", error=str(e))


# router routes for vigenere cipher
@app.route("/vigenere")
def vigenere():
    return render_template("vigenere.html")


@app.route("/vigenere/encrypt", methods=["POST"])
def vigenere_encrypt():
    text = request.form["inputPlainText"]
    key = request.form["inputKeyPlain"]
    try:
        Vigenere = VigenereCipher()
        encrypted_text = Vigenere.vigenere_encrypt(text, key)
        return render_result("Vigenère Cipher", "/vigenere", [("text", text), ("key", key), ("encrypted text", encrypted_text)])
    except ValueError as e:
        return render_result("Vigenère Cipher", "/vigenere", error=str(e))


@app.route("/vigenere/decrypt", methods=["POST"])
def vigenere_decrypt():
    text = request.form["inputCipherText"]
    key = request.form["inputKeyCipher"]
    try:
        Vigenere = VigenereCipher()
        decrypted_text = Vigenere.vigenere_decrypt(text, key)
        return render_result("Vigenère Cipher", "/vigenere", [("text", text), ("key", key), ("decrypted text", decrypted_text)])
    except ValueError as e:
        return render_result("Vigenère Cipher", "/vigenere", error=str(e))


# router routes for rail fence cipher
@app.route("/railfence")
def railfence():
    return render_template("railfence.html")


@app.route("/railfence/encrypt", methods=["POST"])
def railfence_encrypt():
    text = request.form["inputPlainText"]
    try:
        key = int(request.form["inputKeyPlain"])
        RailFence = RailFenceCipher()
        encrypted_text = RailFence.rail_fence_encrypt(text, key)
        return render_result("Rail Fence Cipher", "/railfence", [("text", text), ("key", key), ("encrypted text", encrypted_text)])
    except ValueError as e:
        return render_result("Rail Fence Cipher", "/railfence", error=str(e))


@app.route("/railfence/decrypt", methods=["POST"])
def railfence_decrypt():
    text = request.form["inputCipherText"]
    try:
        key = int(request.form["inputKeyCipher"])
        RailFence = RailFenceCipher()
        decrypted_text = RailFence.rail_fence_decrypt(text, key)
        return render_result("Rail Fence Cipher", "/railfence", [("text", text), ("key", key), ("decrypted text", decrypted_text)])
    except ValueError as e:
        return render_result("Rail Fence Cipher", "/railfence", error=str(e))


# router routes for playfair cipher
@app.route("/playfair")
def playfair():
    return render_template("playfair.html")


@app.route("/playfair/encrypt", methods=["POST"])
def playfair_encrypt():
    text = request.form["inputPlainText"]
    key = request.form["inputKeyPlain"]
    try:
        Playfair = PlayFairCipher()
        matrix = Playfair.create_playfair_matrix(key)
        encrypted_text = Playfair.playfair_encrypt(text, matrix)
        return render_result("Playfair Cipher", "/playfair", [("text", text), ("key", key), ("encrypted text", encrypted_text)])
    except ValueError as e:
        return render_result("Playfair Cipher", "/playfair", error=str(e))


@app.route("/playfair/decrypt", methods=["POST"])
def playfair_decrypt():
    text = request.form["inputCipherText"]
    key = request.form["inputKeyCipher"]
    try:
        Playfair = PlayFairCipher()
        matrix = Playfair.create_playfair_matrix(key)
        decrypted_text = Playfair.playfair_decrypt(text, matrix)
        return render_result("Playfair Cipher", "/playfair", [("text", text), ("key", key), ("decrypted text", decrypted_text)])
    except ValueError as e:
        return render_result("Playfair Cipher", "/playfair", error=str(e))


# router routes for transposition cipher
@app.route("/transposition")
def transposition():
    return render_template("transposition.html")


@app.route("/transposition/encrypt", methods=["POST"])
def transposition_encrypt():
    text = request.form["inputPlainText"]
    try:
        key = int(request.form["inputKeyPlain"])
        Transposition = TranspositionCipher()
        encrypted_text = Transposition.encrypt(text, key)
        return render_result("Transposition Cipher", "/transposition", [("text", text), ("key", key), ("encrypted text", encrypted_text)])
    except ValueError as e:
        return render_result("Transposition Cipher", "/transposition", error=str(e))


@app.route("/transposition/decrypt", methods=["POST"])
def transposition_decrypt():
    text = request.form["inputCipherText"]
    try:
        key = int(request.form["inputKeyCipher"])
        Transposition = TranspositionCipher()
        decrypted_text = Transposition.decrypt(text, key)
        return render_result("Transposition Cipher", "/transposition", [("text", text), ("key", key), ("decrypted text", decrypted_text)])
    except ValueError as e:
        return render_result("Transposition Cipher", "/transposition", error=str(e))


# main function
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
