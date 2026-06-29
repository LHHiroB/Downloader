## Tổng quan dự án

Dự án này là một trình tải xuống cục bộ được xây dựng bằng FastAPI cho phần backend và HTML/CSS/JavaScript thuần túy cho phần frontend. Ứng dụng cho phép người dùng quản lý hàng đợi tải xuống video YouTube và TikTok.


## Mục tiêu

Trong quá trình thực hiện bài test, em sử dụng AI như một công cụ hỗ trợ phân tích yêu cầu, thiết kế kiến trúc, sinh mã nguồn và hỗ trợ xử lý lỗi. Thay vì yêu cầu AI tạo toàn bộ dự án trong một lần, em chia bài toán thành nhiều giai đoạn nhỏ. Sau mỗi giai đoạn, em đều chạy thử và kiểm tra kết quả trước khi tiếp tục bước tiếp theo.

---

## Bước 1 - Phân tích yêu cầu và lựa chọn công nghệ

Đầu tiên em yêu cầu AI phân tích yêu cầu của bài test và gợi ý các công nghệ phù hợp.

**Ví dụ Prompt**

> Phân tích yêu cầu của bài test và đề xuất kiến trúc phù hợp, frontend nên sử dụng gì, backend nên sử dụng gì và các thư viện Python phù hợp để xây dựng một ứng dụng tải video YouTube/TikTok chạy trên máy local.

**Kết quả**

Sau khi tham khảo các phương án, em lựa chọn:

- Backend: FastAPI
- Frontend: HTML / CSS / JavaScript (Vanilla)
- Download Engine: yt-dlp
- Media Processing: FFmpeg
- Concurrency: asyncio

---

## Bước 2 - Tạo bộ khung dự án

Sau khi lựa chọn công nghệ, em yêu cầu AI tạo bộ khung cho toàn bộ project.

**Ví dụ Prompt**

> Tạo bộ khung project sử dụng FastAPI làm backend và HTML/CSS/JavaScript làm frontend. Frontend được serve trực tiếp bởi FastAPI. Thiết kế cấu trúc thư mục rõ ràng và dễ mở rộng.

**Mục tiêu**

- Tạo cấu trúc project ban đầu.
- Phân chia rõ Frontend và Backend.
- Chuẩn bị nền tảng để phát triển các chức năng tiếp theo.

---

## Bước 3 - Kiểm thử Backend với yt-dlp

Trước khi xây dựng giao diện, em ưu tiên kiểm tra Backend.

**Ví dụ Prompt**

> Viết module Python gọi yt-dlp để tải một video. yt-dlp.exe đã được đặt sẵn trong thư mục `backend/lib`, hãy sử dụng trực tiếp file này.

**Mục tiêu**

- Kiểm tra việc tích hợp yt-dlp.
- Kiểm tra việc thực thi lệnh từ Python.
- Đảm bảo Backend có thể tải video thành công.

---

## Bước 4 - Ghép Video và Audio bằng FFmpeg

Sau khi tải thành công video, em tiếp tục xử lý việc ghép Video và Audio.

**Ví dụ Prompt**

> Sau khi yt-dlp tải xong hai file Video và Audio, hãy sử dụng FFmpeg trong thư mục `backend/lib` để tự động ghép thành một file MP4 hoàn chỉnh và xóa các file tạm sau khi ghép thành công.

**Mục tiêu**

- Hoàn thiện quy trình tải video chất lượng cao.
- Tự động ghép Video và Audio.

---

## Bước 5 - Xây dựng giao diện đơn giản

Khi Backend đã hoạt động ổn định, em bắt đầu xây dựng giao diện.

**Ví dụ Prompt**

> Thiết kế giao diện đơn giản bằng HTML/CSS/JavaScript gồm ô nhập URL, nút Download và thanh tiến trình. Kết nối giao diện với Backend thông qua REST API.

**Mục tiêu**

- Kiểm tra luồng hoạt động từ Frontend đến Backend.
- Cho phép tải một video thông qua giao diện.

---

## Bước 6 - Nâng cấp lên tải nhiều video

Sau khi hoàn thiện quy trình tải một video, em mở rộng chương trình để hỗ trợ nhiều video cùng lúc.

**Ví dụ Prompt**

> Nâng cấp chương trình để hỗ trợ nhiều URL trong hàng đợi, sử dụng asyncio để chạy nhiều worker đồng thời và hiển thị trạng thái của từng tác vụ trên giao diện.

**Mục tiêu**

- Hỗ trợ Download Queue.
- Hỗ trợ tải nhiều video cùng lúc.
- Theo dõi tiến trình của từng video.

---

## Bước 7 - Hoàn thiện, tối ưu và sửa lỗi

Sau khi các chức năng chính đã hoàn thành, em tiếp tục sử dụng AI để hoàn thiện sản phẩm.

Các công việc bao gồm:

- Tối ưu cấu trúc project.
- Tối ưu giao diện.
- Cải thiện khả năng bảo trì.
- Bổ sung xử lý lỗi.
- Sửa các lỗi phát sinh trong quá trình kiểm thử.
- Cải thiện hiệu năng.

**Ví dụ Prompt**

> Phân tích log lỗi sau và xác định nguyên nhân.

> Tối ưu lại cấu trúc project nhưng không thay đổi chức năng.

> Cải thiện giao diện nhưng giữ nguyên toàn bộ logic hiện tại.

---

## Quy trình phát triển

Quá trình phát triển được thực hiện theo các bước sau:

1. Phân tích yêu cầu và lựa chọn công nghệ.
2. Tạo bộ khung dự án.
3. Hoàn thiện và kiểm thử Backend.
4. Tích hợp yt-dlp.
5. Tích hợp FFmpeg.
6. Xây dựng Frontend.
7. Nâng cấp hỗ trợ tải nhiều video.
8. Tối ưu, kiểm thử và sửa lỗi.

Sau mỗi bước, em đều chạy thử và kiểm tra kết quả trước khi chuyển sang bước tiếp theo. AI được sử dụng như một công cụ hỗ trợ phân tích, gợi ý giải pháp, sinh mã nguồn và hỗ trợ debug. Toàn bộ mã nguồn sau khi được AI sinh ra đều được em kiểm tra, chạy thử và điều chỉnh trước khi sử dụng trong dự án.