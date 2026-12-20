# Tham chiếu component

Trang này nói về các component và asset ngoài `NetworkManager`, `NetworkObject` và `NetworkBehaviour`. `NetworkTransform`, `NetworkAnimator`, các component contact và `ObserverRange` nằm trong `Fomoxa.Networking`; số còn lại nằm trong `Fomoxa.Unity`. Các field Inspector của chúng được liệt kê trong [cấu hình](configuration.md).

## NetworkTransform <a href="#networktransform" id="networktransform"></a>

`public sealed class NetworkTransform : NetworkBehaviour`, được giải thích trong hướng dẫn [NetworkTransform](../synchronization/transform.md).

| Member | Type | Mô tả |
|---|---|---|
| `SyncPosition`, `SyncRotation`, `SyncScale` | `bool` | Những phần được replicate; chỉ đọc |
| `InterpolationTicks` | `int` | Số tick client hiển thị object chậm so với `TimeManager.ViewTick`, cũng dùng cho lag compensation; chỉ đọc |
| `Visual` | `Transform` | Đọc và ghi. Object con được làm mượt sau các lần sửa prediction. |
| `SmoothingTime` | `float` | Đọc và ghi; giá trị âm thành 0 |
| `Teleport()` | `void` | Trên server, khiến client nhảy tới transform tiếp theo thay vì interpolate. Ở nơi khác không làm gì. |
| `OnCorrected` | `event Action<TransformCorrection>` | Phát trên client của owner sau mỗi lần replay có object; xem [lần sửa của prediction](../advanced/debugging.md#prediction-corrections) |
| `LastCorrection` | `TransformCorrection?` | Lần sửa gần nhất; `null` cho tới lần đầu |
| `DrawCorrections` | `bool` | Get và set. Vẽ các lần sửa thành gizmo trong Editor. |
| `CorrectionSeconds` | `float` | Get và set; giá trị dưới 0.1 thành 0.1 |
| `OwnerAuthority` | `bool` | Client của owner có quyết định transform hay không, xem [cho owner quyết định](../synchronization/transform.md#letting-the-owner-decide). Trước khi spawn, nó đặt giá trị ban đầu; sau khi spawn chỉ server đặt được, và đặt trên client sẽ ném `InvalidOperationException`. Bật nó cho object có behaviour dự đoán sẽ ném `InvalidOperationException`. |
| `OwnerInterpolationTicks` | `int` | Số tick của owner mà server áp chậm so với mẫu mới nhất của owner; chỉ đọc |
| `OwnerSampleFilter` | `NetworkOwnerSampleFilter` | Get và set trên server. Được gọi cho mỗi mẫu của owner trước khi áp; trả `false` thì bỏ mẫu. `null` nhận mọi mẫu. |
| `IsOwnerSending` | `bool` | `true` trên client của owner trong lúc server cho nó quyết định; `false` trên server, trên client khác và trước khi spawn |

`TransformCorrection` là một `public readonly struct` trong `Fomoxa.Unity` với `uint Tick`, `Vector3 PositionBefore`, `PositionAfter`, `PositionOffset`, `Quaternion RotationBefore`, `RotationAfter` và `float RotationDegrees`.

`public delegate bool NetworkOwnerSampleFilter(in NetworkTransformSample accepted, in NetworkTransformSample incoming, uint ticks)` trong `Fomoxa.Unity` là kiểu của `OwnerSampleFilter`. `accepted` là mẫu cuối mà server đã nhận, hoặc pose của server ở mẫu đầu tiên của một lượt và ở lần owner teleport, khi đó `ticks` bằng 0. Ngoài hai trường hợp đó, `ticks` là số tick của owner giữa hai mẫu.

`NetworkTransformSample` là một `public readonly struct` trong `Fomoxa.Unity`, xem một `TransformSample` của Core bằng kiểu Unity: `uint Tick` (tick của owner), `byte Mask` (bit 1 vị trí, 2 góc xoay, 4 tỉ lệ: các phần owner gửi trong mẫu này), `Vector3 LocalPosition`, `Quaternion LocalRotation`, `Vector3 LocalScale`, `bool Settle`, `byte Generation`, `TransformSample Core` mà nó bọc, và hàm tạo công khai `NetworkTransformSample(TransformSample core)`. Các phần không có trong `Mask` mang giá trị của `accepted`.

## NetworkStatsDisplay <a href="#networkstatsdisplay" id="networkstatsdisplay"></a>

`public sealed class NetworkStatsDisplay : MonoBehaviour`, giải thích trong [debug](../advanced/debugging.md#on-screen-statistics). Ngoài các field Inspector, nó không có thành viên public nào, và `ScreenCorner` là enum của field Corner: `TopLeft`, `TopRight`, `BottomLeft`, `BottomRight`.

## NetworkAnimator <a href="#networkanimator" id="networkanimator"></a>

`public sealed class NetworkAnimator : NetworkBehaviour`, đánh dấu `[RequireComponent(typeof(Animator))]` và được giải thích trong hướng dẫn [NetworkAnimator](../synchronization/animator.md).

| Member | Type | Mô tả |
|---|---|---|
| `Animator` | `Animator` | `Animator` được replicate |
| `FloatStep` | `float` | Bước làm tròn parameter float; chỉ đọc |
| `SetTrigger(string name)`, `SetTrigger(int hash)` | `void` | Kích hoạt một trigger và replicate nó từ bên đang quyết định animation. Ném `ArgumentException` với trigger không tồn tại, và `InvalidOperationException` trên server trong lúc owner quyết định. |
| `OwnerAuthority` | `bool` | Client của owner có quyết định animation hay không, xem [cho owner quyết định](../synchronization/animator.md#letting-the-owner-decide). Trước khi spawn nó đặt giá trị ban đầu; sau khi spawn chỉ server đặt được, và đặt nó trên client ném `InvalidOperationException`. Bật nó khi đã có dòng thời gian ném `InvalidOperationException`. |
| `OwnerStateFilter` | `AnimatorStateFilter` | Đọc và ghi trên server. Được gọi cho mỗi state từ owner; trả `false` để bỏ nó. `null` chấp nhận mọi state. |
| `Timeline` | `AnimatorTimeline` | [Dòng thời gian animation](../synchronization/animation-timeline.md), đặt trong `OnStartServer` và `OnStartClient`. Đặt lại cùng dòng thời gian không có tác dụng; đặt một dòng thời gian khác trong lúc một state đang phát, đặt khi `OwnerAuthority` đang bật, hoặc đặt một dòng thời gian có state ở layer mà `Animator` không có, đều ném `InvalidOperationException`. |
| `Play(string path)` | `void` | Trên server, bắt đầu một state của dòng thời gian trên layer của nó từ thời điểm 0. Ném `InvalidOperationException` trên client, trước khi spawn và khi chưa có dòng thời gian, và `ArgumentException` với đường dẫn mà dòng thời gian không có. |
| `GetCurrentState(int layer = 0)` | `string` | Đường dẫn của state dòng thời gian mà layer đang phát trên server; `null` trước lần `Play` đầu tiên và trên client |
| `GetNormalizedTime(int layer = 0)` | `float` | State đã chạy được bao xa trên server, từ 0 tới 1; 0 trên client |
| `IsFinished(int layer = 0)` | `bool` | State không lặp đã chạy tới cuối trên server hay chưa; `false` trên client |

`public delegate bool AnimatorStateFilter(AnimatorState accepted, AnimatorState incoming)` trong `Fomoxa.Networking` là type của `OwnerStateFilter`. `AnimatorState` là system model trong `Fomoxa.Networking.Messaging` mang animation, với `Layout`, `Speed`, `Floats`, `Ints`, `Bools`, `Triggers`, `LayerWeights`, `LayerStates` và `LayerStarts`.

## NetworkHitboxes <a href="#networkhitboxes" id="networkhitboxes"></a>

`public sealed class NetworkHitboxes : MonoBehaviour`, đánh dấu `[DisallowMultipleComponent]` và `[RequireComponent(typeof(NetworkObject))]`, được giải thích trong [lag compensation](../physics/lag-compensation.md#choose-the-objects).

| Member | Type | Mô tả |
|---|---|---|
| `Hitboxes` | `IReadOnlyList<Transform>` | Đọc và ghi. Các transform mà server đưa lùi lại khi rewind object; `null` thành danh sách rỗng. |

## Component contact <a href="#contact-components" id="contact-components"></a>

`NetworkCollision` và `NetworkTrigger` (3D), `NetworkCollision2D` và `NetworkTrigger2D` (2D) đều là `public sealed class ... : MonoBehaviour, IContactSource<...>`, được giải thích trong hướng dẫn [contact event](../physics/contacts.md).

| Member | Type | Mô tả |
|---|---|---|
| `OnEnter` | `event Action<Collider>` hoặc `Action<Collider2D>` | Một collider bắt đầu chạm |
| `OnExit` | như trên | Một collider thôi chạm |
| `Touching` | `IReadOnlyCollection<Collider>` hoặc `<Collider2D>` | Các collider đang chạm tính tới tick đã công bố gần nhất |
| `AdditionalSize` | `float` | Chỉ có trên `NetworkCollision` và `NetworkTrigger`. Đọc và ghi; giá trị âm thành 0. |
| `GetContactPoints(Collider other, List<NetworkContactPoint> into)` | `int` | Chỉ có trên `NetworkCollision`; `NetworkCollision2D` nhận `Collider2D` và `List<NetworkContactPoint2D>`. Xoá `into`, thêm các điểm mà collider của component chạm `other` và trả về số điểm |
| `IsAttached` | `bool` | Một component physics đã tiếp quản component này và báo contact từ world của chính nó |
| `Attach(tracker, query)`, `Detach(query)` | `bool`, `void` | Do component physics tự báo contact gọi; `RigidbodyPhysics` không dùng chúng |

`NetworkContactPoint` và `NetworkContactPoint2D` là kiểu `public readonly struct` trong `Fomoxa.Unity`, có `Point`, `Normal` (`Vector3` hoặc `Vector2` của UnityEngine) và `float Depth`, cùng nghĩa với `ContactPointInfo` trong [physics API](physics.md#data-types).

## Observer <a href="#observers" id="observers"></a>

### ObserverRule <a href="#observerrule" id="observerrule"></a>

`public abstract class ObserverRule : ScriptableObject`, được giải thích trong hướng dẫn [observer](../objects/observers.md).

| Member | Mô tả |
|---|---|
| `public abstract bool Observes(NetworkObject networkObject, ulong peerId)` | Peer có observe object hay không. Chạy trên server. Không được spawn, despawn, đổi owner, dựng lại observer hay đổi nhóm. |
| `public virtual bool RebuildsPeriodically` | Server có tính lại observer sau mỗi Observer Interval tick hay không. True nếu không override. |

### DistanceRule <a href="#distancerule" id="distancerule"></a>

`public sealed class DistanceRule : ObserverRule`, tạo bằng Assets > Create > Fomoxa > Distance Rule.

| Member | Type | Mô tả |
|---|---|---|
| `Radius` | `float` | Đọc và ghi. Khoảng cách observe tính từ bất kỳ object nào peer sở hữu; giá trị âm thành 0. |

### ObserverRange <a href="#observerrange" id="observerrange"></a>

`public sealed class ObserverRange : MonoBehaviour`, đánh dấu `[DisallowMultipleComponent]`. Đặt nó trên một `NetworkObject` để thay bán kính của `DistanceRule` cho riêng object đó.

| Member | Type | Mô tả |
|---|---|---|
| `Radius` | `float` | Đọc và ghi; giá trị âm thành 0 |

## Transport <a href="#transports" id="transports"></a>

| Component | Mô tả |
|---|---|
| `NetworkTransport` | `public abstract class NetworkTransport : MonoBehaviour` với `public abstract ITransportFactory CreateFactory()` |
| `UdpNetworkTransport` | UDP; không có field |
| `EncryptedUdpNetworkTransport` | UDP mã hóa bằng ChaCha20-Poly1305; field Target và Behind Gateway, property `Tokens` và `Registry`. Xem [UDP mã hóa](../connections/transports/encrypted-udp.md) |
| `TcpNetworkTransport` | TCP; field Use Tls, property `UseTls` và `Tls`. Xem [TLS phía client](../connections/transports/tls.md) |
| `WebSocketNetworkTransport` | WebSocket; code native trên desktop, trình duyệt trong WebGL; property `Tls` cho URL `wss://` trên desktop |
| `EncryptedWebSocketNetworkTransport` | Chỉ phía client: datagram UDP mã hóa thành message WebSocket tới `fomoxa-gateway`; property `Tls` và `Registry`. Xem [WebSocket mã hóa](../connections/transports/encrypted-websocket.md) |
| `MultiNetworkTransport` | Nhiều transport, mỗi transport một port, trên một server |
| `SimulatedNetworkTransport` | Một transport khác có thêm độ trễ, jitter, mất gói, lặp gói và sai thứ tự, trong Editor và bản build Development. Xem [giả lập mạng](../connections/transports/simulated.md) |

[Tổng quan transport](../connections/transports/README.md) giải thích từng transport.

## Asset được sinh <a href="#generated-assets" id="generated-assets"></a>

| Type | Mô tả |
|---|---|
| `NetworkPrefabList` | `ScriptableObject` có `IReadOnlyList<NetworkObject> Prefabs`; được ghi thành `FomoxaPrefabList.asset` |
| `NetworkSceneList` | `ScriptableObject` có `Count`, `SceneIdAt(int)`, `PathAt(int)`; được ghi thành `FomoxaSceneList.asset` |

`NetworkObject` và `NetworkBehaviour` có [trang tham chiếu](network-object.md) riêng, và [cấu hình](configuration.md) liệt kê các field Inspector của mọi component.
