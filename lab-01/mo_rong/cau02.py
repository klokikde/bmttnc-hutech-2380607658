import re

chuoi = input("Nhập chuỗi: ")
tong_duong = 0
tong_am = 0
# Mỗi dãy chữ số là một số; nếu ngay trước nó là dấu '-' thì tính vào tổng âm
for m in re.finditer(r"(-?)(\d+)", chuoi):
    so = int(m.group(2))
    tong_duong += so
    if m.group(1) == "-":
        tong_am -= so
print(f"Giá trị dương: {tong_duong}. Giá trị âm: {tong_am}")
