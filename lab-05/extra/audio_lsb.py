"""Câu 02 (demo): giấu tin trong ÂM THANH (file WAV) bằng phương pháp LSB.

Ý tưởng giống giấu tin trong ảnh: mỗi mẫu âm thanh (sample) là một con số, ta thay bit cuối cùng
của số đó bằng một bit của thông điệp. Âm thanh đổi đi rất ít nên tai người gần như không nghe ra.
Phải dùng định dạng không nén (WAV); nén kiểu MP3 sẽ làm mất các bit đã giấu.

Cách chạy:  python audio_lsb.py   (tự tạo file tone.wav, giấu tin, rồi giải mã để kiểm tra)
"""
import math
import struct
import wave

HEADER_BITS = 32  # 32 bit đầu lưu độ dài thông điệp (byte)


def make_demo_tone(path, seconds=3, freq=440, rate=44100):
    """Tạo một file WAV 16 bit đơn kênh chứa âm thuần để làm 'âm thanh gốc'."""
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        frames = b''.join(struct.pack('<h', int(12000 * math.sin(2 * math.pi * freq * t / rate)))
                          for t in range(seconds * rate))
        w.writeframes(frames)


def hide(src_wav, dst_wav, message):
    with wave.open(src_wav, 'rb') as w:
        params = w.getparams()
        frames = bytearray(w.readframes(w.getnframes()))
    width = params.sampwidth  # số byte mỗi mẫu; byte đầu của mẫu (little-endian) là byte thấp nhất

    data = message.encode('utf-8')
    bits = format(len(data), '032b') + ''.join(format(b, '08b') for b in data)
    n_samples = len(frames) // width
    if len(bits) > n_samples:
        raise ValueError("Thông điệp quá dài so với file âm thanh")

    for i, bit in enumerate(bits):
        pos = i * width
        frames[pos] = (frames[pos] & 0xFE) | int(bit)

    with wave.open(dst_wav, 'wb') as w:
        w.setparams(params)
        w.writeframes(bytes(frames))


def reveal(wav_path):
    with wave.open(wav_path, 'rb') as w:
        width = w.getsampwidth()
        frames = w.readframes(w.getnframes())

    def read_bits(start, count):
        return ''.join(str(frames[(start + i) * width] & 1) for i in range(count))

    length = int(read_bits(0, HEADER_BITS), 2)
    if (HEADER_BITS + length * 8) > len(frames) // width:
        raise ValueError("File này không chứa thông điệp hợp lệ")
    bits = read_bits(HEADER_BITS, length * 8)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)).decode('utf-8')


if __name__ == "__main__":
    make_demo_tone("tone.wav")
    hide("tone.wav", "tone_hidden.wav", "Thông điệp bí mật trong âm thanh")
    print("Thông điệp lấy lại:", reveal("tone_hidden.wav"))
