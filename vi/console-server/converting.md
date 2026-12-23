# Chuyển mã server Unity

Trang này dành cho game mà server đã chạy trong Unity với `com.fomoxa.networking`. Bạn tự chuyển mã server của mình, từng class một, thành [class dùng chung](runtime.md#shared-classes) mà cả Unity lẫn project console đều biên dịch. Class đã chuyển vẫn chạy trong Unity, nên server Unity và client của nó vẫn hoạt động giữa hai lần chuyển, và sau mỗi class bạn có thể so server console với server Unity.

## Thứ tự công việc <a href="#the-order-of-the-work" id="the-order-of-the-work"></a>

1. Liệt kê các class mà server chạy: các class `NetworkBehaviour` trên prefab và scene object, cùng code game mà chúng gọi. Class chỉ client chạy, như giao diện, camera và hiệu ứng, giữ nguyên.
2. Với mỗi class, thêm `partial` nếu chưa có, chuyển phần chỉ Unity chạy sang một file thứ hai đặt theo tên class, như `CoinSpawner.Unity.cs`, và thay API Unity trong file chính theo các [bảng](#correspondence-tables) bên dưới.
3. Thêm file chính vào các mục `Compile` của [project console](project.md#the-project-file), và đăng ký class trong `Program.cs`: [`Prefabs.Register`](runtime.md#prefabs) cho prefab, [`RegisterSceneBehaviour`](runtime.md#scene-objects-and-boot-scenes) cho scene object.
4. Build project console. Mỗi lỗi biên dịch nêu tên một type hoặc member của Unity mà file chính vẫn dùng.
5. Chạy server console, kết nối một client Unity, và chơi phần game mà class đó điều khiển.

API server không cam kết cho cùng kết quả với các hàm Unity mà nó thay thế. `FomoxaMath.SmoothDamp`, `SeededRandom` và các hàm thay thế khác theo công thức trong [trang tham chiếu](reference.md#helpers), nên giá trị tính bằng chúng có thể khác giá trị của server Unity. Hãy kiểm các luật game phụ thuộc vào những giá trị đó bằng cách chơi thử.

## Ví dụ: bộ sinh coin <a href="#example-a-coin-spawner" id="example-a-coin-spawner"></a>

Một scene object của game scene sinh một coin mỗi hai giây ở vị trí ngẫu nhiên quanh nó, giữ tối đa năm coin, gỡ mỗi coin sau sáu giây, và phát một âm thanh trên các client cho mỗi coin mới. Prefab coin có một `NetworkTransform` và một behaviour `Coin` không có code riêng. Trước khi chuyển, `Assets/Network/CoinSpawner.cs` là:

```csharp
using System.Collections;
using Fomoxa.Networking;
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner : NetworkBehaviour
    {
        [SerializeField] private NetworkObject coinPrefab;
        [SerializeField] private float interval = 2f;
        [SerializeField] private float coinLifetime = 6f;
        [SerializeField] private int maxCoins = 5;
        [SerializeField] private float halfWidth = 8f;
        [SerializeField] private float halfHeight = 4f;
        [SerializeField] private AudioSource spawnSound;

        public override void OnStartServer()
        {
            StartCoroutine(SpawnCoins());
        }

        private IEnumerator SpawnCoins()
        {
            while (true)
            {
                yield return new WaitForSeconds(interval);
                if (FindObjectsByType<Coin>().Length >= maxCoins)
                {
                    continue;
                }

                Vector3 position = transform.position + new Vector3(Random.Range(-halfWidth, halfWidth), Random.Range(-halfHeight, halfHeight), 0f);
                NetworkObject coin = Instantiate(coinPrefab, position, Quaternion.identity);
                NetworkManager.ServerManager.Spawn(coin);
                StartCoroutine(RemoveLater(coin));
                SendCoinSpawnedObserversRpc();
                Debug.Log($"coin {coin.ObjectId} at {position}, {Time.time:F1} s");
            }
        }

        private IEnumerator RemoveLater(NetworkObject coin)
        {
            yield return new WaitForSeconds(coinLifetime);
            if (coin != null && coin.IsSpawned)
            {
                NetworkManager.ServerManager.Despawn(coin);
            }
        }

        [ClientRpc]
        private void CoinSpawned()
        {
            spawnSound.Play();
        }
    }
}
```

Sau khi chuyển, `Assets/Network/CoinSpawner.cs` là file dùng chung:

```csharp
using System;
using System.Collections.Generic;
using System.Numerics;
using Fomoxa.Networking;
using Generated;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner : NetworkBehaviour
    {
        public float Interval = 2f;
        public float CoinLifetime = 6f;
        public int MaxCoins = 5;
        public float HalfWidth = 8f;
        public float HalfHeight = 4f;

        private readonly List<Coin> coins = new List<Coin>();
        private readonly List<(NetworkObject Coin, TickTimer Removal)> removals = new List<(NetworkObject Coin, TickTimer Removal)>();
        private TimeManager time;
        private SeededRandom random;
        private TickTimer nextCoin;

        public override void OnStartServer()
        {
            time = NetworkManager.TimeManager;
            random = new SeededRandom((ulong)DateTime.UtcNow.Ticks);
            nextCoin = TickTimer.FromSeconds(time, Interval);
            time.OnTick += SpawnCoins;
        }

        public override void OnStopServer()
        {
            time.OnTick -= SpawnCoins;
        }

        private void SpawnCoins()
        {
            RemoveExpiredCoins();
            if (!nextCoin.Expired(time))
            {
                return;
            }

            nextCoin = TickTimer.FromSeconds(time, Interval);
            NetworkManager.FindBehaviours(coins);
            if (coins.Count >= MaxCoins)
            {
                return;
            }

            Vector3 position = NetworkObject.Position + new Vector3(random.Range(-HalfWidth, HalfWidth), random.Range(-HalfHeight, HalfHeight), 0f);
            NetworkObject coin = NetworkManager.Prefabs.Take(FomoxaPrefabs.CoinId, position, Quaternion.Identity);
            NetworkManager.ServerManager.Spawn(coin);
            removals.Add((coin, TickTimer.FromSeconds(time, CoinLifetime)));
            SendCoinSpawnedObserversRpc();
            Log.Info($"coin {coin.ObjectId} at {position}, {time.TickTime:F1} s");
        }

        private void RemoveExpiredCoins()
        {
            for (int index = removals.Count - 1; index >= 0; index--)
            {
                (NetworkObject coin, TickTimer removal) = removals[index];
                if (!removal.Expired(time))
                {
                    continue;
                }

                removals.RemoveAt(index);
                if (coin.IsSpawned)
                {
                    NetworkManager.ServerManager.Despawn(coin);
                }
            }
        }

        [ClientRpc]
        private void CoinSpawned()
        {
            PlaySpawnSound();
        }

        partial void PlaySpawnSound();
    }
}
```

`Assets/Network/CoinSpawner.Unity.cs` giữ phần âm thanh:

```csharp
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner
    {
        [SerializeField] private AudioSource spawnSound;

        partial void PlaySpawnSound()
        {
            spawnSound.Play();
        }
    }
}
```

Những gì đã đổi:

- **Các coroutine** thành một handler của `TimeManager.OnTick` với hai loại `TickTimer`: `nextCoin` cho khoảng thời gian giữa hai coin, và mỗi coin một timer trong `removals` cho thời gian tồn tại của nó. `OnStopServer` gỡ handler. Timer đếm theo tick nguyên, nên thời gian tính bằng giây được làm tròn lên tick kế tiếp.
- **`Instantiate` và field prefab coin** thành `NetworkManager.Prefabs.Take` với hằng sinh ra `FomoxaPrefabs.CoinId`. `Take` trả về một object chưa spawn, như `Instantiate`, nên `Spawn` giữ nguyên.
- **`FindObjectsByType<Coin>`** thành `NetworkManager.FindBehaviours(coins)`, hàm này điền vào một list mà class giữ các behaviour `Coin` của các object đã spawn.
- **`Random.Range`** thành một field `SeededRandom`. Ở đây seed lấy từ đồng hồ, nên mỗi lần chạy cho vị trí khác; seed cố định cho cùng các vị trí ở mọi lần chạy.
- **`transform.position`, `Vector3` và `Quaternion.identity`** thành `NetworkObject.Position` và các type của `System.Numerics`.
- **`coin != null`** bị bỏ: `IsSpawned` là phép kiểm đúng ở cả hai phía.
- **`Debug.Log` và `Time.time`** thành `Log.Info` và `TimeManager.TickTime`.
- **Các field `[SerializeField]`** thành field public có giá trị khởi tạo là giá trị ở console. Trong Unity, Inspector vẫn đặt được chúng nhưng theo tên mới, nên hãy đặt lại trên scene object. Field `AudioSource` nằm trong file Unity, vì chỉ Unity có type này.
- **RPC** giữ tên, nên Editor sinh cùng model và client không cần đổi gì. Thân của nó gọi partial method `PlaySpawnSound`, mà chỉ file Unity cài.

`Coin` không dùng API Unity, nên nó là class dùng chung ngay từ đầu. Project console biên dịch `Coin.cs` và `CoinSpawner.cs`, nhưng không biên dịch `CoinSpawner.Unity.cs`, và `Program.cs` đăng ký cả hai class rồi đọc game scene, nơi bộ sinh coin là một scene object:

```csharp
options.BootScenes = new[] { FomoxaScenes.GameId };

var runner = new ServerRunner(options);
NetworkManager manager = runner.NetworkManager;
manager.Prefabs.Register(FomoxaPrefabs.CoinId, FomoxaPrefabs.CoinFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Coin() });
manager.Prefabs.RegisterSceneBehaviour(() => new CoinSpawner());
```

## Ví dụ: người chơi của Red Runner <a href="#example-the-red-runner-player" id="example-the-red-runner-player"></a>

[Bước 14](../examples/redrunner/rapier-and-console/step-14-server-api.md) của ví dụ Red Runner chuyển một game thật theo cách này, trong commit [`39d292a`](https://github.com/fomoxa/RedRunner/commit/39d292a8efc627fc9b4f33231e8c39952daa470f). `NetworkPlayer` giữ luật của nó trong `Networking/NetworkPlayer.cs` và chuyển animation của nhân vật, phím bấm và màn hình bắt đầu sang `Networking/Unity/NetworkPlayer.Unity.cs`. Trước đó, bước input của nó chạy code chuyển động riêng của nhân vật:

```csharp
protected override void OnApplyInput(InputContext context)
{
    float tickDelta = (float)NetworkManager.TimeManager.TickDelta;
    bool fresh = !context.Repeated;
    float axis = context.RepeatedTicks > m_MaxRepeatedTicks ? 0f : move;
    m_Character.Simulate(axis, fresh && jump, fresh && roll, tickDelta, !context.Replaying);
    HoldWhileDead();
}
```

Sau đó, trong file dùng chung:

```csharp
protected override void OnApplyInput(InputContext context)
{
    PhysicsBody2D body = NetworkObject.PhysicsBody2D;
    if (!body.IsValid || !TryGetLevel(out CataloguePlayer player))
    {
        return;
    }

    float tickDelta = (float)NetworkManager.TimeManager.TickDelta;
    bool fresh = !context.Repeated;
    float axis = context.RepeatedTicks > player.MaxRepeatedTicks ? 0f : move;
    bool jumping = fresh && jump;
    RunnerActions actions = m_Motion.Simulate(body, SettingsOf(player), axis, jumping, fresh && roll, jumping && Grounded(), dead, tickDelta);
    if (!dead)
    {
        Vector3 scale = NetworkObject.LocalScale;
        scale.X = m_Motion.Facing;
        NetworkObject.LocalScale = scale;
    }

    Simulated(actions, !context.Replaying);
    HoldWhileDead();
}
```

- **Giá trị trong Inspector,** `m_MaxRepeatedTicks` và các thông số chạy của `RedCharacter`, được đọc từ level catalogue mà game vốn đã xuất từ prefab người chơi. File Unity giữ field `m_MaxRepeatedTicks` để bước xuất đọc được nó.
- **Chuyển động** chạy trên body Rapier của object, `NetworkObject.PhysicsBody2D`, bằng class `RunnerMotion` của game, và hướng mặt là scale X của `NetworkObject.LocalScale`.
- **Hiệu ứng nhảy và lăn** đi qua partial method `Simulated`, mà file Unity cài bằng `RedCharacter.Present`.

## Ví dụ: người chơi của infra demo <a href="#example-the-infra-demo-player" id="example-the-infra-demo-player"></a>

[Infra demo](../examples/infra-demo/README.md) chuyển class `Player` của nó theo cùng cách, trong commit [`c7c64ff`](https://github.com/fomoxa/fomoxa-infra-demo/commit/c7c64ff5ffe66aae166e566a7c63d564ce32921f). `MyGame/Assets/Network/Player.cs` được client Unity và [pod](../examples/infra-demo/architecture/game-server.md) cùng biên dịch, còn `Player.Unity.cs` giữ input từ bàn phím và bot, log spawn của client và dòng `[Pos]`. `PlayerEntity.cs` của pod, bản thứ hai của code di chuyển, bị xoá. Trước đó, bước input dùng transform và kiểu toán của Unity:

```csharp
protected override void OnApplyInput(InputContext context)
{
    Vector3 direction = Vector3.ClampMagnitude(new Vector3(x, 0f, z), 1f);
    if (direction.sqrMagnitude > 0.0001f)
    {
        transform.rotation = Quaternion.LookRotation(direction, Vector3.up);
    }

    Vector3 position = transform.position;
    float positionX = position.x;
    float positionZ = position.z;
    float feet = position.y - Course.HalfHeight;
    Course.Simulate(ref positionX, ref feet, ref positionZ, ref verticalSpeed, direction.x, direction.z, jump, (float)NetworkManager.TimeManager.TickDelta);
    transform.position = new Vector3(positionX, feet + Course.HalfHeight, positionZ);
```

Sau đó, trong file dùng chung:

```csharp
protected override void OnApplyInput(InputContext context)
{
    Vector3 direction = FomoxaMath.ClampLength(new Vector3(x, 0f, z), 1f);
    if (direction.LengthSquared() > 0.0001f)
    {
        NetworkObject.Rotation = FomoxaMath.LookRotation(direction, Vector3.UnitY);
    }

    Vector3 position = NetworkObject.Position;
    float positionX = position.X;
    float positionZ = position.Z;
    float feet = position.Y - Course.HalfHeight;
    Course.Simulate(ref positionX, ref feet, ref positionZ, ref verticalSpeed, direction.X, direction.Z, jump, (float)NetworkManager.TimeManager.TickDelta);
    NetworkObject.Position = new Vector3(positionX, feet + Course.HalfHeight, positionZ);
```

- **`transform`** thành `NetworkObject.Position` và `NetworkObject.Rotation`, mà `NetworkTransform` của pod gửi đi.
- **`Vector3.ClampMagnitude` và `Quaternion.LookRotation`** thành `FomoxaMath.ClampLength` và `FomoxaMath.LookRotation` trên kiểu `System.Numerics`.
- **`OnGatherInput`** ở lại file dùng chung và gọi partial method `GatherInput`, mà `Player.Unity.cs` cài bằng phím, góc quay của camera hoặc bot.

## Bảng tương ứng <a href="#correspondence-tables" id="correspondence-tables"></a>

Mỗi dòng nêu một type hoặc member của Unity mà code server dùng, và thứ thay nó trong file dùng chung. "File Unity" nghĩa là code chuyển sang file mà chỉ Unity biên dịch, và file dùng chung gọi tới nó qua một `partial` method, như `PlaySpawnSound` ở trên. [Trang tham chiếu](reference.md) liệt kê các member của API server.

### Object và spawn <a href="#objects-and-spawning" id="objects-and-spawning"></a>

| Unity | Code dùng chung |
|---|---|
| `transform`, `gameObject` | `NetworkObject`. Object không có `NetworkObject` không tồn tại ở console |
| `transform.position`, `rotation` | `NetworkObject.Position`, `Rotation`, trong world space |
| `localPosition`, `localRotation`, `localScale` | `NetworkObject.LocalPosition`, `LocalRotation`, `LocalScale` |
| `SetLocalPositionAndRotation` | `NetworkObject.SetLocalPose(position, rotation)` |
| `eulerAngles` | `FomoxaMath.ToYawPitchRoll(rotation)`, tính bằng radian; dựng ngược bằng `Quaternion.CreateFromYawPitchRoll` |
| `transform.parent`, `SetParent` | `NetworkObject.Parent`, `SetParent(parent, keepWorldPose)`. Parent là một network object; `null` bỏ parent |
| `GetComponent<T>`, `TryGetComponent`, `GetComponents<T>` | `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>(list)`, tìm trong các network behaviour của object. `T` có thể là interface |
| `GetComponentInParent<T>` | `NetworkObject.Parent?.GetBehaviour<T>()` |
| `CompareTag` | `TryGetBehaviour<T>` với một type behaviour đánh dấu object. Không có tag |
| `gameObject.SetActive`, `activeInHierarchy` | `NetworkObject.Active`, `ActiveInTree` |
| `gameObject.scene` | `NetworkObject.Scene`, network scene instance; `ServerManager.MoveToScene` chuyển object |
| `gameObject.layer` | Số layer của các collider trong mô tả body; xem [physics](#physics) |
| `Instantiate` | `NetworkManager.Prefabs.Take(prefabId, position, rotation)`, rồi `ServerManager.Spawn`. Id là một hằng của `FomoxaPrefabs` |
| `Destroy(gameObject)` | `ServerManager.Despawn(NetworkObject)`. Object có pool quay về pool |
| `Destroy(gameObject, delay)` | Một `TickTimer`, rồi `Despawn` |
| `obj == null`, `obj != null` với object đã bị hủy | `IsSpawned`. Ở console, object đã despawn không thành `null` |
| `FindObjectsByType<T>` | `NetworkManager.FindBehaviours<T>(list)`, theo thứ tự object id, rồi behaviour index |
| `AddComponent`, `new GameObject` | Không có ở console: object đến từ prefab đã đăng ký và từ scene file |
| `DontDestroyOnLoad`, `Object.name` | Không có ở console. Log `ObjectId` và `PrefabId` thay cho tên |
| `enabled` của component | Không có ở console. Dùng một field của class cho logic có thể tắt, và `PhysicsBody2D.Enabled` cho body |
| `StartCoroutine`, `Invoke`, `WaitForSeconds` | `TimeManager.OnTick` và các field `TickTimer` |
| `WaitForEndOfFrame`, `WaitForSecondsRealtime` | File Unity |

### Toán <a href="#math" id="math"></a>

| Unity | Code dùng chung |
|---|---|
| `Vector2`, `Vector3`: `x`, `y`, `z`, toán tử, `magnitude`, `sqrMagnitude`, `normalized`, `Distance`, `zero` | `System.Numerics.Vector2`, `Vector3`: `X`, `Y`, `Z`, toán tử, `Length()`, `LengthSquared()`, `Vector3.Normalize(v)`, `Vector3.Distance(a, b)`, `Vector3.Zero` |
| `Vector3.up`, `forward`, `right` | `Vector3.UnitY`, `UnitZ`, `UnitX` |
| Chuyển đổi ngầm giữa `Vector3` và `Vector2` | `FomoxaMath.XY(v)`, `FomoxaMath.WithZ(v, z)` |
| `Vector3.Lerp`, `Mathf.Lerp` | `FomoxaMath.Lerp(from, to, t)`, hàm này kẹp `t` vào [0, 1] |
| `LerpUnclamped` | `Vector3.Lerp` của `System.Numerics`, hàm này không kẹp |
| `MoveTowards` | `FomoxaMath.MoveTowards(current, target, maxDistance)` |
| `ClampMagnitude` | `FomoxaMath.ClampLength(value, maxLength)` |
| `SmoothDamp` | `FomoxaMath.SmoothDamp(current, target, ref velocity, smoothTime, maxSpeed, deltaTime)`, với `(float)TimeManager.TickDelta` làm `deltaTime` trong code tick |
| `Quaternion.identity`, `Inverse`, `Slerp`, `rotation * vector` | `Quaternion.Identity`, `Quaternion.Inverse`, `Quaternion.Slerp`, `Vector3.Transform(vector, rotation)` |
| `Quaternion.Euler` | `Quaternion.CreateFromYawPitchRoll(yaw, pitch, roll)`, tính bằng radian; trong 2D, `FomoxaMath.FromAngle2D(angle)` |
| `Quaternion.LookRotation` | `FomoxaMath.LookRotation(forward, up)` |
| `Vector3.Angle`, `Vector2.SignedAngle` | `FomoxaMath.Angle(from, to)`, `FomoxaMath.SignedAngle2D(from, to)`, tính bằng radian |
| `Mathf.Deg2Rad`, `Rad2Deg` | `FomoxaMath.DegreesToRadians(degrees)`, `RadiansToDegrees(radians)` |
| `Mathf.Abs`, `Min`, `Max`, `Sin`, `Cos`, `Exp`, `Log10`, `Round`, `PI` | `MathF` và `Math` của .NET. `MathF.Round` làm tròn giá trị nằm giữa hai số nguyên về số chẵn |
| `Mathf.Clamp`, `CeilToInt` | `Math.Clamp`, `(int)MathF.Ceiling(value)` |
| `Mathf.Sign` | `FomoxaMath.Sign(value)`: 1 với 0, như với số dương. `MathF.Sign` trả về 0 với 0 |
| `Mathf.Approximately` | `FomoxaMath.Approximately(a, b, tolerance)`, với sai số do bạn chọn |
| `Mathf.Repeat` | `FomoxaMath.Repeat(value, length)` |
| `Bounds` | `BoundingBox`, `BoundingBox2D`; hộp bao của một body là `GetBounds` của world chứa nó |
| `Color` | File Unity |

### Thời gian, log, số ngẫu nhiên và dữ liệu <a href="#time-logging-random-numbers-and-data" id="time-logging-random-numbers-and-data"></a>

| Unity | Code dùng chung |
|---|---|
| `Time.deltaTime` trong code tick | `TimeManager.TickDelta` |
| `Time.time` | `TimeManager.TickTime`, số tick nhân độ dài một tick |
| `Time.unscaledTime`, `realtimeSinceStartup` | `System.Diagnostics.Stopwatch` hoặc `DateTime.UtcNow` của .NET |
| `Debug.Log`, `LogWarning`, `LogError`, `LogException` | `Log.Info`, `Warning`, `Error`, `Exception` của behaviour, hoặc `NetworkManager.Log` |
| `Debug.DrawRay`, `Gizmos` | File Unity |
| `Random.Range`, `Random.value` | Một field `SeededRandom`: `Range(min, max)`, `NextFloat()` |
| Field `[SerializeField]` | Field public có giá trị khởi tạo là giá trị ở console. Field có type của Unity và các attribute `Header`, `Range`, `Tooltip` chuyển sang file Unity |
| `[RequireComponent]`, `[DisallowMultipleComponent]` | File Unity. Ở console, phần đăng ký prefab liệt kê các behaviour |
| Thiết lập dạng `ScriptableObject` | Một class C# thường do code của bạn tạo |
| `TextAsset.bytes` | Một `byte[]` mà code dùng chung nhận: file Unity đọc từ asset, chương trình console đọc từ file |
| `UnityEvent` | Một `event Action` của C# |
| `RuntimeInitializeOnLoadMethod` | File Unity. Process console khởi động với các field static mới |
| `SceneManager.LoadScene` cho một level của game | `ServerManager.Scenes`, nạp các [network scene](../objects/scenes.md) |
| `Application.Quit` | `ServerRunner.Stop()` trong chương trình của bạn |
| `Application.isEditor`, `targetFrameRate`, `version` | Không có ở console. Giữ phiên bản game dưới dạng hằng |
| Input, âm thanh, particle, camera, renderer, giao diện | File Unity |

### Network behaviour <a href="#network-behaviours" id="network-behaviours"></a>

Class dùng chung giữ các callback, RPC, state, input và các member prediction của `NetworkBehaviour`. Những gì project Unity đặt trong Inspector, project console đặt trong code:

| Unity | Project console |
|---|---|
| Các component `NetworkBehaviour` của một prefab | Hàm truyền cho `Prefabs.Register`, tạo chúng theo cùng thứ tự |
| Các trường `NetworkObject` của prefab: Despawn With Owner, Visibility, Observer Rules, Lag Compensated, Pooled, Warmup Count | `PrefabOptions` |
| Các trường của `NetworkTransform`, `NetworkAnimator`, `ObserverRange` | Đối số constructor, như `new NetworkTransform(syncScale: true)` |
| Controller `Animator` của một `NetworkAnimator` | Một `AnimatorLayout` với các parameter theo thứ tự của controller |
| Một scene object | `RegisterSceneBehaviour` cho mỗi type behaviour, và scene id trong `BootScenes` hoặc một network scene mà server nạp |
| `NetworkHitboxes` | Không có ở console: các body của object có lag compensation là hitbox của nó |

### Physics <a href="#physics" id="physics"></a>

Console mô phỏng physics bằng [Rapier](physics.md), và client dùng `RapierPhysics`.

| Unity | Code dùng chung |
|---|---|
| `Rigidbody2D.position`, `linearVelocity`, `angularVelocity`, `AddForce` | `NetworkObject.PhysicsBody2D`: `Position`, `Velocity`, `AngularVelocity`, `AddForce`, `AddImpulse` |
| `Rigidbody2D.MovePosition` trên body kinematic | `PhysicsBody2D.Velocity = (target - PhysicsBody2D.Position) / (float)TimeManager.TickDelta` |
| `Rigidbody2D.bodyType` | `PhysicsWorld2D.SetKind(body, kind)` |
| `Rigidbody2D.simulated`, `Collider2D.enabled` | `PhysicsBody2D.Enabled`, cho cả body |
| `Physics2D.IgnoreCollision` | `PhysicsWorld2D.SetCollisionIgnored(a, b, ignored)`, cho một cặp body |
| `Collider2D.bounds` | `PhysicsWorld2D.GetBounds(body)` |
| `Collider2D.offset`, `BoxCollider2D.size`, `isTrigger`, layer của GameObject | `BodyDesc2D` mà code dùng chung khai cho prefab trong `PrefabBodies` của nó, mỗi collider một `ColliderDesc2D` |
| `Rigidbody2D` trên GameObject con của prefab | Một body con trong `PrefabBodies`, và `OnBody(ChildBody.Of2D(index))` cho các behaviour trên GameObject đó; xem [nhiều body](physics.md#several-bodies) |
| `OnTriggerEnter2D`, `OnTriggerExit2D` | `NetworkTrigger2D.OnContactEnter`, `OnContactExit` |
| `OnCollisionEnter2D`, `OnCollisionExit2D`, `Collision2D.contacts` | `NetworkCollision2D.OnContactEnter`, `OnContactExit`, `GetContactPoints(contact, list)` |
| `Collision2D.collider`, `.gameObject` | `NetworkContact.Body`, `NetworkContact.Object` (`null` với level) |
| `Physics2D.Raycast`, `OverlapCircleAll`, `OverlapBoxAll` | `NetworkObject.PhysicsWorld2D`: `Raycast`, `Overlap` với một `BodyShape2D` |
| `RaycastHit2D.collider` | `RayHit2D.Body` và `RayHit2D.ColliderIndex`, và `NetworkManager.TryGetObject(world, body, out networkObject)` |
| `LayerMask.GetMask`, `NameToLayer` | `1 << layer` với các hằng layer trong code của bạn, trong một `QueryFilter` |
| `HingeJoint2D` và các joint khác của prefab | `RapierScenes.SetPrefabJoints`; xem [joint của prefab](../rapier/joints.md#joints-of-prefabs-on-a-console-server) |
| `OnJointBreak2D` | `RapierScenes.JointBroken`; xem [joint gãy được](../rapier/joints.md#joints-that-break) |

Bản 3D làm giống vậy với `PhysicsBody`, `PhysicsWorld`, `NetworkTrigger`, `NetworkCollision` và `BodyDesc`.

### Animator <a href="#animator" id="animator"></a>

| Unity | Code dùng chung |
|---|---|
| `Animator.SetTrigger`, `ResetTrigger`, `SetBool`, `SetFloat`, `SetInteger`, `speed`, `SetLayerWeight` | Các member cùng tên của `NetworkAnimator`, lấy bằng `GetBehaviour<NetworkAnimator>()` |
| `GetBool`, `GetFloat`, `GetInteger` | Các member cùng tên của `NetworkAnimator` |
| `Animator.Play`, `CrossFade`, `GetCurrentAnimatorStateInfo` cho các state mà luật chơi dựa vào | `NetworkAnimator.Play`, `GetCurrentState`, `GetNormalizedTime`, `IsFinished` với một [dòng thời gian animation](../synchronization/animation-timeline.md) |
| Animation event mà luật chơi dựa vào | Event của dòng thời gian animation, nhận trong `OnAnimatorEvent` |
| Root motion | Di chuyển trong code dùng chung, xem [root motion](#root-motion) |
| State và animation event chỉ phục vụ hiển thị | File Unity. Console không chạy animation controller |

## Root motion <a href="#root-motion" id="root-motion"></a>

Với root motion, Mecanim di chuyển object theo chuyển động lưu trong clip. Console không chạy animation controller, nên game dựa vào root motion phải di chuyển object trong code dùng chung: gán cho mỗi state có di chuyển một tốc độ, đọc state hiện tại của [dòng thời gian animation](../synchronization/animation-timeline.md) ở mỗi tick, rồi di chuyển object theo tốc độ đó. Hãy tắt Apply Root Motion trên `Animator`, để server Unity và client không di chuyển object thêm một lần nữa.

`Knight` ở trang dòng thời gian animation lao về phía trước trong lúc chém. Trong file dùng chung, một handler của `TimeManager.OnTick` di chuyển nó; handler này chạy sau khi dòng thời gian đã tiến trong cùng tick. `UseMoves` là method ở trang đó, dùng để đặt dòng thời gian:

```csharp
private const float LungeSpeed = 2.5f;

public override void OnStartServer()
{
    UseMoves();
    NetworkManager.TimeManager.OnTick += Lunge;
}

public override void OnStopServer()
{
    NetworkManager.TimeManager.OnTick -= Lunge;
}

private void Lunge()
{
    if (animator.GetCurrentState() != "Base Layer.Slash" || animator.IsFinished())
    {
        return;
    }

    float distance = LungeSpeed * animator.Speed * (float)NetworkManager.TimeManager.TickDelta;
    NetworkObject.Position += Vector3.Transform(Vector3.UnitZ, NetworkObject.Rotation) * distance;
}
```

`Vector3` ở đây là `System.Numerics.Vector3`. Tốc độ trong code thay cho chuyển động của clip, nên hãy đo quãng đường clip đi được trong Unity rồi chia cho độ dài của state. Clip có tốc độ thay đổi trong state cần một tốc độ phụ thuộc vào `GetNormalizedTime`.
