# 04: Client Unity: mở project, dựng scene, build, chạy

Tài liệu này hướng dẫn mở project Unity trong repo (`MyGame/`), dựng hai scene Lobby và Game, build bản chạy Windows và kết nối vào cụm
([02: cụm giả](getting-started/quickstart-mock-cluster.md) hoặc [03, cụm Kubernetes](deploy/README.md)).

| Thứ | Giá trị |
|---|---|
| Unity | 6000.5.7f1 (đúng phiên bản trong `MyGame/ProjectSettings/ProjectVersion.txt`) |
| Hệ điều hành client | Windows 64-bit (bản build `MyGame.exe`) |
| Git | phải có trong `PATH` (Unity tải package Fomoxa từ GitHub) |
| .NET SDK 8 | chỉ cần khi chạy `fomoxac` bằng dòng lệnh |

## Bước 1. Mở project <a href="#step-1-open-the-project" id="step-1-open-the-project"></a>

Mục tiêu: Unity mở được `MyGame/` và tải đủ package.

Thao tác:

1. Mở Unity Hub → Add → Add project from disk → chọn thư mục `MyGame` của repo (với WSL2: `\\wsl$\Ubuntu\home\<bạn>\fomoxa-infra-demo\MyGame`; nên clone repo vào ổ Windows nếu muốn mở bằng Unity Hub Windows cho nhanh).
2. Hub báo thiếu phiên bản `6000.5.7f1` → Install đúng phiên bản đó.
3. Mở project, đợi import lần đầu (vài phút).

Ý nghĩa: `Packages/manifest.json` khai báo hai package lấy thẳng từ GitHub:

```json
"com.fomoxa.networking": "https://github.com/fomoxa/com.fomoxa.networking.git#0.12.1",
"com.fomoxa.rpc":        "https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.18"
```

Unity gọi `git` để clone chúng về `Library/PackageCache/`; commit chính xác được ghim trong `packages-lock.json`.

Kiểm tra: `Window → Package Manager` → ô *In Project* thấy cả hai package; thanh Console không có lỗi đỏ.

Lỗi thường gặp:

| Triệu chứng | Cách xử lý |
|---|---|
| `[Package Manager] ... git ... not found` | cài Git và đảm bảo `git --version` chạy được trong PowerShell; mở lại Unity Hub |
| UPM báo lỗi JSON dù file nhìn bình thường | `manifest.json` bị BOM. Mở bằng VS Code, góc dưới phải thấy `UTF-8 with BOM` → *Save with Encoding* → `UTF-8` |
| `Assembly name collision: Fomoxa.Unity` | có package `fomoxa.unity` cài thừa trong `manifest.json`; xoá dòng đó |
| Lỗi đỏ `CS0246/CS0103` sau khi `git pull` | mã sinh tự động lệch model → [Sinh lại mã](#regenerating-code-after-changing-a-model-or-rpc) |

## Bước 2. Dựng hai scene (Rebuild Scene) <a href="#step-2-build-the-two-scenes-rebuild-scene" id="step-2-build-the-two-scenes-rebuild-scene"></a>

Repo đã có sẵn `Assets/Scenes/Lobby.unity` (sảnh) và `Assets/Scenes/Game.unity` (trận đấu), nên bạn có thể sang thẳng Bước 3. Dựng lại sau khi đổi các bục, prefab người chơi hoặc `DemoScene.cs`.

Thao tác: menu Tools → Demo → Rebuild Scene.

Hoặc dòng lệnh (PowerShell, chạy từ thư mục gốc repo):

```powershell
$Unity = "C:\Program Files\Unity\Hub\Editor\6000.5.7f1\Editor\Unity.exe"
& $Unity -batchmode -nographics -projectPath "$PWD\MyGame" -executeMethod DemoScene.Build -logFile - | Out-Host
```

`| Out-Host` làm PowerShell đợi Unity chạy xong và in log. Đóng Editor trước, vì Unity chỉ mở một project một lần.

Ý nghĩa: `DemoScene.Build` (trong `Assets/Editor/DemoScene.cs`) làm lần lượt:

| # | Việc | Kết quả |
|---|---|---|
| 1 | tạo scene Game: đèn, sàn, 8 cột mốc, 18 bục nhảy (dựng theo `Course`), camera `PlayerCamera` | |
| 2 | tạo prefab `Player` (capsule + `NetworkObject` + `NetworkTransform` + `Player`) | `Assets/Prefabs/Player.prefab` |
| 3 | tạo `Network Manager` (+ transport UDP mã hoá) và `Launcher`; gắn HUD trong trận (`MatchHud.uxml`) | |
| 4 | chạy các bước của Fomoxa: gom prefab/scene vào danh sách của `NetworkManager` | |
| 5 | tạo scene Lobby: camera nền tối, object `Backend` (`RoomJoiner` + `BootRouter`), giao diện sảnh (`Lobby.uxml`) | |
| 6 | đặt Build Settings: `Lobby` (index 0) rồi `Game` | |

Kết quả mong đợi, Console (hoặc log của lệnh batch) có:

```
[Demo] lobby scene built: Assets/Scenes/Lobby.unity
[Demo] scene built: Assets/Scenes/Game.unity
[Demo] prefab built: Assets/Prefabs/Player.prefab
```

Kiểm tra:

1. `File → Build Profiles` (hoặc *Build Settings*): danh sách scene đúng thứ tự `Scenes/Lobby` rồi `Scenes/Game`, cả hai được tích.
2. Không có dòng lỗi `[Demo] prefab:` hoặc `[Demo] scene:` trong Console.
3. Mở `Lobby.unity`: Hierarchy có `Lobby Camera`, `Backend`, `Lobby UI`.
4. Mở `Game.unity`: Hierarchy có `Network Manager`, `Match HUD`, `Main Camera`, `Platform 1`...`Platform 18`.

Vì sao hai scene? Sảnh (đăng nhập, danh sách phòng, bạn bè) không cần sàn/nhân vật/mạng game, và chỉ khi người chơi bấm vào phòng và đã có ticket thì scene `Game` mới được tải. Xem [Luồng hai scene](#the-two-scene-flow).

Lỗi thường gặp:

| Triệu chứng | Cách xử lý |
|---|---|
| Thiếu menu `Tools → Demo` | script Editor lỗi biên dịch, xem Console, sửa lỗi đỏ trước |
| `[Demo] build failed: ...` | đọc exception ngay dưới dòng đó; thường là package chưa tải xong (Bước 1) |
| Ô nhập/nút không hiện chữ trong sảnh | `LobbyPanelSettings.asset` chưa có theme: chạy menu Tools → Demo → Add Lobby UI rồi kiểm tra ô *Theme Style Sheet* của asset đó trỏ tới `LobbyTheme.tss` |
| Sau khi Rebuild thấy nhiều file `.meta` mới | bình thường: commit chúng cùng scene, nếu không GUID đổi giữa các máy |

## Bước 3. Chạy thử trong Editor <a href="#step-3-try-it-in-the-editor" id="step-3-try-it-in-the-editor"></a>

Mục tiêu: vào được game từ chính Unity Editor.

1. Bật backend: [cụm giả (02)](getting-started/quickstart-mock-cluster.md#step-2-start-the-mock-cluster) hoặc [cụm K8s (03)](deploy/README.md).
2. Mở `Assets/Scenes/Lobby.unity` → bấm Play.
3. Thẻ Đăng ký → tên + mật khẩu (≥ 8 ký tự) → Tạo tài khoản → lưu mã khôi phục → Tôi đã lưu mã.
4. Thẻ Phòng → bấm `arena:1`.

Kết quả mong đợi:
- Trạng thái chạy qua: *Đang kết nối backend → Đang đăng nhập → Đang vào phòng → Đã nhận ticket → Đang tải màn chơi...* rồi scene `Game` hiện ra.
- Console: `[Join] logged in as <tên>`, `[Match] arena:1 -> 127.0.0.1:7778`, `[Player] spawn on client id=... mine=True`.
- Với cụm giả vào ngay; với cụm thật (Nakama) cần 2 người cùng bấm một phòng (mở thêm một client).

Chế độ dev không cần backend (Host): mở `Game.unity` trực tiếp → Play → HUD hiện *Công cụ dev* → Host (server cục bộ + người chơi) để chơi một mình, không qua sảnh.

## Bước 4. Build bản chạy Windows <a href="#step-4-build-the-windows-player" id="step-4-build-the-windows-player"></a>

Mục tiêu: `Builds/MyGame.exe` (dùng để chạy nhiều client và cho `test-p5`).

Thao tác: menu Tools → Demo → Build Windows Player.

Hoặc dòng lệnh:

```powershell
$Unity = "C:\Program Files\Unity\Hub\Editor\6000.5.7f1\Editor\Unity.exe"
& $Unity -batchmode -nographics -projectPath "$PWD\MyGame" -executeMethod DemoScene.BuildPlayer -logFile - | Out-Host
```

Ý nghĩa: build hai scene `Lobby` và `Game` (theo thứ tự đó) cho `StandaloneWindows64`, ghi vào `MyGame/Builds/MyGame.exe`.

Kết quả mong đợi: log có `[Demo] player build: Succeeded -> Builds/MyGame.exe`.

Kiểm tra: `Test-Path MyGame\Builds\MyGame.exe` → `True`.

Lỗi thường gặp: build thất bại với "scene not in build" → chưa chạy Rebuild Scene (Bước 2).

## Bước 5. Chạy bản build và tham số dòng lệnh <a href="#step-5-run-the-build-and-use-the-flags" id="step-5-run-the-build-and-use-the-flags"></a>

Chạy bình thường (backend ở `127.0.0.1:9600`, mặc định của cụm giả và cụm k3d):

```powershell
.\MyGame\Builds\MyGame.exe
```

Tham số:

| Tham số | Ý nghĩa |
|---|---|
| `-backend:host:port` | nối backend khác mặc định `127.0.0.1:9600`, ví dụ `-backend:192.168.1.50:9600` |
| `-tls` | bật TLS khi nối backend (dùng chứng chỉ do CA công cộng cấp) |
| `-tlspin:<SHA256-hex>` | bật TLS và chỉ tin chứng chỉ có đúng vân tay này (chứng chỉ tự ký). Lấy pin từ `scripts/gen-tls-cert.sh` hoặc từ banner của cụm giả. Thường đi với `-backend:127.0.0.1:9643` |
| `-autojoin` | tự đăng nhập (kiểu khách qua `-device`) và vào phòng, không cần bấm UI |
| `-name:<tên>` `-room:<phòng>` `-device:<id>` | đi kèm `-autojoin`. Nakama cần id dài 10 đến 128 ký tự |
| `-batchmode -nographics -logFile <file>` | tham số chuẩn của Unity để chạy ẩn và ghi log (dùng cho test tự động) |
| `-bot` | nhân vật tự chạy theo vòng tròn và nhảy định kỳ (kiểm thử) |
| `-trace` | in vị trí nhân vật 2 giây một lần |
| `-host`, `-client`, `-pod` | chế độ cũ bỏ qua sảnh, vào thẳng scene `Game`: Host cục bộ, nối trực tiếp, hoặc chạy bản Unity làm pod |

Ví dụ nối cụm giả qua TLS:

```powershell
.\MyGame\Builds\MyGame.exe -backend:127.0.0.1:9643 -tlspin:C5B502A6036815A39E6E60AC21398651BFFB9AD4FF19BDD5C6397D9FF74C5167
```

(Thay bằng pin in ra khi bạn khởi động cụm giả/chạy `gen-tls-cert.sh`.)

Ví dụ hai client tự động (giống `test-p5`):

```powershell
.\MyGame\Builds\MyGame.exe -batchmode -nographics -logFile ana.log -autojoin -name:ana -device:dev-client-ana -room:arena:1
.\MyGame\Builds\MyGame.exe -batchmode -nographics -logFile bo.log  -autojoin -name:bo  -device:dev-client-bo  -room:arena:1
Start-Sleep 15
Select-String -Path ana.log,bo.log -Pattern "mine=True"
Stop-Process -Name MyGame      # the two hidden clients keep running until you stop them
```

Mỗi log phải có dòng `mine=True` (đã vào pod, có nhân vật của mình).

Điều khiển trong trận:

| Phím | Tác dụng |
|---|---|
| W A S D / mũi tên | di chuyển theo hướng camera |
| Space | nhảy |
| Giữ chuột phải + kéo, hoặc Q / E | xoay camera |
| Lăn chuột | zoom |
| Esc hoặc Tab | mở/đóng menu (bảng điểm, mời bạn, thoát phòng). HUD ẩn khi đang chơi để Space không bấm nhầm nút |

Luật chơi: 18 bục xếp xoắn ốc, mỗi bục cao hơn bục trước 1,4 m. Điểm = số bậc cao nhất đã đứng lên; kỷ lục cá nhân được lưu vào hồ sơ.

## Luồng hai scene <a href="#the-two-scene-flow" id="the-two-scene-flow"></a>

```
 Lobby.unity                                         Game.unity
 +--------------------------------------+            +--------------------------------------+
 | RoomJoiner (DontDestroyOnLoad)       |            | Network Manager + Launcher           |
 | LobbyScreen (UI Toolkit: Lobby.uxml) |  click a   | Match HUD (UI Toolkit: MatchHud.uxml)|
 |  login / register / recover          |  room      | PlayerCamera, floor, 18 platforms    |
 |  rooms, friends, account, online     | ---------> |                                      |
 +--------------------------------------+  ticket in +--------------------------------------+
                                          <---------
                                          leave room or lose connection
```

1. `RoomJoiner` (tồn tại xuyên suốt hai scene) giữ kết nối tới backend: đăng nhập, danh sách phòng, báo "còn online" mỗi 5 giây, bạn bè, bảng điểm.
2. Bấm phòng → `RoomJoiner.JoinRoom` xin ticket → `MatchSession.Begin(phòng, ticket)` → chỉ lúc này `SceneManager.LoadSceneAsync("Game")`.
3. `Launcher.Start()` trong `Game` lấy ticket ra (`MatchSession.TryTake`) và `ClientManager.StartConnection(address, port, ticket)` nối UDP vào gateway/pod.
4. Thoát phòng (nút, hoặc mất kết nối) → `MatchSession.ReturnToLobby` tải lại `Lobby`, vẫn đăng nhập.

Mã chính (đều trong `MyGame/Assets/Network/`): `RoomJoiner.cs`, `LobbyScreen.cs`, `MatchHudScreen.cs`, `MatchSession.cs`, `Launcher.cs`, `Player.cs`, `Player.Unity.cs`, `PlayerCamera.cs`, `BootRouter.cs`;
dùng chung với server: `Player.cs` (di chuyển và số bậc; phần chỉ Unity là `Player.Unity.cs`), `Models/Course.cs` (hình học bục + vật lý nhảy), `Generated/StateModels/MoveInput.cs` (đầu vào gửi lên server, do Unity Editor sinh từ các trường `[NetworkInput]` của `Player`).

## Chỉnh giao diện <a href="#editing-the-ui" id="editing-the-ui"></a>

Giao diện là asset UI Toolkit, không vẽ bằng code:

| File | Vai trò |
|---|---|
| `Assets/UI/Lobby.uxml`, `Lobby.uss` | bố cục và kiểu dáng sảnh |
| `Assets/UI/MatchHud.uxml`, `MatchHud.uss` | HUD trong trận |
| `Assets/UI/LobbyTheme.tss` | theme mặc định của UI Toolkit |
| `Assets/UI/LobbyPanelSettings.asset` | cài đặt panel (tự tạo) |

Mở `.uxml` bằng UI Builder (`Window → UI Toolkit → UI Builder`) hoặc sửa màu/kích thước trong `.uss`. Nếu đổi `name="..."` của phần tử thì phải đổi theo trong `LobbyScreen.cs`/`MatchHudScreen.cs` (chúng tìm phần tử theo tên).
Sau khi sửa, chạy Tools → Demo → Add Lobby UI nếu cần gắn lại UI vào scene.

## Sinh lại mã khi đổi model hoặc RPC <a href="#regenerating-code-after-changing-a-model-or-rpc" id="regenerating-code-after-changing-a-model-or-rpc"></a>

Dữ liệu trao đổi qua mạng (đăng nhập, phòng, bảng điểm... và `MoveInput`) được mô tả bằng các lớp C# có thuộc tính `[Network]`. Bạn tự viết tất cả các lớp này, trừ `MoveInput` do Unity Editor sinh từ các trường của `Player`. Công cụ `fomoxac`
đọc chúng và sinh mã mã hoá/giải mã (`Generated/*.cs`). Backend và Unity có hai cây mã sinh riêng cần khớp nhau:

| Cây | Model | Mã sinh | Cấu hình |
|---|---|---|---|
| Backend | `MyGame.Backend/MyGame.Backend/Models/*.cs` + `Services.cs` | `.../Generated/` | `fomoxa.toml` cùng thư mục |
| Unity (và server game) | `MyGame/Assets/Network/Models/**` + `Rpc/Services.cs` | `MyGame/Assets/Network/Generated/` | `Assets/FomoxaSettings.asset` (sinh ra `MyGame/fomoxa.toml`) |

Model/dịch vụ phía Unity là bản sao của backend (`Models/Backend/*.cs`, `Rpc/Services.cs`).

Quy trình thêm hoặc sửa một RPC/model (ví dụ thêm trường vào `RoomInfo`):

```bash
cd ~/fomoxa-infra-demo
FOMOXAC=$PWD/MyGame.Backend/tools/fomoxac/linux-x64/fomoxac
chmod +x "$FOMOXAC"

# 1) Edit the backend models and services (MyGame.Backend/MyGame.Backend/Models/*.cs, Services.cs), then generate the backend code
( cd MyGame.Backend/MyGame.Backend && "$FOMOXAC" generate )

# 2) Copy them to Unity
cp MyGame.Backend/MyGame.Backend/Models/{Players,Pods,Rooms,Social}.cs MyGame/Assets/Network/Models/Backend/
cp MyGame.Backend/MyGame.Backend/Services.cs MyGame/Assets/Network/Rpc/Services.cs

# 3) Generate the Unity and game server code
( cd MyGame && "$FOMOXAC" generate )

# 4) Check the committed generated code matches the models (CI runs this too)
( cd MyGame.Backend/MyGame.Backend && "$FOMOXAC" generate --check )
( cd MyGame && "$FOMOXAC" generate --check )
```

Trên Windows dùng `MyGame.Backend\tools\fomoxac\win-x64\fomoxac.exe generate`. Trong Unity cũng có menu Tools → Fomoxa → Generate (chạy cùng công cụ cho cây `MyGame`).

Ý nghĩa: `generate` ghi lại `*.cs` và `.fomoxa/schema.json`; `--check` chỉ so sánh và thoát mã khác 0 nếu mã sinh đã cũ (in `fomoxac: up to date` khi khớp).
Thêm trường hoặc model mới làm đổi "vân tay" giao thức → client, backend và pod phải được build lại cùng lúc (bản `MyGame.exe` cũ sẽ không bắt tay được với backend mới).

Kết quả mong đợi:

```
✓ RoomTicket.rpc unchanged
...
fomoxac: up to date
```

Lỗi thường gặp:

| Triệu chứng | Cách xử lý |
|---|---|
| `SchemaConflict` / `MessageId conflict` / client bị ngắt ngay khi kết nối | mã sinh cũ không khớp model: xoá `MyGame/Assets/Network/Generated/*.cs` rồi sinh lại (bước 3) |
| `CS0103: The name '...NetAdapter' does not exist` | chưa sinh mã hoặc Unity chưa biên dịch xong; sinh lại, đợi vòng xoay biên dịch hết |
| `FRPC003` khi biên dịch `Services.cs` | model RPC chưa có codec: phải sinh mã (bước 1/3) trước khi thêm `Services.cs` |
| Unity treo khi Generate | process `fomoxac` kẹt: tắt nó trong Task Manager, kiểm tra đường dẫn Models/Generated trong asset `Assets/FomoxaSettings.asset` (file `MyGame/fomoxa.toml` được sinh từ asset này, đừng sửa tay), chạy lại |
| Thấy hàng chục file `Generated/*.cs` đổi chỉ ở dòng `fomoxac-version`/`generated-at` | bình thường khi đổi phiên bản `fomoxac`; nội dung giao thức không đổi |

## Lỗi thường gặp khi chơi <a href="#common-problems-while-playing" id="common-problems-while-playing"></a>

| Triệu chứng | Nguyên nhân / cách xử lý |
|---|---|
| Đăng nhập báo "wrong name or password" | đúng tên nhưng sai mật khẩu, hoặc tên chưa đăng ký (dùng thẻ Đăng ký). 5 lần sai liên tiếp bị khoá tên đó 60 giây |
| "this name is already taken" | tên đã đăng ký (không phân biệt hoa thường). Đổi tên khác |
| Quên mật khẩu | thẻ Quên mật khẩu: tên + mã khôi phục + mật khẩu mới |
| Bấm phòng rồi chờ mãi ở "Đang ghép trận" | cụm thật (Nakama) cần 2 người cùng bấm một phòng, trong 15 giây. Dùng "Auto matchmaking" hoặc mở client thứ hai |
| "No game server runs version X" | client có `Application.version` khác phiên bản pod (`FOMOXA_VERSION` trong `fleet.yaml`, mặc định `1.0`). Project đang đặt `Player Settings → Version = 1.0` khớp `FOMOXA_VERSION=1.0`; nếu bạn đổi một bên thì đổi cả bên kia (cụm giả mặc định không kiểm phiên bản, trừ khi có `--strict-version`) |
| Client dừng với `PrefabMismatch` | client và game server build từ hai bản mã nguồn khác nhau: build lại cả hai từ cùng một commit. Sau khi Rebuild Scene làm đổi prefab `Player`, commit `FomoxaPrefabs.cs` và build lại cả game server |
| Vào được phòng nhưng không thấy người khác | prefab chưa đăng ký với `NetworkManager`: chạy Rebuild Scene (Bước 2) và kiểm tra không có lỗi `[Demo] prefab:` |
| Nhân vật đi nhưng không nhảy | Space bị UI nuốt: HUD phải ẩn khi đang chơi (Esc/Tab chỉ mở khi bạn muốn). Nếu vẫn lỗi, đảm bảo bản build mới nhất |
| Camera đứng yên/không thấy nhân vật | Console tìm dòng `[Camera] have not seen my character after 8 seconds` và `[Player] spawn on client ... mine=True` |
| Kết nối UDP mãi không vào được trong WSL2 + Windows | [07](troubleshooting.md#a-windows-client-cannot-reach-a-cluster-in-wsl2) |

## Checklist cuối <a href="#checklist" id="checklist"></a>

- [ ] Unity `6000.5.7f1` mở project, Package Manager thấy 2 package Fomoxa, Console không lỗi đỏ
- [ ] Build Settings có `Lobby` (0) rồi `Game` (1)
- [ ] Play từ `Lobby.unity`: đăng ký, lưu mã khôi phục, vào `arena:1`, scene `Game` tải sau khi có ticket
- [ ] Trong trận: WASD theo camera, Space nhảy, HUD ẩn, Esc/Tab mở menu có bảng điểm
- [ ] `Builds/MyGame.exe` tồn tại; hai client `-autojoin` cùng in `mine=True`
- [ ] `fomoxac generate --check` ở cả hai cây đều `up to date`

Tiếp theo: [05: Vận hành](operations/README.md).
