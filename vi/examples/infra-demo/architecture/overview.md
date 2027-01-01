# Tổng quan kiến trúc

Lên đầu tài liệu: [trang chủ tài liệu](../README.md) · Tiếp: [backend.md](backend.md)

Phần này giải thích các thành phần khớp nhau thế nào và mỗi thành phần nằm ở đâu trong repo. Hãy đọc trước khi sửa code. Các trang còn lại nói về từng thành phần: [backend](backend.md), [cơ sở dữ liệu và ghép trận](database-and-matchmaking.md), [game server](game-server.md), [client Unity](client-code.md), [giao diện RPC](rpc-api.md) và [hướng dẫn phát triển](development.md).

## Các thành phần <a href="#components" id="components"></a>

| Thành phần | Ở đâu | Ngôn ngữ | Việc làm |
|---|---|---|---|
| Client Unity | `MyGame/` | C# (Unity 6) | đăng nhập, sảnh, trận đấu, giao diện |
| Backend | `MyGame.Backend/` | C# (.NET 10) | server duy nhất client nói chuyện cho tài khoản, phòng, bạn bè và điểm |
| Directory | `gateway/` (build từ mã Rust) | Rust | sổ đăng ký các pod game server, phát ticket, theo dõi drain |
| Gateway | `gateway/` | Rust | cổng UDP chuyển lưu lượng game đã mã hoá tới đúng pod |
| Game server (pod) | `MyGame/Server~/` | C# (.NET 10) | chạy một phòng, mô phỏng di chuyển và nhảy |
| Postgres | `deploy/k8s/postgres.yaml` | | tài khoản, sảnh và ghép trận của backend. [Ba node YugabyteDB](../deploy/high-availability.md) thay được nó |
| TLS proxy | `deploy/k8s/tls-proxy.yaml` | nginx | kết thúc TLS trước backend ([chi tiết](../deploy/traffic-and-tls.md)) |
| Agones | cài bằng Helm | Go | vòng đời game server: `Ready`, `Allocated`, `Shutdown` |
| Cụm giả | `tools/MockCluster/` | C# (.NET 10) | thay directory, backend và pod trên một máy |

## Các cổng <a href="#ports" id="ports"></a>

| Cổng | Giao thức | Ai lắng nghe | Ai kết nối |
|---|---|---|---|
| 9600 | TCP, fRPC | backend | client (không mã hoá) và TLS proxy |
| 9601 | WebSocket, fRPC | backend | client trình duyệt |
| 9643 | TCP, TLS | TLS proxy | client |
| 7777 | UDP | gateway | client (lưu lượng game) |
| 7778 | UDP | từng pod game server | gateway |
| 9602 | TCP, fRPC | backend, chỉ trong cụm | pod game server |
| 9500 | TCP, fRPC | directory | backend, gateway, pod |
| 9501 | TCP, fRPC | directory | công cụ quản trị |
| 5432 | TCP, SQL | Postgres, chỉ trong cụm | backend |
| 9610, 9611 | HTTP | backend, pod | Prometheus (`/metrics`) |

Client chỉ chạm tới TCP 9600 hoặc 9643 và UDP 7777. Mọi thứ còn lại nằm trong cụm.

## Từ đăng nhập đến vào chơi <a href="#from-login-to-playing" id="from-login-to-playing"></a>

```mermaid
sequenceDiagram
    participant C as Client Unity
    participant B as Backend
    participant S as Postgres
    participant D as Directory
    participant G as Gateway
    participant P as Pod game server
    C->>B: Accounts.Login
    B->>S: kiểm tra mật khẩu
    B-->>C: AccountSession (vé đăng nhập)
    C->>B: Players.Login (vé đăng nhập, trên kết nối mới)
    B-->>C: PlayerWelcome
    C->>B: Lobby.JoinRoom (RoomKey, Version)
    B->>S: ghép hai người trong một giao dịch
    B->>D: xin connect token cho phòng
    D-->>B: địa chỉ, cổng, token
    B-->>C: RoomTicket
    C->>G: UDP kèm connect token
    G->>P: chuyển tới pod đang giữ phòng
    P-->>C: tạo người chơi, mô phỏng bắt đầu
    P->>B: ReportRoom và ReportScores (mỗi 1 đến 2 giây)
```

Bằng lời:

1. Client mở kết nối đầu tiên tới backend và đăng nhập bằng mật khẩu. Backend kiểm với cơ sở dữ liệu rồi trả một vé đăng nhập có chữ ký.
2. Client mở kết nối chính bằng vé đó. Backend kiểm chữ ký trong bộ nhớ, không hỏi cơ sở dữ liệu. Nếu sau này kết nối đứt, client quay lại bằng cùng vé ([vé đăng nhập](backend.md#login-tickets)).
3. Client xin vào phòng. Với `auto`, backend ghép hai người đang chờ và cho họ phòng ít người nhất. Với phòng có tên như `arena:1`, người chơi vào ngay nếu đang có người chơi ở đó, còn không thì chờ người thứ hai.
4. Backend xin directory connect token cho pod đang giữ phòng.
5. Client gửi gói UDP kèm token tới gateway. Gateway chuyển tới pod đó. Mọi lưu lượng game được mã hoá bằng khoá sinh từ token.
6. Pod báo số người và điểm về backend qua cổng 9602, nuôi danh sách phòng, bảng điểm và kỷ lục.

## Ai được tin việc gì <a href="#who-is-trusted-with-what" id="who-is-trusted-with-what"></a>

Mỗi kết nối giữa các thành phần xác thực bằng một khoá trong `deploy/secrets` ([danh sách](../reference.md#3-secrets)). Mỗi khoá chỉ mở một cánh cửa.

| Khoá | Dùng giữa | Mục đích |
|---|---|---|
| `directory/root` | chính directory | khoá gốc của nó; 64 ký tự hex |
| `directory/backend` | backend và directory | backend xin directory ticket |
| `directory/gateway` | gateway và directory | gateway hỏi directory chuyển tiếp tới đâu |
| `directory/pod` | game server và directory | pod đăng ký và giữ phòng |
| `directory/admin` | công cụ quản trị và directory | quản trị directory (`Drain`, `ReadPods`) |
| `backend-pod` | game server và backend | `ReportRoom` và `ReportScores` ở cổng 9602 |
| `ticket` | mọi backend | ký và kiểm vé đăng nhập |
| `database/password` | backend và cơ sở dữ liệu | kết nối SQL |

Một pod game server chỉ giữ `pod` và `backend-pod`. Nếu một pod bị chiếm, nó không thể phát ticket hay đọc tài khoản.

## Dữ liệu nằm ở đâu <a href="#what-is-stored-where" id="what-is-stored-where"></a>

Mọi thứ phải còn lại sau khi khởi động lại, hoặc hai backend phải thấy giống nhau, đều nằm trong cơ sở dữ liệu. Chi tiết ở [các bảng](database-and-matchmaking.md#tables).

| Dữ liệu | Thời gian sống |
|---|---|
| Tài khoản, băm mật khẩu và mã khôi phục, kỷ lục, bạn bè | vĩnh viễn |
| Ai đang online | 20 giây không có tín hiệu |
| Số người trong phòng | 10 giây không có báo cáo |
| Bảng điểm | 15 giây không có báo cáo |
| Lời mời vào phòng | 2 phút |
| Số lần sai mật khẩu | 60 giây |
| Người đang tìm trận | 3 giây không có tín hiệu |
| Vé đăng nhập đã thu hồi | tới lúc vé hết hạn |

Backend chỉ giữ bản sao trong bộ nhớ, nên bạn khởi động lại nó hoặc chạy nhiều bản được. Directory thì khác: nó giữ danh sách phòng và pod trong bộ nhớ, và học lại từ các pod sau khi khởi động ([khoảng chờ](../deploy/high-availability.md#the-directory)).
