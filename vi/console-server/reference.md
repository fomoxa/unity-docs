# Tham chiếu API server

API server nằm trong namespace `Fomoxa.Networking`. Các type dùng chung của nó có cùng tên, cùng namespace và cùng các member dùng chung trong Unity và ở console, nên một class dùng chung biên dịch được ở cả hai nơi. Một test của package kiểm rằng mọi member `public` và `protected` của các type console đều có trong Unity với cùng chữ ký, trừ các member được đánh dấu *chỉ có ở console* bên dưới. Các type trong Unity có thêm member, liệt kê trong trang của các component Unity; code dùng chung không dùng được các member đó.

Vector và phép quay là các type của `System.Numerics`. Góc tính bằng radian.

## Chỉ có ở console <a href="#console-only" id="console-only"></a>

### ServerRunnerOptions <a href="#serverrunneroptions" id="serverrunneroptions"></a>

| Member | Ý nghĩa |
|---|---|
| `static ServerRunnerOptions Parse(string[] args)` | Đọc `-port <number>` và `-logFile <path>`; các đối số khác nằm lại trong `Remaining`. Ném `ArgumentNullException` với `null`, và `ArgumentException` với option thiếu giá trị, option có hai lần, hoặc port nằm ngoài khoảng 0 tới 65535 |
| `ushort Port` | Lấy từ `-port`; mặc định 7777 |
| `string LogFile` | Lấy từ `-logFile`; `null` thì log ghi ra standard output |
| `IReadOnlyList<string> Remaining` | Các đối số `Parse` không đọc, theo thứ tự |
| `FomoxaRegistry Registry` | Bắt buộc. Điền bằng `FomoxaAdapters.RegisterAll` được sinh ra |
| `NetworkSettings Settings` | Mặc định `new NetworkSettings()`. Timing mode phải là `TimingMode.Tick` |
| `ITransportFactory Transport` | Mặc định `new UdpTransportFactory()` |
| `IPhysicsScenes Physics` | Mặc định `null`. `ServerRunner` không dispose nó |
| `string SceneFolder` | Mặc định là `Scenes` trong `AppContext.BaseDirectory` |
| `IReadOnlyList<uint> BootScenes` | Mặc định rỗng |
| `bool Listen` | Mặc định `true`: `Run` bắt đầu lắng nghe trên `Port` |
| `bool StopOnSignal` | Mặc định `true`: `SIGTERM` và `SIGINT` gọi `Stop` trong lúc `Run` chạy |

Chỉ có thể lấy instance qua `Parse`.

### ServerRunner <a href="#serverrunner" id="serverrunner"></a>

| Member | Ý nghĩa |
|---|---|
| `ServerRunner(ServerRunnerOptions options)` | Tạo `NetworkManager`. Ném `ArgumentNullException` khi `options` hoặc `options.Registry` là `null`, và `ArgumentException` với timing mode khác `Tick` hoặc boot scene không có scene file |
| `NetworkManager NetworkManager` | Manager của server này |
| `int Run()` | Lắng nghe khi `Listen` bật, chạy các frame cho tới `Stop`, rồi ngừng lắng nghe và trả về 0. Trả về 1 sau khi đã log một exception từ việc lắng nghe hoặc từ một frame. Mỗi frame chạy mọi tick đã tới hạn, rồi process ngủ tới tick kế tiếp. Gọi lần thứ hai ném `InvalidOperationException` |
| `void Stop()` | Kết thúc `Run` sau frame hiện tại. Gọi được từ bất kỳ thread nào |

### PrefabRegistry, các member của console <a href="#prefabregistry-console-members" id="prefabregistry-console-members"></a>

| Member | Ý nghĩa |
|---|---|
| `void Register(uint prefabId, uint fingerprint, Func<NetworkBehaviour[]> createBehaviours, PrefabOptions options = null)` | Khai báo một prefab. `createBehaviours` trả về các behaviour mới theo thứ tự behaviour index; hàm chạy một lần cho mỗi object được tạo. Ném `ArgumentNullException` với hàm `null`, `ArgumentOutOfRangeException` với prefab id 0 hoặc `WarmupCount` âm, và `ArgumentException` với prefab id đã đăng ký. Việc tạo object ném `InvalidOperationException` khi hàm trả về `null`, một behaviour `null`, một behaviour thuộc object khác hoặc một behaviour đặt trên body con mà prefab không có |
| `void RegisterSceneBehaviour<T>(Func<T> create) where T : NetworkBehaviour` | Khai báo cách tạo các behaviour type `T` trên scene object, theo khóa `typeof(T).FullName`. Ném `ArgumentNullException` với `null` và `ArgumentException` với type đã đăng ký |

### PrefabOptions <a href="#prefaboptions" id="prefaboptions"></a>

| Member | Mặc định | Ý nghĩa |
|---|---|---|
| `PrefabBodies Bodies` | `null` | Body gốc và các body con của prefab; xem [physics](physics.md#bodies-of-prefabs) |
| `bool Pooled` | `false` | Giữ các object đã despawn cho `Take` |
| `int WarmupCount` | 0 | Số object tạo sẵn cho pool khi server khởi động |
| `bool DespawnWithOwner` | `true` | Despawn object khi owner của nó ngắt kết nối |
| `NetworkVisibility Visibility` | `Rule` | Thiết lập [observer](../objects/observers.md) của object |
| `IReadOnlyList<IObserverRule> ObserverRules` | rỗng | Các [observer rule riêng](../objects/observers.md#rules-of-one-object) của object; khi khác rỗng, chúng thay `ServerManager.ObserverRule` cho object đó |
| `bool LagCompensated` | `false` | Giữ lịch sử tư thế của các body cho [lag compensation](../physics/lag-compensation.md) |

`Register` chép các option, nên sửa instance sau đó không có tác dụng.

### PrefabBodies <a href="#prefabbodies" id="prefabbodies"></a>

Trong namespace `Fomoxa.Networking.Simulation`. Các body của một prefab, là class bất biến.

| Member | Ý nghĩa |
|---|---|
| `PrefabBodies(BodyDesc2D? body2D = null, BodyDesc? body = null, IEnumerable<BodyDesc2D> childBodies2D = null, IEnumerable<BodyDesc> childBodies = null)` | Chép các danh sách; `null` là danh sách rỗng |
| `BodyDesc2D? Body2D`, `BodyDesc? Body` | Body gốc của từng chiều không gian, hoặc `null`. Vị trí và góc quay của nó không được dùng |
| `IReadOnlyList<BodyDesc2D> ChildBodies2D`, `IReadOnlyList<BodyDesc> ChildBodies` | Các body con theo thứ tự hierarchy, mỗi body có vị trí và góc quay so với gốc |

### BehaviourPlacement <a href="#behaviourplacement" id="behaviourplacement"></a>

| Member | Ý nghĩa |
|---|---|
| `T OnBody<T>(this T behaviour, ChildBody body) where T : NetworkBehaviour` | Đặt một behaviour của prefab lên một [body con](physics.md#several-bodies) và trả lại behaviour đó. Ném `ArgumentNullException` với `null` và `InvalidOperationException` với behaviour đã thuộc một object |

### AnimatorLayout <a href="#animatorlayout" id="animatorlayout"></a>

Mô tả các parameter của một animator controller cho `NetworkAnimator` ở console.

| Member | Ý nghĩa |
|---|---|
| `AddFloat(string name)`, `AddInteger(string name)`, `AddBool(string name)`, `AddTrigger(string name)` | Thêm một parameter. Khai báo theo thứ tự của controller. Tên rỗng hoặc trùng ném `ArgumentException` |
| `int LayerCount` | Số layer của controller, mặc định 1. Nhỏ hơn 1 ném `ArgumentOutOfRangeException` |

Layout gửi tới client là một hash FNV-1a của các tên và loại cùng số layer, giống giá trị Unity tính từ controller, nên client có controller khác sẽ log lỗi và bỏ qua state của animator.

### Constructor của các component dựng sẵn <a href="#constructors-of-the-built-in-components" id="constructors-of-the-built-in-components"></a>

| Constructor | Đối số |
|---|---|
| `NetworkTransform(bool syncPosition = true, bool syncRotation = true, bool syncScale = false, float positionThreshold = 0.01f, float rotationThreshold = 0.1f, float scaleThreshold = 0.01f, bool ownerAuthority = false)` | Các trường của Inspector, với giá trị mặc định của nó |
| `NetworkAnimator(AnimatorLayout layout, float floatStep = 0.01f, bool ownerAuthority = false)` | Các parameter và các trường của Inspector. Layout được chép |
| `ObserverRange(float radius = 50f)` | Bán kính |
| `NetworkTrigger()`, `NetworkTrigger2D()`, `NetworkCollision()`, `NetworkCollision2D()` | Không có |

## Các type dùng chung <a href="#shared-types" id="shared-types"></a>

### NetworkManager <a href="#networkmanager" id="networkmanager"></a>

| Member | Ý nghĩa |
|---|---|
| `ServerManager ServerManager`, `TimeManager TimeManager` | Các manager mô tả trong [server](../connections/server.md) và [tick](../concepts/tick.md) |
| `PrefabRegistry Prefabs` | Các prefab của manager này |
| `NetworkLog Log` | Log của ứng dụng và của package |
| `void FindBehaviours<T>(List<T> into) where T : class` | Xóa `into` rồi thêm các behaviour type `T` của mọi object đã spawn ở server, sắp theo object id rồi behaviour index. Ném `ArgumentNullException` với `null` |
| `bool TryGetObject(IPhysicsWorld2D world, BodyHandle body, out NetworkObject networkObject)`, và dạng `IPhysicsWorld` | Network object sở hữu một body của world. `false` với body tĩnh của level, body thuộc world của manager khác, hoặc world `null` |

### PrefabRegistry, member dùng chung <a href="#prefabregistry-shared-member" id="prefabregistry-shared-member"></a>

| Member | Ý nghĩa |
|---|---|
| `NetworkObject Take(uint prefabId, Vector3 position, Quaternion rotation, NetworkScene scene = default)` | Một object của prefab ở tư thế đó, chưa spawn, lấy từ pool khi prefab có pool và có object đang chờ. Ném `ArgumentException` với prefab id chưa đăng ký và với scene instance mà server này chưa load |

### NetworkObject <a href="#networkobject" id="networkobject"></a>

| Member | Ý nghĩa |
|---|---|
| `uint ObjectId` | Id của object đã spawn; 0 khi chưa spawn |
| `uint PrefabId`, `ulong SceneObjectId` | Prefab id, 0 với scene object; scene object id, 0 với object của prefab |
| `ulong OwnerId`, `bool IsOwner` | Peer sở hữu object; client cục bộ có sở hữu nó hay không |
| `bool IsSpawned` | Object đã spawn hay chưa. Dùng nó thay cho so sánh với `null`, vốn chỉ nhận ra object đã bị hủy trong Unity |
| `NetworkManager NetworkManager` | Manager khi đã spawn; nếu không thì `null` |
| `bool DespawnWithOwner`, `NetworkVisibility Visibility`, `bool LagCompensated` | Như trong `PrefabOptions`. Đặt chúng trước `Spawn` |
| `IReadOnlyList<IObserverRule> ObserverRules` | Như trong `PrefabOptions`. Đặt khi object đang spawn thì observer của nó được tính lại |
| `IReadOnlyList<NetworkBehaviour> Behaviours` | Các behaviour theo thứ tự behaviour index |
| `Vector3 Position`, `Quaternion Rotation` | Tư thế trong world space. Khi có body, là tư thế của body |
| `Vector3 LocalPosition`, `Quaternion LocalRotation`, `Vector3 LocalScale` | Tư thế so với parent; khi không có parent, là tư thế trong world |
| `void SetLocalPose(Vector3 position, Quaternion rotation)` | Đặt cả hai trong một lần gọi |
| `NetworkObject Parent` | Network object cha, hoặc `null` |
| `void SetParent(NetworkObject parent, bool keepWorldPose = true)` | Đổi parent của một object đã spawn qua `ServerManager.SetParent`; `null` bỏ parent. Ném `InvalidOperationException` khi object chưa spawn ở server |
| `bool Active`, `bool ActiveInTree` | Cờ active của chính object; object và mọi parent của nó có đều active hay không |
| `NetworkScene Scene` | Network scene instance của object; `default` nếu không có |
| `PhysicsBody2D PhysicsBody2D`, `PhysicsBody PhysicsBody` | Body gốc khi đã spawn và có physics backend |
| `IReadOnlyList<PhysicsBody2D> PhysicsBodies2D`, `IReadOnlyList<PhysicsBody> PhysicsBodies` | Body gốc, nếu có, rồi tới các body con |
| `IPhysicsWorld2D PhysicsWorld2D`, `IPhysicsWorld PhysicsWorld` | Các world của scene instance chứa object; `null` khi không có physics backend |
| `T GetBehaviour<T>()`, `bool TryGetBehaviour<T>(out T behaviour)`, `void GetBehaviours<T>(List<T> into)` | Behaviour đầu tiên, hoặc mọi behaviour, type `T` trong `Behaviours`. `T` là class hoặc interface |

### NetworkBehaviour <a href="#networkbehaviour" id="networkbehaviour"></a>

| Member | Ý nghĩa |
|---|---|
| `NetworkObject NetworkObject` | Object của behaviour |
| `NetworkManager NetworkManager`, `NetworkLog Log` | Manager của object và log của nó; `null` khi object chưa spawn |
| `byte BehaviourIndex` | Vị trí của behaviour trong `Behaviours` |
| `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>` | Các method cùng tên của `NetworkObject`, gọi trên object của behaviour |
| `OnStartServer`, `OnStopServer`, `OnStartClient`, `OnStopClient`, `OnOwnerChangedServer`, `OnOwnerChangedClient`, `OnSceneChangedServer`, `OnSceneChangedClient` | Các [callback](../reference/callbacks.md). Console chỉ gọi các callback phía server |
| `OnGatherInput`, `OnApplyInput`, `OnCaptureState`, `OnRestoreState`, `OnReconciled`, `IsPredicting`, `IsReplaying`, `ReconcileCount` | [Prediction](../prediction/overview.md) |
| `SetStateDirty`, `SendServerRpc`, `SendObserversRpc`, `SendTargetRpc` | [State](../synchronization/state.md) và [RPC](../messaging/rpc.md); code được sinh gọi chúng |

### Các component dựng sẵn <a href="#built-in-components" id="built-in-components"></a>

| Type | Member dùng chung | Chỉ có trong Unity |
|---|---|---|
| `NetworkTransform` | `SyncPosition`, `SyncRotation`, `SyncScale`, `OwnerAuthority`, `Teleport()` | `Visual`, `SmoothingTime`, `InterpolationTicks`, `OwnerInterpolationTicks`, `OwnerSampleFilter`, `IsOwnerSending`, `LastCorrection`, `OnCorrected`, `DrawCorrections`, `CorrectionSeconds` |
| `NetworkAnimator` | `SetTrigger`, `ResetTrigger`, `SetBool`, `SetFloat`, `SetInteger`, `GetBool`, `GetFloat`, `GetInteger` theo tên parameter; `Speed`; `SetLayerWeight(layer, weight)`; `FloatStep`; `OwnerAuthority`; `Timeline`, `Play`, `GetCurrentState`, `GetNormalizedTime`, `IsFinished` của [dòng thời gian animation](../synchronization/animation-timeline.md) | `Animator`, `OwnerStateFilter`, `SetTrigger(int hash)` |
| `NetworkTrigger2D`, `NetworkTrigger` | `OnContactEnter`, `OnContactExit` | `OnEnter`, `OnExit`, `Touching`, `AdditionalSize`, `Attach`, `Detach`, `IsAttached` |
| `NetworkCollision2D`, `NetworkCollision` | `OnContactEnter`, `OnContactExit`, `GetContactPoints(in NetworkContact other, List<ContactPointInfo2D> into)` (3D: `ContactPointInfo`), trả về số điểm | Giống các trigger |
| `ObserverRange` | `Radius` | |
| `NetworkMessageBehaviour` | `NetworkManager` (đọc và ghi), và cho code được sinh: `SendServerMessage`, `SendClientMessage`, `BroadcastClientMessage` | `OnEnable`, `OnDisable` |
| `NetworkAuthenticator` | `RegisterServer`, `OnServerAuthenticating`, `RegisterClient`, `OnClientAuthenticating`, và các method gửi cho code được sinh | |

`NetworkContact` có `BodyHandle Body`, body kia, và `NetworkObject Object`, network object của body đó hoặc `null`.

Ở console, `NetworkAnimator` giữ các parameter trong bộ nhớ và gửi chúng đi:

- Tên không có trong layout, hoặc parameter khác loại, ném `ArgumentException`; tên `null` ném `ArgumentNullException`. Trong Unity, cùng các lời gọi đó ném cùng các exception đó theo parameter của `Animator`.
- `ResetTrigger` kiểm tên và loại nhưng không rút lại một trigger đã được tính để gửi.
- `SetLayerWeight(0, weight)` không có tác dụng, vì trọng số của base layer không được gửi. Layer nhỏ hơn 0 hoặc từ `LayerCount` trở lên ném `ArgumentOutOfRangeException`.
- `Speed` bắt đầu ở 1; parameter và trọng số bắt đầu ở 0 hoặc `false`, kể cả khi một object trong pool được dùng lại.
- Layer có state trong dòng thời gian gửi hash của state dòng thời gian và một bộ đếm lần bắt đầu, như mô tả ở [client thấy gì](../synchronization/animation-timeline.md#what-clients-see). Các layer khác gửi state 0.
- Khi owner quyết định (`OwnerAuthority`), parameter của owner thay cho giá trị đang lưu và `SetTrigger` ném `InvalidOperationException`.

Ở console, `NetworkMessageBehaviour` đăng ký các handler `[ServerMessage]` của nó khi `NetworkManager` được đặt và gỡ chúng khi nó được đặt về `null`. Các method gửi ném `InvalidOperationException` khi nó chưa có manager; `SendServerMessage` trả về `SendResult.NotConnected`. `ObserverRange.Radius` được `DistanceObserverRule` dùng cho object của nó.

## Hàm hỗ trợ <a href="#helpers" id="helpers"></a>

Các type này nằm trong Core, nên code Unity cũng dùng được.

### FomoxaMath <a href="#fomoxamath" id="fomoxamath"></a>

Một class static. `t`, khoảng cách và góc là `float`.

| Member | Kết quả |
|---|---|
| `XY(Vector3 v)` | `(v.X, v.Y)` |
| `WithZ(Vector2 v, float z)` | `(v.X, v.Y, z)` |
| `Lerp(from, to, t)` cho `float`, `Vector2`, `Vector3` | `from + (to - from) × clamp(t, 0, 1)`. `Vector3.Lerp` của .NET không kẹp `t` |
| `MoveTowards(current, target, maxDistance)` cho `float`, `Vector2`, `Vector3` | `target` khi khoảng cách từ `current` tới nó không quá `maxDistance`; nếu không thì `current` dời một đoạn `maxDistance` về phía `target` |
| `ClampLength(value, maxLength)` cho `Vector2`, `Vector3` | `value` khi độ dài của nó không quá `maxLength`; nếu không thì `value × maxLength / length` |
| `SmoothDamp(current, target, ref velocity, smoothTime, maxSpeed, deltaTime)` cho `float`, `Vector2`, `Vector3` | Xem bên dưới |
| `ToYawPitchRoll(Quaternion q)` | `(yaw, pitch, roll)` sao cho `Quaternion.CreateFromYawPitchRoll(yaw, pitch, roll)` cho ra `q`. Với `q` đã chuẩn hóa: pitch `= asin(clamp(2(WX − YZ), −1, 1))`, yaw `= atan2(2(WY + XZ), 1 − 2(X² + Y²))`, roll `= atan2(2(WZ + XY), 1 − 2(X² + Z²))`. Khi `|sin pitch| > 1 − 10⁻⁶`, roll bằng 0 và yaw `= 2 atan2(Y, W)` |
| `FromAngle2D(float angle)` | Phép quay một góc `angle` quanh trục Z |
| `LookRotation(Vector3 forward, Vector3 up)` | Phép quay đưa `Vector3.UnitZ` về `forward` và `Vector3.UnitY` về phía `up`. Identity khi `forward` bằng 0. Khi `up` song song với `forward`, dùng `Vector3.UnitY` thay thế, hoặc `Vector3.UnitX` khi `forward` thẳng đứng |
| `Angle(Vector3 from, Vector3 to)` | `acos(clamp(from · to / (|from| |to|), −1, 1))`, trong [0, π]; 0 khi một trong hai bằng 0 |
| `SignedAngle2D(Vector2 from, Vector2 to)` | `atan2(from.X to.Y − from.Y to.X, from · to)`, dương theo chiều ngược kim đồng hồ, trong [−π, π] |
| `DegreesToRadians(d)`, `RadiansToDegrees(r)` | `d × π / 180`, `r × 180 / π` |
| `Sign(float value)` | 1 khi `value ≥ 0`, nếu không thì −1. `MathF.Sign` trả về 0 với 0 |
| `Approximately(a, b, tolerance)` | `|a − b| ≤ tolerance` |
| `Repeat(float value, float length)` | `value − floor(value / length) × length`, trong [0, `length`). Ném `ArgumentOutOfRangeException` nếu không có `length > 0` |

`SmoothDamp` đưa `current` về phía `target` như một lò xo giảm chấn tới hạn với `ω = 2 / smoothTime`, và cập nhật `velocity`:

```text
offset = current − target, its length clamped to maxSpeed × smoothTime
decay  = exp(−ω × deltaTime)
drift  = (velocity + ω × offset) × deltaTime
velocity ← (velocity − ω × drift) × decay
result   = target + (offset + drift) × decay
```

Với `deltaTime ≤ 0` nó trả về `current` và giữ nguyên `velocity`. Với `smoothTime ≤ 0` nó trả về `target` và đặt `velocity` về 0. Trong code tick, truyền `(float)TimeManager.TickDelta` làm `deltaTime`.

### BoundingBox, BoundingBox2D <a href="#boundingbox-boundingbox2d" id="boundingbox-boundingbox2d"></a>

Các struct chỉ đọc cho hộp song song với các trục.

| Member | Ý nghĩa |
|---|---|
| `BoundingBox(Vector3 corner, Vector3 oppositeCorner)` | Hộp nằm giữa hai góc đối nhau, theo thứ tự bất kỳ |
| `static FromCenterSize(center, size)` | Hộp có tâm và kích thước đó; dùng giá trị tuyệt đối của `size` |
| `Min`, `Max`, `Center`, `Size` | Các góc, `(Min + Max) / 2` và `Max − Min` |
| `Contains(point)` | Điểm nằm trong hoặc trên biên hay không |
| `Intersects(other)` | Hai hộp chồng lên nhau hoặc chạm nhau hay không |

### TickTimer <a href="#ticktimer" id="ticktimer"></a>

Một struct chỉ đọc hết hạn tại một tick. `default(TickTimer)` là timer không chạy.

| Member | Ý nghĩa |
|---|---|
| `static FromTicks(TimeManager time, uint ticks)` | Hết hạn tại `time.Tick + ticks` |
| `static FromSeconds(TimeManager time, double seconds)` | `FromTicks` với `ceiling(seconds × TickRate)` tick. Ném `ArgumentOutOfRangeException` với `seconds` âm hoặc quá lớn |
| `bool IsRunning` | Timer có được tạo bằng `FromTicks` hoặc `FromSeconds` hay không |
| `bool Expired(TimeManager time)` | Timer đang chạy và đã tới tick hết hạn hay chưa |
| `uint RemainingTicks(TimeManager time)` | Số tick còn lại tới khi hết hạn; 0 khi đã hết hạn hoặc không chạy |

Các method ném `ArgumentNullException` khi `time` là `null`. Giữ timer trong một field và kiểm nó trong một tick:

```csharp
private TickTimer respawn;

private void Die()
{
    respawn = TickTimer.FromSeconds(NetworkManager.TimeManager, 3);
}

private void ServerTick()
{
    if (respawn.Expired(NetworkManager.TimeManager))
    {
        respawn = default;
        Respawn();
    }
}
```

### SeededRandom <a href="#seededrandom" id="seededrandom"></a>

Bộ sinh số ngẫu nhiên có state riêng. Cùng seed cho cùng một dãy trong Unity và ở console.

| Member | Ý nghĩa |
|---|---|
| `SeededRandom(ulong seed)` | Khởi tạo state từ seed |
| `uint NextUInt()` | Giá trị 32 bit kế tiếp |
| `ulong NextULong()` | Hai giá trị: giá trị đầu là 32 bit cao |
| `float NextFloat()` | 24 bit cao của `NextUInt()` chia cho 2²⁴, trong [0, 1) |
| `float Range(float min, float max)` | `min + (max − min) × NextFloat()`, trong [`min`, `max`) |
| `int Range(int min, int maxExclusive)` | Một số nguyên phân bố đều trong [`min`, `maxExclusive`), không lệch. Ném `ArgumentOutOfRangeException` khi `maxExclusive ≤ min` |

Thuật toán là xoshiro128\*\*. Constructor chạy SplitMix64 hai lần từ `seed`; nửa thấp và nửa cao của kết quả thứ nhất thành word 0 và 1 của state, của kết quả thứ hai thành word 2 và 3. State toàn số 0 thì word 0 được đặt bằng 1.

### NetworkLog <a href="#networklog" id="networklog"></a>

| Member | Ý nghĩa |
|---|---|
| `Info(string message)` | Thông tin |
| `Warning(string message)` | Cảnh báo |
| `Error(string message)` | Lỗi |
| `Exception(Exception error)` | Một exception |

Trong Unity các lời gọi này đi tới `Debug.Log`, `Debug.LogWarning`, `Debug.LogError` và `Debug.LogException`. Ở console chúng là các dòng trên standard output, hoặc trong file của `-logFile`, với tiền tố `Warning: `, `Error: ` và `Exception: ` cho ba loại sau.

### Bổ sung cho TimeManager <a href="#timemanager-additions" id="timemanager-additions"></a>

`TimeManager.TickTime` là `Tick × TickDelta`, thời điểm của tick tính bằng giây kể từ khi server bắt đầu chạy tick.
