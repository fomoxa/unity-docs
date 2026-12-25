# Tutorial: game nhiều người chơi đầu tiên

Tutorial này dựng một game nhiều người chơi nhỏ qua ba phần. Mỗi người chơi đang kết nối là một capsule. Người sở hữu capsule cho nó đi bằng phím mũi tên và bấm **Jump**. Server di chuyển capsule và đếm số lần nhảy, rồi mọi client đều thấy capsule di chuyển và con số thay đổi.

<figure><img src="../../.gitbook/assets/screenshots/tutorial-two-players.png" alt="Game view của tutorial hoàn chỉnh, chạy dưới dạng host với một client thứ hai đã kết nối. Hai capsule trắng đứng cạnh nhau, một capsule cao hơn sau khi nhảy. Góc trên bên trái có dòng trạng thái server: Started, peers: 2, client: Started, nút Stop và nút Jump."><figcaption><p>Game hoàn chỉnh, chạy dưới dạng host với một client thứ hai đã kết nối.</p></figcaption></figure>

## Bạn sẽ làm gì <a href="#what-you-build" id="what-you-build"></a>

| Phần | Bạn thêm | Bạn học được |
|---|---|---|
| [1. Chuẩn bị project](project-setup.md) | Một `NetworkManager`, một script player và một player prefab | `NetworkObject`, `NetworkBehaviour`, field state, field input, RPC, code sinh ra |
| [2. Khởi động server](server.md) | Một launcher khởi động server và spawn một player cho mỗi client | `ServerManager`, event kết nối, spawn, dedicated server |
| [3. Kết nối client](clients.md) | Client và host | `ClientManager`, kết nối lại, host mode |

## Trước khi bắt đầu <a href="#before-you-start" id="before-you-start"></a>

- Hoàn thành [cài đặt](../installation.md). Giữ nguyên hai thư mục mà **Tools > Fomoxa > Setup** đề xuất, `Assets/Network/Models` và `Assets/Network/Generated`. Tutorial cũng dùng cửa sổ này để thiết lập scene.
- Biết cách tạo script, prefab và scene trong Unity.
- Đặt **Active Input Handling** trong **Project Settings > Player > Other Settings** là **Input Manager (Old)** hoặc **Both**. Script player đọc phím mũi tên bằng `Input.GetAxisRaw`, hàm này cần Input Manager. Project tạo từ template của Unity 6000.5.7f1 bắt đầu với **Input System Package (New)**. Muốn chỉ dùng Input System thì đọc input action của bạn trong `OnGatherInput`.

Game vẽ nút bấm bằng `OnGUI`, nên không cần thiết lập UI.

Game hoàn chỉnh cũng là sample Quickstart của package; xem [cài đặt](../installation.md#the-quickstart-sample). Import sample vào project chưa có `Player.cs` và `Launcher.cs` của tutorial này.

## Chuyện gì xảy ra khi người chơi nhảy <a href="#what-happens-when-a-player-jumps" id="what-happens-when-a-player-jumps"></a>

Mọi thứ trong game đi theo một đường. Client của owner xin server cho nhảy, server thay đổi capsule, rồi server gửi kết quả cho mọi client.

```mermaid
sequenceDiagram
    participant Owner as Client của owner
    participant Server
    participant Other as Các client khác
    Owner->>Server: server RPC Jump
    Note over Server: chạy Jump(): dời transform<br/>và tăng Jumps
    Server->>Owner: cập nhật transform và state mới
    Server->>Other: cập nhật transform và state mới
    Note over Owner,Other: NetworkTransform dời capsule,<br/>OnStatsChanged log số lần nhảy mới
```

Client không bao giờ tự dời capsule, vì server nắm game state. [Authority](../../concepts/authority.md) giải thích lý do, và [prediction](../../prediction/overview.md) cho thấy cách một game làm nhân vật của chính người chơi phản hồi ngay lập tức.

## Kết quả đã kiểm thử <a href="#tested-result" id="tested-result"></a>

Code trong tutorial này đã được chạy trên Unity 6000.5.7f1: dưới dạng host, cùng một client thứ hai kết nối qua UDP, nhảy, rồi ngắt kết nối. Các ảnh chụp lấy từ lần chạy đó.

Bắt đầu với [phần 1](project-setup.md).
