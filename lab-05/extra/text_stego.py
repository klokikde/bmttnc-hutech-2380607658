"""Câu 02 (demo): giấu tin trong VĂN BẢN bằng ký tự "vô hình" (zero-width).

Ý tưởng: Unicode có hai ký tự rộng bằng 0, mắt thường không nhìn thấy:
    U+200B (zero-width space)      -> đại diện bit 0
    U+200C (zero-width non-joiner) -> đại diện bit 1
Ta đổi thông điệp thành chuỗi bit rồi chèn các ký tự này vào sau chữ cái đầu của văn bản bình thường.

Cách chạy:  python text_stego.py
"""
ZERO = '\u200b'
ONE = '\u200c'


def hide(cover_text, secret):
    bits = ''.join(format(byte, '08b') for byte in secret.encode('utf-8'))
    invisible = ''.join(ONE if b == '1' else ZERO for b in bits)
    return cover_text[:1] + invisible + cover_text[1:]


def reveal(stego_text):
    bits = ''.join('1' if ch == ONE else '0' for ch in stego_text if ch in (ZERO, ONE))
    data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - len(bits) % 8, 8))
    return data.decode('utf-8')


if __name__ == "__main__":
    cover = "Hôm nay trời đẹp quá!"
    stego = hide(cover, "mật khẩu: 1234")
    print("Văn bản gốc   :", cover, f"({len(cover)} ký tự)")
    print("Văn bản đã giấu:", stego, f"({len(stego)} ký tự)  <- nhìn giống hệt nhưng dài hơn")
    print("Hai chuỗi giống nhau khi in ra?", stego.replace(ZERO, '').replace(ONE, '') == cover)
    print("Thông điệp lấy lại:", reveal(stego))
