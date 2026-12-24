# Bước 14: API server

## Mục tiêu <a href="#goal" id="goal"></a>

Bước này chuyển game online sang API server của `com.fomoxa.networking` 0.9.0. `NetworkPlayer` và `NetworkLevel` thành class dùng chung, biên dịch ở Unity và ở server console, nên luật server của người chơi và của level chỉ viết một lần. `Server~/` chỉ còn điểm vào, và một Dockerfile build nó thành container image Native AOT.

## Điểm xuất phát <a href="#starting-point" id="starting-point"></a>

Server console của bước 13 trên `com.fomoxa.networking` 0.8.0 và Rapier 0.5.0, commit `5f7f273`.

## Vấn đề <a href="#problem" id="problem"></a>

Sau bước 13, luật server có hai bản. Trong Unity, `NetworkPlayer` áp input bằng `RunnerMotion`, giết người chơi khi chạm chướng ngại hay rơi dưới `y = 0`, hồi sinh sau một khoảng chờ và đưa họ về điểm xuất phát từ khối cuối. Trong `Server~/`, `PlayerBehaviour` làm cùng việc đó với field riêng, log riêng và cách lấy body riêng. `NetworkLevel` cũng như `LevelBehaviour` và `ServerGame` của console đều chọn seed, dựng level và di chuyển chướng ngại. Sửa một luật phải sửa ở cả hai bản, và `PathCheck` cùng các phép kiểm console khác có mặt để bắt lúc hai bản lệch nhau.

Server console viết trên các type mà 0.9.0 chuyển thành internal, nên nó không còn biên dịch với package mới.

## Khái niệm Fomoxa <a href="#fomoxa-concepts" id="fomoxa-concepts"></a>

- [Viết server](../../../console-server/runtime.md), đặc biệt là [class dùng chung](../../../console-server/runtime.md#shared-classes), [gọi code Unity từ code dùng chung](../../../console-server/runtime.md#calling-unity-code-from-shared-code), [chương trình](../../../console-server/runtime.md#the-program) và [prefab](../../../console-server/runtime.md#prefabs)
- [Project](../../../console-server/project.md), đặc biệt là [code game dùng chung với Unity](../../../console-server/project.md#game-code-shared-with-unity) và [phát hành](../../../console-server/project.md#publishing)
- [Chuyển mã server Unity](../../../console-server/converting.md)

## Thiết kế <a href="#design" id="design"></a>

Mỗi class có một file dùng chung trong `Networking/` và một file Unity trong `Networking/Unity/`. Cả hai khai `partial class`, nên trong Unity chúng là một class. `Server~/RedRunner.Server.csproj` biên dịch `Networking/*.cs` và bỏ `Networking/Unity/`, nên ở server console class chỉ gồm file dùng chung.

| File | Ai biên dịch | Nội dung |
|---|---|---|
| `Networking/NetworkPlayer.cs` | Unity và server console | Field mạng, input, prediction và reconcile, chướng ngại, rơi, hồi sinh, khối cuối, log |
| `Networking/NetworkLevel.cs` | Unity và server console | Seed, dựng level bằng `BuiltLevel.Build`, di chuyển chướng ngại mỗi tick, spawn người chơi cho mỗi peer |
| `Networking/Unity/NetworkPlayer.Unity.cs` | Unity | Đọc phím, cảm biến chạm đất, hiệu ứng và animation chết của `RedCharacter`, người chơi cục bộ của `NetworkGame` |
| `Networking/Unity/NetworkLevel.Unity.cs` | Unity | `TerrainGenerator`, các component `PathFollower` của block, Rapier world của scene |
| `Networking/Unity/NetworkGame.cs` | Unity | Màn hình bắt đầu, host, join, rời, `-server`; chuyển từ `Networking/` cùng file `.meta`, nên scene vẫn giữ tham chiếu |

File dùng chung gọi các method `partial void` ở chỗ game cần Unity. File Unity cài chúng. Ở server console chúng không có thân, và trình biên dịch bỏ các lời gọi.

| Class | Method | Phần Unity cài |
|---|---|---|
| `NetworkPlayer` | `GatherInput` | Đọc trục và các nút đã ghi nhận trong `Update` khi game đang chạy |
| | `FindClientLevel(ref NetworkLevel)` | `FindFirstObjectByType<NetworkLevel>()` trên client, nơi `NetworkManager.FindBehaviours` không tìm thấy gì |
| | `StartedOnServer`, `StartedOnClient`, `StoppedOnClient` | Nhặt vật phẩm, hiện số mạng, người chơi cục bộ của `NetworkGame` |
| | `Simulated(RunnerActions, bool effects)` | `RedCharacter.Present`: hướng mặt, hiệu ứng nhảy và lăn |
| | `Died`, `Respawned`, `LifeChanged` | `RedCharacter.Die`, `Reset`, hiện số mạng |
| `NetworkLevel` | `BuildingLevel` | Dựng `TerrainGenerator` theo seed, tìm các path follower, đặt `LevelPhysics` là `RapierPhysics` của scene |
| | `LevelBuilt` | Gắn các path follower vào các vật di chuyển của `BuiltLevel` |
| | `LevelMoved(uint tick, float tickDelta)` | `PathFollower.FollowTick` |

Cả hai phía đọc thông số người chơi từ `CataloguePlayer` của catalogue, như server console đã làm trước đó. Game online chỉ chạy trên Rapier: class dùng chung lấy world từ `NetworkObject.PhysicsWorld2D` và body từ `NetworkObject.PhysicsBody2D`, và `NetworkLevel` ở Unity ném `InvalidOperationException` khi `Network Manager` không có `RapierPhysics`. Game offline giữ physics của Unity.

## File <a href="#files" id="files"></a>

```
Assets/Scripts/RedRunner/Networking/NetworkPlayer.cs
Assets/Scripts/RedRunner/Networking/NetworkLevel.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkPlayer.Unity.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkLevel.Unity.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkGame.cs
Assets/Scripts/RedRunner/Characters/RedCharacter.cs
Assets/Editor/RedRunner/Networking/LevelCatalogueExport.cs
Server~/Program.cs
Server~/RedRunner.Server.csproj
Server~/Dockerfile
Server~/Dockerfile.dockerignore
Tools/unity-windows.sh
Tools/README.md
Tools/PortChecks/Editor/PortSetup.cs
```

`Server~/ServerGame.cs`, `Server~/LevelBehaviour.cs` và `Server~/PlayerEntity.cs` bị xoá.

## Triển khai <a href="#implementation" id="implementation"></a>

### Người chơi <a href="#the-player" id="the-player"></a>

Phần kiểm cái chết trong tick server là cùng một luật ở cả hai bản của bước 13. Trước đó, Unity:

```csharp
if (!m_Character.IsDead.Value && transform.position.y < 0f)
{
    m_Character.Die(DeathCause.Fall);
}

if (m_Character.IsDead.Value)
{
    dead = true;
    cause = (byte)m_Character.DeathCause;
    m_RespawnTick = time.Tick + (uint)Mathf.CeilToInt(m_RespawnDelay * time.TickRate);
    Debug.Log($"[RedRunner] player {NetworkObject.OwnerId} died: {m_Character.DeathCause}");
}
```

Trước đó, `PlayerBehaviour` trong `Server~/PlayerEntity.cs`:

```csharp
if (!dead && body.Position.Y < 0f)
{
    Die(DeathCause.Fall);
}

if (dead)
{
    state.Dead = true;
    state.Cause = cause;
    respawnTick = time.Tick + (uint)Math.Ceiling(game.Catalogue.Player.RespawnDelay * time.TickRate);
    game.Log($"[RedRunner] player {Entity.Record.OwnerId} died: {(DeathCause)cause}");
}
```

Sau đó, một lần trong `Networking/NetworkPlayer.cs`:

```csharp
if (!dead && physicsBody.IsValid && physicsBody.Position.Y < 0f)
{
    Die(PlayerDeath.Fall);
}

if (dead)
{
    m_RespawnTick = time.Tick + (uint)Math.Ceiling(player.RespawnDelay * time.TickRate);
    Log.Info($"[RedRunner] player {NetworkObject.OwnerId} died: {Cause}");
    Died();
}
```

`dead` và `cause` là các field `[NetworkState]` của class ở cả hai phía, `Log` là `NetworkLog` của behaviour, và `Died()` để file Unity chạy animation chết. Nguyên nhân chết là enum `PlayerDeath` trong file dùng chung, theo thứ tự của `DeathCause` trong game, nên byte trên dây không đổi; `DeathCause` nằm trong `Characters/`, thư mục mà server console không biên dịch.

`OnApplyInput` chạy `RunnerMotion.Simulate` trên `NetworkObject.PhysicsBody2D`, rồi gọi `Simulated(actions, !context.Replaying)`. `RedCharacter` bỏ `RunnerMotion` và `Simulate` riêng của nó, và `RedCharacter.Present(RunnerActions, int facing, bool effects)` chỉ hiển thị kết quả. `OnGatherInput` được override trong file dùng chung và gọi `GatherInput`: các field `[NetworkInput]` khai ở đó, và generator báo `FOMOXA021` cho class có field như vậy mà không override `OnGatherInput`.

Ở server, `NetworkPlayer` tìm level bằng `NetworkManager.FindBehaviours`, hàm chỉ trả behaviour của object đã spawn ở server. Ở client nó gọi `FindClientLevel`.

### Level <a href="#the-level" id="the-level"></a>

`NetworkLevel.OnStartServer` chọn seed, log `[RedRunner] level seed <seed>`, dựng level và đăng ký `ServerManager.OnRemoteConnectionState`. Việc spawn người chơi chuyển vào đây từ `NetworkGame`, class chỉ có ở Unity:

```csharp
private void SpawnPlayer(ConnectionStateArgs args)
{
    if (args.State != ConnectionState.Started)
    {
        return;
    }

    CataloguePlayer player = Catalogue.Player;
    var at = new System.Numerics.Vector3(player.SpawnX, player.SpawnY, 0f);
    NetworkObject spawned = NetworkManager.Prefabs.Take(FomoxaPrefabs.RedRunnerId, at, System.Numerics.Quaternion.Identity);
    NetworkManager.ServerManager.Spawn(spawned, args.PeerId);
    Log.Info(FormattableString.Invariant($"[RedRunner] spawned a player for peer {args.PeerId} at ({player.SpawnX:F2}, {player.SpawnY:F2})"));
}
```

`NetworkGame` mất field `m_PlayerPrefab`, và `PortSetup.Joining` không còn gán nó.

### Chương trình <a href="#the-program" id="the-program"></a>

Trước đó, `ServerGame` tạo runtime từ các type của console, và `PlayerEntity`, `PlayerTransform`, `PlayerBehaviour`, `LevelBehaviour` lặp lại các component Unity (bước 13). Sau đó, `Program.Main` điền `ServerRunnerOptions` và đăng ký các class dùng chung:

```csharp
ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
LevelCatalogue catalogue = NetworkLevel.Read(File.ReadAllBytes(Path.Combine(AppContext.BaseDirectory, "LevelCatalogue.bytes")));
using (var physics = new RapierScenes(new Vector3(0f, -9.81f, 0f)))
{
    options.Registry = new FomoxaRegistry();
    FomoxaAdapters.RegisterAll(options.Registry);
    options.Settings = new NetworkSettings { TickRate = TickRate, PhysicsBackend = PhysicsBackend.Rapier };
    options.Physics = physics;
    options.BootScenes = new[] { FomoxaScenes.PlayId };
    var runner = new ServerRunner(options);
    NetworkManager manager = runner.NetworkManager;
    manager.Prefabs.Register(
        FomoxaPrefabs.RedRunnerId,
        FomoxaPrefabs.RedRunnerFingerprint,
        () => new NetworkBehaviour[] { new NetworkTransform(syncRotation: false, syncScale: true), new NetworkPlayer() },
        new PrefabOptions { Body2D = PlayerBody(catalogue.Player) });
    manager.Prefabs.RegisterSceneBehaviour(() => new NetworkLevel { Catalogue = catalogue, LevelPhysics = new ConsoleLevelPhysics(physics) });
    if (options.Remaining.Contains("-log-paths"))
    {
        LogPaths(manager);
    }

    return runner.Run();
}
```

Behaviour của prefab liệt kê theo thứ tự component của prefab, `NetworkTransform` với thiết lập của `NetworkTransform` trên prefab. `PlayerBody` đổi `CataloguePlayer.Body` của catalogue thành một `BodyDesc2D` bằng `SceneFileGeometry.TryGetBody2D`. `ConsoleLevelPhysics` thêm collider và body của level vào world mặc định của `RapierScenes`. `-log-paths` log một dòng `PORT-PATH` mỗi 10 tick cho `PathCheck`, như `ServerGame` đã làm. `ServerRunner` đọc `-port` và `-logFile`, log `server listening on port <port>`, và dừng khi gặp Ctrl+C hay `SIGTERM`.

### Project <a href="#the-project" id="the-project"></a>

`RedRunner.Server.csproj` import `Standalone~/Fomoxa.Networking.Console.props` từ package, file biên dịch code của package cho server console, và đặt `FomoxaRapier` để cùng file đó biên dịch backend Rapier và chép thư viện native của nó. Project biên dịch `Networking/*.cs` không gồm thư mục con, `Networking/Models`, `Networking/Generated` trừ `Generated/UnityCodecs`, và `Simulation`. Nó vẫn chép `LevelCatalogue.bytes` và các scene file cạnh file chạy. `Core` và `Rapier` mặc định là các bản clone cạnh thư mục RedRunner, như ở bước 13.

### Container image <a href="#the-container-image" id="the-container-image"></a>

`Server~/Dockerfile` build server bằng `dotnet publish -r linux-x64 -p:PublishAot=true` trên image .NET 8 SDK và chép file chạy, `libfomoxa_rapier.so`, `LevelCatalogue.bytes` và `Scenes/` sang image `runtime-deps`. Build context là thư mục chứa `RedRunner` và hai bản clone package. `Server~/Dockerfile.dockerignore` chỉ cho vào các thư mục mà bản build cần.

### Số dòng <a href="#line-counts" id="line-counts"></a>

Đếm trên `Networking/` và `Server~/`, không tính file `.meta`.

| | Trước (`5f7f273`) | Sau |
|---|---:|---:|
| Class viết tay trong `Networking/` | 714 | 849 (dùng chung: `NetworkLevel` 104, `NetworkPlayer` 311; Unity: `NetworkGame` 135, `NetworkLevel.Unity` 162, `NetworkPlayer.Unity` 137) |
| `Server~/` | 570 (`PlayerEntity` 314, `ServerGame` 131, `LevelBehaviour` 30, `Program` 48, `.csproj` 47) | 182 (`Program` 112, `.csproj` 33, `Dockerfile` 22, `Dockerfile.dockerignore` 15) |
| Tổng | 1284 | 1031 |

Code C# của game trong các thư mục này giảm từ 1237 xuống 961 dòng. Luật server chỉ còn một bản, trong 415 dòng của các file dùng chung.

## Chạy thử <a href="#running-it" id="running-it"></a>

Bạn cần .NET 8 SDK trên Windows x64 hoặc Linux x64. Clone ba repository cạnh nhau, hai package ở đúng tag mà `Packages/manifest.json` của Red Runner cài:

```
git clone --branch 0.12.1 https://github.com/fomoxa/com.fomoxa.networking.git
git clone --branch 0.7.5 https://github.com/fomoxa/networking-rapier.git
git clone https://github.com/fomoxa/RedRunner.git
```

Sau đó khởi động server từ thư mục `RedRunner/Server~`, nơi [`global.json` riêng của nó](../../../console-server/project.md#the-net-sdk-version) có hiệu lực:

```
dotnet run -c Release -- -port 7777 -logFile server.log
```

Log hiện `[RedRunner] level seed <seed>`, rồi `server listening on port 7777`. Khởi động game trong Unity Editor hoặc bản build player, nhập địa chỉ server trên màn hình bắt đầu và bấm Play. Khi các package ở chỗ khác, hãy truyền thư mục của chúng bằng đường dẫn tuyệt đối với `-p:Core=<folder>` và `-p:Rapier=<folder>`.

Để chạy trong container, build image từ thư mục chứa ba bản clone, rồi chạy nó:

```
docker build -f RedRunner/Server~/Dockerfile -t redrunner-server .
docker run --rm -p 7777:7777/udp redrunner-server -port 7777
```

## Kiểm thử <a href="#test" id="test"></a>

Sáu phép kiểm Play Mode vào một server riêng chạy với server console bằng `Tools/unity-windows.sh play-console <check>` và với container bằng `Tools/unity-windows.sh play-docker <check>`: `JoinCheck`, `MoveCheck`, `LifeCheck`, `PathCheck`, `CrowdCheck` và `CrashCheck`. `play-docker` build image bằng Docker Desktop trên Windows, chạy container với `-p 7777:7777/udp`, chờ `server listening` trong log của nó, chạy phép kiểm rồi xoá container. `Tools/README.md` tả cả hai chế độ.

## Kết quả mong đợi <a href="#expected-result" id="expected-result"></a>

- `dotnet run` build không có warning, và server lắng nghe trên UDP port 7777.
- Client vào, chạy, nhảy, chết trong nước và hồi sinh ở điểm bắt đầu như với server Unity.
- Hai client thấy nhân vật của nhau, và các chướng ngại ở cùng một chỗ trên cả hai tại cùng một tick.
- Container image khởi động và dừng theo cùng cách đó.

## Commit <a href="#commit" id="commit"></a>

```
Commit: 39d292a
Message: Move the online game to the Fomoxa server API: shared NetworkPlayer and NetworkLevel, Server~ reduced to its entry point, AOT Dockerfile and play-docker checks
```

Xem [`39d292a`](https://github.com/fomoxa/RedRunner/commit/39d292a8efc627fc9b4f33231e8c39952daa470f) trên GitHub. Commit sau nó chuyển `Packages/manifest.json` từ thư mục package cục bộ sang tag `0.9.0` và `0.6.0`. Một commit sau nữa chuyển manifest sang tag `0.11.0` và `0.7.1`. Trong `Server~/Program.cs`, commit đó cũng thay `Body2D`, đã bị bỏ khỏi `PrefabOptions` ở 0.10.0, bằng `Bodies = new PrefabBodies(body2D: PlayerBody(catalogue.Player))`; xem [nâng cấp từ 0.9.0](../../../release-notes.md#upgrading-from-090). Commit tiếp theo chuyển manifest sang tag `0.11.1` và `0.7.2` và chuẩn bị project cho Unity 7: thêm `Server~/global.json` và xoá `Assets/SaveGameFree`, thư viện mà bản online không còn dùng và không biên dịch được trên Unity 7. Commit mới nhất chuyển manifest sang tag `0.12.1` và `0.7.5` và sinh lại code mạng, vì 0.12.1 [sửa cách code sinh ra đọc mảng](../../../release-notes.md#0121); code của game không đổi. Đây là bước cuối của ví dụ.
