# sh2-nx-60

Phần tối ưu **Silent Hill 2** cho Nintendo Switch đời đầu, dùng với bản port [cutarev/sh2-nx](https://github.com/cutarev/sh2-nx).

Người tối ưu: **Ninh Trần** · [English](README.md)

> Đây là mã nguồn để tham khảo, chưa phải bản cài sẵn. Chưa thử dựng lại từ kho này.

## Đã tối ưu và cải thiện

| Phần | Trước | Sau |
|---|---|---|
| Phòng gương, fps thật | 20,5–22 | **29,7** |
| Phòng gương, fps hiển thị | 20,5–22 | **59,5** |

- Sinh khung LSFG x2 viết riêng cho port dùng OpenGL.
- Mã game gọi hàm và giữ dữ liệu bằng thanh ghi, đỡ ghi ra bộ nhớ.
- Rung khi đánh và khi bị đánh, đã cầm máy xác nhận.

Không ép xung. Số đo trên một máy Switch V1, ở các cảnh đã ghi; chưa chơi trọn game. fps hiển thị có tính khung do LSFG sinh ra, độ trễ bấm nút vẫn theo fps thật.

## Kho này có gì và không có gì

- Chỉ có script và mã do dự án này viết.
- **Không có mã của bản port gốc.** Kho [cutarev/sh2-nx](https://github.com/cutarev/sh2-nx) không kèm giấy phép, nên bạn lấy mã trực tiếp từ đó. Script của mình chỉ trích vài dòng ngắn để tìm đúng chỗ cần sửa.
- Vài bước tối ưu CPU được tính trong bảng nhưng chưa để ở đây, vì script còn trích nhiều dòng của bản gốc.
- Không có file game, NRO hay `Lossless.dll`.

Cần thêm [lsfg-nx-x3](https://github.com/galasat1/lsfg-nx-x3) và [hd-rumble-nx](https://github.com/galasat1/hd-rumble-nx). Đường dẫn trong script phải sửa tay.

## Ghi công

- Bản port gốc: [cutarev/sh2-nx](https://github.com/cutarev/sh2-nx). Đưa game lên Switch là công của tác giả bản đó.
- LSFG là công nghệ của Lossless Scaling (THS); nguồn mã xem ở lsfg-nx-x3.

## Giấy phép

Copyright (C) 2026 Ninh Trần, cho phần mã do dự án này viết: GPL-3.0-or-later. Giấy phép này không áp dụng cho mã của bản port gốc.

## Bản quyền và miễn trừ trách nhiệm

- Phần mã do dự án này viết thuộc bản quyền của Ninh Trần. **Ai dùng lại phần mã này đều phải ghi danh "Ninh Trần" kèm link https://github.com/galasat1/sh2-nx-60**, giữ tệp [NOTICE](NOTICE) và tuân theo GPL-3.0 (điều khoản bổ sung theo mục 7b).
- Tên game, hình ảnh, âm thanh, nội dung và nhãn hiệu thuộc về chủ sở hữu tương ứng. Dự án không liên kết và không được bảo trợ bởi các hãng game, Nintendo hay Lossless Scaling.
- Kho này không cung cấp game và không ủng hộ vi phạm bản quyền. Chỉ dùng với bản game bạn sở hữu hợp pháp, và tự kiểm tra luật nơi bạn sống.
- Mã được cung cấp nguyên trạng, **không có bất kỳ bảo hành nào**. Chạy homebrew hoặc ép xung có thể gây treo máy, mất dữ liệu, hỏng máy hoặc bị khoá tài khoản. Bạn tự chịu rủi ro; trong phạm vi luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh.
- Nếu bạn là chủ bản quyền và thấy nội dung cần gỡ, hãy mở Issue để được xem xét.
