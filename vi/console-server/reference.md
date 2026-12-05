# Tham chiếu backend console

Các type của backend console nằm trong namespace `Fomoxa.Networking.Standalone` và được đóng gói dưới dạng mã nguồn trong `Standalone~`. Các type của backend contract nằm ở tầng 1, trong những namespace nêu bên dưới. Các trang [runtime](runtime.md) và [physics](physics.md) giải thích cách dùng chúng.

## StandaloneRuntime <a href="#standaloneruntime" id="standaloneruntime"></a>

`public static class StandaloneRuntime` có một member, `Create`, mà các tham số của nó được liệt kê trong [runtime](runtime.md#standaloneruntimecreate). Nó ném `ArgumentNullException` khi thiếu `prefabs`, `behaviours`, `scenes` hoặc `log`, và `ArgumentException` với boot scene không có scene file.

## StandaloneEntity <a href="#standaloneentity" id="standaloneentity"></a>

`public class StandaloneEntity : INetworkEntity, IRewindTargets`, với constructor `StandaloneEntity(uint prefabId, IReadOnlyList<EntityBehaviour> behaviours)`.

| Member | Type | Mô tả |
|---|---|---|
| `PrefabId` | `uint` | Prefab id đưa vào constructor; 0 với scene object |
| `SceneObjectId` | `ulong` | Scene object id của một scene object; nếu không thì 0 |
| `Scene` | `NetworkScene` | Đọc và ghi. Bản network scene mà entity thuộc về; `default` nếu không có |
| `DespawnWithOwner` | `bool` | Đọc và ghi; mặc định true |
| `Visibility` | `NetworkVisibility` | Đọc và ghi; mặc định `Rule` |
| `LagCompensated` | `bool` | Đọc và ghi; mặc định false. Server có giữ lịch sử pose của các body của entity cho [lag compensation](../physics/lag-compensation.md) hay không |
| `EntityBehaviours` | `IReadOnlyList<EntityBehaviour>` | Các behaviour, theo thứ tự behaviour index |
| `Record` | `EntityRecord` | Bản ghi của entity khi đang spawn; nếu không thì null |
| `Body`, `Body2D` | `PhysicsBody`, `PhysicsBody2D` | Physics body khi đã spawn với một physics backend |
| `Position`, `Rotation`, `Scale` | `Vector3`, `Quaternion`, `Vector3` | Virtual. Đọc và ghi; vị trí và góc xoay đọc và ghi body khi có body. Khi có cha, vị trí và góc xoay là giá trị trong thế giới. |
| `LocalPosition`, `LocalRotation` | `Vector3`, `Quaternion` | Đọc và ghi. Pose so với cha; khi không có cha thì bằng `Position` và `Rotation` |
| `Parent` | `StandaloneEntity` | Cha; null khi không có |
| `SetParent(StandaloneEntity parent, bool worldPositionStays = true)` | `void` | Đổi cha như `Transform.SetParent`. Ném `ArgumentException` với chính entity hoặc một entity con của nó. Không được replicate; với entity đã spawn hãy dùng [`ServerManager.SetParent`](../objects/parenting.md#re-parent-at-run-time). |
| `Nested` | `IReadOnlyList<StandaloneEntity>` | Các entity [lồng](../objects/parenting.md#nested-objects), theo thứ tự được thêm |
| `AddNested(StandaloneEntity child)` | `void` | Thêm một entity lồng trong lúc factory dựng entity; pose của entity con trở thành pose so với entity này. Ném `ArgumentNullException`, `InvalidOperationException` khi một trong hai entity đã spawn, `ArgumentException` với entity con đã có cha. |
| `Active` | `bool` | Đọc và ghi; mặc định true. Đóng vai `GameObject.activeSelf`: entity lồng không active thì không được spawn khi object gốc spawn, và `Despawn` một entity lồng đặt nó về false |
| `TryGetBody(out BodyDesc)`, `TryGetBody2D(out BodyDesc2D)` | `bool` | Virtual. Body cần tạo lúc spawn; mặc định là body từ scene file |
| `GetChildBodies(List<ChildBodyDesc>)`, `GetChildBodies2D(List<ChildBodyDesc2D>)` | `void` | Virtual. Thêm các body con cần tạo sau body gốc; mặc định là body con từ scene file, hoặc không có |
| `Bodies`, `Bodies2D` | `IReadOnlyList<PhysicsBody>`, `IReadOnlyList<PhysicsBody2D>` | Body gốc nếu có, rồi các body con theo thứ tự danh sách; rỗng khi chưa gắn body |

## StandalonePrefabs <a href="#standaloneprefabs" id="standaloneprefabs"></a>

| Member | Mô tả |
|---|---|
| `void Register(uint prefabId, uint fingerprint, Func<StandaloneEntity> create)` | Đăng ký một factory. Đăng ký cùng id, fingerprint và factory hai lần không làm gì; fingerprint hoặc factory khác cho cùng id thì ném exception. Prefab id 0 cũng ném exception. |

Trên client console, factory phải trả về một entity chưa spawn.

## StandaloneBehaviours <a href="#standalonebehaviours" id="standalonebehaviours"></a>

| Member | Mô tả |
|---|---|
| `void Register(string typeName, Func<EntityBehaviour> create)` | Đăng ký factory cho các behaviour của scene object có type Unity mang tên đầy đủ này |
| `void Register(string typeName, Func<BehaviourSite, EntityBehaviour> create)` | Như trên, kèm chỗ đặt của behaviour. Đăng ký lại cùng factory không làm gì |

`BehaviourSite` (`Fomoxa.Networking.Standalone`) là một `readonly struct` có `bool TryGetBody(out ChildBody body)` trả về body con trên GameObject của behaviour, hoặc false khi không có.

## Body con <a href="#child-bodies" id="child-bodies"></a>

| Type | Namespace | Mô tả |
|---|---|---|
| `ChildBodyDesc` | `Fomoxa.Networking.Standalone` | `ChildBodyDesc(in BodyDesc body, Vector3 localPosition, Quaternion localRotation)`; vị trí và góc xoay trong `body` được thay bằng pose suy từ entity |
| `ChildBodyDesc2D` | `Fomoxa.Networking.Standalone` | `ChildBodyDesc2D(in BodyDesc2D body, Vector2 localPosition, float localRotation)`, góc theo radian |
| `ChildBody` | `Fomoxa.Networking` | `ChildBody.Of(int index)` và `ChildBody.Of2D(int index)` chỉ tới một phần tử của `GetChildBodies` hoặc `GetChildBodies2D`; `Index`, `Is2D`. Chỉ số âm ném `ArgumentOutOfRangeException` |

## Scene file <a href="#scene-files" id="scene-files"></a>

| Type | Mô tả |
|---|---|
| `public interface ISceneFiles` | `bool Knows(uint sceneId)`, `byte[] Read(uint sceneId)` |
| `public sealed class SceneFileDirectory : ISceneFiles` | Đọc `<scene id>.fomoxascene` từ thư mục đưa vào constructor |
| `SceneFileFormat` (`Fomoxa.Networking.Objects`) | `Read(FomoxaRegistry, ReadOnlyMemory<byte>)` và `Write(FomoxaRegistry, SceneFile)`; `Extension` là `.fomoxascene` |
| `SceneFileGeometry` (`Fomoxa.Networking.Objects`) | Chuyển đổi giữa các model scene file với `ColliderDesc`, `BodyDesc` và dạng 2D của chúng |

## Các type tầng 1 mà console dùng <a href="#layer-1-types-the-console-uses" id="layer-1-types-the-console-uses"></a>

| Type | Namespace | Mô tả |
|---|---|---|
| `NetworkRuntime` | `Fomoxa.Networking` | `ServerManager`, `ClientManager`, `TimeManager`, `Physics`, `BeginFrame(TimeSpan now, double elapsedSeconds)`, `EndFrame()`. `Version` là phiên bản package. |
| `NetworkSettings` | `Fomoxa.Networking` | Các thiết lập mà Inspector của `NetworkManager` giữ trong Unity, dưới dạng property với cùng giá trị mặc định, và `PhysicsBackend`. Ngoại lệ là `StateMarkWarning`, một `TimeSpan` mặc định bằng 0, nên [phép kiểm quên đánh dấu state](../advanced/debugging.md#forgotten-state-marks) tắt trừ khi bạn đặt nó |
| `NetworkLog` | `Fomoxa.Networking` | `NetworkLog(Action<Exception> exception, Action<string> warning)`, một overload thêm `Action<string> error`, và `NetworkLog.Console` |
| `EntityBehaviour` | `Fomoxa.Networking` | Class cơ sở của behaviour console, với các callback và phần đăng ký của `NetworkBehaviour`, `SetStateDirty()`, `SyncTransform(TransformSync, ITransformReceiver)` cho tư thế của entity, `SyncTransform(TransformSync, ChildBody, ITransformReceiver)` cho tư thế của một body con so với entity và `SyncTransform(TransformSync, ITransformSource, ITransformReceiver)` cho nguồn khác |
| `TransformSync`, `TransformSyncSettings` | `Fomoxa.Networking` | Luật gửi của `NetworkTransform`: `TransformSyncSettings(syncPosition, syncRotation, syncScale, positionThreshold, rotationThreshold, scaleThreshold)`, `TransformSync.Teleport()`, và để [cho owner quyết định](../synchronization/transform.md#letting-the-owner-decide): `OwnerAuthority`, `OwnerInterpolationTicks`, `OwnerSampleFilter` và `IsOwnerSending` |
| `ITransformWriter`, `OwnerSampleFilter` | `Fomoxa.Networking` | `WriteLocal(in position, in rotation, in scale)`, server gọi để áp pose của owner khi owner quyết định và source là của bạn; bật `OwnerAuthority` cho source không cài nó sẽ ném `InvalidOperationException`. `bool OwnerSampleFilter(in TransformSample accepted, in TransformSample incoming, uint ticks)` |
| `ITransformSource`, `ITransformReceiver`, `TransformSample` | `Fomoxa.Networking` | `ReadLocal(out position, out rotation, out scale)` trên server; `ResetReceive()` và `Receive(in TransformSample)` trên client |
| `INetworkEntity`, `EntityRecord` | `Fomoxa.Networking` | Interface mà manager spawn, và bản ghi của một entity đã spawn: `ObjectId`, `OwnerId`, `IsOwner`, `OnServer`, `OnClient`, `Representation` |

## Backend contract <a href="#backend-contract" id="backend-contract"></a>

`StandaloneRuntime.Create` dựng một `NetworkBackends` từ các interface này. Backend cho engine khác hiện thực chúng và tự truyền một `NetworkBackends` vào constructor của `NetworkRuntime`.

| Interface | Namespace | Vai trò |
|---|---|---|
| `IServerEntityBackend` | `Fomoxa.Networking.Objects` | Kiểm tra spawn, cho fingerprint và bản network scene của một entity, chuẩn bị, kích hoạt và kết thúc entity trên server |
| `IServerSceneHost` | `Fomoxa.Networking.Objects` | Load và unload các bản scene trên server, đưa ra scene object của boot scene, liệt kê scene object của một bản |
| `IClientEntityBackend` | `Fomoxa.Networking.Objects` | Tạo entity cho các lần spawn, đặt scene object, kết thúc entity và ẩn hoặc hiện chúng trên host |
| `ISceneHost` | `Fomoxa.Networking.Objects` | Load và unload các bản scene trên client |
| `IClientPredictionBackend` | `Fomoxa.Networking.Prediction` | Các world và history của entity được dự đoán, proxy, và lúc bắt đầu, kết thúc một lần sửa; `EndCorrection(entity, tick)` nhận tick của state bị sửa |
| `IPhysicsWorlds`, `IPhysicsScenes`, `IPhysicsMotion` | `Fomoxa.Networking.Simulation` | Physics cho vòng tick, physics theo bản scene cho backend console, và phần báo entity vừa di chuyển (không bắt buộc) để server bỏ qua transform đứng yên |

Constructor là `NetworkRuntime(FomoxaRegistry registry, NetworkSettings settings, ITransportFactory transport, NetworkBackends backends, Func<TimeSpan> clock, NetworkLog log)`.
