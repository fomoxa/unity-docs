# Cài đặt

Trang này thêm package vào một project Unity và thiết lập việc sinh code. Khi xong, project biên dịch được cùng code sinh ra và sẵn sàng cho [tutorial](tutorial/README.md).

## Yêu cầu <a href="#requirements" id="requirements"></a>

- Unity 6000.3 (Unity 6.3 LTS) trở lên. Package đã được kiểm trên Windows với 6000.3.31f1, 6000.5.7f1 và bản beta 7000.0.0b2 của Unity 7.
- Editor Windows x64, Linux x64 hoặc macOS. Trình sinh code `fomoxac` đi kèm cho cả ba. Trên macOS, đó là một binary cho cả Apple silicon và Intel, cần macOS 11 trở lên.

Package phụ thuộc vào các module có sẵn Physics, Physics 2D và Animation. Package khai báo chúng là dependency, nên Package Manager tự bật chúng.

Unity 6 chạy script trên Mono, và package lách ba chỗ thiếu của Mono. `AesGcm` không chạy được trên Mono, nên [UDP mã hóa](../connections/transports/encrypted-udp.md) dùng BouncyCastle, thư viện đi kèm package. `X509Chain` của Mono không có kho chứng chỉ gốc, nên [TLS phía client](../connections/transports/tls.md) kiểm chứng chỉ bằng BouncyCastle với bộ gốc riêng của package. Trên Windows, `Socket.Send` trên socket không chặn lại chặn khi bộ đệm gửi đầy, nên mỗi lần gửi qua TCP và WebSocket đều kiểm trước xem socket còn nhận thêm được không. Unity 7 chuyển script từ Mono sang CoreCLR. UDP mã hóa vẫn dùng BouncyCastle ở đó, vì `AesGcm` không chạy được trong bản build WebGL của Unity 7. Một phiên bản sau của package sẽ kiểm chứng chỉ trên CoreCLR bằng `X509Chain` của .NET, còn phép kiểm trước mỗi lần gửi giữ lại cho tới khi package bỏ Unity 6.

## Thêm package <a href="#add-the-package" id="add-the-package"></a>

### Từ Git URL <a href="#from-a-git-url" id="from-a-git-url"></a>

1. Trong Unity, mở **Window > Package Manager**.
2. Bấm nút **+** và chọn **Install package from git URL**.
3. Nhập URL rồi bấm **Install**:

```
https://github.com/fomoxa/com.fomoxa.networking.git
```

Để ghim một phiên bản, thêm branch, tag hoặc commit sau dấu `#`, ví dụ `https://github.com/fomoxa/com.fomoxa.networking.git#<tag>`.

### Từ thư mục cục bộ <a href="#from-a-local-folder" id="from-a-local-folder"></a>

Để làm việc với một bản copy cục bộ, chọn **Install package from disk** trong cùng menu và chọn file `package.json` của package. Package Manager sẽ thêm một mục `file:` vào `Packages/manifest.json`. Bạn cũng có thể tự viết mục đó. Một đường dẫn tương đối với thư mục `Packages` của project chạy được trên mọi máy có cùng cấu trúc thư mục:

```json
"com.fomoxa.networking": "file:../../com.fomoxa.networking"
```

## Tạo settings asset <a href="#create-the-settings-asset" id="create-the-settings-asset"></a>

Package cần biết model của bạn nằm ở đâu và code sinh ra được ghi vào đâu. Cả hai thư mục được đặt trong một asset `FomoxaSettings`.

Chọn **Tools > Fomoxa > Setup**. Cửa sổ đề xuất `Assets/Network/Models` và `Assets/Network/Generated`, hai thư mục mà tutorial dùng. Bấm **Setup**. Nút này tạo hai thư mục, một file `.gitkeep` trống trong thư mục model và `Assets/FomoxaSettings.asset` mang hai đường dẫn, rồi chạy sinh code một lần. Sau đó cửa sổ hiện đường dẫn của settings asset, và **Setup** tắt khi project đã có settings asset.

<figure><img src="../.gitbook/assets/screenshots/setup-window-install.png" alt="Cửa sổ Fomoxa Setup trong một project mới. Cửa sổ báo project chưa có asset FomoxaSettings. Models Folder là Assets/Network/Models, Generated Folder là Assets/Network/Generated, và nút Setup bên dưới đang bật." width="460"><figcaption><p>Cửa sổ setup trước khi bấm.</p></figcaption></figure>

Muốn dùng thư mục khác thì sửa hai đường dẫn trước khi bấm **Setup**. Muốn đổi về sau thì chọn asset và sửa các field của nó trong Inspector.

<figure><img src="../.gitbook/assets/screenshots/fomoxa-settings-inspector.png" alt="Inspector của một asset FomoxaSettings với Models Folder là Assets/Network/Models và Generated Folder là Assets/Network/Generated." width="460"><figcaption><p>Settings asset dùng trong tutorial.</p></figcaption></figure>

| Field | Cửa sổ đề xuất | Ý nghĩa |
|---|---|---|
| Models Folder | `Assets/Network/Models` | Thư mục `fomoxac` đọc model của bạn |
| Generated Folder | `Assets/Network/Generated` | Thư mục package ghi codec, adapter và các danh sách |

Giữ đúng một asset `FomoxaSettings` trong project. Nếu có hai, package log `more than one FomoxaSettings asset exists; keep exactly one` và không sinh gì.

Hãy commit file `.gitkeep`. `fomoxac` dừng khi thiếu thư mục model, còn Git không giữ thư mục trống. Unity bỏ qua các file có tên bắt đầu bằng dấu chấm.

## Sample Quickstart <a href="#the-quickstart-sample" id="the-quickstart-sample"></a>

Package có một sample, Quickstart: game mà [tutorial](tutorial/README.md) dựng, kèm một `NetworkStatsDisplay` ở góc trên bên phải hiện kết nối, tick và lưu lượng. Sample không mang settings asset và code sinh ra, nên hãy tạo settings asset trước.

1. Mở **Window > Package Manager**, chọn Fomoxa Networking, mở **Samples** và bấm **Import** cạnh Quickstart. Unity chép sample vào `Assets/Samples`, và package sinh code cho script player của nó.
2. Mở `Scenes/Game.unity` của sample và thêm nó vào **Scene List** trong **File > Build Profiles**.
3. Trong **Tools > Fomoxa > Setup**, bấm **Assign generated lists to the open scene**, rồi lưu scene.
4. Vào Play Mode và bấm **Host**. Cho capsule đi bằng phím mũi tên và bấm **Jump**.

Người chơi thứ hai cần một bản build player, như [phần 3 của tutorial](tutorial/clients.md#3-add-a-second-client). Script player đọc phím bằng Input Manager, nên **Active Input Handling** trong **Project Settings > Player > Other Settings** phải là **Input Manager (Old)** hoặc **Both**.

Sample dùng cùng tên class và tên model với tutorial: `MyGame.Network.Player`, `MyGame.Network.Launcher`, `PlayerStats`, `PlayerInput` và `PlayerJump`. Trong project đã có script của tutorial, Unity báo class bị trùng và package báo model bị trùng, nên hãy xoá `Player.cs` và `Launcher.cs` của tutorial trước khi import sample.

## Việc sinh code diễn ra thế nào <a href="#how-code-generation-works" id="how-code-generation-works"></a>

Package sinh code sau mỗi lần biên dịch script. Bạn cũng có thể chạy nó bằng **Tools > Fomoxa > Generate**.

<figure><img src="../.gitbook/assets/diagrams/code-generation.svg" alt="Model của bạn, system model của package, RPC model, state model và message model của các method message và method xác thực đi vào fomoxac. fomoxac ghi codec, NetSchema.cs, Handshake.cs và Runtime.cs. Sau đó package ghi codec cho type của Unity, adapter, FomoxaAdapters.cs và FomoxaUnityRegistration.cs. Bước prefab và bước scene ghi danh sách prefab và danh sách scene. Khi khởi động, FomoxaUnityRegistration điền FomoxaRegistry.Default, và NetworkManager đọc registry đó trong Awake."><figcaption><p>Một lần sinh code đọc gì, ghi gì, và kết quả đến được NetworkManager như thế nào.</p></figcaption></figure>

Một lần sinh code đi qua các bước sau:

1. Package copy các model của chính nó, như message spawn và message transform, vào `FomoxaSystemModels/` ở thư mục gốc của project, để model của bạn và model của package tạo thành một schema chung.
2. Với mỗi RPC, package viết một model vào `RpcModels/` trong Generated Folder, với mỗi behaviour có field state hoặc field input, package viết model của chúng vào `StateModels/`, và với mỗi message khai báo trên một `NetworkMessageBehaviour` hoặc một `NetworkAuthenticator`, package viết một model vào `MessageModels/`. Với mỗi class `[NetworkData]` trong Models Folder, package viết một model tường minh vào `FomoxaDataModels/` ở gốc project.
3. Package viết `fomoxa.toml` từ settings asset và chạy `fomoxac`. `fomoxac` viết codec cho mọi model, `NetSchema.cs` chứa message id và fingerprint, `Handshake.cs` và `Runtime.cs`.
4. Package viết codec cho các type của Unity mà model của bạn dùng, như `Vector3`, vào `UnityCodecs/`. Thư mục này chỉ xuất hiện khi có model dùng type của Unity. Codec của các enum trong class dữ liệu cũng được viết như vậy vào `EnumCodecs/`.
5. Package viết một adapter cho mỗi codec, `FomoxaAdapters.cs` để đăng ký các adapter đó, và `FomoxaUnityRegistration.cs` để chạy việc đăng ký khi Play Mode hoặc bản build khởi động.

Danh sách prefab và danh sách scene đến từ hai bước riêng, chạy khi bạn lưu một prefab, sửa một scene hoặc danh sách scene trong Build Profiles, và trước mỗi lần build player. [Tutorial](tutorial/project-setup.md#3-make-the-player-prefab) cho thấy lúc nào chúng cần đến. [Tích hợp Editor](../advanced/editor-integration.md) mô tả từng bước và từng file sinh ra.

Bạn không bao giờ tự gọi việc đăng ký. Khi Play Mode hoặc bản build khởi động, `FomoxaUnityRegistration` đăng ký schema và codec vào `FomoxaRegistry.Default`, và mọi `NetworkManager` đọc chúng từ đó trong `Awake`.

## File cần commit <a href="#files-to-commit" id="files-to-commit"></a>

| Đường dẫn | Nội dung |
|---|---|
| `fomoxa.toml` | Cấu hình của `fomoxac`, viết từ settings asset. Hãy sửa asset, không sửa file này. |
| `FomoxaSystemModels/` | Các model của chính package. Thư mục nằm ngoài `Assets` nên Unity không biên dịch nó. |
| `FomoxaDataModels/` | Một model tường minh cho mỗi class `[NetworkData]`, cũng nằm ngoài `Assets`. Thư mục chỉ xuất hiện khi project có class như vậy. |
| `.fomoxa/` | Các file schema do `fomoxac` viết, như `schema.json`. |
| Generated Folder | Mọi thứ ở trên, cộng với danh sách prefab, danh sách scene, các hằng số của chúng và một scene file cho mỗi network scene. |

Commit tất cả, để một bản clone mới biên dịch được trước khi trình sinh code chạy.

## Kiểm tra kết quả <a href="#check-the-result" id="check-the-result"></a>

Sau khi Unity biên dịch xong:

- Console không có lỗi nào bắt đầu bằng `[Fomoxa]`.
- Generated Folder có `NetSchema.cs`, `FomoxaAdapters.cs`, `FomoxaUnityRegistration.cs` và các adapter như `MessageBundleNetAdapter.cs`.

Mỗi khi schema thay đổi, ví dụ sau khi bạn thêm một model, package log một cảnh báo `[Fomoxa]` liệt kê từng thay đổi, như `+ new message`, kèm việc thay đổi đó có tương thích với các bản build trước hay không. Cảnh báo này là bình thường, không phải lỗi.

Nếu sinh code thất bại, xem [xử lý sự cố](troubleshooting.md#code-generation-fails).

Code sinh ra nằm trong một namespace đặt theo tên thư mục cuối của đường dẫn Generated Folder. Với `Assets/Network/Generated`, namespace là `Generated`, vì vậy các ví dụ trong tài liệu này đều bắt đầu bằng `using Generated;`.

Tiếp tục với [tutorial](tutorial/README.md).
