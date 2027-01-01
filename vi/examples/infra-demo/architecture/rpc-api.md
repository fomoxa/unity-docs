# Giao diện RPC

Lên đầu tài liệu: [trang chủ tài liệu](../README.md) · Trước: [client-code.md](client-code.md) · Tiếp: [using-frpc.md](using-frpc.md)

Client, backend và game server nói chuyện với nhau qua fRPC. Các dịch vụ được khai báo trong `MyGame.Backend/MyGame.Backend/Services.cs` và các message trong `MyGame.Backend/MyGame.Backend/Models/*.cs`. `fomoxac` sinh codec và client có kiểu từ chúng, và project Unity có bản khai báo riêng giống hệt dưới `MyGame/Assets/Network/`. Để gọi chúng hoặc thêm dịch vụ của riêng bạn, xem [Dùng fRPC](using-frpc.md).

## Dịch vụ <a href="#services" id="services"></a>

| Dịch vụ | Ai gọi | Cần role |
|---|---|---|
| `Accounts` | client, trên kết nối chưa đăng nhập | không với `Login`, `Register`, `Recover` và `Guest`; `player` với phần còn lại |
| `Players` | client, như bước đăng nhập của kết nối | không (lệnh này xác thực) |
| `Lobby` | client đã đăng nhập | `player` |
| `Pods` | game server, như đăng nhập của nó | không (lệnh này xác thực) |
| `PodGate` | game server | `pod` |

### `Accounts` <a href="#accounts" id="accounts"></a>

| Phương thức | Request | Response | Mục đích |
|---|---|---|---|
| `Login` | `AccountLogin` | `AccountSession` | kiểm mật khẩu, trả vé đăng nhập |
| `Register` | `AccountRegister` | `AccountSession` | tạo tài khoản. Câu trả lời chứa mã khôi phục |
| `Recover` | `AccountRecover` | `AccountSession` | đặt mật khẩu mới bằng mã khôi phục. Câu trả lời chứa mã mới |
| `Guest` | `GuestLogin` | `AccountSession` | vé cho một tên không thuộc tài khoản nào |
| `ChangePassword` | `ChangePasswordRequest` | `AccountSession` | cần mật khẩu cũ. Thu hồi các vé cũ hơn và trả vé mới |
| `Logout` | `LogoutRequest` | `ActionResult` | thu hồi một vé đăng nhập |

### `Players` <a href="#players" id="players"></a>

| Phương thức | Request | Response | Ghi chú |
|---|---|---|---|
| `Login` | `PlayerLogin` | `PlayerWelcome` | mở kết nối chính bằng vé đăng nhập ([vé đăng nhập](backend.md#login-tickets)) |

### `Lobby` <a href="#lobby" id="lobby"></a>

| Phương thức | Request | Response | Mục đích |
|---|---|---|---|
| `JoinRoom` | `JoinRoomRequest` | `RoomTicket` | tìm phòng, trả connect token của nó. Có thể lỗi `NoRoomForVersion` |
| `ListRooms` | `ListRoomsRequest` | `RoomList` | các phòng kèm số người và trạng thái |
| `Presence` | `PresenceRequest` | `OnlineList` | đánh dấu bạn online trong một phòng, trả mọi người đang online |
| `GetProfile` | `ProfileRequest` | `PlayerProfile` | bậc cao nhất và số trận của một người |
| `Social` | `SocialRequest` | `SocialState` | bạn bè, lời mời kết bạn và lời mời vào phòng |
| `FriendAction` | `FriendActionRequest` | `ActionResult` | `Action`: `request`, `accept`, `decline`, `remove` hoặc `dismiss-invite` |
| `Invite` | `InviteRequest` | `ActionResult` | mời một người bạn vào phòng |
| `Scoreboard` | `ScoreboardRequest` | `ScoreboardState` | bảng xếp hạng của một phòng |

### `Pods` <a href="#pods" id="pods"></a>

| Phương thức | Request | Response |
|---|---|---|
| `Login` | `PodLogin` | không |

### `PodGate` <a href="#podgate" id="podgate"></a>

| Phương thức | Request | Response | Mục đích |
|---|---|---|---|
| `ReportRoom` | `RoomReport` | không | số người và sức chứa của một phòng |
| `ReportScores` | `ScoreReport` | không | số bậc hiện tại của từng người trong phòng |
| `TransferPlayer` | `TransferPlayerRequest` | `RoomTicket` | chuyển một người sang phòng khác. Có khai báo nhưng chưa dùng |

Các dịch vụ giữa backend, pod và directory (`Directory`, `DirectoryAdmin`) thuộc runtime Fomoxa và được liệt kê ở [tham khảo](../reference.md#7-backend-rpc-interface).

## Các message <a href="#messages" id="messages"></a>

Kiểu của trường là kiểu mạng: `string`, `bytes`, `bool`, `u16`, `u32`, `i64` và mảng.

| Message | Trường |
|---|---|
| `AccountLogin` | `Player` string, `Password` bytes |
| `AccountRegister` | `Player` string, `Password` bytes |
| `AccountRecover` | `Player` string, `RecoveryCode` bytes, `NewPassword` bytes |
| `GuestLogin` | `Player` string |
| `AccountSession` | `Player` string, `Ticket` bytes, `RecoveryCode` string |
| `LogoutRequest` | `Ticket` bytes |
| `PlayerLogin` | `Ticket` bytes |
| `PlayerWelcome` | `Player` string |
| `JoinRoomRequest` | `RoomKey` string, `Version` string |
| `RoomTicket` | `Address` string, `Port` u16, `Connection` bytes, `WebSocketUrl` string, `RoomKey` string |
| `NoRoomForVersion` | `Version` string |
| `ListRoomsRequest` | không có |
| `RoomInfo` | `RoomKey` string, `Players` u32, `Capacity` u32, `State` string (`open`, `waiting`, `full`) |
| `RoomList` | `Rooms` mảng `RoomInfo` |
| `PresenceRequest` | `Room` string |
| `OnlinePlayer` | `Name` string, `Room` string |
| `OnlineList` | `Players` mảng `OnlinePlayer` |
| `ActionResult` | `Ok` bool, `Message` string |
| `ChangePasswordRequest` | `OldPassword` string, `NewPassword` string |
| `ProfileRequest` | `Player` string |
| `PlayerProfile` | `Name` string, `BestSteps` u32, `Matches` u32, `CreatedUnix` i64 |
| `FriendInfo` | `Name` string, `Online` bool, `Room` string, `BestSteps` u32 |
| `InviteInfo` | `From` string, `Room` string |
| `SocialRequest` | không có |
| `SocialState` | `Friends` mảng `FriendInfo`, `Incoming` mảng string, `Outgoing` mảng string, `Invites` mảng `InviteInfo` |
| `FriendActionRequest` | `Action` string, `Target` string |
| `InviteRequest` | `To` string, `Room` string |
| `ScoreEntry` | `Name` string, `Steps` u32, `Best` u32 |
| `ScoreboardRequest` | `Room` string |
| `ScoreboardState` | `Entries` mảng `ScoreEntry` |
| `PodLogin` | `Key` bytes |
| `RoomReport` | `RoomKey` string, `Players` u32, `Capacity` u32 |
| `PodScore` | `Player` string, `Steps` u32 |
| `ScoreReport` | `Room` string, `Entries` mảng `PodScore` |
| `TransferPlayerRequest` | `Player` string, `RoomKey` string, `Version` string |

Bản thân lưu lượng game không phải RPC. Message duy nhất là `MoveInput` (di chuyển và `Jump`) cùng transform được đồng bộ và trạng thái người chơi, gửi qua UDP mã hoá.

## Lỗi <a href="#errors" id="errors"></a>

Một lệnh thất bại mang mã trạng thái và thông báo. Những mã client hay gặp:

| Mã | Khi nào |
|---|---|
| `InvalidArgument` | tên không hợp lệ, mật khẩu yếu, hoặc trường bắt buộc bị rỗng |
| `Unauthenticated` | sai mật khẩu hoặc mã khôi phục, hoặc vé đăng nhập đã hết hạn hay bị thu hồi và bạn phải đăng nhập lại |
| `ResourceExhausted` | tên bị khoá 60 giây sau năm lần sai mật khẩu |
| `FailedPrecondition` | không có người thứ hai trong 15 giây, phòng đã đầy, tên đã có người dùng, hoặc không pod nào chạy phiên bản của client |
| `Unavailable` | cơ sở dữ liệu hoặc directory không trả lời. Client thử lại được |

`Accounts/Calls.cs` ánh xạ các lỗi tài khoản sang các mã này. Mọi lỗi tài khoản khác, như tên đã có người dùng, thành `FailedPrecondition`.
