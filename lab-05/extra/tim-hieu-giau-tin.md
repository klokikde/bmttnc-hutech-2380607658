# Câu 02: Tìm hiểu kỹ thuật giấu tin (Steganography) trong video, văn bản và âm thanh

## 0. Nhắc lại ý tưởng chung
- **Mã hóa**: làm cho người khác *không đọc được* nội dung, nhưng họ vẫn biết là có thông điệp.
- **Giấu tin (steganography)**: làm cho người khác *không biết là có thông điệp*.
- Hai thứ hay được dùng cùng nhau: mã hóa thông điệp trước, rồi mới giấu.
- Một phương pháp giấu tin tốt cần: **khó phát hiện** (tai/mắt không nhận ra), **chứa được nhiều** (dung lượng), **bền** (không mất khi nén, cắt, đổi định dạng).
  Ba yêu cầu này thường đánh đổi nhau.

## 1. Giấu tin trong văn bản
| Kỹ thuật | Cách làm | Ưu / nhược |
|---|---|---|
| **Ký tự vô hình (zero-width)** | Chèn ký tự Unicode rộng bằng 0 (U+200B, U+200C...) để biểu diễn bit 0/1 | Rất khó thấy bằng mắt; nhưng copy sang nơi lọc ký tự lạ thì mất, và công cụ dò Unicode phát hiện được |
| **Khoảng trắng** | Thêm dấu cách hoặc tab ở cuối dòng: có = 1, không = 0 (kiểu "snow") | Dễ làm; mất nếu trình soạn thảo tự xóa khoảng trắng thừa |
| **Thay từ đồng nghĩa** | Chọn một trong hai từ giống nghĩa ("lớn" / "to") để biểu diễn bit | Văn bản vẫn tự nhiên; dung lượng rất nhỏ |
| **Chữ cái đầu câu (acrostic)** | Ghép chữ cái đầu mỗi dòng/câu thành thông điệp | Dễ thiết kế; người đọc tinh ý dễ phát hiện |
| **Thay đổi định dạng** | Đổi nhẹ font, cỡ chữ, màu (gần như trùng nền) | Mất khi chuyển sang văn bản thuần |

Demo trong thư mục này: `text_stego.py` (kỹ thuật ký tự vô hình).

## 2. Giấu tin trong âm thanh
| Kỹ thuật | Cách làm | Ưu / nhược |
|---|---|---|
| **LSB** | Thay bit cuối của từng mẫu âm thanh bằng bit thông điệp | Đơn giản, chứa được nhiều; mất khi nén MP3 hoặc xử lý âm thanh |
| **Echo hiding** | Thêm tiếng vang cực nhẹ: độ trễ khác nhau tương ứng bit 0 hoặc 1 | Bền hơn LSB; tai người rất khó nghe ra |
| **Phase coding** | Thay đổi pha của tín hiệu ở đoạn đầu để mã hóa dữ liệu (tai người kém nhạy với pha) | Khó phát hiện; dung lượng thấp |
| **Spread spectrum** | Rải thông điệp thành "tiếng ồn" nhỏ trải trên nhiều tần số | Bền trước nén và nhiễu; phức tạp hơn |
| **Che giấu ở tần số cao** | Đặt dữ liệu ở dải tần mà tai người khó nghe | Dễ bị lọc mất |

Demo trong thư mục này: `audio_lsb.py` (LSB trên file WAV).

## 3. Giấu tin trong video
Video thực chất là nhiều ảnh (khung hình) ghép lại kèm âm thanh, nên có nhiều chỗ để giấu:
| Kỹ thuật | Cách làm | Ưu / nhược |
|---|---|---|
| **LSB trên từng khung hình** | Áp dụng giống giấu tin trong ảnh cho nhiều khung hình | Dung lượng lớn; bị mất khi video bị nén lại (YouTube, Zalo...) |
| **Hệ số DCT** | Sửa nhẹ các hệ số DCT trong khối ảnh (chính là dữ liệu mà H.264/JPEG dùng) | Sống sót qua nén tốt hơn LSB |
| **Vector chuyển động (motion vectors)** | Điều chỉnh nhẹ vector chuyển động của mã hóa video | Khó phát hiện; cần xử lý ở mức bộ mã hóa |
| **Giấu ở luồng âm thanh của video** | Dùng kỹ thuật giấu tin âm thanh ở mục 2 | Tận dụng được kỹ thuật có sẵn |
| **Trường metadata / khung dư** | Giấu trong phần tiêu đề hoặc khung không hiển thị | Rất dễ làm, rất dễ bị phát hiện bằng công cụ phân tích |

## 4. Phát hiện giấu tin (steganalysis) và rủi ro
- Dấu hiệu: file lớn hơn bình thường, thống kê các bit cuối bất thường (kiểm tra chi-square), ảnh/âm thanh có "nhiễu" lạ, văn bản chứa ký tự Unicode lạ.
- Giấu tin chỉ là **che giấu**, không phải bảo mật: nếu kẻ tấn công biết thuật toán thì lấy ra được ngay. Vì vậy nên **mã hóa thông điệp trước khi giấu**.
- Ứng dụng hợp pháp: đóng dấu bản quyền ẩn (watermark), truy vết rò rỉ tài liệu, liên lạc riêng tư. Cũng bị lạm dụng để giấu mã độc hoặc rò rỉ dữ liệu, nên các hệ thống an ninh có kiểm tra steganalysis.
