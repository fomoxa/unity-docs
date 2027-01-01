# Fomoxa for Unity

Fomoxa for Unity (`com.fomoxa.networking`) là package networking theo mô hình server-authoritative cho game Unity. Package được xây trên giao thức Fomoxa và runtime C# của giao thức là Fomoxa.Net. Game khai báo RPC, state và input ngay trên script bằng attribute, package sinh các model và codec mang chúng đi, còn các component như `NetworkManager`, `NetworkObject` và `NetworkBehaviour` lo phần kết nối, spawn, RPC, state, transform và client-side prediction.

<figure><img src=".gitbook/assets/diagrams/topology.svg" alt="Một dedicated server với ba client, và một tiến trình host chạy server cùng client của người chơi host, có hai client từ xa."><figcaption><p>Game chạy một dedicated server hoặc một host. Client gửi input và yêu cầu; server gửi lại những gì đã xảy ra.</p></figcaption></figure>

| | |
|---|---|
| Package | `com.fomoxa.networking` 0.15.0 |
| Unity | 6000.3 trở lên |
| Giấy phép | Apache-2.0 |
| Trình sinh code đi kèm | `fomoxac` v0.2.4, Windows x64, Linux x64 và macOS |

## Bắt đầu từ đâu <a href="#where-to-start" id="where-to-start"></a>

| Nếu bạn muốn | Hãy đọc |
|---|---|
| Biết package làm được gì và không làm gì | [Giới thiệu](getting-started/introduction.md) |
| Thêm package vào project | [Cài đặt](getting-started/installation.md) |
| Làm một game nhiều người chơi nhỏ theo từng bước | [Tutorial](getting-started/tutorial/README.md) |
| Hiểu package hoạt động bên dưới ra sao | [Kiến thức nền](concepts/architecture.md) |
| Thêm một tính năng, có code chạy được | Các hướng dẫn trong Kết nối, Network object, Messaging, Đồng bộ, Prediction và Physics |
| Đưa một game có sẵn lên online | [Ví dụ Red Runner](examples/redrunner/README.md), chuyển một game platformer một người chơi lên online qua chín bước |
| Triển khai một game có backend, Postgres và Agones | [Infra demo](examples/infra-demo/README.md), dựng cả cụm trên k3d từng bước |
| Tra một type hoặc một member | [Tham chiếu](reference/api.md) |
| Sửa một chỗ không chạy | [Xử lý sự cố](getting-started/troubleshooting.md) |
| Nâng cấp từ phiên bản trước | [Ghi chú phát hành](release-notes.md) |
| Đặt câu hỏi hoặc báo lỗi | [Nhận trợ giúp](getting-started/troubleshooting.md#getting-help) |
| Chạy nhiều server sau một địa chỉ | [Cụm server](deploy/cluster.md) |

## Package làm được gì <a href="#what-the-package-covers" id="what-the-package-covers"></a>

Package kết nối các peer qua UDP, TCP hoặc WebSocket, và một server có thể lắng nghe trên nhiều transport cùng lúc. UDP có thể được mã hoá, client WebGL gửi được cùng các datagram mã hoá đó qua WebSocket, và client native dùng được TLS trên TCP và WebSocket. Server có thể xác thực peer trước khi peer bắt đầu, kick peer kèm lý do, hoặc chuyển peer sang server khác. Host mode nối client của người chơi host vào server qua một kết nối trong cùng tiến trình thay vì qua socket.

Network object được spawn từ prefab hoặc đặt sẵn trong scene, có thể chứa network object lồng bên trong, được server đổi cha, và lấy từ một pool có sẵn. Mỗi object có thể có một owner, và mức hiển thị khác nhau với từng peer. Client gọi server và server gọi client qua RPC khai báo bằng attribute. Mỗi behaviour có thể đánh dấu field là state, được gửi bằng delta encoding, `NetworkTransform` gửi transform có interpolation và teleport, còn `NetworkAnimator` gửi các parameter của Animator. Network scene có thể được load cho mọi người hoặc chỉ cho một số peer. Để thử trúng, server có thể đưa object lùi về chỗ client đã thấy chúng bằng lag compensation.

Package còn có client-side prediction với input, reconciliation và replay, kể cả rollback physics 3D và 2D của Unity. Client WebGL kết nối qua WebSocket của trình duyệt.

[Giới thiệu](getting-started/introduction.md#what-is-not-included) liệt kê những gì package không làm.

## Ngoài physics của Unity và server Unity <a href="#beyond-unitys-physics-and-unity-servers" id="beyond-unitys-physics-and-unity-servers"></a>

Có hai phần tùy chọn xây trên package, dùng khi game đã chạy được trong Unity. [Rapier physics](rapier/overview.md) là một package riêng thay physics của Unity bằng Rapier, để rollback phát lại physics của server một cách chính xác. [Server console](console-server/overview.md) chạy server của game như một chương trình .NET, không cần Unity. Phần còn lại của tài liệu không phụ thuộc vào hai phần này, và phần thứ hai của [ví dụ Red Runner](examples/redrunner/rapier-and-console/README.md) dùng cả hai.

Fomoxa không được Unity Technologies hay các công ty liên kết của Unity Technologies tài trợ và không liên kết với họ. Unity là nhãn hiệu hoặc nhãn hiệu đã đăng ký của Unity Technologies hoặc các công ty liên kết của Unity Technologies tại Hoa Kỳ và các nơi khác.

Fomoxa is not sponsored by or affiliated with Unity Technologies or its affiliates. Unity is a trademark or registered trademark of Unity Technologies or its affiliates in the U.S. and elsewhere.
