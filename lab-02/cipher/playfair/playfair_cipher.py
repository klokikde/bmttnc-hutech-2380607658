class PlayFairCipher:
    ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # bảng 25 chữ cái, gộp J vào I

    def __init__(self) -> None:
        pass

    def create_playfair_matrix(self, key):
        key = key.upper().replace("J", "I")
        matrix = []
        for letter in key + self.ALPHABET:
            if letter in self.ALPHABET and letter not in matrix:
                matrix.append(letter)
        playfair_matrix = [matrix[i:i + 5] for i in range(0, 25, 5)]
        return playfair_matrix

    def find_letter_coords(self, matrix, letter):
        for row in range(len(matrix)):
            for col in range(len(matrix[row])):
                if matrix[row][col] == letter:
                    return row, col

    def _prepare_text(self, plain_text):
        text = "".join(c for c in plain_text.upper().replace("J", "I") if c in self.ALPHABET)
        pairs = []
        i = 0
        while i < len(text):
            a = text[i]
            b = text[i + 1] if i + 1 < len(text) else "X"  # lẻ ký tự: thêm X
            if a == b:
                pairs.append(a + "X")   # cặp trùng: LL -> LX
                i += 1
            else:
                pairs.append(a + b)
                i += 2
        return pairs

    def playfair_encrypt(self, plain_text, matrix):
        encrypted_text = ""
        for pair in self._prepare_text(plain_text):
            row1, col1 = self.find_letter_coords(matrix, pair[0])
            row2, col2 = self.find_letter_coords(matrix, pair[1])
            if row1 == row2:
                encrypted_text += matrix[row1][(col1 + 1) % 5] + matrix[row2][(col2 + 1) % 5]
            elif col1 == col2:
                encrypted_text += matrix[(row1 + 1) % 5][col1] + matrix[(row2 + 1) % 5][col2]
            else:
                encrypted_text += matrix[row1][col2] + matrix[row2][col1]
        return encrypted_text

    def playfair_decrypt(self, cipher_text, matrix):
        cipher_text = "".join(c for c in cipher_text.upper().replace("J", "I") if c in self.ALPHABET)
        if len(cipher_text) % 2 != 0:
            raise ValueError("Bản mã Playfair phải có số ký tự chẵn")
        decrypted_text = ""
        for i in range(0, len(cipher_text), 2):
            row1, col1 = self.find_letter_coords(matrix, cipher_text[i])
            row2, col2 = self.find_letter_coords(matrix, cipher_text[i + 1])
            if row1 == row2:
                decrypted_text += matrix[row1][(col1 - 1) % 5] + matrix[row2][(col2 - 1) % 5]
            elif col1 == col2:
                decrypted_text += matrix[(row1 - 1) % 5][col1] + matrix[(row2 - 1) % 5][col2]
            else:
                decrypted_text += matrix[row1][col2] + matrix[row2][col1]

        # Loại bỏ ký tự 'X' đã thêm vào: X nằm giữa hai ký tự giống nhau, hoặc X ở cuối
        banro = ""
        for i, ch in enumerate(decrypted_text):
            if (ch == "X" and 0 < i < len(decrypted_text) - 1
                    and decrypted_text[i - 1] == decrypted_text[i + 1]):
                continue
            banro += ch
        if banro.endswith("X"):
            banro = banro[:-1]
        return banro
