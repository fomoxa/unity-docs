# ClientManager reference

`public sealed class ClientManager` in `Fomoxa.Networking` has no public constructor; you reach it through `NetworkManager.ClientManager`. The [client](../connections/client.md) guide explains how to use it.

## Connection

| Member | Description |
|---|---|
| `void StartConnection(string address, ushort port)` | Connects to a server. When the same manager runs a server, connects through the in-process connection and ignores both arguments. Throws `InvalidOperationException` when already running, and on a transport that needs a grant. |
| `void StartConnection(string address, ushort port, ReadOnlyMemory<byte> connection)` | Connects with a grant from `ConnectTokens.Issue` on [encrypted UDP](../connections/transports/encrypted-udp.md#on-the-client); retries reuse the grant. A host's own client ignores it. Throws `ArgumentException` when the transport does not take a grant or the bytes are not one. |
| `void StopConnection()` | Sends a leave message, closes the connection, despawns the client's objects and cancels pending retries |
| `ConnectionState State` | `Stopped`, `Starting`, `Authenticating` or `Started` |
| `ulong LocalPeerId` | The peer id the server gave this client; 0 before the server accepts it and after it stops |
| `IClientAuthenticator Authenticator` | The client side of the [authentication](../connections/authentication.md). Get and set; setting it while the client is running throws `InvalidOperationException`. |
| `TimeSpan Rtt` | Smoothed round-trip time to the server; zero for a host's client and before the first clock answer |
| `TrafficStatistics Statistics` | [Traffic counters](../advanced/debugging.md#traffic-counters); `null` when Collect Statistics is off |

## Objects and prediction

| Member | Description |
|---|---|
| `IReadOnlyDictionary<uint, INetworkEntity> Spawned` | Objects spawned on this client, by object id; each value is a `NetworkObject` in Unity |
| `void Spawn(INetworkEntity networkObject)` | [Spawns](../objects/spawning.md#spawning-from-a-client) an instance on this client at once, owned by the client, and asks the server to spawn it. On a host, the server spawns it at once. Throws `ArgumentNullException`, `ArgumentException` for an object already spawned, and `InvalidOperationException` when the client is not started, the prefab does not allow predicted spawns, the object is a scene object, nested, or has nested objects, its network scene is not loaded, or no object id is left. |
| `void TakeOwnership(INetworkEntity networkObject)` | Makes this client the owner at once and asks the server to [confirm](../objects/ownership.md#taking-ownership-from-a-client). On a host, the server decides at once. Throws `ArgumentNullException`, and `InvalidOperationException` when the object is not spawned on this client or does not allow taking ownership. |
| `int PredictedSpawnIdsLeft` | Object ids the server keeps for this client's spawns and that it has not used yet |
| `bool IsReplaying` | True while the client replays input during reconciliation |
| `ClientScenes Scenes` | The network scene instances of this client, described below |

### ClientScenes

`public sealed class ClientScenes`, a type in `Fomoxa.Networking`, reached through `ClientManager.Scenes`.

| Member | Description |
|---|---|
| `uint SceneIdOf(NetworkScene scene)` | The scene id of an instance the client has loaded or is loading; 0 otherwise |
| `bool TryGetScene(NetworkScene scene, out Scene unityScene)` | The `Scene` the client loaded for the instance, or the server's `Scene` on a host; an extension method in `Fomoxa.Unity` |
| `bool TryGetNetworkScene(Scene unityScene, out NetworkScene scene)` | The instance a `Scene` of the client belongs to, or of the server on a host; an extension method in `Fomoxa.Unity` |
| `event Action<NetworkScene, uint> OnLoadStarted` | The client started loading an instance of the scene id |
| `event Action<NetworkScene, float> OnLoadProgress` | The loader reported progress for the instance being loaded, clamped to 0 to 1; never raised on a host |
| `event Action<NetworkScene> OnLoaded` | The client finished loading an instance |
| `event Action<NetworkScene> OnUnloaded` | The client finished unloading an instance |

## Messages

| Member | Description |
|---|---|
| `SendResult Send(uint messageId, ReadOnlySpan<byte> payload)` | Queues a message for the server; `NotConnected` while stopped. Before `Started`, the message waits in the queue. |
| `SendResult Send<T>(IMessageCodec<T> codec, T value)` | Encodes the value with the codec and queues it like `Send(codec.MessageId, payload)`. Throws `ArgumentNullException` for a null codec. |
| `SendResult SendToObject(uint messageId, uint objectId, byte behaviourIndex, ReadOnlySpan<byte> body)` | Queues an object message for the server |
| `MessageDispatcher Dispatcher` | Handlers for incoming messages |

## Events

| Event | Argument |
|---|---|
| `OnClientConnectionState` | `ConnectionStateArgs`, including `WillRetry` |
| `OnSendDropped` | `SendDroppedArgs` |
| `OnReceiveDropped` | `ReceiveDroppedArgs` |
| `OnHandlerException` | `HandlerExceptionArgs`; logged when nobody subscribes; `Disconnect` has no effect, because the client always stops |
| `OnObjectMismatch` | `ObjectMismatchArgs`; logged when nobody subscribes |
| `OnTransferring` | `TransferringArgs`; the server moved the client to another server. See [server transfer](../connections/transfer.md). |
| `OnLocalPeerAssigned` | `ulong`, the client's peer id; the server accepted the client |
| `OnPredictedSpawnRejected` | `INetworkEntity`; the server refused a spawn from this client, after the object despawned |
| `OnOwnershipRejected` | `INetworkEntity`; the server refused an ownership request, after the owner went back to the server's owner |

[Events and callbacks](callbacks.md) describes the event arguments.

## Reconnection

Reconnection is configured on the `NetworkManager` with Max Reconnect Retries and Reconnect Interval Seconds. The client does not retry after `LocalStop`, `HandlerException`, `PrefabMismatch`, `ObjectMismatch`, `PhysicsBackendMismatch`, `InvalidFragment`, `ServerClosed`, `UnauthenticatedMessage`, `TlsRejected`, or a `HandshakeFailed` other than `Timeout`, and never retries a host's in-process connection. After `Transferred` it connects at once to the server it was moved to, and later retries go there too, unless the transfer's grant does not fit the transport, in which case `WillRetry` is false.

The related types are [NetworkManager](network-manager.md), [ServerManager](server-manager.md) and [TimeManager](time-manager.md).
