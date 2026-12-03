# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | `seed: int`, `counter: int` (`>= 0`), `mod: int` (`>= 1`) | `int` trong `[0, mod - 1]`, là phần dư của $seed^{counter}$ khi chia cho `mod` | - Bẫy 1 (`counter == 0`, `mod > 1`): trả về `1`.<br>- Bẫy 2 (`mod == 1`, kể cả `counter == 0`): trả về `0`.<br>- Bẫy 3 (`seed > mod`): rút gọn `seed % mod` nên vẫn ra đúng kết quả.<br>- Bẫy 5 (`counter = 5000` hoặc `10^9`): vượt giới hạn đệ quy mặc định của Python (~1.000), gây `RecursionError`. |
| `otp_value_v2(seed, counter, mod)` | `seed: int`, `counter: int` (`>= 0`), `mod: int` (`>= 1`) | `int` trong `[0, mod - 1]`, cùng kết quả với `otp_value_v1` | - Bẫy 1 (`counter == 0`, `mod > 1`): trả về `1`.<br>- Bẫy 2 (`mod == 1`, kể cả `counter == 0`): trả về `0`.<br>- Bẫy 3 (`seed > mod`): rút gọn `seed % mod` nên vẫn ra đúng kết quả.<br>- Bẫy 5 (`counter = 5000` hoặc `10^9`): chạy rất nhanh (tối đa ~31 lời gọi), không gặp `RecursionError`. |
| `otp_message(seed, counter, mod)` | `seed: int`, `counter: int`, `mod: int` | `str` dạng `"Mã xác thực lần <counter>: <mã 6 chữ số>"` (thêm số `0` ở đầu bằng `:06d`) | - Bẫy 1 (`counter == 0`, `mod > 1`): `"Mã xác thực lần 0: 000001"`.<br>- Bẫy 2 (`mod == 1`): `"Mã xác thực lần <counter>: 000000"`.<br>- Bẫy 3 (`seed > mod`): hiển thị đúng mã 6 chữ số.<br>- Bẫy 4: `counter < 0` trả về `"Bộ đếm không hợp lệ."`; `mod < 1` hoặc `mod > 1000000` trả về `"Cấu hình thiết bị không hợp lệ."`.<br>- Bẫy 5 (`counter = 5000` và `10^9`): trả về đúng chuỗi trong vài micro giây (dưới 2 giây). |

## 2. Giải pháp 1: Đệ quy giảm bộ đếm đi 1 (lũy thừa tuyến tính)

**Ý tưởng:**
Áp dụng công thức $a^n \bmod m = ((a^{n-1} \bmod m) \times (a \bmod m)) \bmod m$. Ở mỗi lời gọi đệ quy, ta giảm bộ đếm `counter` đi 1 cho tới trường hợp cơ sở `counter == 0`, sau đó nhân dần với `seed % mod` và lấy phần dư ở mỗi bước quay lên để các số trung gian không bao giờ vượt quá $mod^2$.

**Minh họa trên ví dụ ở mục 1** (`seed = 7`, `counter = 3`, `mod = 1000000`):
- `otp_value_v1(7, 3, 1000000)` gọi `otp_value_v1(7, 2, 1000000)`
- `otp_value_v1(7, 2, 1000000)` gọi `otp_value_v1(7, 1, 1000000)`
- `otp_value_v1(7, 1, 1000000)` gọi `otp_value_v1(7, 0, 1000000)` -> trả về `1`
- Quay lên: `(1 * 7) % 1000000 = 7` -> `(7 * 7) % 1000000 = 49` -> `(49 * 7) % 1000000 = 343` -> mã `000343`.

**Mã giả:**
```text
HÀM otp_value_v1(seed, counter, mod):
    NẾU mod == 1:
        TRẢ VỀ 0
    NẾU counter == 0:
        TRẢ VỀ 1
    TRẢ VỀ (otp_value_v1(seed, counter - 1, mod) * (seed % mod)) % mod
```

**Ba câu hỏi kiểm tra (đệ quy) và độ sâu call stack lớn nhất:**
1. **Trường hợp cơ sở (Base case):** `mod == 1` trả về `0`; `counter == 0` trả về `1` (không gọi đệ quy nữa).
2. **Phần ghép (Recursive step):** Giả sử `otp_value_v1(seed, counter - 1, mod)` trả về đúng $seed^{counter - 1} \bmod mod$, khi nhân thêm `(seed % mod)` rồi `% mod` ta thu được đúng $seed^{counter} \bmod mod$.
3. **Tiến về cơ sở (Progress):** Ở mỗi lời gọi, `counter` giảm đi 1 (`counter - 1`) với `counter >= 0`, nên chắc chắn chạm `counter == 0` sau đúng `counter` bước.
- **Độ sâu call stack lớn nhất:** `counter + 1` khung ngăn xếp. Với `counter = 10^9`, độ sâu là $10^9 + 1$, vượt xa giới hạn mặc định ~1.000 của Python và gây `RecursionError`.

## 3. Giải pháp 2: Đệ quy chia đôi số mũ (lũy thừa nhị phân — Binary Exponentiation)

**Ý tưởng:**
Thay vì giảm bộ đếm đi 1, ta chia đôi bộ đếm ở mỗi bước dựa trên đẳng thức $a^n = (a^{\lfloor n/2 \rfloor})^2$ khi $n$ chẵn và $a^n = (a^{\lfloor n/2 \rfloor})^2 \times a$ khi $n$ lẻ. Giá trị nửa mũ `half = otp_value_v2(seed, counter // 2, mod)` chỉ được tính **một lần** rồi bình phương và lấy dư, giúp số lời gọi giảm từ tuyến tính xuống lôgarit.

**Minh họa trên ví dụ ở mục 1** (`seed = 7`, `counter = 3`, `mod = 1000000`):
- `otp_value_v2(7, 3, 1000000)` gọi `otp_value_v2(7, 1, 1000000)`
- `otp_value_v2(7, 1, 1000000)` gọi `otp_value_v2(7, 0, 1000000)` -> trả về `1`
- Quay lên `counter = 1` (lẻ): `half = 1`, `result = (1 * 1) % 1000000 = 1`, nhân thêm `7` -> `7`
- Quay lên `counter = 3` (lẻ): `half = 7`, `result = (7 * 7) % 1000000 = 49`, nhân thêm `7` -> `343` -> mã `000343`.

**Mã giả:**
```text
HÀM otp_value_v2(seed, counter, mod):
    NẾU mod == 1:
        TRẢ VỀ 0
    NẾU counter == 0:
        TRẢ VỀ 1
    half = otp_value_v2(seed, counter // 2, mod)
    result = (half * half) % mod
    NẾU counter % 2 == 1:
        result = (result * (seed % mod)) % mod
    TRẢ VỀ result
```

**Ba câu hỏi kiểm tra (đệ quy) và độ sâu call stack lớn nhất:**
1. **Trường hợp cơ sở (Base case):** `mod == 1` trả về `0`; `counter == 0` trả về `1`.
2. **Phần ghép (Recursive step):** Giả sử `half` bằng đúng $seed^{\lfloor counter/2 \rfloor} \bmod mod$. Nếu `counter` chẵn ($counter = 2k$), `half * half % mod` bằng $seed^{2k} \bmod mod$; nếu `counter` lẻ ($counter = 2k + 1$), nhân thêm `(seed % mod)` rồi `% mod` cho đúng $seed^{2k+1} \bmod mod$.
3. **Tiến về cơ sở (Progress):** Với mọi `counter >= 1`, `counter // 2 < counter` và vẫn $\ge 0$, nên sau tối đa $\lfloor \log_2(counter) \rfloor + 1$ bước sẽ chạm `counter == 0`.
- **Độ sâu call stack lớn nhất:** $\lfloor \log_2(counter) \rfloor + 2$ (với `counter >= 1`). Khi `counter = 10^9`, độ sâu chỉ là $\lfloor \log_2(10^9) \rfloor + 2 = 29 + 2 = 31$ khung ngăn xếp, hoàn toàn an toàn trên mọi thiết bị.

## 4. Đo thời gian và số lời gọi

Đo với `seed = 123457`, `mod = 999983` bằng `timeit.repeat` (lấy giá trị nhỏ nhất trong 5 lần lặp, chia cho số vòng lặp mỗi lần để ra thời gian trung bình 1 lời gọi):

| Kích thước (`counter`) | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| 100 | 0.0000072 | 0.0000008 | 101 | 8 |
| 200 | 0.0000137 | 0.0000009 | 201 | 9 |
| 400 | 0.0000474 | 0.0000010 | 401 | 10 |
| 800 | 0.0001101 | 0.0000011 | 801 | 11 |
| 1.000.000 ($10^6$) | `RecursionError` | 0.0000022 | Vượt giới hạn (~1.000) | 21 |
| 1.000.000.000 ($10^9$) | `RecursionError` | 0.0000036 | Vượt giới hạn (~1.000) | 31 |

**Phiên bản Python và máy đo:** Python 3.14.6 trên Windows 11, CPU Intel64 Family 6 Model 191 Stepping 2 (GenuineIntel).

## 5. So sánh

| Tiêu chí | Giải pháp 1 (`otp_value_v1`) | Giải pháp 2 (`otp_value_v2`) |
|---|---|---|
| Thời gian (Big-O) | $O(\text{counter})$ | $O(\log(\text{counter}))$ |
| Bộ nhớ phụ, kể cả call stack (Big-O) | $O(\text{counter})$ (ngăn xếp đệ quy) | $O(\log(\text{counter}))$ (ngăn xếp đệ quy) |
| Kết quả đo | Tăng tuyến tính (7,2 µs ở 100 lên 110,1 µs ở 800); gặp `RecursionError` từ ~1.000 | Gần như hằng số: chỉ 0,8 µs ở 100 và 3,6 µs ở $10^9$ (31 lời gọi) |
| Dễ đọc, dễ bảo trì | Rất ngắn, dễ hiểu trực giác theo định nghĩa lũy thừa | Ngắn gọn (~10 dòng), rõ ràng, dễ bảo trì nếu lưu biến `half` để tránh gọi lặp |
| Phù hợp với bối cảnh | Không phù hợp: hỏng ngay từ lần thanh toán thứ ~1.000 trên thiết bị yếu | Rất phù hợp: chạy tức thì trên bộ xử lý yếu ngay cả khi `counter = 10^9`, tốn cực ít stack |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`otp_value_v2` — đệ quy chia đôi số mũ)** cho `otp_message`.
Dựa trên bảng so sánh:
1. Yêu cầu nghiệp vụ bắt buộc thiết bị xử lý `counter` lên tới $10^9$ trong dưới 2 giây và không được báo `RecursionError`. Giải pháp 1 có độ phức tạp $O(\text{counter})$ cả về thời gian lẫn call stack nên vỡ ngăn xếp ngay từ ~1.000.
2. Giải pháp 2 đạt $O(\log(\text{counter}))$ thời gian và $O(\log(\text{counter}))$ bộ nhớ phụ: ở $10^9$ chỉ mất **31 lời gọi** và **3,6 micro giây**, rất phù hợp với phần cứng hạn chế của thiết bị thanh toán MoMo, đồng thời mã nguồn vẫn gọn và dễ đọc.

## 6. Chạy tay

Dữ liệu chạy tay: `seed = 3`, `counter = 13`, `mod = 1000` (kết quả đúng: $3^{13} = 1.594.323 \equiv 323 \pmod{1000}$).

| Lời gọi (thứ tự đi xuống -> quay lên) | Giải pháp 1 (`otp_value_v1`) | Giải pháp 2 (`otp_value_v2`) |
|---|---|---|
| 1 | `counter = 13` -> gọi `counter = 12` | `counter = 13` -> gọi `counter = 6` |
| 2 | `counter = 12` -> gọi `counter = 11` | `counter = 6` -> gọi `counter = 3` |
| 3 | `counter = 11` -> gọi `counter = 10` | `counter = 3` -> gọi `counter = 1` |
| 4 | `counter = 10` -> gọi `counter = 9` | `counter = 1` -> gọi `counter = 0` |
| 5 | `counter = 9` -> gọi `counter = 8` | `counter = 0` (cơ sở) -> trả về `1` (0 phép nhân) |
| 6 | `counter = 8` -> gọi `counter = 7` | Quay lên `counter = 1` (lẻ): `half = 1`; `(1*1)%1000 = 1`; `(1*3)%1000 = 3` (2 phép nhân) |
| 7 | `counter = 7` -> gọi `counter = 6` | Quay lên `counter = 3` (lẻ): `half = 3`; `(3*3)%1000 = 9`; `(9*3)%1000 = 27` (2 phép nhân) |
| 8 | `counter = 6` -> gọi `counter = 5` | Quay lên `counter = 6` (chẵn): `half = 27`; `(27*27)%1000 = 729` (1 phép nhân) |
| 9 | `counter = 5` -> gọi `counter = 4` | Quay lên `counter = 13` (lẻ): `half = 729`; `(729*729)%1000 = 441`; `(441*3)%1000 = 323` (2 phép nhân) |
| 10 | `counter = 4` -> gọi `counter = 3` | *(đã hoàn tất)* |
| 11 | `counter = 3` -> gọi `counter = 2` | |
| 12 | `counter = 2` -> gọi `counter = 1` | |
| 13 | `counter = 1` -> gọi `counter = 0` | |
| 14 | `counter = 0` (cơ sở) -> trả về `1` (0 phép nhân) | |
| Quay lên GP1 (13 -> 1) | `c=1: (1*3)%1000 = 3`; `c=2: 9`; `c=3: 27`; `c=4: 81`; `c=5: 243`; `c=6: 729`; `c=7: 187`; `c=8: 561`; `c=9: 683`; `c=10: 49`; `c=11: 147`; `c=12: 441`; `c=13: (441*3)%1000 = 323` (mỗi bước 1 phép nhân) | |

**Tổng số phép nhân:** giải pháp 1 là **13** phép nhân (14 lời gọi), giải pháp 2 là **7** phép nhân (5 lời gọi).
