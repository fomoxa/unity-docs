# Lag compensation

Client thấy người chơi khác ở chỗ họ đứng cách đây một lúc: dữ liệu của họ cần thời gian để tới, và client còn hiển thị họ chậm thêm [Interpolation Ticks](../synchronization/transform.md#client-behavior). Khi người chơi bắn vào thứ đang thấy trên màn hình, server kiểm tra phát bắn với thế giới ở hiện tại, và mục tiêu đã đi chỗ khác. Lag compensation cho server đưa mục tiêu về đúng chỗ client đó đã thấy, chạy phép thử trúng, rồi đưa chúng về lại.

Package giữ lịch sử và di chuyển mục tiêu. Bạn gửi thời điểm người chơi đã thấy, gọi `ServerManager.Rewind` trên server, và truy vấn physics bên trong callback bằng API của physics backend.

## Chọn object <a href="#choose-the-objects" id="choose-the-objects"></a>

Bật Lag Compensated trên `NetworkObject` của mọi object mà phát bắn có thể trúng. Server khi đó ghi pose của các mục tiêu của nó vào cuối mỗi tick:

- Mặc định, mục tiêu là các [body](physics-body.md) của object. Cách này cần một [component physics](overview.md) trên `NetworkManager` (`RigidbodyPhysics` hoặc Rapier), và truy vấn đi qua backend đó.
- Có thêm component `NetworkHitboxes` trên cùng GameObject thì mục tiêu là các transform trong danh sách Hitboxes của nó, ví dụ các bone mang collider của một nhân vật. Hitbox không cần component physics của Fomoxa; truy vấn đi qua physics của Unity.

Object không bật Lag Compensated thì không có lịch sử, và `NetworkHitboxes` trên object đó không có tác dụng.

Lịch sử dài bằng Lag Compensation History Seconds trên `NetworkManager` (mặc định 1 giây). Nó nên bao được round trip lớn nhất bạn chấp nhận cộng độ trễ nội suy; client báo một thời điểm cũ hơn thì nhận pose cũ nhất còn giữ.

## Gửi thời điểm client đã thấy <a href="#send-the-moment-the-client-saw" id="send-the-moment-the-client-saw"></a>

`TimeManager.ViewTick` là ước lượng của client về tick server mà dữ liệu mới nhất của nó mang theo, có phần lẻ. Đọc nó khi người chơi bắn và gửi kèm phát bắn, ví dụ làm tham số của một server RPC. Trên server, rewind cho peer đã bắn và bắn tia bên trong callback:

```csharp
using Fomoxa.Networking;
using Fomoxa.Unity;
using UnityEngine;

public sealed partial class Shooter : NetworkBehaviour
{
    [SerializeField] private float range = 100f;

    public void Fire()
    {
        SendShootServerRpc(NetworkManager.TimeManager.ViewTick, transform.position, transform.forward);
    }

    [ServerRpc]
    private void Shoot(ulong peerId, double viewTick, Vector3 origin, Vector3 direction)
    {
        NetworkManager.ServerManager.Rewind(peerId, viewTick, () =>
        {
            if (Physics.Raycast(origin, direction, out RaycastHit hit, range))
            {
                Debug.Log($"peer {peerId} hit {hit.collider.name}");
            }
        });
    }
}
```

Game thật kiểm tra `origin` với vị trí của chính người bắn trước khi tin nó, như [lỗi](../concepts/error-handling.md#validate-client-data-in-server-handlers) mô tả, còn `Rewind` đã giới hạn `viewTick` lùi về được bao xa.

Với mỗi object, server trừ Interpolation Ticks của `NetworkTransform` đầu tiên của object khỏi view tick, vì client vẽ object ở xa chậm hơn `ViewTick` đúng chừng đó. Khi hai bên dùng cùng Interpolation Ticks, pose được rewind là pose client đã vẽ, nằm giữa hai tick nếu view tick có phần lẻ.

## Rewind làm gì <a href="#what-rewind-does" id="what-rewind-does"></a>

`ServerManager.Rewind(peerId, viewTick, callback)`:

- di chuyển mục tiêu của mọi object có lag compensation mà peer observe, trừ object do chính peer đó sở hữu, vì owner thấy object của mình ở chỗ nó predict hoặc tự di chuyển;
- để nguyên object spawn sau thời điểm đó, và dùng pose mới nhất cho thời điểm muộn hơn tick hiện tại;
- gọi `callback`, rồi đưa mọi mục tiêu về lại, kể cả khi callback ném; exception đó sau đó đi tiếp tới nơi gọi;
- gọi `callback` mà không di chuyển gì khi peer là client của chính host, vốn thấy thế giới của server đúng như nó đang là.

Hàm ném `InvalidOperationException` khi server chưa start (nên cũng ném trên client) và khi bị gọi lại từ bên trong một callback, `ArgumentNullException` với callback `null`, và `ArgumentOutOfRangeException` với view tick không phải số hữu hạn.

Rewind không bao giờ đổi mô phỏng. Vận tốc, trạng thái ngủ và contact giữ nguyên, và tick kế tiếp chạy như thể chưa có gì xảy ra.

## Truy vấn theo loại mục tiêu <a href="#queries-per-target-type" id="queries-per-target-type"></a>

| Mục tiêu | Cách di chuyển | Truy vấn bằng |
|---|---|---|
| Body, `RigidbodyPhysics` | `Rigidbody.position` và `rotation`, sau đó khôi phục cùng trạng thái ngủ của body | `Physics.Raycast` và các truy vấn khác của Unity, hoặc `Raycast`, `ShapeCast`, `Overlap` của world |
| Body, Rapier | Một pose chỉ truy vấn dùng; mô phỏng không thấy nó | `Raycast`, `ShapeCast`, `Overlap` của world ([truy vấn](queries.md)) |
| Hitbox | `Transform.SetPositionAndRotation`, rồi `Physics.SyncTransforms` và `Physics2D.SyncTransforms` | `Physics.Raycast` và các truy vấn khác của Unity |

Một physics backend tự viết tham gia bằng cách cài `SetQueryPose` và `ClearQueryPose` của `IPhysicsWorld` và `IPhysicsWorld2D` ([tham chiếu physics](../reference/physics.md)).

## Console server <a href="#console-server" id="console-server"></a>

Ở console server, bật `LagCompensated` trong `PrefabOptions` của prefab, hoặc trên `NetworkObject` của nó trước `Spawn`; mục tiêu là các body của object, gồm cả [body con](../console-server/physics.md#several-bodies). `ServerManager.Rewind` chạy giống vậy, và truy vấn đi qua physics world của scene chứa object.

## Giới hạn <a href="#limitations" id="limitations"></a>

- Rewind chỉ đúng tới mức view tick client gửi lên đúng. Client có thể cố tình gửi một thời điểm cũ hơn; độ dài lịch sử giới hạn nó lùi được bao xa.
- Contact và contact point không được rewind.
- Object có nhiều `NetworkTransform` dùng Interpolation Ticks của cái đầu tiên.
- Di chuyển transform của hitbox nằm dưới một `Rigidbody` có thể khiến Unity tính lại khối lượng và quán tính của body đó.
