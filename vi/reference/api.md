# Danh mục API

Trang này liệt kê các public type của package theo namespace. Type đánh dấu "building block" là public để tầng 1 có thể được dùng và test riêng, còn type đánh dấu "backend contract" là thứ một backend khác Unity hiện thực hoặc gọi tới. Code game truy cập các tính năng tương ứng qua manager và component, và thường không dùng trực tiếp các type này. Các component mà [chương trình server](../console-server/runtime.md) dùng chung với project Unity nằm trong namespace `Fomoxa.Networking` nhưng thuộc assembly `Fomoxa.Unity`, nên có mục riêng.

## Fomoxa.Networking (tầng 2, assembly Fomoxa.Unity) <a href="#fomoxanetworking-layer-2-assembly-fomoxaunity" id="fomoxanetworking-layer-2-assembly-fomoxaunity"></a>

| Type | Loại | Trang |
|---|---|---|
| `NetworkManager` | Component | [Tham chiếu](network-manager.md) |
| `NetworkObject` | Component | [Tham chiếu](network-object.md) |
| `NetworkBehaviour` | Component trừu tượng | [Tham chiếu](network-object.md#networkbehaviour) |
| `NetworkMessageBehaviour` | Component trừu tượng | [Messaging API](messaging.md#networkmessagebehaviour) |
| `NetworkTransform`, `NetworkAnimator` | Component | [Component](components.md) |
| `NetworkCollision`, `NetworkTrigger`, `NetworkCollision2D`, `NetworkTrigger2D` | Component | [Component](components.md#contact-components) |
| `NetworkContact` | Struct | [Tham chiếu API server](../console-server/reference.md#built-in-components) |
| `ObserverRange` | Component | [Component](components.md#observerrange) |
| `NetworkAuthenticator` | Component trừu tượng | [Xác thực](../connections/authentication.md) |
| `PrefabRegistry` | Class | [Tham chiếu NetworkManager](network-manager.md#prefabregistry) |

## Fomoxa.Unity (tầng 2, assembly Fomoxa.Unity) <a href="#fomoxaunity-layer-2-assembly-fomoxaunity" id="fomoxaunity-layer-2-assembly-fomoxaunity"></a>

| Type | Loại | Trang |
|---|---|---|
| `TransportManager` | Class | [Tham chiếu NetworkManager](network-manager.md#transportmanager) |
| `TransformCorrection`, `NetworkTransformSample`, `NetworkOwnerSampleFilter` | Struct, delegate | [Component](components.md#networktransform) |
| `NetworkHitboxes` | Component | [Component](components.md#networkhitboxes) |
| `NetworkStatsDisplay`, `ScreenCorner` | Component, enum | [Component](components.md#networkstatsdisplay) |
| `IContactQuery`, `IContactQuery2D`, `NetworkContactPoint`, `NetworkContactPoint2D` | Interface, struct | [Component](components.md#contact-components) |
| `ObserverRule`, `DistanceRule` | Type asset | [Component](components.md#observers) |
| `SceneRegistry`, `ISceneLoader`, `SceneLoadRequest`, `NetworkScenesExtensions` | Class, interface, struct, extension method | [Tham chiếu NetworkManager](network-manager.md#sceneregistry) |
| `NetworkPrefabList`, `NetworkSceneList` | Type asset được sinh | [Tích hợp Editor](../advanced/editor-integration.md) |
| `NetworkTransport`, `UdpNetworkTransport`, `EncryptedUdpNetworkTransport`, `EncryptedWebSocketNetworkTransport`, `TcpNetworkTransport`, `WebSocketNetworkTransport`, `MultiNetworkTransport`, `SimulatedNetworkTransport` | Component | [Component](components.md#transports) |
| `NetworkPhysics`, `RigidbodyPhysics` | Component | [Physics API](physics.md#physics-components) |
| `UnityPhysicsWorld`, `UnityPhysicsWorld2D`, `BodyDescriptions` | Physics world, helper | [Physics API](physics.md#unity-worlds) |
| `NetworkBody`, `NetworkBody2D`, `NetworkBodyState`, `NetworkBodyState2D`, `NetworkRayHit`, `NetworkRayHit2D`, `NetworkShapes`, `NetworkPhysicsQueries` | Struct, static class | [Physics API](physics.md#networkbody) |

## Fomoxa.Networking (tầng 1, assembly Fomoxa.Networking) <a href="#fomoxanetworking-layer-1-assembly-fomoxanetworking" id="fomoxanetworking-layer-1-assembly-fomoxanetworking"></a>

| Type | Loại | Trang |
|---|---|---|
| `ServerManager` | Class | [Tham chiếu](server-manager.md) |
| `ClientManager` | Class | [Tham chiếu](client-manager.md) |
| `TimeManager`, `TimingMode` | Class, enum | [Tham chiếu](time-manager.md) |
| `NetworkScenes`, `NetworkScene`, `ScenePhysics` | Class, struct, enum | [Tham chiếu ServerManager](server-manager.md#scenes) |
| `ClientScenes` | Class | [Tham chiếu ClientManager](client-manager.md#clientscenes) |
| `NetworkVisibility` | Enum | [Tham chiếu NetworkObject](network-object.md) |
| `AnimatorStateFilter` | Delegate | [Component](components.md#networkanimator) |
| `AnimatorTimeline` | Class | [Dòng thời gian của animation](../synchronization/animation-timeline.md) |
| `IRewindTargets`, `IRewindTarget` | Interface | [Physics API](physics.md#interfaces) |
| `NetworkRpcs`, `RpcOptions`, `NetworkState`, `StateReaders`, `NetworkInput`, `InputContext` | Type đăng ký | [Tham chiếu](network-object.md#registration-types) |
| `NetworkList<T>`, `NetworkDictionary<TKey, TValue>`, `NetworkSet<T>`, `NetworkCollections`, `NetworkListOperation`, `NetworkDictionaryOperation`, `NetworkSetOperation`, `NetworkListChanged<T>`, `NetworkDictionaryChanged<TKey, TValue>`, `NetworkSetChanged<T>` | Type collection | [Collection](../synchronization/collections.md) |
| `ServerRpcAttribute`, `ClientRpcAttribute`, `NetworkRpcAttribute`, `NetworkDataAttribute`, `NetworkIgnoreAttribute`, `NetworkTypeAttribute`, `NetworkChannelAttribute`, `MessageAdapterAttribute`, `ServerMessageAttribute`, `ClientMessageAttribute`, `ServerAuthenticationMessageAttribute`, `ClientAuthenticationMessageAttribute` | Attribute | [Attribute](attributes.md) |
| `Channel` | Enum | [Channel](../messaging/channels.md) |
| `FomoxaRegistry`, `RpcMessageIds` | Class | [Messaging API](messaging.md) |
| `FomoxaMath`, `BoundingBox`, `BoundingBox2D`, `TickTimer`, `SeededRandom` | Static class, struct, class | [Tham chiếu API server](../console-server/reference.md#helpers) |
| `INetworkEntity` | Interface | Type của các giá trị trong `Spawned`; `NetworkObject` hiện thực nó |
| `IObserverRule`, `ObserverContext`, `DistanceObserverRule` | Interface, class | Rule nằm sau `ObserverRule` và `DistanceRule` |
| `ObserverGroups` | Class | [Tham chiếu ServerManager](server-manager.md#observergroups) |
| `IServerAuthenticator`, `IClientAuthenticator`, `ServerAuthentication`, `ClientAuthentication`, `ServerAuthenticationContext`, `ClientAuthenticationContext` | Interface, class | [Xác thực](../connections/authentication.md) |
| `TransferTickets`, `IUsedTicketStore`, `MemoryUsedTicketStore` | Class, interface, class | [Chuyển server](../connections/transfer.md#transfertickets) |
| `ConnectTokens` | Class | [UDP mã hóa](../connections/transports/encrypted-udp.md#issuing-grants) |
| `EntityRecord`, `NetworkRuntime`, `NetworkSettings`, `NetworkBackends`, `ITransformSource`, `ITransformReceiver`, `ITransformWriter`, `TransformSample`, `TransformSync`, `TransformSyncSettings`, `OwnerSampleFilter` | Backend contract | |
| `NetworkLog` | Class | [Tham chiếu API server](../console-server/reference.md#networklog) |

## Fomoxa.Networking.Messaging <a href="#fomoxanetworkingmessaging" id="fomoxanetworkingmessaging"></a>

| Type | Loại | Trang |
|---|---|---|
| `IMessageCodec<T>`, `MessageDecodeException` | Interface, exception | [Messaging API](messaging.md) |
| `MessageDispatcher`, `PayloadHandler`, `ObjectPayloadHandler`, `HandlerRegistrationException`, `MessageChannels` | Class, delegate | [Messaging API](messaging.md) |
| `AnimatorState`, `AnimatorAuthority`, `InputFrames`, `LocalPeer`, `MessageBundle`, `BundleEntry`, `ObjectFrame`, `ReliableObjectFrame`, `FragmentStart`, `FragmentPart`, `SessionClose`, `ObjectSpawn`, `ObjectSceneSpawn`, `ObjectNestedSpawn`, `ObjectDespawn`, `ObjectOwnerChange`, `ObjectSceneMove`, `ObjectParentChange`, `ObjectIdGrant`, `OwnershipRequest`, `OwnershipAnswer`, `PeerLeave`, `ReconcileState`, `ReliableAck`, `SceneLoad`, `SceneLoaded`, `SceneUnload`, `StateDelta`, `StateResync`, `TickPing`, `TickPong`, `TransformFrame`, `TransformSettle`, `TransformAuthority`, `CollectionChanges`, `CollectionContent`, `CollectionContents`, `CollectionResync`, `PeerTransfer`, `TransferTicket` | System model của package | [Messaging API](messaging.md#system-models) |
| `BoolValue`, `I8Value`, `U8Value`, `I16Value`, `U16Value`, `I32Value`, `U32Value`, `I64Value`, `U64Value`, `F32Value`, `F64Value`, `StringValue` | System model một field, mang phần tử collection kiểu nguyên thuỷ | [Messaging API](messaging.md#system-models) |
| `SceneFile`, `SceneFileObject`, `SceneFilePose`, `SceneFileBody`, `SceneFileBody2D`, `SceneFileCollider`, `SceneFileCollider2D`, `SceneFileMaterial` | System model của scene file | [Tích hợp Editor](../advanced/editor-integration.md#scene-files) |
| `BundleFormat`, `BundleReader`, `BundleWriter`, `ObjectHeader`, `SeqHeader`, `OutgoingEntry`, `OutgoingKind`, `OutgoingQueue`, `QueuedMessage`, `EnqueueResult`, `MessageSender`, `ReliableChannel`, `ReliableVerdict`, `SessionProtocol`, `ZeroRuns` | Building block | |

## Fomoxa.Networking.Sessions <a href="#fomoxanetworkingsessions" id="fomoxanetworkingsessions"></a>

| Type | Loại | Trang |
|---|---|---|
| `ConnectionState`, `ServerState`, `StopReason`, `SendResult` | Enum | [Lỗi và lý do dừng](errors.md) |
| `ConnectionStateArgs`, `ServerConnectionStateArgs`, `SendDroppedArgs`, `ReceiveDroppedArgs`, `HandlerExceptionArgs`, `TransferringArgs` | Tham số event | [Event và callback](callbacks.md) |
| `SessionLimits`, `ReconnectPolicy` | Thiết lập | [Cấu hình](configuration.md) |
| `TrafficStatistics`, `ServerTrafficStatistics`, `TrafficDirection`, `MessageTraffic`, `TrafficCount` | Bộ đếm | [Debug](../advanced/debugging.md#traffic-counters) |
| `ClientSession`, `ServerSession`, `ClientReconnector`, `SessionInbox`, `SessionOutbox`, `FlushPolicy`, `SendResults` | Building block | |

## Fomoxa.Networking.Objects <a href="#fomoxanetworkingobjects" id="fomoxanetworkingobjects"></a>

| Type | Loại | Trang |
|---|---|---|
| `ObjectMismatchKind`, `ObjectMismatchArgs`, `ObjectOwnerChangedArgs`, `ObjectSceneMovedArgs`, `ObserverAddedArgs`, `ServerRpcRejectedArgs`, `SpawnResult` | Enum, tham số event | [Lỗi](errors.md), [Callback](callbacks.md) |
| `IServerEntityBackend`, `IClientEntityBackend`, `IServerSceneHost`, `ISceneHost`, `SceneFileFormat`, `SceneFileGeometry` | Backend contract | |
| `ServerObjects`, `ClientObjects`, `ServerScenes`, `ObjectTable`, `ObjectRow`, `SpawnedObject`, `SpawnData`, `SpawnSource`, `IObjectSpawner`, `ObjectProtocol`, `StateProtocol`, `CollectionProtocol`, `TransformProtocol`, `SceneProtocol`, `SpawnTransform` | Building block | |

## Fomoxa.Networking.Timing và Fomoxa.Networking.Prediction <a href="#fomoxanetworkingtiming-and-fomoxanetworkingprediction" id="fomoxanetworkingtiming-and-fomoxanetworkingprediction"></a>

| Type | Loại | Trang |
|---|---|---|
| `IClientPredictionBackend` | Backend contract | |
| `InputRejectedArgs` | Tham số event | [Event và callback](callbacks.md) |
| `ClientClock`, `ClockEstimator`, `ClockProtocol`, `ClockSettings`, `ServerClock`, `ServerInputs`, `InputProtocol` | Building block | [Tick và thời gian](../concepts/tick.md) |

## Fomoxa.Networking.Simulation <a href="#fomoxanetworkingsimulation" id="fomoxanetworkingsimulation"></a>

| Type | Loại | Trang |
|---|---|---|
| `PhysicsBody`, `PhysicsBody2D`, `BodyState`, `BodyState2D` | Struct | [Physics API](physics.md) |
| `IPhysicsSimulation`, `IPhysicsWorld`, `IPhysicsWorld2D`, `PhysicsSnapshot`, `PhysicsHistory`, `PhysicsHistories`, `PhysicsBackend` | Interface, class, enum | [Physics API](physics.md) |
| `BodyHandle`, `BodyKind`, `BodyShape`, `BodyShape2D`, `ShapeKind`, `ShapeKind2D`, `ColliderDesc`, `ColliderDesc2D`, `ColliderMaterial`, `CombineRule`, `BodyDesc`, `BodyDesc2D`, `BodyMotion`, `BodyMotion2D`, `BodyLocks`, `BodyLocks2D`, `StaticGroup`, `RayHit`, `RayHit2D`, `PrefabBodies` | Type dữ liệu | [Physics API](physics.md) |
| `IPhysicsWorlds`, `IPhysicsScenes`, `IContactTracker`, `IContactSource<TContact>`, `ContactTracker<TContact>`, `ContactSet<TContact>` | Backend contract | [Physics API](physics.md#backend-contract) |

## Fomoxa.Networking.Transports <a href="#fomoxanetworkingtransports" id="fomoxanetworkingtransports"></a>

| Type | Loại | Trang |
|---|---|---|
| `ITransportFactory`, `ITransportConnector`, `ConnectStatus`, `ITlsRejection` | Interface, enum | [Transport tùy chỉnh](../connections/transports/custom-transport.md) |
| `IConnectionTransportFactory`, `IConnectionData` | Interface | [Tổng quan transport](../connections/transports/README.md#how-a-transport-plugs-in) |
| `UdpTransportFactory`, `EncryptedUdpTransportFactory`, `EncryptedWebSocketTransportFactory`, `TcpTransportFactory`, `WebSocketTransportFactory`, `WebSocketSettings`, `MultiTransportFactory` | Factory | [Transport](../connections/transports/README.md) |
| `TlsSettings`, `TlsRoots`, `ITlsCertificateCheck`, `TlsCertificateCheck` | TLS phía client | [TLS phía client](../connections/transports/tls.md) |
| `LoopbackTransport`, `LoopbackListener`, `CompositeListener` | Transport | [Loopback](../connections/transports/loopback.md) |
| `SimulatedTransportFactory`, `NetworkConditions` | Factory, thiết lập | [Giả lập mạng](../connections/transports/simulated.md#on-a-console-server) |
| `IHostResolver`, `HostResolver`, `ResolveStatus` | Phân giải tên | [Tổng quan transport](../connections/transports/README.md#non-blocking-operation) |

## Fomoxa.Unity.Editor <a href="#fomoxaunityeditor" id="fomoxaunityeditor"></a>

| Type | Loại | Trang |
|---|---|---|
| `FomoxaSettings` | Type asset | [Tích hợp Editor](../advanced/editor-integration.md) |
| `FomoxaUnityTypes`, `FomoxaUnityField`, `FomoxaUnityType` | Layout type của Unity | [Codec tùy chỉnh](../advanced/custom-codecs.md) |
| `AnimatorDescriptions` | Static class | [Dòng thời gian của animation](../synchronization/animation-timeline.md#check-the-timeline-against-the-controller) |
| `FomoxaHook`, `FomoxaGenerator`, `FomoxaPrefabStep`, `FomoxaSceneStep`, `FomoxaSceneFileStep`, `FomoxaSceneFileImporter`, `FomoxaSceneObjectIds`, `FomoxaRpcScanner`, `FomoxaChannelScanner`, `FomoxaPrefabBuild`, `FomoxaRpcBuild` cùng các type dữ liệu của chúng | Các bước Editor | [Tích hợp Editor](../advanced/editor-integration.md) |

## Từ các DLL đi kèm <a href="#from-the-bundled-dlls" id="from-the-bundled-dlls"></a>

| Type | Namespace | Trang |
|---|---|---|
| `NetworkAttribute`, `CodecAttribute` (`[Network]`, `[Codec]`) | `Fomoxa` | [Model và codec](../messaging/models.md) |
| `HandshakeFailure`, `SendStatus`, `Schema`, `FomoxaWire` | `Fomoxa.Net` | [Lỗi](errors.md) |
| `ITransport`, `IListenerTransport`, `SendOutcome`, `ReceiveOutcome`, `AcceptOutcome`, `TransportKind` | `Fomoxa.Net.Transports` | [Transport tùy chỉnh](../connections/transports/custom-transport.md) |
