"""Sinh mã xác thực theo bộ đếm cho thiết bị thanh toán MoMo tại cửa hàng (mô hình đơn giản hóa)."""


def otp_value_v1(seed, counter, mod):
    """Tính seed mũ counter chia lấy dư cho mod bằng đệ quy giảm bộ đếm đi 1.

    Ý tưởng: tách một thừa số seed và đệ quy với (counter - 1), lấy dư ở mỗi bước nhân.
    Độ phức tạp: thời gian O(counter), bộ nhớ phụ O(counter) do call stack.
    """
    if mod == 1:
        return 0
    if counter == 0:
        return 1
    return (otp_value_v1(seed, counter - 1, mod) * (seed % mod)) % mod


def otp_value_v2(seed, counter, mod):
    """Tính seed mũ counter chia lấy dư cho mod bằng đệ quy chia đôi số mũ (lũy thừa nhị phân).

    Ý tưởng: tính half = (seed mũ (counter // 2)) % mod một lần rồi bình phương;
    nếu counter lẻ thì nhân thêm (seed % mod).
    Độ phức tạp: thời gian O(log(counter)), bộ nhớ phụ O(log(counter)) do call stack.
    """
    if mod == 1:
        return 0
    if counter == 0:
        return 1
    half = otp_value_v2(seed, counter // 2, mod)
    result = (half * half) % mod
    if counter % 2 == 1:
        result = (result * (seed % mod)) % mod
    return result


def otp_message(seed, counter, mod):
    """Mã hiển thị 6 chữ số trên thiết bị, dùng giải pháp chia đôi số mũ (otp_value_v2).

    Độ phức tạp: thời gian O(log(counter)), bộ nhớ phụ O(log(counter)).
    """
    if counter < 0:
        return "Bộ đếm không hợp lệ."
    if mod < 1 or mod > 1000000:
        return "Cấu hình thiết bị không hợp lệ."
    value = otp_value_v2(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {value:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983))
