# Server console

Server console là một chương trình .NET chạy server của game mà không cần Unity Engine. Client Unity kết nối tới nó như kết nối tới một server Unity: cùng transport, cùng handshake và cùng message. Máy chủ chỉ cần .NET runtime, và tiến trình server không mang theo gì của player Unity.

Bạn viết logic server một lần, dưới dạng class `NetworkBehaviour`, rồi biên dịch cùng các file đó trong project Unity và trong project console. Package có hai bản cài của các class mà những file này dùng, gồm `NetworkBehaviour`, `NetworkObject`, `NetworkManager` và các component dựng sẵn: trong Unity chúng là component trên GameObject, còn trong project console chúng chạy trên Core của package, phần không phụ thuộc engine. Tập kiểu này là API server. Nó dùng `System.Numerics` cho vector và phép quay, có tên và quy tắc riêng, nên class dùng chung không gọi `transform`, `Rigidbody2D` hay `Debug.Log`.

API server có những gì một server game cần: tư thế và cây của network object, spawn, RPC, state, input, physics qua [Rapier](../rapier/overview.md), tham số animator và dòng thời gian animation, hẹn giờ, số ngẫu nhiên và log. Code vẽ, phát âm thanh hay đọc input nằm ở file thứ hai của cùng class `partial`, và chỉ Unity biên dịch file đó.

Hãy chọn server console khi logic của server viết được bằng API server và một tiến trình server nhỏ hơn, khởi động nhanh hơn đáng với công sức đó. Nếu không, hãy chạy server như một player Unity, như mô tả trong [dedicated server](../deploy/dedicated-server.md); khi đó code server dùng được mọi API của Unity.

## Nó gồm những gì <a href="#what-it-is-made-of" id="what-it-is-made-of"></a>

<figure><img src="../.gitbook/assets/diagrams/console-stack.svg" alt="Năm tầng. Chương trình server của bạn: Main, ServerRunner và phần đăng ký prefab, trong Server~. Code game dùng chung: các class NetworkBehaviour mà project Unity cũng biên dịch, trong Assets. API server bản console: ServerRunner, NetworkManager, NetworkObject, NetworkBehaviour, dạng source trong com.fomoxa.networking/Standalone~. Core, Fomoxa.Networking, dạng source trong Runtime/Core. Các thư viện Fomoxa.Net và Fomoxa.Attributes trong Runtime/Plugins. Project Unity vẫn là nguồn của model, prefab id, fingerprint và scene file."><figcaption><p>Server console biên dịch các class dùng chung và code sinh ra của project Unity với bản console của API server.</p></figcaption></figure>

Package đóng gói bản console dưới dạng mã nguồn trong `Standalone~`, một thư mục Unity không import. Một file project trong thư mục đó dựng nó cùng Core thành assembly tên `Fomoxa.Networking`, và project console của bạn tham chiếu assembly này qua `Fomoxa.Networking.Console.props`. Project của bạn biên dịch các class dùng chung, code sinh ra của project Unity và `Program.cs` của riêng nó. Project Unity vẫn là nguồn của model, prefab id, fingerprint và scene file.

| Trong Unity | Trong server console |
|---|---|
| `NetworkManager` trong scene | `ServerRunner.NetworkManager`, do một [`ServerRunner`](runtime.md#the-program) tạo từ `ServerRunnerOptions` |
| Prefab có `NetworkObject` | Một prefab id đăng ký bằng [`PrefabRegistry.Register`](runtime.md#prefabs) cùng một hàm tạo các behaviour của nó |
| Các trường của `NetworkObject` trong Inspector | `PrefabOptions` |
| Component `NetworkBehaviour` | Cùng class đó, biên dịch từ cùng file |
| `NetworkTransform`, `NetworkAnimator`, `ObserverRange` với giá trị trong Inspector | Cùng các class đó, tạo bằng tham số của hàm dựng |
| Scene object | Scene file do Editor xuất, cùng một factory cho mỗi kiểu behaviour, đăng ký bằng [`RegisterSceneBehaviour`](runtime.md#scene-objects-and-boot-scenes) |
| `RigidbodyPhysics` | Không có physics của Unity. [Rapier](physics.md) chạy physics, và client dùng `RapierPhysics` |
| `Debug.Log` | `NetworkManager.Log`, ghi ra standard output hoặc vào file truyền bằng `-logFile` |

## Yêu cầu <a href="#requirements" id="requirements"></a>

- .NET 10 SDK, hoặc SDK mới hơn kèm runtime .NET 10.
- Một project Unity có `com.fomoxa.networking`, đã sinh code và xuất [scene file](../advanced/editor-integration.md#scene-files). Editor ghi `FomoxaStamp.cs` vào thư mục code sinh ra khi xuất scene file; thiếu file này thì project console không build được.
- Một bản `com.fomoxa.networking` trên đĩa, cùng phiên bản với project Unity, ví dụ bản clone repo Git của nó ở tag phát hành. Bản console được build vào `Build~` bên trong thư mục đó, nên thư mục phải ghi được.
- C# 9. Core và API server được viết cho phiên bản C# mà Unity biên dịch, nên project console dùng `LangVersion` 9.0.
- Với physics: package `com.fomoxa.networking.rapier` trên đĩa, ở phiên bản khớp với project Unity.

## Giới hạn <a href="#limitations" id="limitations"></a>

- Bản console của API server chỉ chạy server. Nó không có client và không có host mode.
- Class dùng chung chỉ biên dịch được trong project console khi nó chỉ dùng API server, .NET và code của bạn. Mọi thứ khác nằm ở file mà chỉ Unity biên dịch, như mô tả trong [viết server](runtime.md#shared-classes).
- Project console liệt kê behaviour của từng prefab bằng code. Không có gì so danh sách đó với prefab: behaviour sai thứ tự nhận nhầm message của nhau mà không báo lỗi, như mô tả trong [prefab](runtime.md#prefabs).
- Project console khai báo [body](physics.md#bodies-of-prefabs) của từng prefab và [joint](../rapier/joints.md#joints-of-prefabs-on-a-console-server) của nó bằng code. Lúc spawn không có gì kiểm chúng với prefab; một test Editor so chúng bằng `BodyDescriptions.Compare` và `JointDescriptions.Compare`.
- `NetworkAnimator` ở console lưu và gửi tham số, tốc độ và trọng số layer, và chạy [dòng thời gian animation](../synchronization/animation-timeline.md) chứa các state và event mà luật chơi dựa vào. Nó không có animation controller và không có [root motion](converting.md#root-motion). Không có gì so dòng thời gian với controller lúc chạy; một test Editor so chúng bằng `AnimatorDescriptions.Compare`.
- `NetworkHitboxes` chỉ có trong Unity. Ở console, các body của một object có lag compensation là hitbox của nó.
- API server không cam kết cho cùng kết quả với các hàm Unity mà nó thay. Trang [tham chiếu](reference.md#fomoxamath) ghi công thức của từng hàm toán học.

Tiếp tục với [project](project.md).
