# Runtime

Trang này viết một server console cho game ở [project đầu tiên của bạn](../getting-started/tutorial/project-setup.md): mỗi người chơi một capsule, state `PlayerStats` với bộ đếm số lần nhảy, và một RPC `Jump` không tham số. Client Unity build từ hướng dẫn đó kết nối tới nó mà không cần sửa.

## Entity và behaviour <a href="#entities-and-behaviours" id="entities-and-behaviours"></a>

Trên console, một network object là một `StandaloneEntity`, và logic mạng của nó nằm trong các class `EntityBehaviour`. `EntityBehaviour` có các callback của `NetworkBehaviour`: `OnStartServer`, `OnStopServer`, `OnStartClient`, `OnStopClient`, các callback đổi owner và `OnReconciled`, cùng `IsPredicting`, `IsReplaying` và `ReconcileCount`. Console không có bước Editor nào đọc field, nên `EntityBehaviour` đăng ký RPC, state và input bằng code, với model: `OnRegisterRpcs`, `OnRegisterState`, `OnRegisterInput`, và các method `SendServerRpc`, `SendObserversRpc`, `SendTargetRpc` nhận adapter của một model hoặc tên một RPC.

Prefab `Player` của hướng dẫn có một `NetworkTransform` và một behaviour `Player`, theo thứ tự đó. Entity console có một behaviour cho mỗi cái, theo cùng thứ tự:

```csharp
using System.Numerics;
using Fomoxa.Networking;
using Fomoxa.Networking.Standalone;
using FomoxaStateModels;
using Generated;

namespace MyGame.Network
{
    public sealed class PlayerEntity : StandaloneEntity
    {
        public PlayerEntity()
            : this(new PlayerTransform(), new Player())
        {
        }

        private PlayerEntity(PlayerTransform transform, Player player)
            : base(FomoxaPrefabs.PlayerId, new EntityBehaviour[] { transform, player })
        {
            player.Entity = this;
        }
    }

    public sealed class PlayerTransform : EntityBehaviour, ITransformReceiver
    {
        public PlayerTransform()
        {
            SyncTransform(new TransformSync(new TransformSyncSettings(true, true, false, 0.01f, 0.1f, 0.01f)), this);
        }

        public void ResetReceive()
        {
        }

        public void Receive(in TransformSample sample)
        {
        }
    }

    public sealed class Player : EntityBehaviour
    {
        private readonly PlayerStats stats = new PlayerStats();

        public StandaloneEntity Entity { get; set; }

        protected override void OnRegisterState(NetworkState state)
        {
            state.Use(PlayerStatsNetAdapter.Instance, stats);
        }

        protected override void OnRegisterRpcs(NetworkRpcs rpc)
        {
            rpc.OnServer(nameof(Jump), peerId => Jump());
        }

        private void Jump()
        {
            Entity.Position += Vector3.UnitY;
            stats.Jumps++;
        }
    }
}
```

`Player` của Unity khai báo state là field `jumps` và đặt tên model là `PlayerStats` bằng `[NetworkStateModel("PlayerStats")]`, nên Editor sinh `FomoxaStateModels.PlayerStats` có property `Jumps` trong `Generated/StateModels/`. Console biên dịch file đó và đăng ký nó bằng `state.Use`, nên gửi đúng những byte mà server Unity gửi.

`PlayerTransform` thay chỗ `NetworkTransform`. `SyncTransform(sync, receiver)` cho behaviour một `TransformSync` và gửi tư thế của entity mang nó, với cùng luật như `NetworkTransform`. Hãy dùng thiết lập của `NetworkTransform` trên prefab: có đồng bộ vị trí, góc xoay và scale hay không, rồi ba ngưỡng. `ITransformReceiver` được gọi trên client console; server để trống. `TransformSync.Teleport()` làm việc giống `NetworkTransform.Teleport()`.

Server chỉ đọc `Position`, `Rotation` và `Scale` của entity sau khi một trong các setter của chúng được gọi, trong lúc [body Rapier](physics.md) của entity di chuyển, và sau `Teleport()`. Sau đó server đọc tiếp sau mỗi tick tới khi đã gửi bản settle. Entity đứng yên không bị đọc lần nào. Hai loại entity được đọc sau mỗi tick:

- class override getter của `Position`, `Rotation` hoặc `Scale`, vì khi đó giá trị có thể đổi mà không qua setter;
- entity có body của một physics backend khác Rapier.

Để gửi một tư thế không phải của entity, hãy truyền `ITransformSource` của bạn vào `SyncTransform(sync, source, receiver)`. Server gọi `ReadLocal` của nó sau mỗi tick.

`EntityBehaviour` không giữ tham chiếu tới entity của nó, nên entity tự truyền chính nó cho các behaviour, như trên.

### Prefab <a href="#prefabs" id="prefabs"></a>

Client kiểm tra một lần spawn theo prefab id và fingerprint, rồi giao message của behaviour index *n* cho `NetworkBehaviour` thứ *n* của prefab. Vì vậy entity console phải khớp prefab:

- prefab id và fingerprint lấy từ các hằng số `FomoxaPrefabs` được sinh ra;
- các behaviour theo thứ tự các component `NetworkBehaviour` của prefab, tức thứ tự Inspector hiển thị, con đứng sau cha;
- mỗi behaviour đăng ký các model mà Editor sinh từ field và RPC của bản Unity tương ứng.

RPC có tham số được khớp theo model sinh ra của nó trong `RpcModels/`. Hãy đăng ký nó bằng adapter của model đó, ví dụ `rpc.OnServer(PlayerFireNetAdapter.Instance, (peerId, fire) => Fire(fire.Yaw))` cho `[ServerRpc] void Fire(ulong peerId, float yaw)` của Unity, rồi đọc tham số từ các property của model. RPC không tham số được tìm theo tên đầy đủ của type behaviour và tên method, như các `RpcModels` được sinh đã đăng ký, nên hãy cho behaviour console cùng namespace và tên class với bản Unity, như `MyGame.Network.Player` ở trên.

## Chương trình <a href="#program" id="program"></a>

```csharp
using System;
using System.Diagnostics;
using System.IO;
using System.Numerics;
using System.Threading;
using Fomoxa.Networking;
using Fomoxa.Networking.Sessions;
using Fomoxa.Networking.Standalone;
using Fomoxa.Networking.Transports;
using Generated;
using MyGame.Network;

namespace MyGame.Server
{
    public static class Program
    {
        public static void Main()
        {
            var registry = new FomoxaRegistry();
            FomoxaAdapters.RegisterAll(registry);

            var prefabs = new StandalonePrefabs();
            prefabs.Register(FomoxaPrefabs.PlayerId, FomoxaPrefabs.PlayerFingerprint, () => new PlayerEntity());

            var clock = Stopwatch.StartNew();
            NetworkRuntime runtime = StandaloneRuntime.Create(
                registry,
                new NetworkSettings(),
                new UdpTransportFactory(),
                prefabs,
                new StandaloneBehaviours(),
                new SceneFileDirectory(Path.Combine(AppContext.BaseDirectory, "Scenes")),
                () => clock.Elapsed,
                NetworkLog.Console);

            runtime.ServerManager.OnRemoteConnectionState += args =>
            {
                if (args.State == ConnectionState.Started)
                {
                    var player = new PlayerEntity { Position = new Vector3(args.PeerId * 2f, 0f, 0f) };
                    runtime.ServerManager.Spawn(player, args.PeerId);
                }
            };

            runtime.ServerManager.StartConnection(7777);
            Console.WriteLine($"server listening on port {runtime.ServerManager.Port}");

            TimeSpan last = clock.Elapsed;
            while (true)
            {
                TimeSpan now = clock.Elapsed;
                runtime.BeginFrame(now, (now - last).TotalSeconds);
                runtime.EndFrame();
                last = now;
                Thread.Sleep(1);
            }
        }
    }
}
```

Chạy nó bằng `dotnet run --project Server~ -c Release`, khởi động một client từ hướng dẫn Unity và bấm Jump: capsule đi lên và bộ đếm tăng, đúng như với server Unity.

## StandaloneRuntime.Create <a href="#standaloneruntimecreate" id="standaloneruntimecreate"></a>

```csharp
public static NetworkRuntime Create(
    FomoxaRegistry registry,
    NetworkSettings settings,
    ITransportFactory transport,
    StandalonePrefabs prefabs,
    StandaloneBehaviours behaviours,
    ISceneFiles scenes,
    Func<TimeSpan> clock,
    NetworkLog log,
    IPhysicsScenes physics = null,
    IReadOnlyList<uint> bootScenes = null)
```

| Tham số | Ý nghĩa |
|---|---|
| `registry` | Một `FomoxaRegistry` được `FomoxaAdapters.RegisterAll` sinh ra điền sẵn |
| `settings` | Các giá trị mà Inspector của `NetworkManager` giữ trong Unity: tick rate, timing mode, kích thước queue, timeout, thiết lập prediction và physics backend. Hãy dùng tick rate mà client mong đợi. |
| `transport` | `UdpTransportFactory`, `TcpTransportFactory`, `WebSocketTransportFactory`, hoặc một `MultiTransportFactory` lắng nghe nhiều loại cùng lúc |
| `prefabs` | Các prefab id mà runtime có thể spawn, mỗi cái kèm fingerprint và một factory |
| `behaviours` | Factory cho behaviour của scene object, theo tên đầy đủ của type Unity của chúng |
| `scenes` | Nơi lấy scene file. `SceneFileDirectory(folder)` đọc `<scene id>.fomoxascene` từ một thư mục. |
| `clock` | Một đồng hồ đơn điệu |
| `log` | Nơi warning và error đi tới. `NetworkLog.Console` ghi ra standard error; `new NetworkLog(exception, warning, error)` gửi chúng đi nơi khác. |
| `physics` | Một `IPhysicsScenes`, hoặc null cho server không có physics; xem [physics](physics.md) |
| `bootScenes` | Các scene id có scene object tồn tại từ đầu, như mô tả bên dưới |

Kết quả là một `NetworkRuntime`, giữ `ServerManager`, `ClientManager` và `TimeManager` mà code Unity truy cập qua `NetworkManager`. Mọi thứ trong các trang [server](../connections/server.md) và [client](../connections/client.md) đều áp dụng cho chúng, trừ những gì liên quan tới object Unity.

## Vòng lặp frame <a href="#the-frame-loop" id="the-frame-loop"></a>

`NetworkRuntime` không tự làm gì. Hãy gọi `BeginFrame(now, elapsedSeconds)` rồi `EndFrame()` một lần mỗi frame của vòng lặp. `BeginFrame` chạy mọi tick đến hạn, theo thứ tự mô tả trong [tick và thời gian](../concepts/tick.md#order-of-one-tick), còn `EndFrame` gửi những gì timing mode Variable đã xếp hàng. Gọi sai thứ tự, hoặc từ bên trong một tick event, sẽ ném exception.

Vòng lặp ở trên ngủ giữa các frame để tiến trình không quay vòng. Mỗi frame chạy mọi tick đến hạn, tối đa `NetworkSettings.MaxTicksPerFrame`, nên một lần ngủ dài hơn một tick không làm game chậm đi miễn là nó ngắn hơn chừng đó tick.

## Spawn <a href="#spawning" id="spawning"></a>

`ServerManager.Spawn(entity, ownerId)` spawn một `StandaloneEntity` giống cách nó spawn một `NetworkObject` trong Unity. Hãy đặt `Position`, `Rotation`, `Scale`, `Scene`, `DespawnWithOwner` và `Visibility` trước lời gọi, vì message spawn mang chúng. `Despawn`, `ChangeOwner` và [`MoveToScene`](../objects/scenes.md#move-an-object-to-another-instance) hoạt động như trong Unity. Server từ chối entity không phải `StandaloneEntity`, và prefab id chưa đăng ký với `StandalonePrefabs`.

`ServerManager.SetParent` đổi cha của các entity đã spawn, và factory có thể dựng [entity lồng](../objects/parenting.md#console-server) bằng `AddNested` trước khi object gốc spawn; `Spawn` của object gốc khi đó spawn cả chúng. Bật `LagCompensated` trên các entity mà phát bắn có thể trúng, và `ServerManager.Rewind` đưa body của chúng lùi lại như mô tả ở [lag compensation](../physics/lag-compensation.md#console-server).

`Scene` đặt entity vào một bản network scene, giới hạn observer của nó ở các peer đã load bản đó, và cũng chọn các physics world của bản đó. Entity để `Scene` là `default`, như entity của một boot scene, dùng các physics world mặc định.

## Raw message <a href="#raw-messages" id="raw-messages"></a>

Server console xử lý [raw message](../messaging/messages.md) của một `NetworkMessageBehaviour` Unity bằng các model mà Editor đã sinh cho chúng trong `MessageModels/`, được project console biên dịch cùng phần còn lại của Generated Folder. Đăng ký một handler trên `ServerManager.Dispatcher` cho mỗi `[ServerMessage]`, và gửi mỗi `[ClientMessage]` bằng `ServerManager.Send` hoặc `ServerManager.Broadcast` với adapter của model. Với component `Chat` của trang đó, có model `ChatPost` và `ChatShow` trong namespace `FomoxaMessageModels`:

```csharp
runtime.ServerManager.Dispatcher.Register(ChatPostNetAdapter.Instance, (peerId, post) =>
    runtime.ServerManager.Broadcast(ChatShowNetAdapter.Instance, new ChatShow { From = peerId, Text = post.Text }));
```

Hãy đăng ký trước `StartConnection`. Property của model là các tham số được gửi, với chữ cái đầu viết hoa. Handler nhận cùng một instance model cho mọi message, nên hãy copy các giá trị bạn muốn giữ. Client console đăng ký trên `ClientManager.Dispatcher` và gửi bằng `ClientManager.Send`.

## Scene object và boot scene <a href="#scene-objects-and-boot-scenes" id="scene-objects-and-boot-scenes"></a>

Một scene object được mô tả bởi scene file của scene chứa nó: scene object id, fingerprint, tư thế, tên đầy đủ của type các behaviour và body của nó. Backend console dựng một `StandaloneEntity` cho nó với các behaviour mà `StandaloneBehaviours` tạo cho những tên type đó:

```csharp
var behaviours = new StandaloneBehaviours();
behaviours.Register("MyGame.Network.Door", () => new Door());
```

Tên type không có factory sẽ ném `behaviour type ... is not registered with StandaloneBehaviours` khi scene load.

Khi GameObject của một behaviour mang một trong các [body con](physics.md#several-bodies) của scene object, factory có thể nhận body đó. Overload có `BehaviourSite` truyền body của GameObject mang behaviour, và `TryGetBody` trả về false với behaviour mà GameObject không có body riêng:

```csharp
behaviours.Register("MyGame.Network.Wheel", site => site.TryGetBody(out ChildBody body) ? new Wheel(body) : new Wheel(default));
```

`Wheel` sau đó có thể truyền `body` cho `SyncTransform` hoặc tìm body trong `Bodies2D`. Hai overload dùng lẫn được cho các tên type khác nhau.

Network scene mà server load qua `ServerManager.Scenes` đọc file của nó khi load. Scene mà client mở trước khi kết nối, như scene game của hướng dẫn, không được load qua mạng. Hãy truyền scene id của nó vào `bootScenes` khi nó có scene object hoặc geometry physics: backend đọc file của nó trong `Create`, spawn scene object của nó khi server khởi động, và load geometry của nó vào các physics world. Client khớp những object đó với scene mà họ đã mở sẵn, như với server Unity. Geometry của mọi boot scene vào các physics world mặc định, nơi entity của các boot scene dùng chung, và server gửi những entity đó như object nằm ngoài mọi network scene.

Trang [physics](physics.md) thêm một physics backend, còn [tham chiếu](reference.md) liệt kê các type console và backend contract.
