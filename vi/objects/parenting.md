# Object cha và object lồng nhau

Một object mạng có thể nằm dưới một object mạng khác theo hai cách: server đổi cha của một object đã spawn lúc chạy bằng `ServerManager.SetParent`, hoặc một prefab (hay một scene) đã chứa sẵn một `NetworkObject` dưới một `NetworkObject` khác. Ở cả hai cách, object con vẫn là một object mạng đầy đủ với object id, behaviour và owner của riêng nó, và client dựng lại đúng cây đó.

## Đổi cha lúc chạy <a href="#re-parent-at-run-time" id="re-parent-at-run-time"></a>

```csharp
manager.ServerManager.SetParent(sword, player);
manager.ServerManager.SetParent(sword, null, worldPositionStays: true);
```

`SetParent(child, parent, worldPositionStays = true)` hoạt động như `Transform.SetParent`: khi `worldPositionStays` bật, object con giữ nguyên vị trí trong thế giới; khi tắt, nó giữ position, rotation và scale cục bộ dưới cha mới. Cha `null` là bỏ cha. Hàm trả về `false` khi object con không được spawn trên server này, và `true` khi cha vốn đã là cha đó.

Cha phải là một `NetworkObject` đã spawn trên server này. Để gắn một object vào một bone hay một socket, hãy đặt một `NetworkObject` lồng trên bone đó trong prefab và dùng nó làm cha (xem [Object lồng nhau](#nested-objects)).

`SetParent` ném:

| Exception | Khi nào |
|---|---|
| `ArgumentNullException` | `child` là `null` |
| `ArgumentException` | cha chưa spawn trên server này, cha chính là object con hoặc nằm dưới nó, cha ở scene khác, object con là scene object, hoặc object con là object lồng |
| `InvalidOperationException` | cha khác `null` và object con có body dynamic |

Chỉ server đổi cha. Tự gọi `transform.SetParent` trên một object đã spawn thì không được replicate, và lần cập nhật transform kế tiếp mang giá trị cục bộ không còn khớp.

### Client thấy gì <a href="#what-the-clients-see" id="what-the-clients-see"></a>

Thay đổi tới mọi observer của object con bằng một message reliable, sau các message đã gửi trước nó. Client đổi cha của instance của mình và giữ pose trong thế giới, rồi các `NetworkTransform` của object con gửi một settle với giá trị cục bộ mới, nên client không nội suy giữa không gian của cha cũ và cha mới.

Object con chỉ hiện với các peer observe cha của nó, kể cả owner của nó. Khi một peer thôi observe cha, nó nhận despawn của các object con trước, lá trước; khi một peer bắt đầu observe cha, nó nhận spawn của cha trước rồi mới tới các object con. Nếu việc đổi cha đưa object con vào dưới một cha mà một peer không observe, peer đó nhận despawn của object con.

Client đang predict object con thì ngừng predict nó ở tick của thay đổi, và bắt đầu lại từ reconcile state đầu tiên ở tick đó hoặc sau đó, như sau khi [chuyển object sang instance khác](scenes.md#move-an-object-to-another-instance).

### Despawn và scene <a href="#despawn-and-scenes" id="despawn-and-scenes"></a>

Despawn một object cha sẽ despawn toàn bộ cây con của nó trước, lá trước, như `Destroy` làm với một cây GameObject. Mỗi object con bị hủy hoặc trả về [pool](spawning.md#built-in-pool) của nó, và object con có pool được tách khỏi cha trước khi trả về.

`MoveToScene` trên một object cha chuyển cả cây, mọi object con cũng được chuyển. `MoveToScene` trên một object đang có cha ném `ArgumentException`; hãy bỏ cha trước.

## Object lồng nhau <a href="#nested-objects" id="nested-objects"></a>

Một `NetworkObject` nằm dưới một `NetworkObject` khác trong cùng prefab là object lồng. Cha của nó là `NetworkObject` gần nhất phía trên. Mỗi object lồng có object id, owner và behaviour riêng; giới hạn 256 behaviour và behaviour index đếm behaviour của từng `NetworkObject` riêng.

### Spawn <a href="#spawn" id="spawn"></a>

`Spawn(root, owner)` spawn object gốc rồi tới mọi object lồng có `GameObject` đang active, cha trước con, tất cả cùng owner và trong cùng một lần gọi:

```csharp
NetworkObject tank = Instantiate(tankPrefab, position, rotation);
manager.ServerManager.Spawn(tank, peerId);
```

Client tạo cả prefab một lần, tắt mọi object lồng của instance mới, và bật từng cái khi spawn của nó tới.

Object lồng đang inactive khi object gốc spawn thì chưa được spawn. Hãy spawn nó sau bằng `Spawn(turret, owner)` khi cha của nó đã spawn; lời gọi đó bật nó lên. Gọi `Spawn` trên một object lồng mà cha chưa spawn sẽ ném `ArgumentException`.

### Despawn <a href="#despawn" id="despawn"></a>

`Despawn` trên một object lồng mà cha vẫn còn spawn sẽ despawn cây con của chính object lồng đó, rồi tắt `GameObject` của nó thay vì hủy, nên instance vẫn giữ đúng hình của prefab. Một lần `Spawn` sau đưa nó trở lại với object id mới. Client cũng làm như vậy.

Despawn object gốc sẽ despawn mọi object lồng trước rồi mới tới object gốc; các object lồng không bị tắt, hủy hay trả về pool riêng. Hủy trực tiếp một object lồng sẽ despawn nó. Object gốc thiếu một object lồng của nó thì bị hủy khi despawn thay vì trả về pool, và object gốc lấy từ pool sẽ có lại các object lồng mà một lần despawn trước đã tắt.

### Quy tắc của cây <a href="#hierarchy-rules" id="hierarchy-rules"></a>

Không đổi cha được cho object lồng: `SetParent` với object con là một object lồng ném `ArgumentException`, nên một instance luôn có hình của prefab. Object lồng có thể làm cha của các object khác; đó là cách gắn một object vào một bone.

Fingerprint của prefab bao cả cây, nên client có prefab với các object lồng khác đi sẽ dừng ngay ở spawn của object gốc với `PrefabMismatch` (`IncompatiblePrefab`). Prefab không có object lồng giữ nguyên fingerprint như trước khi có object lồng.

### Scene object lồng nhau <a href="#nested-scene-objects" id="nested-scene-objects"></a>

Scene object cũng có thể lồng nhau. Mỗi `NetworkObject` trong scene giữ scene object id riêng, và server spawn cha trước con. Client kiểm tra rằng scene object nó tìm thấy nằm dưới instance của cha, và dừng với `ObjectMismatch` (`InvalidSpawn`) nếu không. Một prefab có object lồng khi đặt vào scene sẽ thành một cây scene object như vậy.

## Physics <a href="#physics" id="physics"></a>

Backend Rigidbody làm theo Unity: collider của object con không có `Rigidbody` riêng thuộc về body của cha. Object con có body dynamic riêng thì không gắn được (`SetParent` ném), và object lồng có `Rigidbody` dynamic thì mô phỏng riêng. Với [Rapier](../rapier/overview.md), collider của object con không được gộp vào body của cha.

## Console server <a href="#console-server" id="console-server"></a>

`StandaloneEntity` có `Parent` và `SetParent(parent, worldPositionStays = true)`, như một `Transform`. Khi có cha, `Position` và `Rotation` vẫn là giá trị trong thế giới, còn `LocalPosition`, `LocalRotation` giữ pose so với cha. Gọi trực tiếp `SetParent` trên entity thì không được replicate; hãy dùng `ServerManager.SetParent`. Factory dựng các entity lồng bằng `AddNested(child)` trước khi object gốc spawn, và `Nested` liệt kê chúng theo thứ tự. Xem [console server](../console-server/runtime.md).
