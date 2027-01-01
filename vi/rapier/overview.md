# Rapier physics

`com.fomoxa.networking.rapier` là một physics backend xây trên [Rapier](https://rapier.rs). Nó thay `RigidbodyPhysics` trên `NetworkManager`, để network object được mô phỏng trong các world của Rapier thay cho PhysX và Box2D của Unity. Đây là một package riêng trong repository [networking-rapier](https://github.com/fomoxa/networking-rapier), và game đã hài lòng với physics của Unity thì không cần nó.

| | |
|---|---|
| Package | `com.fomoxa.networking.rapier` 0.7.11 |
| Yêu cầu | `com.fomoxa.networking` 0.15.0 hoặc một bản vá 0.15 sau nó |
| Unity | 6000.3 trở lên |
| Nền tảng | Windows x64 và arm64, Linux x64 và arm64, macOS, Android `arm64-v8a` và `armeabi-v7a`, iOS, Web; xem [cài đặt](setup.md#platforms) |
| Rapier | `rapier3d` và `rapier2d` 0.36.0, build với `enhanced-determinism` |
| Giấy phép | Apache-2.0; Rapier và các crate được link khác liệt kê trong `Third Party Notices.md` |

## Khi nào nên dùng <a href="#when-to-use-it" id="when-to-use-it"></a>

Rollback với `RigidbodyPhysics` chỉ gần đúng. PhysX và Box2D không lưu được dữ liệu contact, nên một lần replay bắt đầu từ tick đã lưu có thể lệch khỏi lần chạy đầu, và client phải sửa lần nữa. [Rollback với physics](../prediction/rollback.md) mô tả chi tiết điều này.

Snapshot của Rapier giữ cả world, kể cả contact, nên replay sau `Load` cho ra đúng các tick như lần chạy đầu. Rapier được ghim một phiên bản và build với `enhanced-determinism`, và cùng các bước cho cùng một state trên mọi nền tảng đã được kiểm, dưới Mono, IL2CPP và .NET. Nhờ đó có hai điều:

- Việc sửa chỉ xảy ra khi input hoặc state của server thật sự khác với prediction của client.
- Một [server console](../console-server/overview.md) chạy không cần Unity có thể mô phỏng cùng physics với client Unity, vì cả hai dựng world từ cùng scene file và cùng mô tả body.

Rapier còn báo body nào vừa di chuyển ở mỗi bước. Server chỉ đọc transform của một network object khi nó đổi, nên object đứng yên không tốn lần đọc transform nào của server. Với `RigidbodyPhysics`, mọi `NetworkTransform` được đọc sau mỗi tick, như mô tả ở [NetworkTransform](../synchronization/transform.md#server-behavior).

## Nó nằm ở đâu <a href="#how-it-fits-in" id="how-it-fits-in"></a>

<figure><img src="../.gitbook/assets/diagrams/rapier-stack.svg" alt="Trong client hoặc server Unity, code game với apply, capture, restore và OnTick dùng NetworkBody và NetworkBody2D, không đổi, và chúng dùng RapierPhysics, một world mỗi bản scene và mỗi chiều. Trong console server không có Unity, chương trình server của bạn với các class NetworkBehaviour dùng chung và cùng model dùng RapierScenes, dựng cùng các world từ cùng scene file. Cả hai nằm trên thư viện native fomoxa_rapier, build từ rapier3d và rapier2d 0.36.0 với enhanced-determinism. Snapshot chứa toàn bộ world Rapier, kể cả contact, nên replay cho ra đúng các tick như lần chạy đầu."><figcaption><p>Code game giữ nguyên; chỉ các tầng bên dưới NetworkBody thay đổi.</p></figcaption></figure>

Code game vẫn dùng `NetworkBody` và `NetworkBody2D`, model input và reconcile, và các component contact. Phần thay đổi nằm bên dưới:

| | `RigidbodyPhysics` | `RapierPhysics` |
|---|---|---|
| Engine | PhysX và Box2D, qua Unity | Rapier, qua một thư viện native |
| World | Một cho mỗi physics scene của Unity | Một cho mỗi network scene và mỗi chiều |
| Geometry tĩnh | Các collider trong scene Unity | Scene file của network scene, cộng các nhóm thêm lúc chạy |
| Snapshot | Chỉ body dynamic, không có contact | Cả world, kể cả contact |
| `Rigidbody` và `Rigidbody2D` | Unity mô phỏng | Chuyển thành kinematic; Rapier ghi tư thế ngược lại vào `Transform` sau mỗi tick |
| Transform server đọc | Mọi `NetworkTransform`, sau mỗi tick | `NetworkTransform` trên object có body chỉ khi nó đổi, trừ khi bật Sync Scale |
| Bật mô phỏng | Khi tick Simulate Physics | Luôn luôn |
| Server console | Không làm được | Cùng world qua `RapierScenes` |

Server và mọi client phải dùng cùng backend. Client có backend khác với server sẽ dừng với `StopReason.PhysicsBackendMismatch`.

## Phần được hỗ trợ <a href="#what-it-supports" id="what-it-supports"></a>

| Phần | Trang |
|---|---|
| Body và collider, nhiều body cho một network object, va chạm liên tục | [Body và collider](bodies.md) |
| Tia, shape cast, overlap, điểm tiếp xúc, lực và mô-men | [Truy vấn physics](../physics/queries.md) và [NetworkBody](../physics/physics-body.md), cùng API với `RigidbodyPhysics` |
| Component contact | [Contact event](contacts.md) |
| Component joint của Unity gồm cả `ConfigurableJoint`, joint gãy được, joint của prefab ở console và joint tạo từ code | [Joint](joints.md) |
| Di chuyển nhân vật kinematic dọc tường, bậc và dốc | [Character controller](character-controller.md) |
| Năm effector 2D của Unity | [Effector](effectors.md) |
| Rewind body cho phép thử trúng, với một pose chỉ truy vấn thấy | [Lag compensation](../physics/lag-compensation.md) |

## Giới hạn <a href="#limitations" id="limitations"></a>

- Không hỗ trợ `CharacterController`, `WheelCollider`, `WheelJoint2D`, `RelativeJoint2D`, `TargetJoint2D` và `FrictionJoint2D`; 3D không có effector vì Unity không có component effector 3D.
- Network object nằm dưới một network object khác giữ body riêng: collider của nó không được gộp vào body của cha như `RigidbodyPhysics` gộp (xem [object cha và object lồng nhau](../objects/parenting.md#physics)).
- Thư viện Web không chạy được khi bật Enable C/C++ Native Multithreading.
- Player trên Linux, macOS và iOS chưa được chạy với phép kiểm hash mà player Windows, Web và Android đã qua. Xem [tính tất định](determinism.md#checked-platforms).

Tiếp tục với [cài đặt](setup.md). [Tính tất định](determinism.md) nêu những gì code game phải làm để mô phỏng giống nhau trên mọi máy.
