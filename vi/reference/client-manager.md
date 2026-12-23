# Tham chiếu ClientManager

`public sealed class ClientManager` trong `Fomoxa.Networking` không có constructor public; bạn truy cập nó qua `NetworkManager.ClientManager`. Hướng dẫn [client](../connections/client.md) giải thích cách dùng nó.

## Kết nối <a href="#connection" id="connection"></a>

| Member | Mô tả |
|---|---|
| `void StartConnection(string address, ushort port)` | Kết nối tới server. Khi cùng manager đang chạy server, kết nối qua kết nối trong tiến trình và bỏ qua cả hai tham số. Ném `InvalidOperationException` khi đang chạy, và trên transport cần vé kết nối. |
| `void StartConnection(string address, ushort port, ReadOnlyMemory<byte> connection)` | Kết nối bằng vé kết nối từ `ConnectTokens.Issue` trên [UDP mã hóa](../connections/transports/encrypted-udp.md#on-the-client); các lần thử lại dùng lại vé. Client chính của host bỏ qua nó. Ném `ArgumentException` khi transport không nhận vé hoặc các byte không phải là vé. |
| `void StopConnection()` | Gửi message rời đi, đóng kết nối, despawn các object của client và hủy các lần thử lại đang chờ |
| `ConnectionState State` | `Stopped`, `Starting`, `Authenticating` hoặc `Started` |
| `ulong LocalPeerId` | Peer id mà server cấp cho client này; 0 trước khi server chấp nhận nó và sau khi nó dừng |
| `IClientAuthenticator Authenticator` | Phía client của [bước xác thực](../connections/authentication.md). Đọc và ghi; đặt khi client đang chạy sẽ ném `InvalidOperationException`. |
| `TimeSpan Rtt` | Round-trip time đã làm mượt tới server; bằng 0 với client của host và trước câu trả lời clock đầu tiên |
| `TrafficStatistics Statistics` | [Bộ đếm lưu lượng](../advanced/debugging.md#traffic-counters); `null` khi Collect Statistics tắt |

## Object và prediction <a href="#objects-and-prediction" id="objects-and-prediction"></a>

| Member | Mô tả |
|---|---|
| `IReadOnlyDictionary<uint, INetworkEntity> Spawned` | Các object đã spawn trên client này, theo object id; trong Unity mỗi giá trị là một `NetworkObject` |
| `void Spawn(INetworkEntity networkObject)` | [Spawn](../objects/spawning.md#spawning-from-a-client) ngay một instance trên client này, client là owner, rồi yêu cầu server spawn nó. Trên host, server spawn ngay. Ném `ArgumentNullException`, `ArgumentException` khi object đã spawn, và `InvalidOperationException` khi client chưa khởi động, prefab không cho spawn dự đoán, object là scene object, là object lồng hoặc có object lồng, network scene của nó chưa nạp, hoặc hết object id. |
| `void TakeOwnership(INetworkEntity networkObject)` | Đặt client này làm owner ngay và yêu cầu server [xác nhận](../objects/ownership.md#taking-ownership-from-a-client). Trên host, server quyết định ngay. Ném `ArgumentNullException`, và `InvalidOperationException` khi object chưa spawn trên client này hoặc không cho nhận owner. |
| `int PredictedSpawnIdsLeft` | Số object id server giữ cho client này để spawn mà client chưa dùng |
| `bool IsReplaying` | True khi client đang replay input trong lúc reconciliation |
| `ClientScenes Scenes` | Các bản network scene của client này, mô tả bên dưới |

### ClientScenes <a href="#clientscenes" id="clientscenes"></a>

`public sealed class ClientScenes`, type trong `Fomoxa.Networking`, lấy qua `ClientManager.Scenes`.

| Member | Mô tả |
|---|---|
| `uint SceneIdOf(NetworkScene scene)` | Scene id của một bản client đã load hoặc đang load; trường hợp còn lại là 0 |
| `bool TryGetScene(NetworkScene scene, out Scene unityScene)` | `Scene` mà client đã load cho bản, hoặc `Scene` của server trên host; một extension method trong `Fomoxa.Unity` |
| `bool TryGetNetworkScene(Scene unityScene, out NetworkScene scene)` | Bản mà một `Scene` của client thuộc về, hoặc của server trên host; một extension method trong `Fomoxa.Unity` |
| `event Action<NetworkScene, uint> OnLoadStarted` | Client bắt đầu load một bản của scene id |
| `event Action<NetworkScene, float> OnLoadProgress` | Loader báo tiến độ của bản đang load, kẹp vào khoảng 0 tới 1; không bao giờ phát trên host |
| `event Action<NetworkScene> OnLoaded` | Client đã load xong một bản |
| `event Action<NetworkScene> OnUnloaded` | Client đã unload xong một bản |

## Message <a href="#messages" id="messages"></a>

| Member | Mô tả |
|---|---|
| `SendResult Send(uint messageId, ReadOnlySpan<byte> payload)` | Đưa một message gửi tới server vào queue; `NotConnected` khi đã dừng. Trước `Started`, message chờ trong queue. |
| `SendResult Send<T>(IMessageCodec<T> codec, T value)` | Encode giá trị bằng codec rồi đưa vào queue như `Send(codec.MessageId, payload)`. Ném `ArgumentNullException` khi codec null. |
| `SendResult SendToObject(uint messageId, uint objectId, byte behaviourIndex, ReadOnlySpan<byte> body)` | Đưa một object message gửi tới server vào queue |
| `MessageDispatcher Dispatcher` | Handler cho message tới |

## Event <a href="#events" id="events"></a>

| Event | Tham số |
|---|---|
| `OnClientConnectionState` | `ConnectionStateArgs`, kể cả `WillRetry` |
| `OnSendDropped` | `SendDroppedArgs` |
| `OnReceiveDropped` | `ReceiveDroppedArgs` |
| `OnHandlerException` | `HandlerExceptionArgs`; được log khi không ai subscribe; `Disconnect` không có tác dụng, vì client luôn dừng |
| `OnObjectMismatch` | `ObjectMismatchArgs`; được log khi không ai subscribe |
| `OnTransferring` | `TransferringArgs`; server chuyển client sang server khác. Xem [chuyển server](../connections/transfer.md). |
| `OnLocalPeerAssigned` | `ulong`, peer id của client; server đã chấp nhận client |
| `OnPredictedSpawnRejected` | `INetworkEntity`; server từ chối một spawn của client này, sau khi object đã despawn |
| `OnOwnershipRejected` | `INetworkEntity`; server từ chối một yêu cầu nhận owner, sau khi owner đã trở về owner theo server |

[Event và callback](callbacks.md) mô tả các tham số event.

## Kết nối lại <a href="#reconnection" id="reconnection"></a>

Việc kết nối lại được cấu hình trên `NetworkManager` bằng Max Reconnect Retries và Reconnect Interval Seconds. Client không thử lại sau `LocalStop`, `HandlerException`, `PrefabMismatch`, `ObjectMismatch`, `PhysicsBackendMismatch`, `InvalidFragment`, `ServerClosed`, `UnauthenticatedMessage`, `TlsRejected`, hoặc `HandshakeFailed` với failure khác `Timeout`, và không bao giờ thử lại kết nối trong tiến trình của host. Sau `Transferred`, nó kết nối ngay tới server được chuyển tới, và các lần thử lại sau đó cũng đi tới đó, trừ khi vé kết nối của lần chuyển không hợp với transport; khi đó `WillRetry` là false.

Các type liên quan là [NetworkManager](network-manager.md), [ServerManager](server-manager.md) và [TimeManager](time-manager.md).
