# Cơ sở dữ liệu và ghép trận

Lên đầu tài liệu: [trang chủ tài liệu](../README.md) · Trước: [backend.md](backend.md) · Tiếp: [game-server.md](game-server.md)

Backend giữ dữ liệu trong một cơ sở dữ liệu SQL và nói chuyện thẳng với nó. Cách chạy thường dùng một Postgres. Với `HA=1`, cùng mã SQL đó chạy trên [ba node YugabyteDB](../deploy/high-availability.md), vốn dùng cùng giao thức với Postgres.

Mã nằm trong `MyGame.Backend/MyGame.Backend/Data/`. Backend cần cơ sở dữ liệu mới chạy được. Muốn chạy game mà không có nó, hãy dùng [cụm giả](../getting-started/quickstart-mock-cluster.md).

## Các bảng <a href="#tables" id="tables"></a>

Backend tự tạo bảng khi khởi động, từ `Data/schema.sql`. Khởi động lại, hoặc khởi động ba backend cùng lúc, không làm thay đổi gì.

| Bảng | Mỗi hàng là | Hết hạn sau |
|---|---|---|
| `accounts` | một tài khoản, kèm băm mật khẩu, băm mã khôi phục và kỷ lục | không bao giờ |
| `friendships` | một người và bạn của họ, hoặc lời mời đang chờ | không bao giờ |
| `wrong_answers` | một tên có lần thử sai | 60 giây |
| `revoked_tickets` | một vé đăng nhập đã đăng xuất | thời hạn của vé |
| `invites` | một lời mời vào phòng | 2 phút |
| `online_players` | một người đang online | 20 giây |
| `scores` | một người trong một phòng | 15 giây |
| `rooms` | một phòng mà pod đã báo | 10 giây |
| `match_seekers` | một người đang tìm trận | 3 giây khi đang tìm, 5 giây sau khi có trận |

Hàng có hạn được so với đồng hồ của cơ sở dữ liệu, nên đồng hồ của các backend không quan trọng. Câu truy vấn nào cũng bỏ qua hàng hết hạn, và mỗi backend xoá chúng mỗi phút một lần.

Để xem một bảng trong cụm:

```bash
kubectl exec -n fomoxa deploy/postgres -- psql -U postgres -d fomoxa -c "select name, best_steps, matches from accounts"
```

## Ghép trận <a href="#matchmaking" id="matchmaking"></a>

Backend nào cũng ghép được hai người bất kỳ. Không backend nào có vai trò đặc biệt, và một backend dừng thì không mất gì.

`Lobby.JoinRoom` đưa người chơi vào `match_seekers` rồi hỏi lại mỗi 0,3 đến 0,7 giây, tối đa 15 giây. Mỗi lần, một giao dịch làm các việc sau:

1. Làm mới hàng của chính người chơi. Nếu backend khác đã ghi phòng vào đó thì trả phòng ấy.
2. Tìm người chờ lâu nhất cho cùng phòng và khoá hàng của họ. Hàng đang bị backend khác khoá thì bỏ qua, nên các backend không chờ nhau.
3. Với `auto`, lấy phòng ít người nhất còn hai ghế trống, và giữ hai ghế đó 15 giây trong lúc người chơi đi tới.
4. Ghi phòng vào cả hai hàng rồi commit.

Người chơi là khoá chính của `match_seekers`, nên không ai ở trong hai trận.

| Người chơi xin | Kết quả |
|---|---|
| `auto` | chờ bất kỳ ai khác cũng xin `auto` |
| phòng đang có người chơi và còn ghế | vào ngay |
| phòng đã đầy | bị từ chối ngay |
| phòng trống | chờ người thứ hai xin cùng phòng |

Với ba backend và 300 người tìm trận cùng một lúc, ai cũng có trận và một nửa chờ dưới 0,4 giây. Phép đo đó chạy mọi thứ trên một máy.

## Khi cơ sở dữ liệu từ chối hoặc biến mất <a href="#when-the-database-refuses-or-disappears" id="when-the-database-refuses-or-disappears"></a>

Postgres và YugabyteDB có thể từ chối một giao dịch trong chốc lát, ví dụ khi hai giao dịch chạm cùng một hàng. Kết nối cũng có thể đứt trước khi câu trả lời của commit tới nơi, và khi đó backend không biết việc đã xong hay chưa.

`Database.cs` xử lý cả hai theo cùng một cách: chạy lại việc đó, với khoảng nghỉ tăng dần, trong tối đa 8 giây. Làm vậy an toàn vì mọi câu lệnh đều được viết sao cho chạy lần hai không thay đổi gì thêm. Có hai ngoại lệ. Một lần sai mật khẩu có thể bị đếm hai lần. Và khi cơ sở dữ liệu biến mất hơn khoảng một phút giữa trận, trận đó có thể bị tính hai lần trong kỷ lục của người chơi.

Sau 8 giây, lời gọi thất bại với `UNAVAILABLE` và client có thể thử lại. Metric `database_retries_total` cho biết việc phải chạy lại bao nhiêu lần.

## Cấu hình <a href="#settings" id="settings"></a>

| Cấu hình | Ý nghĩa |
|---|---|
| `Fomoxa__Database__Connection` | [chuỗi kết nối Npgsql](https://www.npgsql.org/doc/connection-string-parameters.html). Ghi nhiều node trong `Host`, cách nhau bằng dấu phẩy |
| `Fomoxa__Database__Password__File` hoặc `Fomoxa__Database__Password__Env` | đọc mật khẩu từ file hoặc từ biến môi trường |

Mỗi backend mở tối đa 20 kết nối. Thêm `Maximum Pool Size` vào chuỗi kết nối để đổi số này, và giữ tổng của mọi backend dưới `max_connections` của cơ sở dữ liệu.

## Sửa các bảng <a href="#changing-the-tables" id="changing-the-tables"></a>

`schema.sql` chỉ tạo những gì còn thiếu (`create table if not exists`). Nó không sửa bảng đã có. Muốn sửa một bảng:

1. Sửa `schema.sql` và các câu SQL dùng bảng đó. Chỉ dùng SQL mà cả Postgres và YugabyteDB đều nhận.
2. Xoá dữ liệu của cơ sở dữ liệu thử: `docker compose -f deploy/compose.yaml down -v`, hoặc xoá volume claim trong cụm.
3. Chạy `./scripts/test-real-backend.sh`. Với YugabyteDB thì chạy thêm `./scripts/test-ha.sh`.

Hệ thống có tài khoản thật cần migration thay cho bước 2. Demo này không có.
