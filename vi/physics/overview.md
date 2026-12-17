# Tổng quan physics

Package có thể chạy physics 3D và 2D của Unity theo tick của network. Khi bật mô phỏng physics, `NetworkManager` step physics mỗi tick một lần, client giữ các body nó không dự đoán ở vị trí được replicate, và prediction có thể rollback physics. Code game truy cập body của một network object qua các type riêng của package, `NetworkBody` và `NetworkBody2D`, nhận và trả các type vector của Unity.

<figure><img src="../.gitbook/assets/diagrams/physics-stack.svg" alt="Tám tầng từ trên xuống. Code game, với apply, capture, restore và OnTick. API physics kiểu Unity: NetworkBody, NetworkBody2D và NetworkRayHit, thuộc tầng 2, Fomoxa.Unity. API physics của Fomoxa: PhysicsBody, PhysicsBody2D và PhysicsHistory. IPhysicsSimulation: Step, CreateSnapshot, Save và Load. IPhysicsWorld và IPhysicsWorld2D: body, lực và truy vấn. Ba tầng này là tầng 1, trong Fomoxa.Networking. Component physics, NetworkPhysics và RigidbodyPhysics, và hiện thực world, UnityPhysicsWorld và UnityPhysicsWorld2D, cũng là tầng 2. Dưới cùng là Unity với PhysicsScene và PhysicsScene2D. Tầng 1 không tham chiếu Unity, nên vector của nó là kiểu System.Numerics. NetworkBody đổi chúng sang kiểu Unity cho code game."><figcaption><p>Code game tới physics của Unity thế nào.</p></figcaption></figure>

Code dùng `NetworkBody` không phụ thuộc vào API `Rigidbody` của Unity, nên chạy nguyên vẹn dưới [backend Rapier](../rapier/overview.md).

## Bật tính năng <a href="#turning-it-on" id="turning-it-on"></a>

Field Physics của `NetworkManager` giữ component chạy physics cho nó, tức `RigidbodyPhysics`. Manager có field Physics trống sẽ tự thêm một `RigidbodyPhysics` vào GameObject của nó khi khởi động, với mô phỏng physics tắt.

1. Thêm `RigidbodyPhysics` vào GameObject của `NetworkManager`.
2. Tick field Simulate Physics của nó.
3. Kéo nó vào field Physics của `NetworkManager`.

Làm như vậy cho server và cho mọi client. Khi có ít nhất một manager mô phỏng physics, package đặt `Physics.simulationMode` và `Physics2D.simulationMode` thành `Script`, để Unity không còn step physics sau `FixedUpdate`, và khôi phục mode ban đầu khi manager cuối cùng như vậy bị hủy.

Từ đó, manager làm bốn việc mỗi tick:

1. Trên client ở xa, đặt các proxy (mô tả bên dưới).
2. Áp dụng input.
3. Step physics world 3D và 2D của mọi scene đã load một lần, bằng `TimeManager.TickDelta`.
4. Truy vấn contact cho các [component contact](contacts.md).

`FixedUpdate` vẫn chạy theo fixed timestep của Unity, nhưng physics không còn tiến lên ở đó, nên lực và thay đổi vận tốc cần được network hóa phải đặt trong `OnApplyInput` hoặc một tick event.

Hãy đặt tick rate bằng tần số mà physics của game đã được tinh chỉnh. Ví dụ, project tinh chỉnh cho fixed timestep 0.02 s khớp với 50 tick mỗi giây.

## Một world, một chủ <a href="#one-world-one-owner" id="one-world-one-owner"></a>

World là một physics scene của Unity, hoặc `PhysicsScene` 3D hoặc `PhysicsScene2D` của các scene dùng nó. Nhiều scene dùng chung một world trừ khi chúng được load với physics cục bộ riêng. Một [bản network scene](../objects/scenes.md#physics-of-an-instance) load với `ScenePhysics.Own` có world 3D và 2D riêng, nên hai phòng của cùng một map trong một server không va chạm nhau. Với `Shared`, giá trị mặc định, bản vào world mặc định.

Mỗi world có một simulation state và được step bởi đúng một `NetworkManager`, đúng một lần mỗi tick. Manager đầu tiên step một world sẽ sở hữu nó, và mọi manager khác trong cùng tiến trình để yên world đó, nên một server manager và một client manager trong cùng tiến trình không bao giờ step cùng một physics hai lần.

## Body được dự đoán và body được interpolate trong cùng world <a href="#predicted-and-interpolated-bodies-in-one-world" id="predicted-and-interpolated-bodies-in-one-world"></a>

<figure><img src="../.gitbook/assets/diagrams/body-roles.svg" alt="Physics world trên client A chứa player của chính A, được mô phỏng, và body của B, một người chơi khác, là kinematic và được đặt tại vị trí NetworkTransform của nó. A va chạm với B ở chỗ client A hiển thị B. Body được dự đoán là các object client A sở hữu và dự đoán: được mô phỏng, lưu mỗi tick và rollback khi có lần sửa. Proxy là mọi networked body khác: kinematic, được đặt trước mỗi step và không nằm trong snapshot."><figcaption><p>Proxy cho phép một body được dự đoán va chạm với object khác ở chỗ client hiển thị chúng.</p></figcaption></figure>

Trên client ở xa, body của một networked object đóng một trong hai vai:

| Vai | Object | Client làm gì |
|---|---|---|
| Predicted | Object client sở hữu và dự đoán | Mô phỏng body; rollback nó khi có sửa |
| Proxy | Mọi networked object khác có body | Biến body thành kinematic và đặt nó vào vị trí `NetworkTransform` trước mỗi lần step |

Proxy cho phép body được dự đoán va chạm với object của người chơi khác tại vị trí client đang hiển thị. Khi một object thôi là proxy, ví dụ vì client trở thành owner của nó, các thiết lập body ban đầu được khôi phục. Server và host mô phỏng mọi body bình thường.

## Body <a href="#bodies" id="bodies"></a>

`NetworkObject.Body` trả về một `NetworkBody` cho `Rigidbody` của object, và `NetworkObject.Body2D` trả về một `NetworkBody2D` cho `Rigidbody2D` của nó. Component body phải nằm trên cùng GameObject với `NetworkObject`. [NetworkBody](physics-body.md) mô tả cả hai type, còn [truy vấn physics](queries.md) nói về tia, shape cast, overlap và điểm tiếp xúc.

## Nhiều body <a href="#several-bodies" id="several-bodies"></a>

Một ragdoll hay một chiếc xe có bánh có `Rigidbody` trên nhiều GameObject dưới một `NetworkObject`. `NetworkObject.Bodies` và `Bodies2D` liệt kê tất cả:

- mọi `Rigidbody` (hoặc `Rigidbody2D`) dưới GameObject của `NetworkObject` mà các GameObject từ nó lên tới đó đều đang hoạt động, theo thứ tự trong hierarchy, nên body trên GameObject gốc đứng đầu. `Rigidbody2D` tắt Simulated không thuộc danh sách, các collider gắn vào nó cũng vậy, như trong Box2D. Vì thế một ragdoll để xương tắt cho tới khi nhân vật chết không thêm body nào;
- danh sách được chốt vào lần đầu component physics cần tới nó, như lần đầu đọc `Bodies` hoặc lần đầu client đặt proxy cho object. Thêm, gỡ `Rigidbody`, bật một GameObject hay bật Simulated sau đó không đổi danh sách cho tới khi object spawn lại;
- danh sách rỗng trước khi object spawn hoặc khi không có component physics.

Trên một client từ xa, body của GameObject con theo quy tắc sau:

| GameObject của body | Client làm gì |
|---|---|
| Có `NetworkTransform` | Server gửi pose của nó. Body là proxy như body gốc, được đặt ở pose đã replicate trước mỗi bước mô phỏng |
| Không có `NetworkTransform` | Client tự mô phỏng body, ví dụ một chi của ragdoll đi theo body gốc đã replicate qua các joint |

`NetworkTransform` trên GameObject con có body sẽ đồng bộ pose của body đó. Dưới backend Rapier, server chỉ đọc nó khi body đã di chuyển, như với body gốc.

Server console không có GameObject, nên nó lấy body của scene object từ scene file và body của prefab từ phần đăng ký, theo cùng thứ tự; xem [nhiều body](../console-server/physics.md#several-bodies).

## Geometry và body thêm lúc chạy <a href="#geometry-and-bodies-added-at-runtime" id="geometry-and-bodies-added-at-runtime"></a>

Một level dựng lúc chạy có thể giao geometry của nó cho component physics. `NetworkPhysics.AddStatic(Scene, IReadOnlyList<ColliderDesc>)` và `AddStatic2D` thêm một nhóm collider tĩnh vào một scene, `AddStatic(GameObject)` và `AddStatic2D(GameObject)` thêm các collider dưới một GameObject, còn `RemoveStatic` gỡ một nhóm ra. `AddBody` và `AddBody2D` thêm một body không thuộc network object nào, như một bục mà mọi peer di chuyển giống nhau theo số tick, và `RemoveBody`, `RemoveBody2D` gỡ nó. `BodyDescriptions.TryDescribe` và `TryDescribe2D` dựng một `BodyDesc` hoặc `BodyDesc2D` từ các collider và `Rigidbody` hoặc `Rigidbody2D` của một GameObject.

Với `RigidbodyPhysics`, một nhóm tĩnh là một GameObject ẩn trong scene, mỗi collider là một con. `AddStatic(GameObject)` trả về nhóm rỗng, vì physics của Unity đã có các collider của GameObject đó. Body dynamic thêm bằng `AddBody` được lưu và khôi phục cùng world của nó, còn body kinematic thì không.

## Physics backend <a href="#physics-backend" id="physics-backend"></a>

Server báo cho mỗi client physics backend nó dùng, và client dùng backend khác sẽ dừng với `StopReason.PhysicsBackendMismatch` và không kết nối lại. Hãy cho server và client cùng một component physics.

## Khi không bật mô phỏng physics <a href="#without-physics-simulation" id="without-physics-simulation"></a>

Khi Simulate Physics tắt, Unity step physics theo fixed timestep của nó, độc lập với tick. Body trên server vẫn di chuyển và `NetworkTransform` vẫn replicate chúng, nhưng bản copy của các body dynamic trên client tự mô phỏng giữa các bản cập nhật. Không có proxy, và prediction không thể rollback physics.

## Giới hạn <a href="#limitations" id="limitations"></a>

Physics của Unity không tất định giữa các máy, và state đã lưu không chứa dữ liệu contact, nên rollback chỉ gần đúng, như [rollback với physics](../prediction/rollback.md) giải thích. Joint, character controller và wheel collider không được lưu hay khôi phục. [Backend Rapier](../rapier/overview.md) lưu toàn bộ world, kể cả joint.

Các trang [NetworkBody](physics-body.md) và [contact event](contacts.md) nói về những gì code game dùng, còn [kiến trúc physics](architecture.md) mô tả các interface bên dưới.
