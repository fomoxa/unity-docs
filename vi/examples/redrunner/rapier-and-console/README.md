# Rapier và server console

Quá trình chuyển [từ offline lên online](../offline-to-online/README.md) kết thúc với một game chạy trên physics 2D của Unity và một server Unity. Phần này đi tiếp từ đó qua năm bước. Nó chuyển game sang [backend Rapier](../../../rapier/overview.md), đưa luật game ra khỏi code Unity, thêm một [server console](../../../console-server/overview.md) chạy cùng game đó mà không cần Unity, rồi viết code mạng của server một lần cho cả hai server.

Cuối cùng game chơi vẫn như cũ. Thay đổi nằm bên dưới:

- Replay của prediction tái tạo đúng physics của server, vì Rapier lưu và khôi phục cả world, kể cả contact.
- Các luật chạy, nhảy, chạm đất, cái chết và chướng ngại di chuyển nằm trong assembly `RedRunner.Simulation` không tham chiếu Unity, mà game Unity và server console cùng gọi.
- Physics của level được dựng từ một level catalogue đã xuất thay vì từ prefab, nên một tiến trình không có Unity cũng dựng được.
- Một chương trình .NET trong `Server~/` chạy server. Client Unity vào nó qua cùng màn hình bắt đầu.
- `NetworkPlayer` và `NetworkLevel` là class dùng chung, biên dịch ở Unity và ở server console, trên [API server](../../../console-server/runtime.md).

## Các bước <a href="#steps" id="steps"></a>

| Bước | Nó thêm gì | Các trang Fomoxa chính |
|---|---|---|
| [10 Backend Rapier](step-10-rapier-backend.md) | `RapierPhysics` trên `Network Manager`, level dưới dạng nhóm tĩnh và body không chủ, chạm đất và cái chết từ tập contact | [Cài đặt Rapier](../../../rapier/setup.md), [Body và collider](../../../rapier/bodies.md) |
| [11 Thư viện mô phỏng](step-11-simulation-library.md) | Luật game trong `RedRunner.Simulation`, một bộ sinh số ngẫu nhiên riêng theo seed | [Tính tất định của Rapier](../../../rapier/determinism.md) |
| [12 Catalogue level](step-12-level-catalogue.md) | `RedRunner.Models`, catalogue đã xuất gồm block, body và đường đi, `LevelBuilder` | [Physics của console](../../../console-server/physics.md) |
| [13 Server console](step-13-console-server.md) | `Server~/`, một server .NET xây trên backend console và `RapierScenes` | [Server console](../../../console-server/overview.md) |
| [14 API server](step-14-server-api.md) | `NetworkPlayer` và `NetworkLevel` dùng chung, `Server~/` chỉ còn `ServerRunner`, một container image Native AOT | [Viết server](../../../console-server/runtime.md), [Chuyển mã server Unity](../../../console-server/converting.md) |

## Commit <a href="#commits" id="commits"></a>

| Bước | Commit |
|---|---|
| 10 | [`beb18a4`](https://github.com/fomoxa/RedRunner/commit/beb18a475db7cd27e9db29271c7bb1cb465f45e3) Run the online game on the Rapier physics backend |
| 11 | [`d8a30c4`](https://github.com/fomoxa/RedRunner/commit/d8a30c4e8f1baef53fc3125eddeb5a6b9d63c93d) Move the game simulation into RedRunner.Simulation |
| 12 | [`c44bcfe`](https://github.com/fomoxa/RedRunner/commit/c44bcfee259504c213a1542353a012b0f07d0805) Build the Rapier level from an exported level catalogue |
| 13 | [`125e3b8`](https://github.com/fomoxa/RedRunner/commit/125e3b8f34182d77bb9184f1a5e192460354bc6b) Add a .NET console server without Unity |
| 14 | [`39d292a`](https://github.com/fomoxa/RedRunner/commit/39d292a8efc627fc9b4f33231e8c39952daa470f) Move the online game to the Fomoxa server API |

Các bước bắt đầu từ [`f164d56`](https://github.com/fomoxa/RedRunner/commit/f164d5624f171b64c8bfc6f029b12be2cfe41e27), điểm kết thúc của phần một. Khác với phần một, mỗi trang hiển thị code của commit của chính nó. Bước 10 tới 13 hiển thị code đó đã chuyển sang API 0.6.0 mà [`207c0a6`](https://github.com/fomoxa/RedRunner/commit/207c0a6929fc9ae5460c688d96e54a9ac6a1a962) và [`0c225cc`](https://github.com/fomoxa/RedRunner/commit/0c225cc9b71416e4184b0f8dcfdc2db57815d6df) đưa vào Red Runner, và bước sau nêu rõ nó thay đổi gì. Bước 14 hiển thị commit của nó đúng như trong repo, trên API 0.9.0.

## Yêu cầu <a href="#requirements" id="requirements"></a>

- Mọi thứ phần một cần. Trò chơi chạy trên [các nền tảng của backend Rapier](../../../rapier/setup.md#platforms), còn server console của bước 13 chỉ chép thư viện native cho Windows x64 và Linux x64.
- .NET 8 SDK, từ bước 13 trở đi.
- Các phép kiểm của những bước này chạy với backend Rapier bằng `Tools/unity-windows.sh`, như ở phần một. Bước 13 thêm `play-console`, chạy cùng các phép kiểm Play Mode đó trên server console. Bước 14 thêm `play-docker`, chạy chúng trên container image của server và cần Docker Desktop trên Windows.

## Xử lý sự cố <a href="#troubleshooting" id="troubleshooting"></a>

- Client dừng ngay sau khi vào với `PhysicsBackendMismatch`: client và server dùng component physics khác nhau. Mọi `Network Manager` của bản build, và `NetworkSettings.PhysicsBackend` của server console, phải dùng Rapier.
- Console cảnh báo `scene 0x... has no scene file`: xuất các network scene file bằng Tools > Fomoxa > Export Network Scene Files và commit `Generated/<scene id>.fomoxascene`.
- Nhân vật chìm qua level hoặc rơi lúc bắt đầu: level chưa được thêm vào Rapier. `NetworkLevel` phải dựng nó ở cả `OnStartServer` và `OnStartClient`, sau khi seed tới, và theo cùng thứ tự trên mọi peer.
- `the level catalogue was exported for a tick of ... s, the game ticks every ... s`: tick rate của `Network Manager` đã đổi sau khi catalogue được xuất. Hãy xuất lại bằng Tools > RedRunner > Export Level Catalogue.
- Server console in ra lỗi `behaviour type ... has no factory; register one with Prefabs.RegisterSceneBehaviour`: một scene object của `Play.unity` có thêm `NetworkBehaviour` mới. Hãy đăng ký một factory cho nó bằng `Prefabs.RegisterSceneBehaviour` trong `Server~/Program.cs`.
- Client thất bại ở handshake với `SchemaConflict` khi nối tới server console: server console được build từ code sinh ra khác. Hãy để Unity sinh code, rồi build lại `Server~`.
- Trò chơi hoặc server console ném `MessageDecodeException` lúc nạp catalogue sau khi nâng package: catalogue chứa các model tệp scene của package, như `SceneFileCollider2D`, và bản package thêm trường vào chúng không đọc được catalogue xuất từ trước. Hãy xuất lại bằng Tools > RedRunner > Export Level Catalogue.

Bắt đầu với [bước 10: backend Rapier](step-10-rapier-backend.md).
