# Server API reference

The server API is in the namespace `Fomoxa.Networking`. Its shared types have the same names, namespaces and shared members in Unity and on the console, so a shared class compiles in both. A package test checks that every `public` and `protected` member of the console types exists with the same signature in Unity, except the members marked *console only* below. The Unity types have more members, listed on the pages of the Unity components; shared code cannot use those.

Vectors and rotations are `System.Numerics` types. Angles are in radians.

## Console only

### ServerRunnerOptions

| Member | Meaning |
|---|---|
| `static ServerRunnerOptions Parse(string[] args)` | Reads `-port <number>` and `-logFile <path>`; the other arguments stay in `Remaining`. Throws `ArgumentNullException` for `null` and `ArgumentException` for an option without a value, an option given twice, or a port outside 0 to 65535 |
| `ushort Port` | From `-port`; 7777 by default |
| `string LogFile` | From `-logFile`; `null` writes the log to standard output |
| `IReadOnlyList<string> Remaining` | The arguments `Parse` did not read, in order |
| `FomoxaRegistry Registry` | Required. Fill it with the generated `FomoxaAdapters.RegisterAll` |
| `NetworkSettings Settings` | `new NetworkSettings()` by default. The timing mode must be `TimingMode.Tick` |
| `ITransportFactory Transport` | `new UdpTransportFactory()` by default |
| `IPhysicsScenes Physics` | `null` by default. `ServerRunner` does not dispose it |
| `string SceneFolder` | `Scenes` in `AppContext.BaseDirectory` by default |
| `IReadOnlyList<uint> BootScenes` | Empty by default |
| `bool Listen` | `true` by default: `Run` starts listening on `Port` |
| `bool StopOnSignal` | `true` by default: `SIGTERM` and `SIGINT` call `Stop` while `Run` runs |

The only way to get an instance is `Parse`.

### ServerRunner

| Member | Meaning |
|---|---|
| `ServerRunner(ServerRunnerOptions options)` | Creates the `NetworkManager`. Throws `ArgumentNullException` when `options` or `options.Registry` is `null`, and `ArgumentException` for a timing mode other than `Tick` or a boot scene without a scene file |
| `NetworkManager NetworkManager` | The manager of this server |
| `int Run()` | Listens when `Listen` is on, runs the frames until `Stop`, then stops listening and returns 0. Returns 1 after it logged an exception from listening or from a frame. Each frame runs every tick that is due, then the process sleeps until the next tick. A second call throws `InvalidOperationException` |
| `void Stop()` | Ends `Run` after the current frame. Safe from any thread |

### PrefabRegistry, console members

| Member | Meaning |
|---|---|
| `void Register(uint prefabId, uint fingerprint, Func<NetworkBehaviour[]> createBehaviours, PrefabOptions options = null)` | Declares a prefab. `createBehaviours` returns new behaviours in behaviour index order; it runs once for every object created. Throws `ArgumentNullException` for a `null` function, `ArgumentOutOfRangeException` for prefab id 0 or a negative `WarmupCount`, and `ArgumentException` for a prefab id that is already registered. Creating an object throws `InvalidOperationException` when the function returns `null`, a `null` behaviour, a behaviour that belongs to another object or a behaviour placed on a child body that the prefab does not have |
| `void RegisterSceneBehaviour<T>(Func<T> create) where T : NetworkBehaviour` | Declares how to create the behaviours of type `T` on scene objects, keyed by `typeof(T).FullName`. Throws `ArgumentNullException` for `null` and `ArgumentException` for a type that is already registered |

### PrefabOptions

| Member | Default | Meaning |
|---|---|---|
| `PrefabBodies Bodies` | `null` | The root body and the child bodies of the prefab; see [physics](physics.md#bodies-of-prefabs) |
| `bool Pooled` | `false` | Keep despawned objects for `Take` |
| `int WarmupCount` | 0 | Objects created for the pool when the server starts |
| `bool DespawnWithOwner` | `true` | Despawn the object when its owner disconnects |
| `NetworkVisibility Visibility` | `Rule` | The [observer](../objects/observers.md) setting of the object |
| `IReadOnlyList<IObserverRule> ObserverRules` | empty | The object's own [observer rules](../objects/observers.md#rules-of-one-object); when not empty, they replace `ServerManager.ObserverRule` for the object |
| `bool LagCompensated` | `false` | Keep a pose history of the bodies for [lag compensation](../physics/lag-compensation.md) |

`Register` copies the options, so changing the instance afterwards has no effect.

### PrefabBodies

In the namespace `Fomoxa.Networking.Simulation`. The bodies of a prefab, an immutable class.

| Member | Meaning |
|---|---|
| `PrefabBodies(BodyDesc2D? body2D = null, BodyDesc? body = null, IEnumerable<BodyDesc2D> childBodies2D = null, IEnumerable<BodyDesc> childBodies = null)` | Copies the lists; `null` is an empty list |
| `BodyDesc2D? Body2D`, `BodyDesc? Body` | The root body of each dimension, or `null`. Its position and rotation are not used |
| `IReadOnlyList<BodyDesc2D> ChildBodies2D`, `IReadOnlyList<BodyDesc> ChildBodies` | The child bodies in hierarchy order, each with its position and rotation relative to the root |

### BehaviourPlacement

| Member | Meaning |
|---|---|
| `T OnBody<T>(this T behaviour, ChildBody body) where T : NetworkBehaviour` | Places a behaviour of a prefab on a [child body](physics.md#several-bodies) and returns the behaviour. Throws `ArgumentNullException` for `null` and `InvalidOperationException` for a behaviour that already belongs to an object |

### AnimatorLayout

Describes the parameters of an animator controller for `NetworkAnimator` on the console.

| Member | Meaning |
|---|---|
| `AddFloat(string name)`, `AddInteger(string name)`, `AddBool(string name)`, `AddTrigger(string name)` | Add a parameter. Declare them in the order of the controller. An empty or repeated name throws `ArgumentException` |
| `int LayerCount` | The number of layers of the controller, 1 by default. Less than 1 throws `ArgumentOutOfRangeException` |

The layout sent to clients is an FNV-1a hash of the names and kinds plus the layer count, the same that Unity computes from the controller, so a client whose controller differs logs an error and ignores the animator's state.

### Constructors of the built-in components

| Constructor | Arguments |
|---|---|
| `NetworkTransform(bool syncPosition = true, bool syncRotation = true, bool syncScale = false, float positionThreshold = 0.01f, float rotationThreshold = 0.1f, float scaleThreshold = 0.01f, bool ownerAuthority = false)` | The fields of the Inspector, with its defaults |
| `NetworkAnimator(AnimatorLayout layout, float floatStep = 0.01f, bool ownerAuthority = false)` | The parameters and the Inspector fields. The layout is copied |
| `ObserverRange(float radius = 50f)` | The radius |
| `NetworkTrigger()`, `NetworkTrigger2D()`, `NetworkCollision()`, `NetworkCollision2D()` | None |

## Shared types

### NetworkManager

| Member | Meaning |
|---|---|
| `ServerManager ServerManager`, `TimeManager TimeManager` | The managers described in [server](../connections/server.md) and [ticks](../concepts/tick.md) |
| `PrefabRegistry Prefabs` | The prefabs of this manager |
| `NetworkLog Log` | The log of the application and of the package |
| `void FindBehaviours<T>(List<T> into) where T : class` | Clears `into` and adds the behaviours of type `T` of every object spawned on the server, ordered by object id, then behaviour index. Throws `ArgumentNullException` for `null` |
| `bool TryGetObject(IPhysicsWorld2D world, BodyHandle body, out NetworkObject networkObject)`, and the `IPhysicsWorld` form | The network object that owns a body of a world. `false` for a static body of the level, a body of another manager's world, or a `null` world |

### PrefabRegistry, shared member

| Member | Meaning |
|---|---|
| `NetworkObject Take(uint prefabId, Vector3 position, Quaternion rotation, NetworkScene scene = default)` | An object of the prefab at that pose, not spawned yet, from the pool when the prefab is pooled and an object waits. Throws `ArgumentException` for a prefab id that is not registered and a scene instance that this server has not loaded |

### NetworkObject

| Member | Meaning |
|---|---|
| `uint ObjectId` | The id of the spawned object; 0 while not spawned |
| `uint PrefabId`, `ulong SceneObjectId` | The prefab id, 0 for a scene object; the scene object id, 0 for a prefab object |
| `ulong OwnerId`, `bool IsOwner` | The peer that owns the object; whether the local client owns it |
| `bool IsSpawned` | Whether the object is spawned. Use it instead of comparing with `null`, which detects a destroyed object only in Unity |
| `NetworkManager NetworkManager` | The manager while spawned; `null` otherwise |
| `bool DespawnWithOwner`, `NetworkVisibility Visibility`, `bool LagCompensated` | As in `PrefabOptions`. Set them before `Spawn` |
| `IReadOnlyList<IObserverRule> ObserverRules` | As in `PrefabOptions`. Setting it while the object is spawned recalculates its observers |
| `IReadOnlyList<NetworkBehaviour> Behaviours` | The behaviours in behaviour index order |
| `Vector3 Position`, `Quaternion Rotation` | The pose in world space. With a body, the body's pose |
| `Vector3 LocalPosition`, `Quaternion LocalRotation`, `Vector3 LocalScale` | The pose relative to the parent; without a parent, the world pose |
| `void SetLocalPose(Vector3 position, Quaternion rotation)` | Sets both in one call |
| `NetworkObject Parent` | The parent network object, or `null` |
| `void SetParent(NetworkObject parent, bool keepWorldPose = true)` | Re-parents a spawned object through `ServerManager.SetParent`; `null` removes the parent. Throws `InvalidOperationException` when the object is not spawned on the server |
| `bool Active`, `bool ActiveInTree` | The object's own active flag; whether it and every parent are active |
| `NetworkScene Scene` | The network scene instance of the object; `default` for none |
| `PhysicsBody2D PhysicsBody2D`, `PhysicsBody PhysicsBody` | The root body while spawned with a physics backend |
| `IReadOnlyList<PhysicsBody2D> PhysicsBodies2D`, `IReadOnlyList<PhysicsBody> PhysicsBodies` | The root body, if any, then the child bodies |
| `IPhysicsWorld2D PhysicsWorld2D`, `IPhysicsWorld PhysicsWorld` | The worlds of the object's scene instance; `null` without a physics backend |
| `T GetBehaviour<T>()`, `bool TryGetBehaviour<T>(out T behaviour)`, `void GetBehaviours<T>(List<T> into)` | The first behaviour, or all behaviours, of type `T` in `Behaviours`. `T` is a class or an interface |

### NetworkBehaviour

| Member | Meaning |
|---|---|
| `NetworkObject NetworkObject` | The object of the behaviour |
| `NetworkManager NetworkManager`, `NetworkLog Log` | The manager of the object and its log; `null` while the object is not spawned |
| `byte BehaviourIndex` | The position of the behaviour in `Behaviours` |
| `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>` | The same methods of `NetworkObject`, called on the behaviour's object |
| `OnStartServer`, `OnStopServer`, `OnStartClient`, `OnStopClient`, `OnOwnerChangedServer`, `OnOwnerChangedClient`, `OnSceneChangedServer`, `OnSceneChangedClient` | The [callbacks](../reference/callbacks.md). The console calls only the server ones |
| `OnGatherInput`, `OnApplyInput`, `OnCaptureState`, `OnRestoreState`, `OnReconciled`, `IsPredicting`, `IsReplaying`, `ReconcileCount` | [Prediction](../prediction/overview.md) |
| `SetStateDirty`, `SendServerRpc`, `SendObserversRpc`, `SendTargetRpc` | [State](../synchronization/state.md) and [RPCs](../messaging/rpc.md); the generated code calls them |

### Built-in components

| Type | Shared members | Unity only |
|---|---|---|
| `NetworkTransform` | `SyncPosition`, `SyncRotation`, `SyncScale`, `OwnerAuthority`, `Teleport()` | `Visual`, `SmoothingTime`, `InterpolationTicks`, `OwnerInterpolationTicks`, `OwnerSampleFilter`, `IsOwnerSending`, `LastCorrection`, `OnCorrected`, `DrawCorrections`, `CorrectionSeconds` |
| `NetworkAnimator` | `SetTrigger`, `ResetTrigger`, `SetBool`, `SetFloat`, `SetInteger`, `GetBool`, `GetFloat`, `GetInteger` by parameter name; `Speed`; `SetLayerWeight(layer, weight)`; `FloatStep`; `OwnerAuthority`; `Timeline`, `Play`, `GetCurrentState`, `GetNormalizedTime`, `IsFinished` of the [animation timeline](../synchronization/animation-timeline.md) | `Animator`, `OwnerStateFilter`, `SetTrigger(int hash)` |
| `NetworkTrigger2D`, `NetworkTrigger` | `OnContactEnter`, `OnContactExit` | `OnEnter`, `OnExit`, `Touching`, `AdditionalSize`, `Attach`, `Detach`, `IsAttached` |
| `NetworkCollision2D`, `NetworkCollision` | `OnContactEnter`, `OnContactExit`, `GetContactPoints(in NetworkContact other, List<ContactPointInfo2D> into)` (3D: `ContactPointInfo`), which returns the number of points | The same as the triggers |
| `ObserverRange` | `Radius` | |
| `NetworkMessageBehaviour` | `NetworkManager` (get and set), and for the generated code `SendServerMessage`, `SendClientMessage`, `BroadcastClientMessage` | `OnEnable`, `OnDisable` |
| `NetworkAuthenticator` | `RegisterServer`, `OnServerAuthenticating`, `RegisterClient`, `OnClientAuthenticating`, and the send methods for the generated code | |

`NetworkContact` has `BodyHandle Body`, the other body, and `NetworkObject Object`, its network object or `null`.

On the console, `NetworkAnimator` keeps its parameters in memory and sends them:

- A name that is not in the layout, or a parameter of another kind, throws `ArgumentException`; a `null` name throws `ArgumentNullException`. In Unity the same calls throw the same exceptions for the parameters of the `Animator`.
- `ResetTrigger` checks the name and kind but does not take back a trigger already counted for sending.
- `SetLayerWeight(0, weight)` has no effect, because the base layer's weight is not sent. A layer below 0 or at least `LayerCount` throws `ArgumentOutOfRangeException`.
- `Speed` starts at 1; parameters and weights start at 0 or `false`, also when a pooled object is reused.
- A layer that has states in the timeline sends the hash of its timeline state and a start counter, as described in [what clients see](../synchronization/animation-timeline.md#what-clients-see). Other layers send state 0.
- When the owner decides (`OwnerAuthority`), the owner's parameters replace the stored ones and `SetTrigger` throws `InvalidOperationException`.

On the console, `NetworkMessageBehaviour` registers its `[ServerMessage]` handlers when `NetworkManager` is set and removes them when it is set to `null`. The send methods throw `InvalidOperationException` while it has no manager; `SendServerMessage` returns `SendResult.NotConnected`. `ObserverRange.Radius` is used by `DistanceObserverRule` for its object.

## Helpers

These types are in Core, so Unity code can use them too.

### FomoxaMath

A static class. `t`, distances and angles are `float`.

| Member | Result |
|---|---|
| `XY(Vector3 v)` | `(v.X, v.Y)` |
| `WithZ(Vector2 v, float z)` | `(v.X, v.Y, z)` |
| `Lerp(from, to, t)` for `float`, `Vector2`, `Vector3` | `from + (to - from) × clamp(t, 0, 1)`. `Vector3.Lerp` of .NET does not clamp |
| `MoveTowards(current, target, maxDistance)` for `float`, `Vector2`, `Vector3` | `target` when its distance from `current` is at most `maxDistance`; otherwise `current` moved `maxDistance` towards `target` |
| `ClampLength(value, maxLength)` for `Vector2`, `Vector3` | `value` when its length is at most `maxLength`; otherwise `value × maxLength / length` |
| `SmoothDamp(current, target, ref velocity, smoothTime, maxSpeed, deltaTime)` for `float`, `Vector2`, `Vector3` | See below |
| `ToYawPitchRoll(Quaternion q)` | `(yaw, pitch, roll)` such that `Quaternion.CreateFromYawPitchRoll(yaw, pitch, roll)` gives `q`. With the normalized `q`: pitch `= asin(clamp(2(WX − YZ), −1, 1))`, yaw `= atan2(2(WY + XZ), 1 − 2(X² + Y²))`, roll `= atan2(2(WZ + XY), 1 − 2(X² + Z²))`. When `|sin pitch| > 1 − 10⁻⁶`, roll is 0 and yaw `= 2 atan2(Y, W)` |
| `FromAngle2D(float angle)` | The rotation by `angle` about the Z axis |
| `LookRotation(Vector3 forward, Vector3 up)` | The rotation that turns `Vector3.UnitZ` to `forward` and `Vector3.UnitY` towards `up`. Identity for a zero `forward`. When `up` is parallel to `forward`, `Vector3.UnitY` is used instead, or `Vector3.UnitX` when `forward` is vertical |
| `Angle(Vector3 from, Vector3 to)` | `acos(clamp(from · to / (|from| |to|), −1, 1))`, in [0, π]; 0 when either is zero |
| `SignedAngle2D(Vector2 from, Vector2 to)` | `atan2(from.X to.Y − from.Y to.X, from · to)`, positive counter-clockwise, in [−π, π] |
| `DegreesToRadians(d)`, `RadiansToDegrees(r)` | `d × π / 180`, `r × 180 / π` |
| `Sign(float value)` | 1 when `value ≥ 0`, −1 otherwise. `MathF.Sign` returns 0 for 0 |
| `Approximately(a, b, tolerance)` | `|a − b| ≤ tolerance` |
| `Repeat(float value, float length)` | `value − floor(value / length) × length`, in [0, `length`). Throws `ArgumentOutOfRangeException` unless `length > 0` |

`SmoothDamp` moves `current` towards `target` like a critically damped spring with `ω = 2 / smoothTime`, and updates `velocity`:

```text
offset = current − target, its length clamped to maxSpeed × smoothTime
decay  = exp(−ω × deltaTime)
drift  = (velocity + ω × offset) × deltaTime
velocity ← (velocity − ω × drift) × decay
result   = target + (offset + drift) × decay
```

With `deltaTime ≤ 0` it returns `current` and leaves `velocity` alone. With `smoothTime ≤ 0` it returns `target` and sets `velocity` to zero. Pass `(float)TimeManager.TickDelta` as `deltaTime` in tick code.

### BoundingBox, BoundingBox2D

Read-only structs for boxes aligned with the axes.

| Member | Meaning |
|---|---|
| `BoundingBox(Vector3 corner, Vector3 oppositeCorner)` | The box between two opposite corners, in any order |
| `static FromCenterSize(center, size)` | The box of that center and size; the absolute value of `size` is used |
| `Min`, `Max`, `Center`, `Size` | The corners, `(Min + Max) / 2` and `Max − Min` |
| `Contains(point)` | Whether the point is inside or on the boundary |
| `Intersects(other)` | Whether the boxes overlap or touch |

### TickTimer

A read-only struct that expires at a tick. `default(TickTimer)` is not running.

| Member | Meaning |
|---|---|
| `static FromTicks(TimeManager time, uint ticks)` | Expires at `time.Tick + ticks` |
| `static FromSeconds(TimeManager time, double seconds)` | `FromTicks` with `ceiling(seconds × TickRate)` ticks. Throws `ArgumentOutOfRangeException` for a negative or too large `seconds` |
| `bool IsRunning` | Whether the timer was created by `FromTicks` or `FromSeconds` |
| `bool Expired(TimeManager time)` | Whether it is running and the expiry tick has been reached |
| `uint RemainingTicks(TimeManager time)` | Ticks until expiry; 0 when expired or not running |

The methods throw `ArgumentNullException` for a `null` `time`. Keep the timer in a field and check it in a tick:

```csharp
private TickTimer respawn;

private void Die()
{
    respawn = TickTimer.FromSeconds(NetworkManager.TimeManager, 3);
}

private void ServerTick()
{
    if (respawn.Expired(NetworkManager.TimeManager))
    {
        respawn = default;
        Respawn();
    }
}
```

### SeededRandom

A random number generator with its own state. The same seed gives the same sequence in Unity and on the console.

| Member | Meaning |
|---|---|
| `SeededRandom(ulong seed)` | Seeds the state |
| `uint NextUInt()` | The next 32-bit value |
| `ulong NextULong()` | Two values: the first is the high 32 bits |
| `float NextFloat()` | The top 24 bits of `NextUInt()` divided by 2²⁴, in [0, 1) |
| `float Range(float min, float max)` | `min + (max − min) × NextFloat()`, in [`min`, `max`) |
| `int Range(int min, int maxExclusive)` | A uniform integer in [`min`, `maxExclusive`), without bias. Throws `ArgumentOutOfRangeException` when `maxExclusive ≤ min` |

The algorithm is xoshiro128\*\*. The constructor runs SplitMix64 twice from `seed`; the low and high halves of the first output become state words 0 and 1, those of the second output words 2 and 3. A state of all zeros becomes word 0 = 1.

### NetworkLog

| Member | Meaning |
|---|---|
| `Info(string message)` | Information |
| `Warning(string message)` | A warning |
| `Error(string message)` | An error |
| `Exception(Exception error)` | An exception |

In Unity these go to `Debug.Log`, `Debug.LogWarning`, `Debug.LogError` and `Debug.LogException`. On the console they are lines on standard output, or in the file of `-logFile`, with the prefixes `Warning: `, `Error: ` and `Exception: ` for the last three.

### TimeManager additions

`TimeManager.TickTime` is `Tick × TickDelta`, the tick time in seconds since the server started its ticks.
