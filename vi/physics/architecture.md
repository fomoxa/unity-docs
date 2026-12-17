# Kiến trúc physics

Trang này mô tả các interface physics ở tầng 1 và component physics của Unity ở tầng 2. Code game thường chỉ cần [`NetworkBody`](physics-body.md), nên hãy đọc tiếp nếu muốn hiểu rollback hoạt động thế nào hoặc muốn dùng trực tiếp các interface.

## Các tầng <a href="#layers" id="layers"></a>

<figure><img src="../.gitbook/assets/diagrams/physics-stack.svg" alt="Tám tầng từ trên xuống. Code game, với apply, capture, restore và OnTick. API physics kiểu Unity: NetworkBody, NetworkBody2D và NetworkRayHit, thuộc tầng 2, Fomoxa.Unity. API physics của Fomoxa: PhysicsBody, PhysicsBody2D và PhysicsHistory. IPhysicsSimulation: Step, CreateSnapshot, Save và Load. IPhysicsWorld và IPhysicsWorld2D: body, lực và truy vấn. Ba tầng này là tầng 1, trong Fomoxa.Networking. Component physics, NetworkPhysics và RigidbodyPhysics, và hiện thực world, UnityPhysicsWorld và UnityPhysicsWorld2D, cũng là tầng 2. Dưới cùng là Unity với PhysicsScene và PhysicsScene2D. Tầng 1 không tham chiếu Unity, nên vector của nó là kiểu System.Numerics. NetworkBody đổi chúng sang kiểu Unity cho code game."><figcaption><p>Các tầng physics và assembly chứa chúng.</p></figcaption></figure>

Tầng 1 không tham chiếu Unity, nên vector của nó là các type `System.Numerics`, và các world của Unity ánh xạ chúng sang physics của Unity. Tầng 2 đặt type của Unity lên trên cho code game: `NetworkBody`, `NetworkBody2D` và state của chúng, `NetworkRayHit` và `NetworkRayHit2D`, `NetworkShapes`, và các extension method truy vấn trong `NetworkPhysicsQueries`. Chúng đổi từng giá trị rồi gọi tầng 1.

## Quy tắc của một world <a href="#the-rule-of-a-world" id="the-rule-of-a-world"></a>

<figure><img src="../.gitbook/assets/diagrams/world-rule.svg" alt="Một world, tức một PhysicsScene, có một state được lưu và load nguyên khối, một owner là manager đầu tiên step nó, và một Step mỗi tick, thêm chỉ khi replay. Vì vậy rollback hoạt động theo world và theo nhóm world, không bao giờ theo từng object."><figcaption><p>Quy tắc mà mọi physics backend tuân theo.</p></figcaption></figure>

World là một simulation state của physics engine. Với `RigidbodyPhysics`, đó là một `PhysicsScene` hoặc một `PhysicsScene2D`, dùng chung bởi mọi scene Unity sử dụng nó. Một `NetworkManager` sở hữu việc step một world, và không manager nào khác trong tiến trình step world đó.

Chỉ chế độ physics của lần load quyết định body của một scene vào world nào. Bản network scene load với `ScenePhysics.Own` nhận `LocalPhysicsMode.Physics3D | LocalPhysicsMode.Physics2D` nên có world riêng; mọi scene khác vào world mặc định. Observer rule và nhóm chỉ lọc peer nào nhận một object, còn các object nằm trong một world vẫn va chạm với nhau dù thuộc nhóm nào. Khi Simulate Physics tắt, Unity step world mặc định còn `NetworkManager` step world của các bản `Own` nó đã load, như trang [network scene](../objects/scenes.md#physics-of-an-instance) mô tả.

Chủ sở hữu step world mỗi tick một lần. Một lần replay step lại world, nhưng chỉ sau khi đã load một state cũ hơn. Do đó rollback làm việc theo world và theo nhóm world, không bao giờ theo object, như mô tả ở mục [rollback group](../prediction/rollback.md#rollback-groups).

## IPhysicsSimulation <a href="#iphysicssimulation" id="iphysicssimulation"></a>

`IPhysicsSimulation` là phần của một world mà vòng lặp tick và rollback cần:

| Member | Ý nghĩa |
|---|---|
| `Backend` | `PhysicsBackend` của world |
| `Step(float seconds)` | Cho world tiến một bước |
| `CreateSnapshot()` | Tạo một snapshot rỗng cho backend này |
| `Save(PhysicsSnapshot into)` | Ghi state hiện tại vào một snapshot |
| `Load(PhysicsSnapshot from)` | Khôi phục một state đã lưu |

Snapshot không biết nó thuộc tick nào; `PhysicsHistory` theo dõi điều đó.

## IPhysicsWorld và IPhysicsWorld2D <a href="#iphysicsworld-and-iphysicsworld2d" id="iphysicsworld-and-iphysicsworld2d"></a>

Cả hai interface đều kế thừa `IPhysicsSimulation`. Chúng tách riêng vì state khác nhau: góc xoay 3D là quaternion, còn góc xoay 2D là một góc.

| Member | 3D | 2D |
|---|---|---|
| Tạo body | `CreateBody(in BodyDesc)` | `CreateBody(in BodyDesc2D)` |
| Gỡ, kiểm tra | `RemoveBody(BodyHandle)`, `Contains(BodyHandle)` | như trên |
| Đọc | `GetBody` trả về `BodyState`, `GetKind`, `GetMass` | `GetBody` trả về `BodyState2D`, `GetKind`, `GetMass` |
| Ghi | `SetBody(BodyHandle, in BodyState)`, `SetKind(BodyHandle, BodyKind)` | `SetBody(BodyHandle, in BodyState2D)`, `SetKind(BodyHandle, BodyKind)` |
| Loại khỏi snapshot | `SetRewindable(BodyHandle, bool)` | như trên |
| Lực | `AddForce`, `AddImpulse`, `AddTorque`, `AddTorqueImpulse`, `AddForceAtPoint`, `AddImpulseAtPoint` với `Vector3` | với `Vector2`, và mô-men kiểu `float` |
| Truy vấn | `Raycast`, `ShapeCast` và `Overlap` với `QueryFilter` | như vậy, với `RayHit2D` |
| Điểm tiếp xúc | `GetContactPoints(body, other, filter, List<ContactPointInfo>)` | với `ContactPointInfo2D` |

Các interface dùng một tập nhỏ type dữ liệu. `BodyHandle` là một id mờ có `IsValid` là false với giá trị mặc định. `BodyKind` là một trong `Dynamic`, `Kinematic` và `Static`. Các hình dạng là `BodyShape` (`Box`, `Sphere`, `Capsule`, `ConvexHull`, `TriangleMesh`) và `BodyShape2D` (`Box`, `Circle`, `Capsule`, `ConvexPolygon`, `Polyline`). Một `ColliderDesc` hoặc `ColliderDesc2D` đặt một hình dạng kèm `ColliderMaterial`, layer và cờ trigger, còn `BodyDesc` và `BodyDesc2D` mô tả một body mới theo loại, các collider, vị trí, góc xoay, khối lượng và một `BodyMotion` hoặc `BodyMotion2D` (khóa trục, trọng lực, damping, va chạm liên tục). Các type còn lại là `BodyState` và `BodyState2D`, `RayHit` và `RayHit2D` (kèm chỉ số của collider bị trúng trong body), `QueryFilter`, cùng `ContactPointInfo` và `ContactPointInfo2D`. [Truy vấn physics](queries.md) mô tả các quy tắc mà mọi backend theo cho truy vấn và điểm tiếp xúc. [Tham chiếu physics API](../reference/physics.md) liệt kê member của chúng.

`PhysicsBody` và `PhysicsBody2D` bọc một world và một handle, nên code không phải làm việc với handle. `NetworkBody` và `NetworkBody2D` bọc chúng thêm một lần với type của Unity, và property `Core` của chúng trả body tầng 1.

## PhysicsHistory <a href="#physicshistory" id="physicshistory"></a>

`PhysicsHistory(world, capacity)` giữ snapshot của một world trong một vòng tròn `capacity` tick:

| Member | Ý nghĩa |
|---|---|
| `Save(uint tick)` | Lưu state hiện tại của world cho một tick, dùng lại snapshot của ô đó |
| `Has(uint tick)` | Tick vẫn còn trong vòng tròn |
| `Load(uint tick)` | Khôi phục tick; trả về false khi tick không còn trong vòng tròn |
| `Clear()` | Quên mọi tick |
| `Capacity` | Kích thước vòng tròn |

Client giữ một history cho mỗi world được dự đoán, với Prediction History làm capacity.

## NetworkPhysics <a href="#networkphysics" id="networkphysics"></a>

`NetworkPhysics` là component trừu tượng mà field Physics của `NetworkManager` giữ, và `RigidbodyPhysics` là component package cung cấp. Manager hỏi nó những world nào cần step, một object thuộc world nào, body của một `NetworkObject` và history của một world. `WorldsOf(Scene, List<IPhysicsSimulation>)` trả về các world của một scene, còn các member `AddStatic` và `AddBody` mô tả trong [tổng quan physics](overview.md#geometry-and-bodies-added-at-runtime) thêm geometry và body lúc chạy.

## Các world của Unity <a href="#the-unity-worlds" id="the-unity-worlds"></a>

`UnityPhysicsWorld` và `UnityPhysicsWorld2D` hiện thực các interface trên một physics scene của Unity. `RigidbodyPhysics` tạo chúng cho các scene nó step, và bạn cũng có thể tự tạo một world từ một `Scene` để dùng các interface bên ngoài vòng lặp network, ví dụ trong test.

| Hành vi | 3D | 2D |
|---|---|---|
| `Step` | `PhysicsScene.Simulate(seconds)` | `PhysicsScene2D.Simulate(seconds)` |
| Nội dung snapshot | Mọi `Rigidbody` dynamic không bị loại: vị trí, góc xoay, vận tốc, vận tốc góc, trạng thái ngủ | Như vậy với `Rigidbody2D` |
| `Register(rigidbody)` | Trả về handle của một `Rigidbody` có sẵn | Như vậy với `Rigidbody2D` |
| `CreateBody` | Tạo một GameObject tên `FomoxaBody` có các collider và một `Rigidbody` trong scene đầu tiên đã load của world, và áp các thiết lập chuyển động của body; `Static` tạo body kinematic | Tạo `FomoxaBody2D` có các collider và một `Rigidbody2D`; `Static` tạo body kinematic |
| Đơn vị | Vận tốc góc tính bằng radian mỗi giây | Góc xoay tính bằng radian, vận tốc góc tính bằng radian mỗi giây |

Dữ liệu contact không thuộc snapshot, khiến replay chỉ là gần đúng. Proxy được loại khỏi snapshot bằng `SetRewindable(handle, false)`.

Để biết package dùng các interface này ra sao, xem [tổng quan physics](overview.md). [Tham chiếu physics API](../reference/physics.md) liệt kê mọi member, và [kiến trúc](../concepts/architecture.md) mô tả tổng thể các tầng.
