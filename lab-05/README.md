# Lab 05 - Ứng dụng bảo mật: Base64, SSL, Blockchain, Giấu tin trong ảnh

Cài thư viện cho từng bài: `pip install -r requirements.txt` (chạy trong thư mục của bài đó).

Các file của 4 bài thực hành (`encrypt.py`, `decrypt.py`, `server.py`, `client.py`, `block.py`, `blockchain.py`, `test_blockchain.py`,
`server-cert.cnf`, `make-cert.bat`) viết **đúng theo code trong giáo trình Lab 5** (trang 155 đến 170).
Phần thêm vào: các file `ui_*.py` (Câu 01), thư mục `extra/` (Câu 02), `.gitignore`, ảnh mẫu `image.jpg`.

| Thư mục | Bài thực hành | Câu 01 (giao diện desktop) |
|---|---|---|
| `base64/` | 5.5.1 Base64 | `ui_base64.py` |
| `ssl/` | 5.5.2 SSL | `ui_client.py` |
| `blockchain/` | 5.5.3 Blockchain | `ui_blockchain.py` |
| `img-hidden/` | 5.5.4 Giấu tin trong ảnh | `ui_img.py` |
| `extra/` | **Câu 02**: tìm hiểu giấu tin trong văn bản / âm thanh / video | `tim-hieu-giau-tin.md`, `text_stego.py`, `audio_lsb.py` |

## Cách chạy

**Bài 1 - Base64** (trong thư mục `base64`)
```
python encrypt.py      # nhập "hutech university" -> data.txt chứa aHV0ZWNoIHVuaXZlcnNpdHk=
python decrypt.py
python ui_base64.py    # giao diện
```

**Bài 2 - SSL** (trong thư mục `ssl`)
```
cd certificates
make-cert.bat          # cần cài OpenSSL và thêm vào Path (xem trang 157-158); tạo server-cert.crt và server-key.key
cd ..
python server.py       # terminal 1
python client.py       # terminal 2 và 3, gõ tin nhắn để chat
python ui_client.py    # hoặc dùng giao diện
```

**Bài 3 - Blockchain** (trong thư mục `blockchain`)
```
python test_blockchain.py     # in 2 khối (khối #2 có Proof: 533) và Is Blockchain Valid: True
python ui_blockchain.py       # giao diện, có nút "Giả mạo dữ liệu" để xem chuỗi bị phát hiện sửa
```

**Bài 4 - Giấu tin trong ảnh** (trong thư mục `img-hidden`)
```
python encrypt.py image.jpg phuocnguyen     # tạo encoded_image.png
python decrypt.py encoded_image.png         # in thông điệp
python decrypt.py image.jpg                 # giải mã ảnh gốc: ra ký tự lung tung (bước 4 trang 170)
python ui_img.py                            # giao diện
```
`image.jpg` là ảnh mẫu tự tạo, bạn có thể thay bằng ảnh của mình.

**Câu 02** (trong thư mục `extra`): đọc `tim-hieu-giau-tin.md`, chạy thử `python text_stego.py` và `python audio_lsb.py`.

## Những điều cần biết khi chạy code của giáo trình

- **Giấu tin trong ảnh:** sau thông điệp có thể dính ký tự lạ (ví dụ `ÿþ...`), giống ảnh chụp ở trang 170. Nguyên nhân là code giấu tin
  đánh dấu kết thúc bằng `1111111111111110` nhưng code giải mã lại tìm `'\0'`. Ngoài ra chỉ giấu được ký tự không dấu. Giao diện `ui_img.py` tự cắt phần rác này cho gọn.
- **SSL:** client dùng `CERT_NONE` nên đường truyền được mã hóa nhưng client không kiểm tra server là thật hay giả. Khi một client thoát,
  `server.py` có thể in lỗi `list.remove(x)` vì `clients.remove` được gọi hai lần (ở `except` và `finally`). Trên Linux, tắt server rồi bật lại ngay có thể báo
  `Address already in use`, đợi khoảng 1 phút hoặc đổi cổng là chạy lại được.
- **Blockchain:** `is_chain_valid` của giáo trình chỉ kiểm tra liên kết hash và proof, không tính lại hash của từng khối. Giao diện `ui_blockchain.py`
  kiểm tra thêm bước tính lại hash nên mới phát hiện được việc sửa giao dịch.
- **Base64** chỉ là đổi định dạng dữ liệu, không phải mã hóa bảo mật.
- File `server-key.key` là khóa riêng nên đã đưa vào `.gitignore`, đừng đưa lên GitHub.
