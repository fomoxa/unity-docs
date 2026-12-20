# Components reference

This page covers the components and assets other than `NetworkManager`, `NetworkObject` and `NetworkBehaviour`. `NetworkTransform`, `NetworkAnimator`, the contact components and `ObserverRange` are in `Fomoxa.Networking`; the others are in `Fomoxa.Unity`. Their Inspector fields are listed in [configuration](configuration.md).

## NetworkTransform

`public sealed class NetworkTransform : NetworkBehaviour`, explained in the [NetworkTransform](../synchronization/transform.md) guide.

| Member | Type | Description |
|---|---|---|
| `SyncPosition`, `SyncRotation`, `SyncScale` | `bool` | Which parts are replicated; read only |
| `InterpolationTicks` | `int` | Ticks behind `TimeManager.ViewTick` that clients show the object, also used for lag compensation; read only |
| `Visual` | `Transform` | Get and set. Child smoothed after prediction corrections. |
| `SmoothingTime` | `float` | Get and set; negative values become 0 |
| `Teleport()` | `void` | On the server, makes clients jump to the next transform instead of interpolating. Does nothing elsewhere. |
| `OnCorrected` | `event Action<TransformCorrection>` | Raised on the owner's client after every replay that includes the object; see [prediction corrections](../advanced/debugging.md#prediction-corrections) |
| `LastCorrection` | `TransformCorrection?` | The last correction; `null` until the first one |
| `DrawCorrections` | `bool` | Get and set. Draws corrections as gizmos in the Editor. |
| `CorrectionSeconds` | `float` | Get and set; values below 0.1 become 0.1 |
| `OwnerAuthority` | `bool` | Whether the owner's client decides the transform, see [letting the owner decide](../synchronization/transform.md#letting-the-owner-decide). Before spawn it sets the starting value; after spawn only the server can set it, and setting it on a client throws `InvalidOperationException`. Turning it on for an object whose behaviours predict throws `InvalidOperationException`. |
| `OwnerInterpolationTicks` | `int` | Owner ticks behind the owner's newest sample that the server applies; read only |
| `OwnerSampleFilter` | `NetworkOwnerSampleFilter` | Get and set on the server. Called for each sample of the owner before it is applied; returning `false` drops it. `null` accepts every sample. |
| `IsOwnerSending` | `bool` | `true` on the owner's client while the server lets it decide; `false` on the server, on other clients and before spawn |

`TransformCorrection` is a `public readonly struct` in `Fomoxa.Unity` with `uint Tick`, `Vector3 PositionBefore`, `PositionAfter`, `PositionOffset`, `Quaternion RotationBefore`, `RotationAfter` and `float RotationDegrees`.

`public delegate bool NetworkOwnerSampleFilter(in NetworkTransformSample accepted, in NetworkTransformSample incoming, uint ticks)` in `Fomoxa.Unity` is the type of `OwnerSampleFilter`. `accepted` is the last sample the server accepted, or the server's pose for the first sample of a turn and for a teleport by the owner, when `ticks` is 0. Otherwise `ticks` is the number of the owner's ticks between the two samples.

`NetworkTransformSample` is a `public readonly struct` in `Fomoxa.Unity` that views a Core `TransformSample` with Unity types: `uint Tick` (the owner's tick), `byte Mask` (bit 1 position, 2 rotation, 4 scale: the parts the owner sent in this sample), `Vector3 LocalPosition`, `Quaternion LocalRotation`, `Vector3 LocalScale`, `bool Settle`, `byte Generation`, the `TransformSample Core` it wraps, and a public constructor `NetworkTransformSample(TransformSample core)`. The parts missing from `Mask` hold the values of `accepted`.

## NetworkStatsDisplay

`public sealed class NetworkStatsDisplay : MonoBehaviour`, explained in [debugging](../advanced/debugging.md#on-screen-statistics). It has no public members besides its Inspector fields, and `ScreenCorner` is the enum of its Corner field: `TopLeft`, `TopRight`, `BottomLeft`, `BottomRight`.

## NetworkAnimator

`public sealed class NetworkAnimator : NetworkBehaviour`, marked `[RequireComponent(typeof(Animator))]` and explained in the [NetworkAnimator](../synchronization/animator.md) guide.

| Member | Type | Description |
|---|---|---|
| `Animator` | `Animator` | The replicated `Animator` |
| `FloatStep` | `float` | Rounding step of float parameters; read only |
| `SetTrigger(string name)`, `SetTrigger(int hash)` | `void` | Fires a trigger and replicates it from the side that decides the animation. Throws `ArgumentException` for an unknown trigger, and `InvalidOperationException` on the server while the owner decides. |
| `OwnerAuthority` | `bool` | Whether the owner's client decides the animation, see [letting the owner decide](../synchronization/animator.md#letting-the-owner-decide). Before spawn it sets the starting value; after spawn only the server can set it, and setting it on a client throws `InvalidOperationException`. Turning it on while a timeline is set throws `InvalidOperationException`. |
| `OwnerStateFilter` | `AnimatorStateFilter` | Get and set on the server. Called for each state from the owner; returning `false` drops it. `null` accepts every state. |
| `Timeline` | `AnimatorTimeline` | The [animation timeline](../synchronization/animation-timeline.md), set in `OnStartServer` and `OnStartClient`. Setting the same timeline again does nothing; setting another one while a state plays, setting one while `OwnerAuthority` is on, or setting one with states on a layer the `Animator` does not have throws `InvalidOperationException`. |
| `Play(string path)` | `void` | On the server, starts a timeline state on its layer from time 0. Throws `InvalidOperationException` on a client, before spawn and without a timeline, and `ArgumentException` for a path the timeline does not have. |
| `GetCurrentState(int layer = 0)` | `string` | The path of the timeline state the layer plays on the server; `null` before its first `Play` and on a client |
| `GetNormalizedTime(int layer = 0)` | `float` | How far the state is on the server, from 0 to 1; 0 on a client |
| `IsFinished(int layer = 0)` | `bool` | Whether a state that does not loop has reached its end on the server; `false` on a client |

`public delegate bool AnimatorStateFilter(AnimatorState accepted, AnimatorState incoming)` in `Fomoxa.Networking` is the type of `OwnerStateFilter`. `AnimatorState` is the system model in `Fomoxa.Networking.Messaging` that carries the animation, with `Layout`, `Speed`, `Floats`, `Ints`, `Bools`, `Triggers`, `LayerWeights`, `LayerStates` and `LayerStarts`.

## NetworkHitboxes

`public sealed class NetworkHitboxes : MonoBehaviour`, marked `[DisallowMultipleComponent]` and `[RequireComponent(typeof(NetworkObject))]`, explained in [lag compensation](../physics/lag-compensation.md#choose-the-objects).

| Member | Type | Description |
|---|---|---|
| `Hitboxes` | `IReadOnlyList<Transform>` | Get and set. The transforms the server moves back when it rewinds the object; `null` becomes an empty list. |

## Contact components

`NetworkCollision` and `NetworkTrigger` (3D) and `NetworkCollision2D` and `NetworkTrigger2D` (2D) are all `public sealed class ... : MonoBehaviour, IContactSource<...>`, explained in the [contact events](../physics/contacts.md) guide.

| Member | Type | Description |
|---|---|---|
| `OnEnter` | `event Action<Collider>` or `Action<Collider2D>` | A collider started touching |
| `OnExit` | same | A collider stopped touching |
| `Touching` | `IReadOnlyCollection<Collider>` or `<Collider2D>` | Colliders touching as of the last published tick |
| `AdditionalSize` | `float` | `NetworkCollision` and `NetworkTrigger` only. Get and set; negative values become 0. |
| `GetContactPoints(Collider other, List<NetworkContactPoint> into)` | `int` | `NetworkCollision` only; `NetworkCollision2D` takes `Collider2D` and `List<NetworkContactPoint2D>`. Clears `into`, adds the points where the component's colliders touch `other` and returns their number |
| `IsAttached` | `bool` | A physics component has taken the component over and reports contacts from its own world |
| `Attach(tracker, query)`, `Detach(query)` | `bool`, `void` | Called by a physics component that reports contacts itself; `RigidbodyPhysics` does not use them |

`NetworkContactPoint` and `NetworkContactPoint2D` are `public readonly struct` types in `Fomoxa.Unity` with `Point`, `Normal` (UnityEngine `Vector3` or `Vector2`) and `float Depth`, with the meaning of `ContactPointInfo` in the [physics API](physics.md#data-types).

## Observers

### ObserverRule

`public abstract class ObserverRule : ScriptableObject`, explained in the [observers](../objects/observers.md) guide.

| Member | Description |
|---|---|
| `public abstract bool Observes(NetworkObject networkObject, ulong peerId)` | Whether the peer observes the object. Runs on the server. Must not spawn, despawn, change owners, rebuild observers or change groups. |
| `public virtual bool RebuildsPeriodically` | Whether the server recalculates observers every Observer Interval ticks. True unless overridden. |

### DistanceRule

`public sealed class DistanceRule : ObserverRule`, which you create with Assets > Create > Fomoxa > Distance Rule.

| Member | Type | Description |
|---|---|---|
| `Radius` | `float` | Get and set. Observation distance from any object the peer owns; negative values become 0. |

### ObserverRange

`public sealed class ObserverRange : MonoBehaviour`, marked `[DisallowMultipleComponent]`. Put it on a `NetworkObject` to replace the `DistanceRule` radius for that object.

| Member | Type | Description |
|---|---|---|
| `Radius` | `float` | Get and set; negative values become 0 |

## Transports

| Component | Description |
|---|---|
| `NetworkTransport` | `public abstract class NetworkTransport : MonoBehaviour` with `public abstract ITransportFactory CreateFactory()` |
| `UdpNetworkTransport` | UDP; no fields |
| `EncryptedUdpNetworkTransport` | UDP encrypted with ChaCha20-Poly1305; fields Target and Behind Gateway, properties `Tokens` and `Registry`. See [encrypted UDP](../connections/transports/encrypted-udp.md) |
| `TcpNetworkTransport` | TCP; field Use Tls, properties `UseTls` and `Tls`. See [client TLS](../connections/transports/tls.md) |
| `WebSocketNetworkTransport` | WebSocket; native code on desktop, the browser in WebGL; property `Tls` for `wss://` URLs on desktop |
| `EncryptedWebSocketNetworkTransport` | Client only: encrypted UDP datagrams as WebSocket messages to `fomoxa-gateway`; properties `Tls` and `Registry`. See [encrypted WebSocket](../connections/transports/encrypted-websocket.md) |
| `MultiNetworkTransport` | Several transports, each with a port, on one server |
| `SimulatedNetworkTransport` | Another transport with added latency, jitter, loss, duplicates and reordering, in the Editor and Development builds. See [network simulation](../connections/transports/simulated.md) |

The [transports overview](../connections/transports/README.md) explains each transport.

## Generated assets

| Type | Description |
|---|---|
| `NetworkPrefabList` | `ScriptableObject` with `IReadOnlyList<NetworkObject> Prefabs`; written as `FomoxaPrefabList.asset` |
| `NetworkSceneList` | `ScriptableObject` with `Count`, `SceneIdAt(int)`, `PathAt(int)`; written as `FomoxaSceneList.asset` |

`NetworkObject` and `NetworkBehaviour` have their own [reference page](network-object.md), and [configuration](configuration.md) lists the Inspector fields of every component.
