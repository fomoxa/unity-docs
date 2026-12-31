# NetworkObject and NetworkBehaviour reference

## NetworkObject

`public sealed class NetworkObject : MonoBehaviour, INetworkEntity, IRewindTargets` in namespace `Fomoxa.Networking`, assembly `Fomoxa.Unity`, marked `[DisallowMultipleComponent]` and explained in the [NetworkObject](../objects/network-object.md) guide. `INetworkEntity` is the interface through which layer 1 handles the object, so a `NetworkObject` can be passed wherever the managers take an `INetworkEntity`. `IRewindTargets` gives layer 1 the poses that [lag compensation](../physics/lag-compensation.md) rewinds.

| Member | Type | Description |
|---|---|---|
| `ObjectId` | `uint` | Assigned by the server at spawn; 0 while not spawned |
| `PrefabId` | `uint` | The prefab id |
| `SceneObjectId` | `ulong` | The scene object id; 0 for prefab instances |
| `OwnerId` | `ulong` | The owner's peer id; 0 for the server or when not spawned |
| `IsOwner` | `bool` | True on the owning client, including a host's client; false on a dedicated server |
| `IsSpawned` | `bool` | Spawned on the server or on a client in this process |
| `NetworkManager` | `NetworkManager` | The manager that spawned the object, on the server or on the client; the same manager for both sides of a host. Set from before `OnStartServer` and `OnStartClient` until after `OnStopServer` and `OnStopClient`; null otherwise, `Awake` included |
| `DespawnWithOwner` | `bool` | Get and set. Despawn when the owner disconnects; otherwise the server takes ownership. |
| `Visibility` | `NetworkVisibility` | Get and set. `Rule`, `Everyone` or `OwnerOnly`. |
| `ObserverRules` | `IReadOnlyList<IObserverRule>` | Get and set. The object's own observer rules, starting from the Observer Rules field. Setting it on the server recalculates the object's observers; `null` sets an empty list, and an empty list leaves the decision to the manager's rule. |
| `Behaviours` | `IReadOnlyList<NetworkBehaviour>` | The object's behaviours in behaviour index order; filled at spawn |
| `Body` | `NetworkBody` | The body of the `Rigidbody` on this GameObject, from the physics component of the `NetworkManager`; invalid when there is none or the object is not spawned |
| `Body2D` | `NetworkBody2D` | The body of the `Rigidbody2D` on this GameObject; invalid when its Simulated is off |
| `Bodies` | `IReadOnlyList<NetworkBody>` | Every body of the object, the body on this GameObject first; empty before the spawn. See [several bodies](../physics/overview.md#several-bodies) |
| `Bodies2D` | `IReadOnlyList<NetworkBody2D>` | The same for `Rigidbody2D` |
| `Pooled` | `bool` | Instances of the prefab are pooled ([built-in pool](../objects/spawning.md#built-in-pool)); set on the prefab |
| `WarmupCount` | `int` | Pooled instances created in advance on each side |
| `LagCompensated` | `bool` | Get and set. The server records the pose of the object's bodies or hitboxes each tick for [lag compensation](../physics/lag-compensation.md). |
| `AllowPredictedSpawn` | `bool` | Get and set. A client may [spawn](../objects/spawning.md#spawning-from-a-client) instances of the prefab; the server reads its own instance's value. |
| `AllowTakeOwnership` | `bool` | Get and set. A client may [take ownership](../objects/ownership.md#taking-ownership-from-a-client) of the object; the server reads its own instance's value. |
| `TakeOwnership()` | `void` | Calls `ClientManager.TakeOwnership` with this object. Throws `InvalidOperationException` when the object is not spawned on a client. |

### NetworkVisibility

`public enum NetworkVisibility` in `Fomoxa.Networking`.

| Value | Observers |
|---|---|
| `Rule` | Decided by the `NetworkManager`'s Observer Rule; everyone when there is none |
| `Everyone` | Every peer |
| `OwnerOnly` | The owner only |

Whatever the value, the owner always observes its objects, and network scenes restrict observers in every case.

## NetworkBehaviour

`public abstract class NetworkBehaviour : MonoBehaviour` in namespace `Fomoxa.Networking`, assembly `Fomoxa.Unity`, explained in the [NetworkBehaviour](../objects/network-behaviour.md) guide.

### Properties

| Member | Type | Description |
|---|---|---|
| `NetworkObject` | `NetworkObject` | The owning object; null until its first spawn |
| `NetworkManager` | `NetworkManager` | `NetworkObject.NetworkManager`; null while the object is not spawned |
| `BehaviourIndex` | `byte` | Position in `NetworkObject.Behaviours` |
| `IsPredicting` | `bool` | The owner's client predicts this behaviour |
| `IsReplaying` | `bool` | The client replays input |
| `ReconcileCount` | `int` | Corrections since the behaviour was created |

### Overridable callbacks

| Member | Access | Runs |
|---|---|---|
| `OnStartServer()` | `public virtual` | After the object spawned on the server |
| `OnStopServer()` | `public virtual` | Before the object despawns on the server |
| `OnStartClient()` | `public virtual` | After the object appeared on a client and its initial state was applied |
| `OnStopClient()` | `public virtual` | Before the object disappears from a client |
| `OnOwnerChangedServer(ulong previousOwnerId)` | `public virtual` | On the server after an owner change |
| `OnOwnerChangedClient(ulong previousOwnerId)` | `public virtual` | On observing clients after an owner change |
| `OnSceneChangedServer(NetworkScene previous, NetworkScene current)` | `public virtual` | On the server after a move to another instance |
| `OnSceneChangedClient(NetworkScene previous, NetworkScene current)` | `public virtual` | On clients that observe the object in both instances, after the move arrived |
| `OnHostVisibility(bool visible)` | `protected virtual` | On a host when its client stops or starts observing the object |
| `OnGatherInput()` | `protected virtual` | On the owner's client once per tick, before the `[NetworkInput]` fields are copied |
| `OnApplyInput(InputContext context)` | `protected virtual` | After the input of a tick was written into the `[NetworkInput]` fields |
| `OnCaptureState()` | `protected virtual` | Before the `[NetworkReconcile]` fields are copied |
| `OnRestoreState()` | `protected virtual` | After the server's state was written into the `[NetworkReconcile]` fields |
| `OnReconciled(uint tick)` | `protected virtual` | On the owner's client after a correction at `tick` |

`OnRegisterGeneratedRpcs`, `OnRegisterGeneratedState` and `OnRegisterGeneratedInput` are used by the source generator and hidden from IntelliSense, so do not override them.

### Send methods

All send methods are `protected`. For each RPC the source generator adds `Send<Method>ServerRpc(...)`, or `Send<Method>ObserversRpc(...)` and `Send<Method>TargetRpc(ulong peerId, ...)`, with the RPC's sent parameters, as described in [RPCs](../messaging/rpc.md#sending). They call these members:

| Member | Returns |
|---|---|
| `SendServerRpc(string rpc)` | `SendResult` |
| `SendServerRpc<TValues>(string rpc, TValues values)` | `SendResult` |
| `SendObserversRpc(string rpc)` | `int`, observers queued for |
| `SendObserversRpc<TValues>(string rpc, TValues values)` | `int` |
| `SendTargetRpc(ulong peerId, string rpc)` | `SendResult` |
| `SendTargetRpc<TValues>(ulong peerId, string rpc, TValues values)` | `SendResult` |

`values` is one value, or a tuple for several. The members throw `ArgumentNullException` for a null name or a null `string` or model value, `InvalidOperationException` when the object is not spawned on the sending side or the RPC has no generated model (`... has no generated parameterless RPC model ...` or `... has no generated RPC model for its parameters ...`), and `ArgumentException` when `values` does not have the types of the RPC's parameters.

### State

`protected void SetStateDirty()` marks the behaviour's state as changed, so the server compares and sends it after the current tick. It only has an effect when the class carries `[NetworkStateModel(OnlyWhenDirty = true)]`, as described in [marking changes](../synchronization/state.md#marking-changes), and does nothing otherwise.

## Registration types

A `NetworkBehaviour` registers its RPCs, state and input through attributes. The source generator turns them into calls on the types below, which it receives in the protected `OnRegisterGeneratedRpcs`, `OnRegisterGeneratedState` and `OnRegisterGeneratedInput` methods of `NetworkBehaviour`. Game code does not call these methods.

### NetworkRpcs

`public sealed class NetworkRpcs` is passed to `NetworkBehaviour.OnRegisterGeneratedRpcs`.

| Member | Description |
|---|---|
| `OnServer<T>(IMessageCodec<T> codec, Action<ulong, T> handler, bool requireOwnership = true, RpcOptions options = RpcOptions.None) where T : new()` | Server RPC with a model |
| `OnClient<T>(IMessageCodec<T> codec, Action<T> handler, RpcOptions options = RpcOptions.None) where T : new()` | Client RPC with a model |
| `OnServer(string rpc, Action<ulong> handler, bool requireOwnership = true, RpcOptions options = RpcOptions.None)` | Parameterless server RPC |
| `OnClient(string rpc, Action handler, RpcOptions options = RpcOptions.None)` | Parameterless client RPC |

Registering the same message id twice on one behaviour throws `HandlerRegistrationException`.

`RpcOptions` is a flags enum in the namespace `Fomoxa.Networking` with the values `None`, `ExcludeOwner`, `RunLocally` and `BufferLast`, which [RPC options](../messaging/rpc.md#options) explains. A server RPC accepts only `RunLocally`; another flag throws `ArgumentException`.

### NetworkState

`public sealed class NetworkState` is passed to `NetworkBehaviour.OnRegisterGeneratedState`.

| Member | Description |
|---|---|
| `Use<T>(IMessageCodec<T> codec, T instance, Action<T> onChanged = null, bool onlyWhenDirty = false) where T : class, new()` | Registers the behaviour's state. `onChanged` receives the previous values. With `onlyWhenDirty`, the server compares the state only after `SetStateDirty()`. |
| `Use<T>(byte index, NetworkList<T> list, IMessageCodec<T> codec, NetworkListChanged<T> onChanged = null) where T : class, new()` | Registers a list of models under `index`. |
| `Use<T>(byte index, NetworkList<T> list, NetworkListChanged<T> onChanged = null)` | Registers a list of a primitive type. |
| `Use<TKey, TValue>(byte index, NetworkDictionary<TKey, TValue> dictionary, IMessageCodec<TValue> codec, NetworkDictionaryChanged<TKey, TValue> onChanged = null) where TValue : class, new()` | Registers a dictionary whose values are models. |
| `Use<TKey, TValue>(byte index, NetworkDictionary<TKey, TValue> dictionary, NetworkDictionaryChanged<TKey, TValue> onChanged = null)` | Registers a dictionary whose values are a primitive type. |
| `Use<T>(byte index, NetworkSet<T> set, NetworkSetChanged<T> onChanged = null)` | Registers a set of a primitive type. |
| `UseEnum<TEnum, TNumber>(Func<TNumber, TEnum> read, Func<TEnum, TNumber> write) where TEnum : struct, Enum` | Lets the `Use` calls that follow take `TEnum` where they take a primitive type. `TNumber` is the enum's underlying type. |
| `Readers` | `StateReaders`, `Observers` by default. With `Owner`, the server sends the state and the collections of the behaviour only to the owner of the object. |
| `SendInterval` | `int`, 1 by default. The server sends the state and the collections only on every this many ticks, counted from the spawn tick. A value below 1 throws `ArgumentOutOfRangeException`. |

`Readers` and `SendInterval` are set during the registration, before or after the `Use` calls; setting either later throws `InvalidOperationException`. `StateReaders` is an enum in the namespace `Fomoxa.Networking` with the values `Observers` and `Owner`, which [state](../synchronization/state.md#sending-state-to-the-owner-only) explains.

### Collections

The collection types are in `Fomoxa.Networking`. Their operations and callbacks are described in [collections](../synchronization/collections.md).

| Type | Description |
|---|---|
| `NetworkList<T>` | A list; implements `IReadOnlyList<T>` |
| `NetworkDictionary<TKey, TValue>` | A dictionary; implements `IReadOnlyDictionary<TKey, TValue>` |
| `NetworkSet<T>` | A set; implements `IReadOnlyCollection<T>` |
| `NetworkListOperation`, `NetworkDictionaryOperation`, `NetworkSetOperation` | The operation passed to a callback |
| `NetworkListChanged<T>`, `NetworkDictionaryChanged<TKey, TValue>`, `NetworkSetChanged<T>` | The callback types |
| `NetworkCollections` | The `Modify` extension methods for lists and dictionaries of models |

### NetworkInput

`public sealed class NetworkInput` is passed to `NetworkBehaviour.OnRegisterGeneratedInput`.

| Member | Description |
|---|---|
| `Use<T>(IMessageCodec<T> codec, Action<T> gather, Action<T, InputContext> apply) where T : class, new()` | Registers the input model |
| `Reconcile<TState>(IMessageCodec<TState> codec, Action<TState> capture, Action<TState> restore, Func<TState, TState, bool> matches = null) where TState : class, new()` | Registers the reconcile model, after `Use` |

### InputContext

`public readonly struct InputContext`.

| Member | Type | Description |
|---|---|---|
| `Tick` | `uint` | The tick of the input |
| `Repeated` | `bool` | The last input is reused for a tick without input |
| `RepeatedTicks` | `uint` | When repeated, the ticks since the reused input's tick; otherwise 0 |
| `Replaying` | `bool` | The call is part of a replay on the owner's client |

The other components are listed in the [components reference](components.md). The [ServerManager reference](server-manager.md) covers spawning and ownership, and the [physics API](physics.md) covers `NetworkBody`.
