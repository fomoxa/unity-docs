# Joint

Joint nối hai body của một network object với nhau, hoặc nối một body với thế giới. Backend Rapier đọc các component joint của Unity khi dựng body của network object, server console khai báo joint của từng prefab, và code game cũng tự tạo được joint qua các world. Joint là một phần của world Rapier, nên snapshot lưu chúng và replay khôi phục chúng cùng các body.

## Component joint <a href="#joint-components" id="joint-components"></a>

`RapierPhysics` đọc các component joint trên mọi body của một network object, sau khi đã dựng xong mọi [body](bodies.md#several-bodies) của object:

| Component | Thành |
|---|---|
| `FixedJoint`, `FixedJoint2D` | Joint cố định. `FixedJoint2D` có frequency lớn hơn 0 thì mềm |
| `HingeJoint`, `HingeJoint2D` | Joint quay, với giới hạn và motor của component. Spring của `HingeJoint` thành motor vị trí |
| `SliderJoint2D` | Joint trượt theo góc của component, với giới hạn và motor của nó |
| `CharacterJoint` | Joint cầu, với giới hạn xoắn và hai giới hạn swing |
| `ConfigurableJoint` | Joint có từng trục khoá, giới hạn hoặc tự do như component đặt, và drive của nó thành motor; xem [ConfigurableJoint](#configurablejoint) |
| `SpringJoint` | Lò xo có độ dài nghỉ bằng Max Distance cộng Tolerance, cùng Spring và Damper |
| `SpringJoint2D` | Lò xo với distance, frequency và damping ratio của component. Frequency bằng 0 thì giữ khoảng cách cố định |
| `DistanceJoint2D` | Dây có độ dài bằng distance của component; tắt Max Distance Only thì khoảng cách được giữ cố định |

Anchor, connected anchor (hoặc Auto Configure Connected Anchor) và Enable Collision áp dụng như trong Unity. Connected Body phải để trống, tức là nối body với thế giới, hoặc là một `Rigidbody` của cùng network object. Joint nối sang network object khác log `the connected body is not a body of the same NetworkObject` và không được dựng. Break Force và Break Torque làm joint [gãy](#breaking-joints).

Các trường hợp sau được báo trong Console, mỗi component một lần cho mỗi lần dựng object:

| Trường hợp | Kết quả |
|---|---|
| `WheelJoint2D`, `RelativeJoint2D`, `TargetJoint2D`, `FrictionJoint2D` và các loại joint khác | Lỗi `is not supported under Rapier`; không có joint |
| Tham số mà backend bỏ qua, theo bảng dưới | Một cảnh báo nêu tên các tham số |

| Component | Bị bỏ qua khi khác mặc định của Unity |
|---|---|
| Mọi joint 3D | Mass Scale, Connected Mass Scale, Enable Preprocessing |
| `HingeJoint` | Độ nảy của giới hạn, Free Spin của motor, và Use Spring cùng Use Motor (motor được dùng) |
| `SpringJoint` | Min Distance |
| `CharacterJoint` | Độ nảy và lò xo của giới hạn, Enable Projection |
| `ConfigurableJoint` | Rotation Drive Mode Slerp (drive góc bị bỏ), Configured In World Space, Swap Bodies, Projection Mode, lò xo và độ nảy của giới hạn, và drive dài khi hai hoặc ba trục dài bị giới hạn. Hai trục dài bị giới hạn còn cho một cảnh báo, vì Rapier giới hạn trong một hình cầu còn Unity giới hạn trong một hình trụ |

Joint chỉ được đọc một lần, khi dựng object. Đổi component joint sau đó không có tác dụng; hãy đổi joint qua world.

## ConfigurableJoint <a href="#configurablejoint" id="configurablejoint"></a>

Khung của `ConfigurableJoint` lấy từ Axis và Secondary Axis như trong Unity, và mỗi thiết lập Motion thành trạng thái của trục tương ứng trong joint Rapier:

| Thiết lập | Joint Rapier |
|---|---|
| X, Y hoặc Z Motion là `Locked` hoặc `Free` | Trục dài bị khoá hoặc tự do |
| Một trong X, Y, Z Motion là `Limited` | Trục đó đi từ −Linear Limit tới +Linear Limit |
| Hai hoặc ba trục là `Limited` | Anchor cách connected anchor không quá Linear Limit, theo mọi hướng |
| Angular X Motion là `Limited` | Từ giá trị nhỏ hơn tới giá trị lớn hơn của Low và High Angular X Limit |
| Angular Y hoặc Z Motion là `Limited` | Từ −limit tới +limit của Angular Y Limit hoặc Angular Z Limit |
| X, Y hoặc Z Drive có Position Spring hoặc Position Damper lớn hơn 0 | Motor trên trục đó, hướng về Target Position và Target Velocity |
| Angular X Drive, Angular YZ Drive có Position Spring hoặc Position Damper lớn hơn 0 | Motor trên từng trục góc, hướng về góc Euler của Target Rotation và Target Angular Velocity |

Motor lấy Position Spring của drive làm độ cứng, Position Damper làm độ cản và Maximum Force làm lực tối đa. Test chạy cùng một `ConfigurableJoint` dưới PhysX và dưới Rapier rồi so chỗ giới hạn chặn body và chỗ drive đưa body tới, trên mọi trục.

## Joint gãy <a href="#breaking-joints" id="breaking-joints"></a>

Component joint có Break Force hoặc Break Torque hữu hạn gãy khi lực hoặc mô-men giữ nó vượt ngưỡng, như trong Unity. Rapier đo lực mà các ràng buộc khoá, giới hạn và motor của joint tác dụng trong bước, và mô-men quanh anchor. Test treo cùng các thanh hàn dưới PhysX, Box2D và Rapier, với ngưỡng thấp hơn và cao hơn tải một chút, và cùng các thanh gãy dưới cả ba engine.

| Component | Khi joint gãy |
|---|---|
| Joint 3D | GameObject nhận `OnJointBreak(float breakForce)`, rồi component bị huỷ |
| Joint 2D có Break Action `Destroy` | GameObject nhận `OnJointBreak2D(Joint2D joint)`, rồi component bị huỷ |
| Joint 2D có Break Action `Disable` | `OnJointBreak2D`, rồi component bị tắt |
| Joint 2D có Break Action `CallbackOnly` | `OnJointBreak2D` sau mỗi bước mà tải vượt một ngưỡng; joint vẫn giữ |
| Joint 2D có Break Action `Ignore` | Không gì cả; ngưỡng không được dùng |

Joint thôi giữ ngay ở bước nó gãy, trên server và trên mọi client mô phỏng object. Message chỉ tới component một lần: khi replay làm joint gãy lại, component đã bị huỷ hoặc tắt.

## Joint tạo từ code <a href="#joints-from-code" id="joints-from-code"></a>

`RapierWorld.CreateJoint(BodyHandle a, BodyHandle b, in JointDesc desc)` và `RapierWorld2D.CreateJoint` với `JointDesc2D` tạo một joint và trả về `JointHandle` của nó. `b` là `default(BodyHandle)` thì `a` được nối với thế giới. `SetJoint(handle, desc)` thay mô tả của joint và giữ hai body của nó, `RemoveJoint(handle)` gỡ joint, và gỡ một body thì gỡ cả các joint của body đó.

`JointDesc` đặt joint trong không gian cục bộ của từng body: một điểm neo và một khung. Khung có sáu trục, `JointAxis.LinearX`, `LinearY`, `LinearZ`, `AngularX`, `AngularY` và `AngularZ`; mỗi trục là `Locked`, `Limited` hoặc `Free` (`JointMotion`) và có thể có motor. `JointDesc2D` có ba trục, `JointAxis2D.LinearX`, `LinearY` và `Angular`. Góc tính theo radian, độ dài theo mét.

| Member | Mô tả |
|---|---|
| `NetworkJoints.Create(Vector3 anchorA, Quaternion frameA, Vector3 anchorB, Quaternion frameB)` | Joint có mọi trục tự do |
| `NetworkJoints.Fixed`, `Revolute`, `Prismatic`, `Spherical`, cùng tham số | Joint cố định khoá mọi trục, joint quay khoá mọi trục trừ `AngularX`, joint trượt khoá mọi trục trừ `LinearX`, joint cầu khoá ba trục dài |
| `NetworkJoints.Rope(anchorA, anchorB, maxLength)` | Dây giữ khoảng cách không quá `maxLength` |
| `NetworkJoints.Spring(anchorA, anchorB, restLength, stiffness, damping)` | Lò xo kéo về `restLength` |
| `WithAxis(JointAxis axis, JointMotion motion)` | Khoá hoặc thả một trục |
| `WithLimit(JointAxis axis, float min, float max)` | Đặt trục thành `Limited` trong một khoảng |
| `WithMotor(JointAxis axis, JointMotorDesc motor)` | Motor trên trục |
| `WithCoupledLinearAxes(bool)` | Coi các trục dài là một khoảng cách giữa hai điểm neo, với giới hạn và motor của `LinearX`. Dây và lò xo được dựng theo cách này |
| `WithSoftness(JointSoftness)` | Ràng buộc mềm với frequency và damping ratio |
| `WithContacts(bool)` | Hai body còn va chạm nhau hay không |
| `WithBreak(float force, float torque)`, `WithBreakReport(float force, float torque)` | Ngưỡng gãy, mô tả ở [dưới](#joints-that-break) |

`MotionOf(axis)`, `LimitOf(axis)` và `MotorOf(axis)` đọc lại một trục. `NetworkJoints.Create2D`, `Fixed2D`, `Revolute2D`, `Prismatic2D`, `Rope2D` và `Spring2D` tạo `JointDesc2D` từ điểm neo `Vector2` và góc theo radian; 2D không có joint cầu. Joint quay 2D khoá hai trục dài, joint trượt 2D khoá `LinearY` và `Angular`.

`JointMotorDesc.Velocity(targetVelocity, damping, maxForce)` đẩy về một vận tốc, `JointMotorDesc.Position(targetPosition, stiffness, damping, maxForce)` đẩy về một vị trí. Lực của motor là `stiffness · (targetPosition − x) + damping · (targetVelocity − v)`, chặn ở `maxForce`. Kiểu này tên là `JointMotorDesc` để không trùng `UnityEngine.JointMotor` trong tệp dùng cả hai namespace.

`NetworkJoints` trong `Fomoxa.Unity.Rapier` tạo mô tả từ `Vector3`, `Quaternion` và `Vector2` của Unity. Console server không có Unity nên dùng constructor của `JointDesc` và `JointDesc.Fixed`, `Revolute`, `Prismatic`, `Spherical`, `Rope`, `Spring` với kiểu `System.Numerics`.

Một cánh cửa quay trên bản lề trong khoảng 0 tới 100 độ và tự đóng lại:

```csharp
using Fomoxa.Networking.Rapier;
using Fomoxa.Unity;
using Fomoxa.Unity.Rapier;
using UnityEngine;

NetworkBody door = networkObject.Body;
Quaternion upright = Quaternion.AngleAxis(90f, Vector3.forward);
JointDesc hinge = NetworkJoints.Revolute(new Vector3(-0.5f, 0f, 0f), upright, hingePoint, upright)
    .WithLimit(JointAxis.AngularX, 0f, 100f * Mathf.Deg2Rad)
    .WithMotor(JointAxis.AngularX, JointMotorDesc.Position(0f, 40f, 4f, 200f));
JointHandle joint = rapier.Scenes.CreateJoint(networkObject, door, default, hinge);
```

`rapier` là component `RapierPhysics` của `NetworkManager`. Body thứ hai là thế giới, nên `hingePoint` là bản lề theo toạ độ thế giới. Cả hai khung xoay trục X của joint thành trục đứng, nên cửa quay quanh trục đó. `RapierScenes.CreateJoint(INetworkEntity owner, NetworkBody a, NetworkBody b, in JointDesc desc)` và overload `NetworkBody2D` với `JointDesc2D` kiểm tra `a` là body của `owner` và gắn joint vào body đó, nên joint mất đi cùng object. Đổi hoặc gỡ joint sau đó qua `rapier.Scenes.WorldOf(scene)`, với `scene` là `NetworkScene` của scene chứa object, như mô tả ở [đọc world](bodies.md#reading-the-worlds). Console server gọi cùng hàm trên `RapierScenes` với `NetworkObject` của nó và các giá trị `PhysicsBody` của object.

Khi object [chuyển sang bản khác](../objects/scenes.md#move-an-object-to-another-instance), `RapierPhysics` dựng lại body và các component joint của nó trong các world của bản mới. Joint tạo bằng `CreateJoint` bị gỡ cùng body cũ, nên hãy tạo lại nó trong `OnSceneChangedServer` hoặc `OnSceneChangedClient`.

### Joint gãy được <a href="#joints-that-break" id="joints-that-break"></a>

`WithBreak(force, torque)` làm joint gãy khi lực giữ nó vượt `force` newton, hoặc mô-men quanh điểm neo vượt `torque` newton mét. Truyền `float.PositiveInfinity` để bỏ một trong hai. Joint đã gãy vẫn ở trong world nhưng thôi giữ; `IsBroken(handle)` trên world cho biết joint đã gãy chưa, và `RemoveJoint` gỡ nó. `SetJoint` giữ joint đã gãy ở trạng thái gãy.

`WithBreakReport(force, torque)` đo cùng cách nhưng không bao giờ làm joint gãy: joint được báo sau mỗi bước mà tải vượt một ngưỡng. `BreakForce` và `BreakTorque` đọc lại ngưỡng, bằng `float.PositiveInfinity` khi chưa đặt; `BreakReportsOnly` phân biệt hai loại.

`CollectBrokenJoints(List<JointHandle> into)` trên một world thêm các joint đã gãy, hoặc vượt ngưỡng báo, trong bước vừa chạy của world đó. `RapierScenes.JointBroken`, một `Action<INetworkEntity, JointHandle>`, chạy cho từng joint đó sau mỗi bước của một world thuộc các scene, với object sở hữu joint, hoặc `null` với joint tạo thẳng trên world. Event cũng chạy trong replay, nên joint gãy lại trong replay được báo lại. Một sợi dây đứt dưới tải 500 newton, trên server:

```csharp
using Fomoxa.Networking;
using Fomoxa.Networking.Rapier;
using Fomoxa.Unity;
using Fomoxa.Unity.Rapier;
using UnityEngine;

JointDesc rope = NetworkJoints.Rope(Vector3.zero, ceilingPoint, 3f).WithBreak(500f, float.PositiveInfinity);
rapier.Scenes.CreateJoint(networkObject, networkObject.Body, default, rope);
rapier.Scenes.JointBroken += (INetworkEntity owner, JointHandle joint) => Debug.Log($"a rope of {owner} snapped");
```

Joint dựng từ component có ngưỡng gãy cũng được báo qua event này, sau khi component đã nhận `OnJointBreak` hoặc `OnJointBreak2D`.

## Joint của prefab trên server console <a href="#joints-of-prefabs-on-a-console-server" id="joints-of-prefabs-on-a-console-server"></a>

Server console không có component joint, nên nó khai báo joint của một prefab bằng `RapierScenes.SetPrefabJoints(uint prefabId, IReadOnlyList<PrefabJoint> joints)`, hoặc overload `PrefabJoint2D` cho body 2D. Mọi object spawn từ prefab đó nhận các joint này, do object sở hữu, sau khi body của nó đã được gắn: lúc spawn, và lại một lần nữa sau khi object chuyển sang bản khác. Danh sách rỗng xoá joint của prefab. Scene object không nhận joint của prefab.

`new PrefabJoint(int body, int connectedBody, in JointDesc desc)` gọi các body bằng chỉ số của chúng trong `PhysicsBodies` (hoặc `PhysicsBodies2D`) của object: body gốc trước nếu có, rồi các [body con](../console-server/physics.md#several-bodies) theo thứ tự. `connectedBody` là một chỉ số khác, hoặc `PrefabJoint.World` để nối body với thế giới. Chỉ số mà object không có ném `ArgumentException` lúc spawn. `WithAutoConfigure(true)` làm việc như Auto Configure Connected Anchor: phía nối của joint lấy từ điểm neo và khung của `body` ở vị trí các body lúc spawn, và `AnchorB`, `FrameB` của mô tả bị bỏ qua.

Một chiếc đèn treo vào body gốc của prefab bằng một mắt xích, cả hai body đều 3D:

```csharp
using System.Numerics;
using Fomoxa.Networking.Rapier;

scenes.SetPrefabJoints(LampPrefabId, new[]
{
    new PrefabJoint(1, 0, JointDesc.Spherical(new Vector3(0f, 0.25f, 0f), Quaternion.Identity, Vector3.Zero, Quaternion.Identity)).WithAutoConfigure(true),
});
```

`scenes` là `RapierScenes` của server, `LampPrefabId` là prefab id của đèn. Gọi `SetPrefabJoints` trước lần spawn đầu tiên của prefab.

Joint phải khớp với component joint của prefab trong Unity, nếu không server và client đang predict sẽ mô phỏng hai object khác nhau. `JointDescriptions.Compare(GameObject prefab, IReadOnlyList<PrefabJoint> joints)` trong `Fomoxa.Unity.Rapier`, và overload với `PrefabJoint2D`, mô tả component joint của prefab như `RapierPhysics` làm và trả về một dòng cho mỗi chỗ khác, theo dạng mà [`BodyDescriptions.Compare`](../console-server/physics.md#bodies-of-prefabs) dùng. Gọi nó từ một test Editor với cùng danh sách mà server truyền.

## Joint khi replay <a href="#joints-in-a-replay" id="joints-in-a-replay"></a>

Snapshot giữ mọi joint cùng mô tả, trạng thái của bộ giải và việc joint đã gãy hay chưa. Khi client nạp một tick cũ:

- joint có trong snapshot và vẫn còn tới giờ lấy mô tả, trạng thái và cờ gãy của snapshot, nên một `SetJoint` gọi sau tick đó bị huỷ và joint gãy sau tick đó giữ lại cho tới khi replay làm nó gãy;
- joint tạo sau tick đó được giữ với mô tả hiện tại, và bắt đầu lại chưa gãy, không có trạng thái bộ giải của các bước trước;
- joint gỡ sau tick đó vẫn bị gỡ.

Hãy tạo và đổi joint trong prediction callback và tick event, theo cùng thứ tự trên mọi peer, như [tính tất định](determinism.md) mô tả.
