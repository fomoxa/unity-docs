# Phiên bản và tương thích

Trang này giải thích số phiên bản của `com.fomoxa.networking` cho bạn biết điều gì, những build nào chơi được với nhau, và điều gì sẽ giữ nguyên trong 1.x.

## Trước 1.0 <a href="#before-10" id="before-10"></a>

| Cập nhật | Ví dụ | Điều sẽ xảy ra |
|---|---|---|
| Bản vá | 0.15.0 lên 0.15.1 | Code của bạn biên dịch được mà không phải sửa. Build của hai phiên bản kết nối và chơi được với nhau. |
| Bản số giữa | 0.15 lên 0.16 | Public API có thể đổi. [Ghi chú phát hành](../release-notes.md) có mục "Nâng cấp từ" ghi việc phải làm, và nói build của hai phiên bản có kết nối được không. |

Luật cho bản vá có hiệu lực từ 0.14.0. Một số bản vá trước đó có đổi public API.

Mỗi thay đổi đều qua hai phép kiểm. Phép thứ nhất so public API với bản phát hành gần nhất và báo lỗi nếu một bản vá bỏ hoặc đổi thứ gì. Phép thứ hai cho bản phát hành gần nhất chơi với code mới qua UDP theo cả hai chiều, gồm spawn, state, RPC và input. Nó chạy trong .NET nên không bao gồm các component Unity.

## Các package đi kèm <a href="#companion-packages" id="companion-packages"></a>

`com.fomoxa.rpc`, `com.fomoxa.networking.steam` và `com.fomoxa.networking.rapier` có số phiên bản riêng. Mỗi package được dựng cho một bản số giữa của `com.fomoxa.networking`, và nhận phiên bản đó cùng các bản vá sau nó. Gặp phiên bản khác, nó báo lỗi ghi rõ cả hai phiên bản. Ghi chú phát hành liệt kê các phiên bản đi với nhau.

## Các build không khớp nhau <a href="#builds-that-do-not-match" id="builds-that-do-not-match"></a>

Server và client so message của nhau khi kết nối. Nếu một message mà cả hai bên đều có lại khác nhau, kết nối dừng với `HandshakeFailed`, thay vì hai build đọc sai dữ liệu của nhau. Xem [lỗi](../reference/errors.md).

Field thêm vào cuối model, hoặc message chỉ một bên có, không làm dừng kết nối. Nhờ vậy bạn có thể cập nhật server trước khi mọi người chơi có client mới, miễn là code của bạn xử lý được phần dữ liệu còn thiếu.

## Điều 1.x sẽ giữ <a href="#what-1x-will-keep" id="what-1x-will-keep"></a>

Các luật này bắt đầu từ 1.0 và áp dụng cho `com.fomoxa.networking`. Các package đi kèm chưa có cam kết như vậy.

- Public type và member của chúng không bị bỏ hay đổi. Thứ gì phải bỏ thì được đánh dấu `[Obsolete]` ở một bản số giữa và bỏ ở 2.0.
- Các build cùng bản số giữa chơi được với nhau.
- Mọi bản phát hành đều có mục "Nâng cấp từ".
- Bản vá không nâng phiên bản Unity tối thiểu. Một bản Unity LTS được hỗ trợ chừng nào Unity còn hỗ trợ công khai nó. Việc ngừng hỗ trợ được báo trước và chỉ xảy ra ở bản số giữa.
- Server console chuyển sang bản .NET hỗ trợ dài hạn mới ở một bản số giữa, muộn nhất sáu tháng trước khi bản cũ hết hỗ trợ. Việc này được báo trong ghi chú phát hành.
- Mọi bản 1.x theo Apache License 2.0, không thu phí theo số người chơi.
- Bản sửa lỗi vào phiên bản 1.x mới nhất. Sau 2.0, phiên bản 1.x cuối cùng nhận thêm bản sửa bảo mật và lỗi nghiêm trọng trong 12 tháng.

Cam kết không bao gồm:

- hai assembly Editor `Fomoxa.Unity.Editor` và `Fomoxa.Rpc.Editor`. Chúng có thể đổi ở bản số giữa.
- các type chỉ public vì code sinh ra cần dùng, như [system model](../reference/messaging.md#system-models) của package.

## Điều không cam kết <a href="#what-is-not-promised" id="what-is-not-promised"></a>

- Ngày ra của một tính năng, hoặc thời hạn sửa một lỗi.
- Số người chơi mỗi server. Các số đo đã công bố đều ghi cách đo.
- Các nền tảng mà ghi chú phát hành không ghi là đã kiểm.
- Bản sửa cho phiên bản cũ hơn bản 1.x mới nhất.
- API server của server console hành xử giống API Unity cùng tên trong mọi trường hợp.

## Khi nào có 1.0 <a href="#when-10-comes" id="when-10-comes"></a>

| Điều kiện | Tình trạng |
|---|---|
| Mỗi thay đổi đều được so public API với bản phát hành gần nhất | Xong ở 0.15.0 |
| Mỗi thay đổi đều được cho chơi với bản phát hành gần nhất | Xong ở 0.15.0 |
| Các package đi kèm nhận mọi bản vá của một bản số giữa | Xong ở 0.15.0 |
| Server console chạy trên một bản .NET còn được hỗ trợ | Xong ở 0.15.0 |
| Ba tháng không có bản phát hành nào phá public API | Tính từ 0.15.0 |
| Một game đã phát hành của người ngoài dự án chạy ổn định trên package | Chưa có |
