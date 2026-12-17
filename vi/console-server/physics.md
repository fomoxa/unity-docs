# Physics

Server console không có physics của Unity. Nó mô phỏng physics bằng [backend Rapier](../rapier/overview.md): `RapierScenes` ở server, `RapierPhysics` ở client Unity, nên hai phía chạy cùng các world Rapier từ cùng scene file và cùng mô tả body. Vì vậy project có server console cũng dùng Rapier ở client.

Class dùng chung tới được body và world qua API server: `NetworkObject.PhysicsBody2D`, `PhysicsWorld2D`, các component tiếp xúc và các truy vấn của `IPhysicsWorld2D`, cùng bản 3D của chúng. Khi đó cùng một đoạn code chạy với `RapierPhysics` trong Unity và với `RapierScenes` ở console.

## Thêm Rapier vào project <a href="#adding-rapier-to-the-project" id="adding-rapier-to-the-project"></a>

Đặt property `FomoxaRapier` là thư mục của package `com.fomoxa.networking.rapier`, trước `Import` của file props:

```xml
<PropertyGroup>
  <Rapier Condition="'$(Rapier)' == ''">$(Game)/../networking-rapier/com.fomoxa.networking.rapier</Rapier>
  <FomoxaRapier>$([MSBuild]::NormalizeDirectory('$(MSBuildProjectDirectory)', '$(Rapier)'))</FomoxaRapier>
</PropertyGroup>

<Import Project="$(Core)/Standalone~/Fomoxa.Networking.Console.props" />
```

Ở đây `$(Rapier)` là bản clone của [networking-rapier](https://github.com/fomoxa/networking-rapier) đặt cạnh các thư mục khác, checkout ở phiên bản mà project Unity dùng. Khi `FomoxaRapier` được đặt, file props dựng assembly `Fomoxa.Networking.Rapier` từ `Runtime/Rapier` của package đó và chép thư viện native cạnh file thực thi. Nó chọn thư viện theo runtime identifier mà bạn publish, hoặc theo máy đang build: Windows x64 và arm64, Linux x64 và arm64, hoặc macOS.

## Tạo physics <a href="#creating-the-physics" id="creating-the-physics"></a>

```csharp
ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
using (var physics = new RapierScenes(new Vector3(0f, -9.81f, 0f)))
{
    options.Registry = new FomoxaRegistry();
    FomoxaAdapters.RegisterAll(options.Registry);
    options.Settings = new NetworkSettings { TickRate = 50, PhysicsBackend = PhysicsBackend.Rapier };
    options.Physics = physics;
    options.BootScenes = new[] { FomoxaScenes.PlayId };
    var runner = new ServerRunner(options);
    NetworkManager manager = runner.NetworkManager;
    manager.Prefabs.Register(FomoxaPrefabs.RunnerId, FomoxaPrefabs.RunnerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Runner() },
        new PrefabOptions { Bodies = RunnerBody.Bodies });
    return runner.Run();
}
```

`RapierScenes` nằm trong namespace `Fomoxa.Networking.Rapier`. Hãy dùng đúng trọng lực của `RapierPhysics` ở client. `NetworkSettings.PhysicsBackend` phải là `Rapier`, vì server báo backend của nó cho từng client, và client dùng `RapierPhysics` sẽ dừng với `PhysicsBackendMismatch` nếu khác. `ServerRunner` không sở hữu physics: hãy dispose `RapierScenes` sau khi `Run` trả về, như khối `using` làm, để giải phóng các world native.

`RapierScenes` giữ một world cho mỗi scene instance và mỗi chiều không gian. Khi server load một network scene instance, scene file của scene đó thêm collider tĩnh, ma trận va chạm giữa các layer và các [effector 2D](../rapier/effectors.md) trên collider tĩnh vào các world của instance đó, nên hai phòng của cùng một bản đồ có hai world riêng, và unload instance thì các world đó bị dispose. Boot scene và object nằm ngoài network scene dùng các world mặc định, đóng vai trò physics world mặc định của Unity: file của mọi boot scene thêm hình học của chúng vào các world này. Ma trận va chạm giữa các layer lấy từ project settings, nên mọi scene file của cùng một bản build mang cùng các ma trận đó.

## Body của prefab <a href="#bodies-of-prefabs" id="bodies-of-prefabs"></a>

Trong Unity, body của prefab đến từ `Rigidbody2D` hoặc `Rigidbody` và các collider của nó. Ở console, phần đăng ký prefab cung cấp chúng trong `PrefabOptions.Bodies`, một `PrefabBodies` giữ `BodyDesc2D` hoặc `BodyDesc` của body gốc và các [body con](#several-bodies) của prefab. Hãy giữ các mô tả trong một class static dùng chung, để phần đăng ký ở console và test trong Unity dùng cùng một giá trị:

```csharp
using System.Numerics;
using Fomoxa.Networking.Simulation;

namespace MyGame.Network
{
    public static class RunnerBody
    {
        public const int PlayerLayer = 8;

        public static readonly BodyDesc2D Description = new BodyDesc2D(
            BodyKind.Dynamic,
            new[] { new ColliderDesc2D(BodyShape2D.Capsule(0.3f, 0.4f), Vector2.Zero, 0f, ColliderMaterial.Default, PlayerLayer, false) },
            Vector2.Zero,
            0f,
            1f,
            new BodyMotion2D(BodyLocks2D.Rotation, 1f, 0f, 0f));

        public static readonly PrefabBodies Bodies = new PrefabBodies(body2D: Description);
    }
}
```

`new PrefabBodies(body2D, body, childBodies2D, childBodies)` nhận mọi phần là tham số tuỳ chọn; body gốc `null` nghĩa là prefab không có body gốc ở chiều không gian đó. Vị trí và góc quay trong mô tả của body gốc không được dùng.

Khi object spawn, console thêm body ở tư thế của object vào các world của scene instance chứa object, hoặc vào các world mặc định. Sau đó `NetworkObject.PhysicsBody2D` trả về body này, còn `Position` và `Rotation` đọc và ghi vào nó, nên `NetworkTransform` và code của bạn thấy tư thế đã mô phỏng. Despawn sẽ gỡ body. `ServerManager.MoveToScene` chuyển body sang các world của instance mới cùng vị trí, góc quay, vận tốc, vận tốc góc, loại body và cờ `Enabled`.

Mô tả phải khớp với prefab, nếu không server và client đang predict sẽ mô phỏng hai body khác nhau. Lúc spawn không có gì kiểm việc này. `BodyDescriptions.Compare(prefab, bodies)` trong namespace `Fomoxa.Unity` liệt kê các chỗ khác nhau, nên một test EditMode trong project Unity có thể kiểm:

```csharp
using System.Collections.Generic;
using Fomoxa.Unity;
using MyGame.Network;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

public sealed class RunnerBodyTest
{
    [Test]
    public void TheConsoleBodyMatchesThePrefab()
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prefabs/Runner.prefab");
        IReadOnlyList<string> differences = BodyDescriptions.Compare(prefab, RunnerBody.Bodies);
        Assert.That(differences, Is.Empty, string.Join("\n", differences));
    }
}
```

`Compare` so loại body, khối lượng, chuyển động và từng collider theo thứ tự: hình dạng, vị trí, góc quay, vật liệu, layer và cờ trigger. Nó không so vị trí và góc quay của body gốc. Sau đó nó so số body con của từng chiều không gian, và từng body con cùng chỉ số: vị trí và góc quay so với gốc, cùng các trường như của body gốc. Hai số được coi là khớp khi chênh nhau không quá `1e-5 × max(1, |a|, |b|)`. Mỗi dòng kết quả nêu một chỗ khác nhau theo dạng `<path>: prefab <value>, description <value>`, trong đó đường dẫn của body con bắt đầu bằng `ChildBodies2D[i]` hoặc `ChildBodies[i]` và tên GameObject của nó.

Layer là các số từ 0 tới 31 do code của bạn khai báo, như `PlayerLayer` ở trên; API server không có tên layer. Trong Unity, `Compare` kiểm chúng với layer của các collider trên prefab.

## Nhiều body <a href="#several-bodies" id="several-bodies"></a>

Prefab hoặc scene object trong Unity có `Rigidbody` trên nhiều GameObject thì có [nhiều body](../physics/overview.md#several-bodies). Ở console, scene object lấy chúng từ scene file, nơi mang các body con mà Editor ghi từ các `Rigidbody` bên dưới mỗi scene object. Prefab khai báo chúng trong danh sách `childBodies2D` và `childBodies` của `PrefabBodies`. Ở cả hai trường hợp console tạo body con cùng body gốc, và `NetworkObject.PhysicsBodies2D` và `PhysicsBodies` liệt kê body gốc trước, nếu có, rồi tới các body con.

Body con của prefab theo thứ tự mà Unity dùng: mọi `Rigidbody` hoặc `Rigidbody2D` đang simulated bên dưới prefab, trừ gốc, trên GameObject đang bật, thuộc chính `NetworkObject` của prefab chứ không thuộc một `NetworkObject` lồng bên trong, theo thứ tự trong hierarchy. Vị trí và góc quay của mỗi mô tả tính so với gốc, không có scale. `BodyDescriptions.Compare` kiểm thứ tự và tư thế.

Behaviour mà GameObject của nó mang một body con thì làm việc với body đó: `NetworkTransform` ở đó gửi tư thế của body con so với object, và component tiếp xúc ở đó theo dõi body con này. Scene object lấy vị trí này từ scene file. Trong danh sách behaviour của prefab, đặt behaviour lên body con bằng `OnBody`, hàm trả lại chính behaviour. Một chiếc đèn lồng treo trên một móc kinematic, với bóng đèn 2D là body con:

```csharp
using System.Numerics;
using Fomoxa.Networking;
using Fomoxa.Networking.Simulation;

var lanternBodies = new PrefabBodies(
    body2D: new BodyDesc2D(BodyKind.Kinematic, BodyShape2D.Box(new Vector2(0.4f, 0.1f)), Vector2.Zero, 0f, 1f),
    childBodies2D: new[] { new BodyDesc2D(BodyKind.Dynamic, BodyShape2D.Circle(0.25f), new Vector2(0f, -1f), 0f, 2f) });

manager.Prefabs.Register(FomoxaPrefabs.LanternId, FomoxaPrefabs.LanternFingerprint,
    () => new NetworkBehaviour[] { new NetworkTransform(), new NetworkTransform().OnBody(ChildBody.Of2D(0)) },
    new PrefabOptions { Bodies = lanternBodies });
```

`ChildBody.Of2D(index)` và `ChildBody.Of(index)` gọi một body con bằng chỉ số của nó trong `ChildBodies2D` hoặc `ChildBodies`. Tạo instance ném `InvalidOperationException` khi một behaviour gọi body con mà prefab không có, và khi behaviour đăng ký bằng `RegisterSceneBehaviour` gọi `OnBody`, vì scene file đặt vị trí behaviour của scene object. `NetworkTransform` trên body con phải để `syncScale` tắt, là mặc định ở console, vì body không có scale.

[Joint](../rapier/joints.md#joints-of-prefabs-on-a-console-server) giữa các body của prefab được khai báo với `RapierScenes` bằng `SetPrefabJoints`.

## Tiếp xúc <a href="#contacts" id="contacts"></a>

`NetworkTrigger2D`, `NetworkCollision2D`, `NetworkTrigger` và `NetworkCollision` báo các tiếp xúc của một body. Chúng là component `NetworkBehaviour`: đặt chúng trên prefab trong Unity và trong danh sách behaviour của phần đăng ký ở console, ở cùng index. Ở console chúng theo dõi body của object, hoặc body con của GameObject chứa chúng trên một scene object. Component trigger báo các collider trigger của body đó, component collision báo các collider còn lại.

```csharp
using Fomoxa.Networking;

namespace MyGame.Network
{
    public sealed partial class Spike : NetworkBehaviour
    {
        private NetworkTrigger2D trigger;

        public override void OnStartServer()
        {
            trigger = GetBehaviour<NetworkTrigger2D>();
            trigger.OnContactEnter += Touched;
        }

        public override void OnStopServer()
        {
            trigger.OnContactEnter -= Touched;
        }

        private void Touched(NetworkContact contact)
        {
            if (contact.Object != null && contact.Object.TryGetBehaviour(out Runner runner))
            {
                runner.Die();
            }
        }
    }
}
```

`OnContactEnter` chạy khi một body khác bắt đầu chạm vào các collider đang được theo dõi, và `OnContactExit` khi nó không còn chạm collider nào trong số đó. `NetworkContact.Body` là body kia, còn `NetworkContact.Object` là network object sở hữu body đó, hoặc `null` với collider tĩnh của level. Component collision còn trả về các điểm tiếp xúc qua `GetContactPoints(contact, list)`. Console báo tiếp xúc từ `OnStartServer` tới `OnStopServer`. Trang [tiếp xúc](../physics/contacts.md) mô tả phía Unity của các component này.

## Truy vấn, công tắc và hình học level <a href="#queries-switches-and-level-geometry" id="queries-switches-and-level-geometry"></a>

`NetworkObject.PhysicsWorld2D` và `PhysicsWorld` trả về các world của scene instance chứa object, hoặc `null` khi không có physics backend. Các [truy vấn](../physics/queries.md) của những world này nhận một `QueryFilter` với layer mask dựng từ số layer của bạn:

```csharp
IPhysicsWorld2D world = NetworkObject.PhysicsWorld2D;
var filter = new QueryFilter(1 << RunnerBody.PlayerLayer, NetworkObject.PhysicsBody2D.Handle, false);
if (world.Raycast(FomoxaMath.XY(NetworkObject.Position), Vector2.UnitX, 5f, filter, out RayHit2D hit)
    && NetworkManager.TryGetObject(world, hit.Body, out NetworkObject other))
{
    Log.Info($"object {other.ObjectId} is {hit.Distance} ahead");
}
```

`NetworkManager.TryGetObject` tìm network object của một body. Nó trả `false` cho body tĩnh của level và cho body của world không thuộc manager này. `hit.ColliderIndex` là vị trí của collider bị trúng trong `Colliders` của mô tả body, nên một body có collider đầu và collider thân phân biệt được hai chỗ. Collider tĩnh của level không có body, và chỉ số của nó là `-1`.

Các world còn thay một số thành viên của `Rigidbody2D` và `Collider2D`:

| Unity | API server |
|---|---|
| `Rigidbody2D.simulated`, `Collider2D.enabled` | `PhysicsBody2D.Enabled`, hoặc `world.SetEnabled(body, enabled)`. Body bị tắt không di chuyển, không va chạm và không xuất hiện trong truy vấn |
| `Physics2D.IgnoreCollision` | `world.SetCollisionIgnored(a, b, ignored)`, cho một cặp body |
| `Collider2D.bounds` | `world.GetBounds(body)`, hộp bao mọi collider của body |
| `Rigidbody2D.bodyType` | `world.SetKind(body, kind)` |
| `Rigidbody2D.MovePosition` trên body kinematic | `PhysicsBody2D.Velocity = (target - PhysicsBody2D.Position) / (float)TimeManager.TickDelta` |

Hình học level mà game dựng lúc chạy, như một level được sinh, đi qua `RapierScenes`: `AddStatic2D(scene, colliders)`, `AddBody2D(scene, body)` và bản 3D của chúng, với `default(NetworkScene)` cho các world mặc định. Code dùng chung không thấy `RapierScenes` của `Main`, nên hãy đưa cho nó một interface mà console cài bằng `RapierScenes` và Unity cài bằng `RapierPhysics`, như [ví dụ Red Runner](../examples/redrunner/README.md) làm với level của nó. Hãy dựng hình học lúc chạy theo cùng thứ tự ở server và ở client.

## Lag compensation <a href="#lag-compensation" id="lag-compensation"></a>

Đặt `LagCompensated` trong `PrefabOptions` cho các prefab mà một phát bắn có thể trúng. Khi đó `ServerManager.Rewind` đưa body của chúng lùi lại như mô tả trong [lag compensation](../physics/lag-compensation.md); ở console các body đó là hitbox.
