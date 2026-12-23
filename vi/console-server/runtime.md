# Viết server

Trang này viết một server console cho game trong [project đầu tiên](../getting-started/tutorial/project-setup.md): mỗi người chơi là một capsule, một state `PlayerStats` có bộ đếm số lần nhảy, và một RPC `Jump` không tham số. Class `Player` trở thành class dùng chung mà cả project Unity lẫn project console cùng biên dịch, và client Unity build từ project kết nối tới server console như kết nối tới một server Unity.

## Class dùng chung <a href="#shared-classes" id="shared-classes"></a>

Class dùng chung kế thừa `NetworkBehaviour` trong namespace `Fomoxa.Networking` và là `partial`. File chính của nó chỉ dùng API server, .NET và code của bạn; project console biên dịch file đó. File thứ hai của cùng class chứa những gì chỉ Unity chạy được, như vẽ, đọc input và âm thanh; chỉ project Unity biên dịch file này.

`Player` của tutorial di chuyển transform của nó và vẽ một nút bằng `OnGUI`. Hãy tách nó thành hai file. `Assets/Network/Player.cs` chứa phần mạng:

```csharp
using System.Numerics;
using Fomoxa.Networking;

namespace MyGame.Network
{
    [NetworkStateModel("PlayerStats")]
    public sealed partial class Player : NetworkBehaviour
    {
        [NetworkState(OnChanged = nameof(OnJumpsChanged))]
        private uint jumps;

        public override void OnStartClient()
        {
            Log.Info($"player {NetworkObject.ObjectId} spawned, owner {NetworkObject.OwnerId}, mine: {NetworkObject.IsOwner}, jumps: {jumps}");
        }

        [ServerRpc]
        private void Jump()
        {
            NetworkObject.Position += Vector3.UnitY;
            jumps++;
        }

        private void OnJumpsChanged(uint previous, uint current)
        {
            Log.Info($"player {NetworkObject.ObjectId} jumps: {previous} -> {current}");
        }
    }
}
```

`Assets/Network/Player.Unity.cs` chứa nút bấm:

```csharp
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class Player
    {
        private void OnGUI()
        {
            if (NetworkObject == null || !NetworkObject.IsOwner)
            {
                return;
            }

            GUILayout.BeginArea(new Rect(10, 70, 160, 30));
            if (GUILayout.Button("Jump"))
            {
                SendJumpServerRpc();
            }

            GUILayout.EndArea();
        }
    }
}
```

Những gì khác so với tutorial:

- `transform.position += Vector3.up` thành `NetworkObject.Position += Vector3.UnitY`. `Vector3` giờ là `System.Numerics.Vector3`, và `NetworkObject.Position` là tư thế của network object: `Transform` trong Unity, tư thế riêng của object ở console.
- `Debug.Log` thành `Log.Info`, ghi vào Console của Unity khi ở Unity và ra standard output khi ở console.
- `OnGUI` chuyển sang file Unity. Unity vẫn gọi nó như trước.

State và RPC giữ nguyên, nên Editor sinh ra đúng các model `PlayerStats` và `PlayerJump` như trước. Ở console, source generator thêm vào class cùng code đăng ký và cùng `SendJumpServerRpc`. `OnStartClient` và `OnJumpsChanged` biên dịch được ở console nhưng không bao giờ chạy ở đó, vì console không chạy client.

### Gọi code Unity từ code dùng chung <a href="#calling-unity-code-from-shared-code" id="calling-unity-code-from-shared-code"></a>

Khi code dùng chung cần kích hoạt một việc chỉ Unity làm, hãy khai báo một method `partial` không có thân trong file dùng chung và cài nó trong file Unity:

```csharp
[ServerRpc]
private void Jump()
{
    NetworkObject.Position += Vector3.UnitY;
    jumps++;
    Jumped();
}

partial void Jumped();
```

```csharp
partial void Jumped()
{
    GetComponent<AudioSource>().Play();
}
```

C# bỏ lời gọi ở nơi không có file nào cài method đó, nên ở console `Jump` không gọi gì cả. Method partial dùng theo cách này trả về `void` và không có tham số `out`.

### Thứ thay API Unity trong code dùng chung <a href="#what-replaces-the-unity-api-in-shared-code" id="what-replaces-the-unity-api-in-shared-code"></a>

| Unity | API server |
|---|---|
| `transform.position`, `rotation`, `localPosition`, `localRotation`, `localScale` | `NetworkObject.Position`, `Rotation`, `LocalPosition`, `LocalRotation`, `LocalScale` |
| `transform.parent`, `SetParent` | `NetworkObject.Parent`, `SetParent(parent, keepWorldPose)` |
| `GetComponent<T>`, `TryGetComponent` | `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>(list)`, tìm trong các network behaviour của object |
| `gameObject.SetActive`, `activeInHierarchy` | `NetworkObject.Active`, `ActiveInTree` |
| `Instantiate` | `NetworkManager.Prefabs.Take(prefabId, position, rotation)`, rồi `ServerManager.Spawn` |
| `Destroy` | `ServerManager.Despawn` |
| `obj == null` cho object đã bị hủy | `NetworkObject.IsSpawned`. Ở console, object đã despawn không bằng `null` |
| `CompareTag` | `TryGetBehaviour<T>` với một kiểu behaviour đánh dấu object |
| `FindObjectsByType` | `NetworkManager.FindBehaviours<T>(list)` |
| `Time.deltaTime`, `Time.time` trong code tick | `TimeManager.TickDelta`, `TimeManager.TickTime` |
| Coroutine, `Invoke`, `WaitForSeconds` | `TimeManager.OnTick` và một trường [`TickTimer`](reference.md#ticktimer) |
| `Random.Range`, `Random.value` | Một trường [`SeededRandom`](reference.md#seededrandom) |
| `Mathf`, `Vector3.MoveTowards`, `Quaternion.LookRotation` | `MathF` và `Math` của .NET, `System.Numerics`, và [`FomoxaMath`](reference.md#fomoxamath) |
| `Debug.Log`, `LogWarning`, `LogError`, `LogException` | `Log.Info`, `Warning`, `Error`, `Exception` |
| Trường `[SerializeField]` | Trường public có giá trị khởi tạo là giá trị dùng ở console; trong Unity, Inspector sửa chúng |
| `Rigidbody2D`, `Physics2D`, `OnCollisionEnter2D` | Body, world và các component tiếp xúc mô tả trong [physics](physics.md) |
| `Animator.SetTrigger`, `SetBool`, `SetFloat` | Các method cùng tên của [`NetworkAnimator`](reference.md#built-in-components) |
| `Animator.Play` và animation event mà luật chơi dựa vào | Một [dòng thời gian animation](../synchronization/animation-timeline.md) trên `NetworkAnimator` |

Góc trong API server tính bằng radian, và phép quay theo quy ước của `System.Numerics`. Trường có `[SerializeField]` và các attribute `Header`, `Range` hay `Tooltip` thuộc về file Unity, vì console không biên dịch chúng.

[Chuyển mã server Unity](converting.md) có danh sách đầy đủ và một ví dụ class trước và sau khi chuyển.

## Chương trình <a href="#the-program" id="the-program"></a>

`Server~/Program.cs`:

```csharp
using System.Numerics;
using Fomoxa.Networking;
using Fomoxa.Networking.Sessions;
using Generated;
using MyGame.Network;

namespace MyGame.Server
{
    public static class Program
    {
        public static int Main(string[] args)
        {
            ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
            options.Registry = new FomoxaRegistry();
            FomoxaAdapters.RegisterAll(options.Registry);

            var runner = new ServerRunner(options);
            NetworkManager manager = runner.NetworkManager;
            manager.Prefabs.Register(FomoxaPrefabs.PlayerId, FomoxaPrefabs.PlayerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Player() });

            manager.ServerManager.OnRemoteConnectionState += connection =>
            {
                if (connection.State == ConnectionState.Started)
                {
                    NetworkObject player = manager.Prefabs.Take(FomoxaPrefabs.PlayerId, new Vector3(connection.PeerId * 2f, 0f, 0f), Quaternion.Identity);
                    manager.ServerManager.Spawn(player, connection.PeerId);
                }
            };

            return runner.Run();
        }
    }
}
```

`ServerRunnerOptions.Parse` đọc `-port` và `-logFile` từ dòng lệnh. `FomoxaAdapters.RegisterAll` đăng ký các codec được sinh, việc mà project Unity làm qua `FomoxaUnityRegistration`. Hàm dựng `ServerRunner` tạo `NetworkManager`, phần đăng ký prefab cho nó biết cách dựng một player, và handler kết nối spawn một player cho mỗi client, như launcher của tutorial. `Run` khởi động server và trả về exit code khi server dừng.

Chạy `dotnet run -c Release` trong `Server~`, mở một client của tutorial và bấm **Jump**: capsule đi lên và Console của client in số lần nhảy mới, như với server Unity.

### ServerRunnerOptions <a href="#serverrunneroptions" id="serverrunneroptions"></a>

`Parse` đọc ba giá trị từ dòng lệnh. Mọi tham số khác trong `args` giữ nguyên thứ tự trong `Remaining`, dành cho tùy chọn của riêng bạn:

| Thành viên | Nghĩa |
|---|---|
| `Port` | Giá trị của `-port <number>`, 7777 nếu không có. Cổng 0 để hệ thống chọn một cổng trống |
| `LogFile` | Giá trị của `-logFile <path>`, hoặc `null` để ghi ra standard output. Tạo `ServerRunner` sẽ tạo mới hoặc ghi đè file |
| `Remaining` | Các tham số còn lại |

`Parse` ném `ArgumentException` cho một tùy chọn thiếu giá trị, một tùy chọn truyền hai lần, và một cổng không phải số nguyên từ 0 tới 65535.

`Main` đặt các giá trị còn lại sau `Parse`:

| Thành viên | Mặc định | Nghĩa |
|---|---|---|
| `Registry` | `null` | Registry mà `FomoxaAdapters.RegisterAll` điền. Bắt buộc |
| `Settings` | `new NetworkSettings()` | Các giá trị mà Inspector của `NetworkManager` giữ trong Unity: tick rate, kích thước hàng đợi, timeout, prediction và physics backend. Dùng đúng tick rate và physics backend của client. Timing mode phải là `TimingMode.Tick` |
| `Transport` | `new UdpTransportFactory()` | `UdpTransportFactory`, `TcpTransportFactory`, `WebSocketTransportFactory`, hoặc một `MultiTransportFactory` nghe trên nhiều transport |
| `Physics` | `null` | Physics của server, ví dụ một `RapierScenes`; `null` nếu không có. Xem [physics](physics.md) |
| `SceneFolder` | `Scenes` cạnh file thực thi | Nơi đọc các scene file, theo tên `<scene id>.fomoxascene` |
| `BootScenes` | rỗng | Các scene id có scene object tồn tại từ đầu, mô tả [bên dưới](#scene-objects-and-boot-scenes) |
| `Listen` | `true` | `Run` có bắt đầu nghe trên `Port` hay không |
| `StopOnSignal` | `true` | `SIGTERM` và `SIGINT` có dừng server hay không |

### ServerRunner <a href="#serverrunner" id="serverrunner"></a>

| Thành viên | Nghĩa |
|---|---|
| `ServerRunner(ServerRunnerOptions options)` | Tạo `NetworkManager`, transport và log của nó theo các tùy chọn. Ném `ArgumentNullException` khi `options` hay `Registry` là `null`, và `ArgumentException` khi timing mode không phải `Tick` |
| `NetworkManager` | Manager của server. Đăng ký prefab và handler sự kiện trên nó trước `Run` |
| `int Run()` | Bắt đầu nghe khi `Listen` bật, chạy các tick tới khi server dừng, ngừng nghe và trả về 0. Khi mở cổng nghe thất bại hoặc một tick ném exception, nó ghi exception vào log, ngừng nghe và trả về 1. Gọi lần hai ném `InvalidOperationException` |
| `void Stop()` | Cho `Run` trả về sau frame hiện tại. Gọi được từ bất kỳ luồng nào |

`Run` in `server listening on port <port>` khi bắt đầu và `server stopped` khi dừng êm. Giữa hai tick, tiến trình ngủ tới lúc tick kế tiếp tới hạn, nên server rảnh gần như không tốn thời gian CPU.

Khi `StopOnSignal` bật, `SIGTERM` và `SIGINT` gọi `Stop`; đó là các tín hiệu mà `docker stop`, Kubernetes và Ctrl+C gửi. Hãy tắt nó khi chương trình của bạn tự xử lý các tín hiệu này, ví dụ để rút hết người chơi trước khi dừng, rồi gọi `Stop` khi đã sẵn sàng. Hãy tắt `Listen` khi chương trình tự bắt đầu nghe bằng `manager.ServerManager.StartConnection(port)`, ví dụ sau khi đã đăng ký với matchmaker. Gọi nó trên luồng đang chạy `Run`, ví dụ trong một handler của `TimeManager.OnTick`.

### Log <a href="#logging" id="logging"></a>

`NetworkManager.Log` và property `Log` của mỗi behaviour ghi từng dòng ra standard output, hoặc vào file của `-logFile`. `Info` ghi nguyên message; `Warning`, `Error` và `Exception` thêm tiền tố `Warning: `, `Error: ` và `Exception: `. Package ghi cảnh báo và lỗi của chính nó vào cùng chỗ đó.

## Prefab <a href="#prefabs" id="prefabs"></a>

Client Unity kiểm một lần spawn bằng prefab id và fingerprint, rồi chuyển message của behaviour index *n* cho `NetworkBehaviour` thứ *n* của prefab. `PrefabRegistry.Register` khai báo cùng prefab đó ở console:

```csharp
manager.Prefabs.Register(FomoxaPrefabs.PlayerId, FomoxaPrefabs.PlayerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Player() });
```

- Prefab id và fingerprint lấy từ các hằng `FomoxaPrefabs` được sinh.
- Hàm trả về các behaviour mới, mỗi cái cho một component `NetworkBehaviour` của prefab, theo thứ tự Inspector hiển thị, con sau cha. `NetworkTransform`, `NetworkAnimator`, `NetworkTrigger2D`, `NetworkCollision2D`, bản 3D của chúng và `ObserverRange` là component `NetworkBehaviour` nên cũng được tính.
- Các component dựng sẵn nhận giá trị Inspector qua tham số hàm dựng, ví dụ `new NetworkTransform(syncRotation: false, syncScale: true)`.

{% hint style="warning" %}
Không có gì so danh sách này với prefab. Khi các behaviour khác thứ tự so với trên prefab, mỗi behaviour nhận RPC và state của một behaviour khác, và server không báo lỗi. Hãy sửa danh sách mỗi khi bạn thêm, bỏ hay đổi thứ tự component `NetworkBehaviour` trên prefab.
{% endhint %}

`PrefabOptions` giữ các giá trị trong Inspector của `NetworkObject` trên prefab:

```csharp
manager.Prefabs.Register(FomoxaPrefabs.BulletId, FomoxaPrefabs.BulletFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Bullet() },
    new PrefabOptions { Pooled = true, WarmupCount = 32 });
```

| Tùy chọn | Mặc định | Trường Inspector |
|---|---|---|
| `DespawnWithOwner` | `true` | Despawn With Owner |
| `Visibility` | `NetworkVisibility.Rule` | Visibility |
| `ObserverRules` | rỗng | Observer Rules |
| `LagCompensated` | `false` | Lag Compensated |
| `AllowPredictedSpawn` | `false` | Allow Predicted Spawn |
| `AllowTakeOwnership` | `false` | Allow Take Ownership |
| `Pooled` | `false` | Pooled |
| `WarmupCount` | 0 | Warmup Count |
| `Bodies` | `null` | `Rigidbody2D` hoặc `Rigidbody` và collider ở gốc prefab và ở các GameObject con của nó, mô tả trong [physics](physics.md#bodies-of-prefabs) |

`Register` ném `ArgumentOutOfRangeException` cho prefab id 0 hay `WarmupCount` âm, và `ArgumentException` khi prefab id đã được đăng ký.

### Spawn <a href="#spawning" id="spawning"></a>

`NetworkManager.Prefabs.Take(prefabId, position, rotation, scene)` trả về một object của prefab đã đăng ký ở một tư thế, chưa spawn. Truyền nó cho `ServerManager.Spawn(networkObject, ownerId)`, hàm này gửi object tới các client quan sát nó. Hãy đặt `Visibility`, `DespawnWithOwner` và các property khác giữa hai lời gọi, vì message spawn mang theo chúng. `Despawn`, `ChangeOwner`, `SetParent` và [`MoveToScene`](../objects/scenes.md#move-an-object-to-another-instance) làm việc như trong Unity.

`scene` đặt object vào một network scene instance mà server đã load; việc này giới hạn observer của nó vào các peer đã load instance đó và chọn các physics world của instance đó. `Take` ném `ArgumentException` cho prefab id chưa đăng ký và cho scene mà server này chưa load.

Với prefab có pool, server tạo `WarmupCount` object khi khởi động, `Take` dùng lại một object đã despawn nếu có object đang chờ, và `Despawn` trả object về pool. Object dùng lại nhận tư thế mới, scale bằng một, dữ liệu prediction và animator được đặt lại; các trường `[NetworkState]`, collection và trường của riêng bạn giữ giá trị của lần dùng trước, như [pool dựng sẵn](../objects/spawning.md#built-in-pool) của Unity.

## Raw message <a href="#raw-messages" id="raw-messages"></a>

Một [`NetworkMessageBehaviour`](../messaging/messages.md) dùng chung giống như một `NetworkBehaviour`. Nó không thuộc prefab nào; ở console bạn tạo nó và gán manager cho nó, việc này đăng ký các handler `[ServerMessage]` của nó:

```csharp
var chat = new Chat { NetworkManager = manager };
```

Đặt `NetworkManager` về `null` sẽ gỡ các handler. Ở console, handler `[ClientMessage]` không được đăng ký và `SendServerMessage` trả về `SendResult.NotConnected`, vì console không chạy client. Class message dùng chung ghi log qua `NetworkManager.Log`, vì `Debug.Log` không biên dịch được ở console.

## Xác thực <a href="#authentication" id="authentication"></a>

Một [`NetworkAuthenticator`](../connections/authentication.md) dùng chung được gán cho server manager thay cho trường trong Inspector:

```csharp
manager.ServerManager.Authenticator = new RoomCodeAuthenticator();
```

Gán nó trước `Run`.

## Scene object và boot scene <a href="#scene-objects-and-boot-scenes" id="scene-objects-and-boot-scenes"></a>

Scene object được mô tả trong scene file của scene chứa nó: scene object id, fingerprint, tư thế, tên đầy đủ của các kiểu behaviour và các body. Console tạo behaviour của nó bằng các factory đăng ký cho những kiểu đó:

```csharp
manager.Prefabs.RegisterSceneBehaviour(() => new Door());
```

Tên đầy đủ của kiểu, ở đây là `MyGame.Network.Door`, là khóa, và class dùng chung có cùng tên đầy đủ ở cả hai project. Hãy đăng ký mọi kiểu behaviour mà scene object dùng. Một kiểu không có factory sẽ ném `InvalidOperationException` với `behaviour type ... has no factory; register one with Prefabs.RegisterSceneBehaviour` khi scene load. Đăng ký cùng một kiểu hai lần ném `ArgumentException`.

Network scene mà server load bằng `ServerManager.Scenes` đọc file của nó khi load. Scene mà client mở trước khi kết nối, như scene game của tutorial, không được load qua mạng. Hãy đưa scene id của nó vào `BootScenes` khi nó có scene object hoặc hình học physics:

```csharp
options.BootScenes = new[] { FomoxaScenes.GameId };
```

Server đọc file của các boot scene khi `ServerRunner` được tạo, spawn scene object của chúng khi server khởi động, và nạp hình học của chúng vào các physics world. Client ghép các object đó với scene mà nó đã mở sẵn, như với một server Unity. Hình học của mọi boot scene vào các physics world mặc định, mà object của các boot scene dùng chung, và server gửi các object đó như object không thuộc network scene nào.

Trang [physics](physics.md) thêm Rapier, và trang [tham chiếu](reference.md) liệt kê API server.
