# Backend

Lên đầu tài liệu: [trang chủ tài liệu](../README.md) · Trước: [overview.md](overview.md) · Tiếp: [database-and-matchmaking.md](database-and-matchmaking.md)

Backend (`MyGame.Backend/MyGame.Backend/`) là server duy nhất client nói chuyện cho mọi việc trừ chính trò chơi. Nó nhận kết nối fRPC, xác thực người chơi, áp dụng luật tài khoản và sảnh, nói chuyện với cơ sở dữ liệu và directory, và nhận báo cáo từ game server. Cùng mã sảnh này cũng chạy trong cụm giả, nên client cư xử giống nhau trên cả hai.

## Bản đồ file <a href="#file-map" id="file-map"></a>

| File | Việc làm |
|---|---|
| `Program.cs` | đọc cấu hình, khởi động backend, đợi Ctrl+C hoặc SIGTERM |
| `BackendSettings.cs` | cấu hình từ `appsettings.json` và biến môi trường `Fomoxa__...` |
| `Backend.cs` | mở ba listener fRPC (người chơi TCP và WebSocket, pod TCP) và endpoint metrics, rồi chuẩn bị cơ sở dữ liệu |
| `Services.cs` | các interface dịch vụ: `Accounts`, `Players`, `Lobby`, `Pods`, `PodGate` ([giao diện RPC](rpc-api.md)) |
| `Players.cs` | phần cài đặt của `Lobby`: vào phòng, và các lời gọi nó chuyển cho `LobbyCore` |
| `Pods.cs` | `Pods.Login` và các lệnh `PodGate` mà game server gọi |
| `DirectoryLink.cs` | kết nối client tới directory, dùng để xin ticket |
| `Data/SqlStore.cs`, `Data/schema.sql` | tài khoản, bạn bè, trạng thái online và điểm bằng SQL, và các bảng |
| `Data/Matchmaking.cs` | hàng chờ, các phòng và giao dịch ghép hai người |
| `Data/Database.cs` | bể kết nối, và chạy lại việc bị cơ sở dữ liệu từ chối trong chốc lát |
| `Data/Upkeep.cs` | xoá hàng hết hạn và đếm người, phòng cho metrics |
| `Accounts/AccountService.cs` | đăng ký, kiểm tra mật khẩu, mã khôi phục, đổi mật khẩu |
| `Accounts/AccountDesk.cs` | dịch vụ `Accounts`, và phép kiểm vé đăng nhập khi mở kết nối |
| `Accounts/LoginTickets.cs` | ký và đọc vé đăng nhập |
| `Accounts/Revocations.cs` | các vé đã thu hồi, nạp từ cơ sở dữ liệu mỗi 5 giây |
| `Accounts/LobbyCore.cs` | hồ sơ, bạn bè, lời mời, bảng điểm, dùng chung giữa backend thật và cụm giả |
| `Accounts/IGameStore.cs` | những gì mã tài khoản và sảnh cần ở kho dữ liệu. Ở đây `SqlStore` cài đặt nó, còn trong cụm giả là `MemoryStore` |
| `Accounts/Metrics.cs` | xuất văn bản Prometheus mà không cần thư viện ngoài |
| `Models/*.cs` | các message mạng ([liệt kê ở đây](rpc-api.md#messages)) |
| `Generated/` | mã do `fomoxac` sinh; không sửa tay |

## Đăng nhập <a href="#login" id="login"></a>

Mật khẩu đi trên một kết nối riêng, tới dịch vụ `Accounts`:

| Phương thức | Hành vi |
|---|---|
| `Register` | tạo tài khoản, lưu băm PBKDF2-SHA256 của mật khẩu (120.000 vòng, salt riêng) và trả mã khôi phục một lần |
| `Login` | kiểm tra mật khẩu. Tên không phân biệt hoa thường. Sai năm lần liên tiếp thì khoá tên đó 60 giây |
| `Recover` | kiểm tra mã khôi phục, đặt mật khẩu mới và trả mã mới. Mã cũ hết hiệu lực |
| `Guest` | chỉ cần một tên từ 1 đến 24 ký tự, không trùng tên của tài khoản nào. Với backend, hai khách cùng tên là một người |

Mỗi phương thức trả một `AccountSession`: tên người chơi, vé đăng nhập và, sau `Register` hoặc `Recover`, mã khôi phục. Chỉ băm của mã khôi phục được lưu, nên mã đã mất không thể hiện lại.

### Vé đăng nhập <a href="#login-tickets" id="login-tickets"></a>

Sau đó client mở kết nối chính bằng `Players.Login`, mang theo vé. Vé ghi tên người chơi, hết hạn sau 12 giờ và được ký bằng khoá mà mọi backend đều có. Kiểm vé không cần cơ sở dữ liệu, nên một backend vừa khởi động nhận lại được nhiều người cùng lúc, và backend nào cũng làm được.

Khi kết nối chính đứt, client chờ một khoảng ngẫu nhiên tăng dần theo số lần thử rồi nối lại bằng cùng vé. Không ai phải gõ lại mật khẩu, và trận đang chơi vẫn chạy, vì game server không cần backend để chơi. Tắt game thì vé mất.

Đổi hoặc khôi phục mật khẩu sẽ thu hồi mọi vé cũ hơn của tài khoản, còn `Accounts.Logout` thu hồi một vé. Các backend khác biết điều đó trong 5 giây. Vé đã thu hồi không mở được kết nối mới; kết nối đang mở thì giữ nguyên.

Các cấu hình là `Fomoxa__Tickets__Key__File`, `Fomoxa__Tickets__AcceptedKey__File`, `Fomoxa__Tickets__Lifetime` và `Fomoxa__Tickets__RevocationInterval`. [Đổi khoá ký](../operations/03-tls-and-keys.md#the-ticket-key) chỉ cách thay khoá mà không đẩy người chơi ra.

Phiên mang một principal, là tên người chơi viết thường. Mọi lệnh `Lobby` đọc nó từ `context.Session.Principal`.

## Lưu trữ tài khoản <a href="#accounts-storage" id="accounts-storage"></a>

Mỗi tài khoản là một hàng trong bảng `accounts`, khoá chính là tên viết thường. Vì vậy hai lần đăng ký cùng một tên ở cùng một lúc không thể cùng thành công. Đổi mật khẩu chỉ sửa hàng đó khi chưa ai sửa nó ở giữa.

`AccountService` và `LobbyCore` nói chuyện với một interface, `IGameStore`. Backend thật luôn dùng SQL. Cụm giả giữ cùng dữ liệu trong bộ nhớ, và ghi ra file JSON khi có `--data`. [Cơ sở dữ liệu và ghép trận](database-and-matchmaking.md) mô tả các bảng.

## Vào phòng <a href="#joining-a-room" id="joining-a-room"></a>

`Lobby.JoinRoom` làm hai việc:

1. `Matchmaking.FindRoomAsync` quyết định phòng. Nó trả lời ngay khi phòng được xin đang có người chơi và còn ghế, từ chối ngay khi phòng đó đầy, còn lại thì chờ người thứ hai tối đa 15 giây ([cách ghép cặp](database-and-matchmaking.md#matchmaking)). Hỏi lại trong 5 giây thì nhận cùng phòng, nên client bị mất câu trả lời có thể thử lại.
2. `DirectoryLink.Ticket` xin directory connect token của phòng đó, và backend trả về dưới dạng `RoomTicket`. Khi directory đang khởi động lại, backend hỏi lại trong tối đa 14 giây.

`RoomTicket.RoomKey` ghi tên phòng, vì client xin `auto` chưa biết mình vào phòng nào.

## Pod báo gì <a href="#what-pods-report" id="what-pods-report"></a>

Game server gọi `PodGate.ReportRoom` và `PodGate.ReportScores` khoảng mỗi 2 giây ở cổng 9602.

| Báo cáo | Dùng để |
|---|---|
| `ReportRoom(RoomKey, Players, Capacity)` | danh sách phòng (`ListRooms`), việc chọn phòng cho `auto`, và các metric `rooms_reported`, `room_players` |
| `ReportScores(Room, [Player, Steps])` | bảng điểm của phòng, kỷ lục của từng người và số trận của họ |

Báo cáo đầu tiên có tên một người trong phòng tính một trận cho người đó. Các báo cáo sau cập nhật số bậc, và lưu kỷ lục mới khi số bậc vượt giá trị đã lưu. Người rời khỏi báo cáo rồi quay lại thì bắt đầu một trận mới.

## Danh sách online, bạn bè và lời mời <a href="#online-list-friends-and-invitations" id="online-list-friends-and-invitations"></a>

`Lobby.Presence(Room)` đánh dấu người gọi là online trong một phòng và trả mọi người đang online, ở backend nào cũng vậy. Client gọi mỗi vài giây, kể cả trong trận, vì kết nối backend vẫn mở. Người không được thấy trong 20 giây coi là offline.

Một tình bạn là hai hàng, mỗi người một hàng. Lời mời kết bạn được lưu là đi ra ở người này và đi vào ở người kia, và `accept` biến cả hai thành bạn. Hai người mời nhau thì thành bạn ngay. Lời mời vào phòng (`Lobby.Invite`) chỉ được gửi giữa bạn bè và nằm trong kết quả `Social` của người nhận 2 phút, hoặc tới khi họ bỏ qua.

## Số liệu <a href="#metrics" id="metrics"></a>

Backend phục vụ văn bản Prometheus ở `Fomoxa__Metrics__Listen` (cổng 9610 trong cụm).

| Metric | Loại | Ý nghĩa |
|---|---|---|
| `logins_total{mode,result}` | counter | số lần đăng nhập bằng mật khẩu, đăng ký, khôi phục và vào làm khách |
| `tickets_total{result}` | counter | số kết nối mở bằng vé đăng nhập |
| `database_up` | gauge | 1 khi backend này tới được cơ sở dữ liệu |
| `database_retries_total` | counter | số việc với cơ sở dữ liệu phải chạy lại |
| `joins_total{result}` | counter | số lần vào phòng |
| `password_changes_total` | counter | số lần đổi mật khẩu |
| `friend_requests_total` | counter | số lời mời kết bạn |
| `room_invites_total` | counter | số lời mời vào phòng |
| `score_reports_total` | counter | số báo cáo điểm nhận từ pod |
| `online_players` | gauge | người được thấy trong 20 giây gần nhất, tính trên mọi backend |
| `rooms_reported` | gauge | số phòng pod đã báo, tính trên mọi backend |
| `room_players` | gauge | số người trong các phòng đó |

Ba gauge cuối giống nhau ở mọi backend, nên hãy lấy giá trị lớn nhất, đừng cộng lại. Mỗi metric được xuất với tiền tố `fomoxa_` (ví dụ `fomoxa_logins_total`). Xem [giám sát](../operations/04-monitoring.md) cho dashboard và luật cảnh báo xây trên chúng.

## Chạy nó <a href="#running-it" id="running-it"></a>

| Cách | Lệnh |
|---|---|
| Với cụm giả (không cần Docker) | `./scripts/run-mock-cluster.sh` |
| Backend thật với Postgres trong docker compose | `./scripts/test-real-backend.sh` (xem [kiểm thử](../testing.md)) |
| Trong cụm | `kubectl apply -f deploy/k8s/backend.yaml` ([đọc manifest](../deploy/manifest-walkthrough.md)) |
