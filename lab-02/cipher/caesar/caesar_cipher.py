from cipher.caesar import ALPHABET


class CaesarCipher:
    def __init__(self):
        self.alphabet = ALPHABET

    def _shift(self, text: str, key: int) -> str:
        alphabet_len = len(self.alphabet)
        result = []
        for letter in text.upper():
            if letter in self.alphabet:
                letter_index = self.alphabet.index(letter)
                result.append(self.alphabet[(letter_index + key) % alphabet_len])
            else:
                result.append(letter)  # giữ nguyên khoảng trắng, số, ký hiệu
        return "".join(result)

    def encrypt_text(self, text: str, key: int) -> str:
        return self._shift(text, key)

    def decrypt_text(self, text: str, key: int) -> str:
        return self._shift(text, -key)
