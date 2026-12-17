# Tham chiếu Physics API

Bốn mục đầu nói về các type trong `Fomoxa.Unity` mà code game dùng, với vector của UnityEngine. Trừ khi có ghi chú khác, các type còn lại trên trang này nằm trong namespace `Fomoxa.Networking.Simulation` và assembly `Fomoxa.Networking`, và vector cùng quaternion của chúng là các type `System.Numerics`. Các hướng dẫn [tổng quan physics](../physics/overview.md), [NetworkBody](../physics/physics-body.md) và [kiến trúc physics](../physics/architecture.md) giải thích cách dùng chúng.

## NetworkBody <a href="#networkbody" id="networkbody"></a>

`public readonly struct NetworkBody` trong `Fomoxa.Unity`, với constructor `NetworkBody(PhysicsBody core)`. Vector và quaternion của nó là type của UnityEngine; mỗi member đổi chúng rồi gọi `Core`.

| Member | Type | Mô tả |
|---|---|---|
| `IsValid` | `bool` | World tồn tại và chứa body |
| `Handle` | `BodyHandle` | Handle của body trong world của nó |
| `Core` | `PhysicsBody` | Cùng body đó với type `System.Numerics` |
| `Position` | `Vector3` | Đọc và ghi |
| `Rotation` | `Quaternion` | Đọc và ghi |
| `Velocity` | `Vector3` | Đọc và ghi; chỉ ghi vào body dynamic |
| `AngularVelocity` | `Vector3` | Radian mỗi giây. Đọc và ghi; chỉ ghi vào body dynamic. |
| `Mass` | `float` | |
| `IsKinematic` | `bool` | |
| `State` | `NetworkBodyState` | Đọc và ghi cả bốn cùng lúc |
| `AddForce(Vector3 force)`, `AddImpulse(Vector3 impulse)`, `AddTorque(Vector3 torque)`, `AddTorqueImpulse(Vector3 torqueImpulse)`, `AddForceAtPoint(Vector3 force, Vector3 point)`, `AddImpulseAtPoint(Vector3 impulse, Vector3 point)` | `void` | Như trên `PhysicsBody` |
| `GetContactPoints(BodyHandle other, List<NetworkContactPoint> into)` | `int` | Xoá `into`, thêm các điểm tiếp xúc với `other` (`default` cho geometry tĩnh) rồi trả về số điểm; một overload nhận `in QueryFilter filter` trước `into`. Ném `ArgumentNullException` khi danh sách là null |

## NetworkBody2D <a href="#networkbody2d" id="networkbody2d"></a>

`public readonly struct NetworkBody2D` trong `Fomoxa.Unity`, với constructor `NetworkBody2D(PhysicsBody2D core)`. Nó có cùng member với `NetworkBody`, nhưng vị trí, vận tốc, lực và điểm là `Vector2`, góc xoay là `float` theo radian, vận tốc góc là `float` theo radian mỗi giây, mô-men là `float`, cùng `NetworkBodyState2D`, `NetworkContactPoint2D` và `Core` kiểu `PhysicsBody2D`.

## Type state, kết quả truy vấn và hình của Unity <a href="#unity-state-hit-and-shape-types" id="unity-state-hit-and-shape-types"></a>

| Type | Member |
|---|---|
| `public struct NetworkBodyState` | Trường `Vector3 Position`, `Quaternion Rotation`, `Vector3 Velocity`, `Vector3 AngularVelocity` |
| `public struct NetworkBodyState2D` | Trường `Vector2 Position`, `float Rotation`, `Vector2 Velocity`, `float AngularVelocity` |
| `public readonly struct NetworkRayHit` | `BodyHandle Body`, `int ColliderIndex`, `Vector3 Point`, `Vector3 Normal`, `float Distance` |
| `public readonly struct NetworkRayHit2D` | `BodyHandle Body`, `int ColliderIndex`, `Vector2 Point`, `Vector2 Normal`, `float Distance` |
| `public static class NetworkShapes` | `BodyShape Box(Vector3 halfExtents)`, `BodyShape2D Box2D(Vector2 halfExtents)` |

Cả năm nằm trong `Fomoxa.Unity`. [`NetworkContactPoint` và `NetworkContactPoint2D`](components.md#contact-components) được mô tả cùng các component contact.

## Extension truy vấn <a href="#query-extensions" id="query-extensions"></a>

`public static class NetworkPhysicsQueries` trong `Fomoxa.Unity` thêm các truy vấn của `IPhysicsWorld` và `IPhysicsWorld2D` với type của UnityEngine, nên chúng chạy với mọi world, kể cả world của Rapier:

| Method trên `IPhysicsWorld` | Mô tả |
|---|---|
| `bool Raycast(Vector3 origin, Vector3 direction, float maxDistance, in QueryFilter filter, out NetworkRayHit hit)` | Lần trúng đầu tiên dọc theo tia; một overload không có `filter` dùng `QueryFilter.All` |
| `bool ShapeCast(in BodyShape shape, Vector3 position, Quaternion rotation, Vector3 direction, float maxDistance, in QueryFilter filter, out NetworkRayHit hit)` | Lần trúng đầu tiên của hộp, cầu hoặc viên nang di chuyển theo một hướng |
| `int Overlap(in BodyShape shape, Vector3 position, Quaternion rotation, in QueryFilter filter, BodyHandle[] results)` | Các body chồng lên hộp, cầu hoặc viên nang; trả về số đã ghi |
| `int Overlap(Vector3 center, float radius, BodyHandle[] results)` | Các body chồng lên hình cầu, với `QueryFilter.All` |

Các method trên `IPhysicsWorld2D` nhận giá trị `Vector2`, góc xoay `float`, `BodyShape2D` và `NetworkRayHit2D`; overload theo bán kính dùng hình tròn.

## PhysicsBody <a href="#physicsbody" id="physicsbody"></a>

`public readonly struct PhysicsBody`, với constructor `PhysicsBody(IPhysicsWorld world, BodyHandle handle)`.

| Member | Type | Mô tả |
|---|---|---|
| `IsValid` | `bool` | World tồn tại và chứa body |
| `Handle` | `BodyHandle` | Handle của body trong world của nó |
| `Position` | `Vector3` | Đọc và ghi |
| `Rotation` | `Quaternion` | Đọc và ghi |
| `Velocity` | `Vector3` | Đọc và ghi; chỉ được ghi vào body dynamic |
| `AngularVelocity` | `Vector3` | Radian mỗi giây. Đọc và ghi; chỉ được ghi vào body dynamic. |
| `Mass` | `float` | |
| `IsKinematic` | `bool` | |
| `State` | `BodyState` | Đọc và ghi cả bốn giá trị cùng lúc |
| `AddForce(Vector3 force)` | `void` | Lực trong bước tiếp theo |
| `AddImpulse(Vector3 impulse)` | `void` | Thay đổi vận tốc bằng `impulse / Mass`; body kinematic bỏ qua |
| `AddTorque(Vector3 torque)` | `void` | Mô-men theo trục thế giới trong bước tiếp theo |
| `AddTorqueImpulse(Vector3 torqueImpulse)` | `void` | Thay đổi vận tốc góc qua tensor quán tính trong hệ thế giới |
| `AddForceAtPoint(Vector3 force, Vector3 point)` | `void` | Lực tại một điểm thế giới trong bước tiếp theo |
| `AddImpulseAtPoint(Vector3 impulse, Vector3 point)` | `void` | Xung lực tại một điểm thế giới |
| `GetContactPoints(BodyHandle other, List<ContactPointInfo> into)` | `int` | Điểm tiếp xúc với `other` (`default` cho geometry tĩnh); một overload nhận `in QueryFilter filter` trước `into` |

## PhysicsBody2D <a href="#physicsbody2d" id="physicsbody2d"></a>

`public readonly struct PhysicsBody2D`, với constructor `PhysicsBody2D(IPhysicsWorld2D world, BodyHandle handle)`. Nó có cùng các member như `PhysicsBody`, nhưng với vị trí, vận tốc, lực và điểm `Vector2`, góc xoay `float` tính bằng radian, vận tốc góc `float` tính bằng radian mỗi giây, mô-men `float`, `BodyState2D` và `ContactPointInfo2D`.

## Type state <a href="#state-types" id="state-types"></a>

| Type | Field |
|---|---|
| `public struct BodyState` | `Vector3 Position`, `Quaternion Rotation`, `Vector3 Velocity`, `Vector3 AngularVelocity` |
| `public struct BodyState2D` | `Vector2 Position`, `float Rotation`, `Vector2 Velocity`, `float AngularVelocity` |

## Interface <a href="#interfaces" id="interfaces"></a>

```csharp
public interface IPhysicsSimulation
{
    PhysicsBackend Backend { get; }
    void Step(float seconds);
    PhysicsSnapshot CreateSnapshot();
    void Save(PhysicsSnapshot into);
    void Load(PhysicsSnapshot from);
}
```

`IPhysicsWorld : IPhysicsSimulation` thêm các member sau:

| Member | Mô tả |
|---|---|
| `BodyHandle CreateBody(in BodyDesc desc)` | Tạo một body |
| `bool RemoveBody(BodyHandle body)` | Gỡ một body; false khi không biết |
| `bool Contains(BodyHandle body)` | Body có tồn tại hay không |
| `BodyState GetBody(BodyHandle body)`, `void SetBody(BodyHandle body, in BodyState state)` | Đọc và ghi state |
| `BodyKind GetKind(BodyHandle body)`, `float GetMass(BodyHandle body)` | Loại và khối lượng |
| `void SetKind(BodyHandle body, BodyKind kind)` | Đổi loại của một body. `Rigidbody` 3D không có loại tĩnh: `UnityPhysicsWorld` ném `ArgumentException` với `BodyKind.Static` |
| `void SetRewindable(BodyHandle body, bool rewindable)` | Đưa body vào hoặc loại khỏi snapshot |
| `void AddForce(BodyHandle body, Vector3 force)`, `void AddImpulse(BodyHandle body, Vector3 impulse)` | Lực |
| `void AddTorque(BodyHandle body, Vector3 torque)`, `void AddTorqueImpulse(BodyHandle body, Vector3 torqueImpulse)` | Mô-men |
| `void AddForceAtPoint(BodyHandle body, Vector3 force, Vector3 point)`, `void AddImpulseAtPoint(BodyHandle body, Vector3 impulse, Vector3 point)` | Lực tại một điểm thế giới |
| `bool Raycast(Vector3 origin, Vector3 direction, float maxDistance, in QueryFilter filter, out RayHit hit)` | Điểm chạm đầu tiên dọc theo tia |
| `bool ShapeCast(in BodyShape shape, Vector3 position, Quaternion rotation, Vector3 direction, float maxDistance, in QueryFilter filter, out RayHit hit)` | Điểm chạm đầu tiên của hộp, cầu hoặc viên nang di chuyển theo một hướng |
| `int Overlap(in BodyShape shape, Vector3 position, Quaternion rotation, in QueryFilter filter, BodyHandle[] results)` | Các body chồng lên hộp, cầu hoặc viên nang; trả về số body đã ghi |
| `int GetContactPoints(BodyHandle body, BodyHandle other, in QueryFilter filter, List<ContactPointInfo> into)` | Điểm tiếp xúc giữa hai body, hoặc với geometry tĩnh khi `other` là `default` |
| `void SetQueryPose(BodyHandle body, Vector3 position, Quaternion rotation)` | Đặt body ở một pose mà truy vấn thấy cho tới `ClearQueryPose`, dùng cho [lag compensation](../physics/lag-compensation.md). `ServerManager.Rewind` xóa mọi query pose trước khi trả về, nên một bước mô phỏng không bao giờ thấy nó. |
| `void ClearQueryPose(BodyHandle body)` | Trả lại cho truy vấn pose thật của body; không làm gì khi chưa đặt query pose |

`IPhysicsWorld2D : IPhysicsSimulation` có cùng các member với `BodyDesc2D`, `BodyState2D`, `Vector2`, góc xoay `float`, mô-men `float`, `BodyShape2D` (hộp, hình tròn hoặc viên nang cho truy vấn), `RayHit2D` và `ContactPointInfo2D`.

`UnityPhysicsWorld` tự di chuyển `Rigidbody` cho query pose, và khôi phục vị trí, góc xoay và trạng thái ngủ của nó trong `ClearQueryPose`. Rapier giữ query pose tách khỏi mô phỏng.

Server lấy các pose qua hai interface trong `Fomoxa.Networking`, mà một entity của [console server](../console-server/runtime.md) hay một loại object tự viết có thể cài:

| Interface | Member |
|---|---|
| `IRewindTargets` | `bool LagCompensated { get; }`, server có giữ lịch sử hay không; `void CollectRewindTargets(List<IRewindTarget> targets)`, thêm các mục tiêu của object |
| `IRewindTarget` | `void ReadPose(out Vector3 position, out Quaternion rotation)`, pose trong thế giới được ghi mỗi tick; `void SetQueryPose(Vector3 position, Quaternion rotation)` và `void ClearQueryPose()`, do `ServerManager.Rewind` gọi |

`public static class PhysicsQueries` giữ các overload không có bộ lọc dưới dạng extension method: `Raycast(origin, direction, maxDistance, out hit)`, `Overlap(center, radius, results)` với hình cầu hoặc hình tròn, và `GetContactPoints(body, other, into)`. Chúng truyền `QueryFilter.All`. [Truy vấn physics](../physics/queries.md) mô tả quy tắc của mọi truy vấn.

## Type dữ liệu <a href="#data-types" id="data-types"></a>

| Type | Member |
|---|---|
| `public enum PhysicsBackend : byte` | `Rigidbody = 1`, `Rapier = 2`; [backend Rapier](../rapier/overview.md) là một package riêng |
| `public enum BodyKind` | `Dynamic`, `Kinematic`, `Static` |
| `public readonly struct BodyHandle` | `int Value`, `bool IsValid` (false với 0) |
| `public readonly struct BodyShape` | `Box(Vector3 halfExtents)`, `Sphere(float radius)`, `Capsule(float radius, float halfHeight)`, `ConvexHull(IReadOnlyList<Vector3> points)` (tối thiểu 4 điểm), `TriangleMesh(IReadOnlyList<Vector3> vertices, IReadOnlyList<int> triangles)`; `Kind`, `HalfExtents`, `Radius`, `HalfHeight`, `Points`, `Triangles` |
| `public readonly struct BodyShape2D` | `Box(Vector2 halfExtents)`, `Circle(float radius)`, `Capsule(float radius, float halfHeight)`, `ConvexPolygon(IReadOnlyList<Vector2> points)` (tối thiểu 3 điểm), `Polyline(IReadOnlyList<Vector2> points)` (tối thiểu 2 điểm, chỉ dùng cho geometry tĩnh) |
| `public enum CombineRule` | `Average`, `Minimum`, `Multiply`, `Maximum`, `Mean` |
| `public readonly struct ColliderMaterial` | `ColliderMaterial(float friction, float restitution, CombineRule frictionCombine, CombineRule restitutionCombine)`; `Default` có friction 0.6, restitution 0, cả hai `Average` |
| `public readonly struct ColliderDesc` | `ColliderDesc(BodyShape shape, Vector3 position, Quaternion rotation, ColliderMaterial material, int layer, bool isTrigger)`; vị trí và góc xoay tính tương đối với body |
| `public readonly struct ColliderDesc2D` | `ColliderDesc2D(BodyShape2D shape, Vector2 position, float rotation, ColliderMaterial material, int layer, bool isTrigger)` |
| `[Flags] public enum BodyLocks` | `None`, `PositionX`, `PositionY`, `PositionZ`, `RotationX`, `RotationY`, `RotationZ` |
| `[Flags] public enum BodyLocks2D` | `None`, `PositionX`, `PositionY`, `Rotation` |
| `public readonly struct BodyMotion` | `BodyMotion(BodyLocks locks, bool useGravity, float linearDamping, float angularDamping)` và một overload thêm `bool continuousCollision` ở cuối; `ContinuousCollision`; `Default` không khóa trục, bật trọng lực, không damping, tắt va chạm liên tục |
| `public readonly struct BodyMotion2D` | `BodyMotion2D(BodyLocks2D locks, float gravityScale, float linearDamping, float angularDamping)` và một overload thêm `bool continuousCollision`; `Default` không khóa trục, gravity scale 1, không damping, tắt va chạm liên tục |
| `public readonly struct BodyDesc` | `BodyDesc(BodyKind kind, BodyShape shape, Vector3 position, Quaternion rotation, float mass)`, và các constructor nhận `IReadOnlyList<ColliderDesc> colliders` thay cho một hình dạng, có thể kèm `in BodyMotion motion` ở cuối |
| `public readonly struct BodyDesc2D` | Tương tự với `BodyShape2D`, `ColliderDesc2D`, `Vector2`, góc xoay `float` và `BodyMotion2D` |
| `public readonly struct StaticGroup` | `NetworkScene Scene` (bản có world giữ nhóm, `default` cho world mặc định), `int Id`, `int FirstIndex`, `int Count`, `bool IsValid` (false với giá trị mặc định); một nhóm collider tĩnh thêm lúc chạy |
| `public readonly struct RayHit` | `RayHit(BodyHandle body, int colliderIndex, Vector3 point, Vector3 normal, float distance)`; `Body`, `ColliderIndex`, `Point`, `Normal`, `Distance`. `ColliderIndex` là vị trí của collider bị trúng trong `Colliders` của mô tả body, hoặc `-1` khi collider không thuộc body nào hay backend không có chỉ số |
| `public readonly struct RayHit2D` | Như trên với giá trị `Vector2` |
| `public sealed class PrefabBodies` | Body gốc và các body con của một prefab trên server console; xem [tham chiếu console](../console-server/reference.md#prefabbodies) |
| `public readonly struct QueryFilter` | `QueryFilter(int layerMask, BodyHandle excludeBody, bool includeTriggers)`; `LayerMask`, `ExcludeBody`, `IncludeTriggers`; `All` và `default` xét mọi layer và trigger, không bỏ body nào |
| `public readonly struct ContactPointInfo` | `Vector3 Point`, `Vector3 Normal` (từ phía kia về body được hỏi), `float Depth` (dương khi chồng lấn) |
| `public readonly struct ContactPointInfo2D` | `Vector2 Point`, `Vector2 Normal`, `float Depth` |
| `public abstract class PhysicsSnapshot` | Class cơ sở cho snapshot của một backend |

`HalfHeight` của capsule là một nửa khoảng cách giữa tâm hai hình cầu ở hai đầu.

## PhysicsHistory <a href="#physicshistory" id="physicshistory"></a>

`public sealed class PhysicsHistory`, với constructor `PhysicsHistory(IPhysicsSimulation world, int capacity)`, trong đó capacity tối thiểu là 1.

| Member | Mô tả |
|---|---|
| `int Capacity` | Kích thước vòng |
| `void Save(uint tick)` | Lưu world cho một tick |
| `bool Has(uint tick)` | Tick có trong vòng hay không |
| `bool Load(uint tick)` | Khôi phục tick; false khi không có |
| `void Clear()` | Quên mọi tick |

`PhysicsHistories` giữ một `PhysicsHistory` cho mỗi world: `PhysicsHistory Of(IPhysicsSimulation world, int capacity)` trả về history của một world và tạo history mới khi capacity đổi, còn `Forget(world)` bỏ nó đi.

## Component physics <a href="#physics-components" id="physics-components"></a>

`public abstract class NetworkPhysics : MonoBehaviour, IPhysicsWorlds` trong `Fomoxa.Unity` là type của field Physics trên `NetworkManager`. Các member game dùng:

| Member | Mô tả |
|---|---|
| `PhysicsBackend Backend` | Backend mà component hiện thực |
| `bool Simulates` | Manager có step physics bằng component này hay không |
| `void WorldsOf(Scene scene, List<IPhysicsSimulation> worlds)` | Các world của một scene |
| `PhysicsBody BodyOf(NetworkObject)`, `PhysicsBody2D Body2DOf(NetworkObject)` | Các body mà `NetworkObject.Body` và `Body2D` bọc |
| `IReadOnlyList<PhysicsBody> BodiesOf(NetworkObject)`, `IReadOnlyList<PhysicsBody2D> Bodies2DOf(NetworkObject)` | Các body mà `NetworkObject.Bodies` và `Bodies2D` bọc |
| `PhysicsBody BodyOf(Transform part)`, `PhysicsBody2D Body2DOf(Transform part)` | Body mà backend dựng cho đúng GameObject đó của một network object, hoặc `default` nếu GameObject không có body |
| `StaticGroup AddStatic(Scene scene, IReadOnlyList<ColliderDesc> colliders)`, `AddStatic2D(Scene, IReadOnlyList<ColliderDesc2D>)` | Thêm một nhóm collider tĩnh vào một scene |
| `StaticGroup AddStatic(GameObject root)`, `AddStatic2D(GameObject root)` | Thêm các collider dưới một GameObject |
| `void RemoveStatic(StaticGroup group)` | Gỡ một nhóm; gỡ hai lần không làm gì |
| `PhysicsBody AddBody(Scene scene, in BodyDesc body)`, `PhysicsBody2D AddBody2D(Scene, in BodyDesc2D)` | Thêm một body không thuộc network object nào; `new NetworkBody(…)` xem nó với type của Unity |
| `void RemoveBody(PhysicsBody body)`, `void RemoveBody2D(PhysicsBody2D body)` | Gỡ body như vậy |

Các member trừu tượng còn lại (`Begin`, `Release`, `HistoryOf`, `PlaceProxy`, `EndProxy`, `ForgetDestroyedProxies`, `WorldsToStep`, `TrackerOf`) do `NetworkManager` gọi.

`public sealed class RigidbodyPhysics : NetworkPhysics` trong `Fomoxa.Unity` chạy PhysX và Box2D của Unity. `Backend` của nó là `PhysicsBackend.Rigidbody`, và `Simulates` trả về field Simulate Physics. `AddStatic(GameObject)` và `AddStatic2D(GameObject)` trả về nhóm rỗng, vì physics của Unity đã có các collider đó.

## Các world của Unity <a href="#unity-worlds" id="unity-worlds"></a>

`UnityPhysicsWorld : IPhysicsWorld` và `UnityPhysicsWorld2D : IPhysicsWorld2D` nằm trong `Fomoxa.Unity`.

| Member | Mô tả |
|---|---|
| Constructor `(Scene scene)` | Một world cho physics scene của scene đó; ném exception với scene không hợp lệ |
| `PhysicsScene` | `PhysicsScene` hoặc `PhysicsScene2D` của Unity |
| `Scenes` | Các scene Unity dùng world này |
| `Register(Rigidbody)` / `Register(Rigidbody2D)` | Handle của một body có sẵn |
| `Backend` | Luôn là `PhysicsBackend.Rigidbody` |

`public static class BodyDescriptions` trong `Fomoxa.Unity` chuyển collider của Unity thành mô tả:

| Member | Mô tả |
|---|---|
| `bool TryDescribe(GameObject root, out BodyDesc desc)`, `TryDescribe2D(GameObject root, out BodyDesc2D desc)` | Mô tả body của một GameObject từ các collider và `Rigidbody` hoặc `Rigidbody2D` của nó; false khi không có collider. Có overload trả thêm các collider nguồn. |
| `StaticColliders(Scene scene, List<Collider> into)`, `StaticColliders2D(Scene, List<Collider2D>)` | Các collider của một scene không thuộc body nào, theo một thứ tự cố định |
| `StaticColliders(GameObject root, List<Collider> into)`, `StaticColliders2D(GameObject, List<Collider2D>)` | Như trên nhưng chỉ dưới một GameObject |
| `IReadOnlyList<string> Compare(GameObject prefab, PrefabBodies bodies)` | Các chỗ khác nhau giữa body của một prefab và mô tả mà server console đăng ký cho nó, mỗi chỗ một dòng; xem [body của prefab](../console-server/physics.md#bodies-of-prefabs) |
| `DescribeStatic(Collider collider, Transform space, List<ColliderDesc> into)`, `DescribeStatic2D(Collider2D, Transform, List<ColliderDesc2D>)` | Thêm mô tả của một collider tĩnh, tương đối với `space`, hoặc với world khi `space` là null |

Loại collider mà mô tả không biểu diễn được sẽ ném `NotSupportedException`.

## Backend contract <a href="#backend-contract" id="backend-contract"></a>

`IPhysicsWorlds` là thứ vòng tick cần từ một physics backend: `Backend`, `WorldsToStep(List<IPhysicsSimulation>)` và `TrackerOf(IPhysicsSimulation)`, hàm trả về contact tracker của một world hoặc null. `IPhysicsScenes : IPhysicsWorlds` thêm những gì [backend console](../console-server/physics.md) cần: load scene file vào các world của một bản scene, body theo entity và theo bản, nhóm tĩnh, các world của một entity, history và proxy. `BodiesAttached(INetworkEntity entity, Vector3 position, Quaternion rotation)` của nó chạy sau khi body gốc và mọi body con của một entity đã được thêm, lúc spawn và sau khi chuyển sang bản khác; `RapierScenes` tạo [joint của prefab](../rapier/joints.md#joints-of-prefabs-on-a-console-server) ở đó. Một backend cũng có thể cài `IPhysicsMotion`: `ReportsMotion(INetworkEntity)` cho biết nó có theo dõi chuyển động của mọi body của một entity hay không, và `CollectMoved(List<INetworkEntity>)` thêm các entity có body đã di chuyển từ lần gọi trước. Server gọi nó mỗi tick một lần, sau các callback của tick, và chỉ đọc transform của các entity này khi chúng di chuyển. `RapierPhysics` và `RapierScenes` cài interface này. `IContactTracker`, `IContactSource<TContact>`, `ContactTracker<TContact>` và `ContactSet<TContact>` theo dõi contact theo tick và khôi phục chúng trong lúc replay.

`NetworkObject.Body` và `Body2D` được liệt kê trong [tham chiếu NetworkObject](network-object.md), còn field Physics của `NetworkManager` trong [cấu hình](configuration.md#networkmanager).
