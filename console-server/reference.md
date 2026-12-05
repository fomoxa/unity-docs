# Console backend reference

The console backend types are in the namespace `Fomoxa.Networking.Standalone` and ship as source in `Standalone~`. The backend contract types are in layer 1, in the namespaces given below. The [runtime](runtime.md) and [physics](physics.md) pages explain how they are used.

## StandaloneRuntime

`public static class StandaloneRuntime` has one member, `Create`, whose parameters are listed in [runtime](runtime.md#standaloneruntimecreate). It throws `ArgumentNullException` for a missing `prefabs`, `behaviours`, `scenes` or `log`, and `ArgumentException` for a boot scene without a scene file.

## StandaloneEntity

`public class StandaloneEntity : INetworkEntity, IRewindTargets`, with the constructor `StandaloneEntity(uint prefabId, IReadOnlyList<EntityBehaviour> behaviours)`.

| Member | Type | Description |
|---|---|---|
| `PrefabId` | `uint` | The prefab id given to the constructor; 0 for scene objects |
| `SceneObjectId` | `ulong` | The scene object id of a scene object; 0 otherwise |
| `Scene` | `NetworkScene` | Get and set. The network scene instance the entity belongs to, which also selects its physics worlds; `default` for none, with the default physics worlds |
| `DespawnWithOwner` | `bool` | Get and set; true by default |
| `Visibility` | `NetworkVisibility` | Get and set; `Rule` by default |
| `LagCompensated` | `bool` | Get and set; false by default. Whether the server keeps a pose history of the entity's bodies for [lag compensation](../physics/lag-compensation.md) |
| `EntityBehaviours` | `IReadOnlyList<EntityBehaviour>` | The behaviours, in behaviour index order |
| `Record` | `EntityRecord` | The entity's record while spawned; null otherwise |
| `Body`, `Body2D` | `PhysicsBody`, `PhysicsBody2D` | The physics body while spawned with a physics backend |
| `Position`, `Rotation`, `Scale` | `Vector3`, `Quaternion`, `Vector3` | Virtual. Get and set; position and rotation read and write the body when there is one. With a parent, position and rotation are world values. |
| `LocalPosition`, `LocalRotation` | `Vector3`, `Quaternion` | Get and set. The pose relative to the parent; the same as `Position` and `Rotation` without one |
| `Parent` | `StandaloneEntity` | The parent; null without one |
| `SetParent(StandaloneEntity parent, bool worldPositionStays = true)` | `void` | Changes the parent like `Transform.SetParent`. Throws `ArgumentException` for the entity itself or one of its children. Not replicated; on a spawned entity use [`ServerManager.SetParent`](../objects/parenting.md#re-parent-at-run-time). |
| `Nested` | `IReadOnlyList<StandaloneEntity>` | The [nested](../objects/parenting.md#nested-objects) entities, in the order they were added |
| `AddNested(StandaloneEntity child)` | `void` | Adds a nested entity while a factory builds the entity; the child's pose becomes its pose relative to this entity. Throws `ArgumentNullException`, `InvalidOperationException` after either entity was spawned, `ArgumentException` for a child that already has a parent. |
| `Active` | `bool` | Get and set; true by default. Stands in for `GameObject.activeSelf`: a nested entity that is not active stays unspawned when its root spawns, and `Despawn` of a nested entity sets it to false |
| `TryGetBody(out BodyDesc)`, `TryGetBody2D(out BodyDesc2D)` | `bool` | Virtual. The body to create at spawn; by default the body from the scene file |
| `GetChildBodies(List<ChildBodyDesc>)`, `GetChildBodies2D(List<ChildBodyDesc2D>)` | `void` | Virtual. Adds the child bodies to create after the root body; by default the child bodies from the scene file, or none |
| `Bodies`, `Bodies2D` | `IReadOnlyList<PhysicsBody>`, `IReadOnlyList<PhysicsBody2D>` | The root body, if any, then the child bodies in list order; empty while no body is attached |

## StandalonePrefabs

| Member | Description |
|---|---|
| `void Register(uint prefabId, uint fingerprint, Func<StandaloneEntity> create)` | Registers a factory. Registering the same id, fingerprint and factory twice does nothing; another fingerprint or factory for the same id throws. Prefab id 0 throws. |

On a console client, the factory must return an entity that is not spawned.

## StandaloneBehaviours

| Member | Description |
|---|---|
| `void Register(string typeName, Func<EntityBehaviour> create)` | Registers the factory for the behaviours of scene objects whose Unity type has this full name |
| `void Register(string typeName, Func<BehaviourSite, EntityBehaviour> create)` | The same, with the site of the behaviour. Registering the same factory again does nothing |

`BehaviourSite` (`Fomoxa.Networking.Standalone`) is a `readonly struct` whose `bool TryGetBody(out ChildBody body)` returns the child body on the behaviour's GameObject, or false when there is none.

## Child bodies

| Type | Namespace | Description |
|---|---|---|
| `ChildBodyDesc` | `Fomoxa.Networking.Standalone` | `ChildBodyDesc(in BodyDesc body, Vector3 localPosition, Quaternion localRotation)`; the position and rotation in `body` are replaced by the pose derived from the entity |
| `ChildBodyDesc2D` | `Fomoxa.Networking.Standalone` | `ChildBodyDesc2D(in BodyDesc2D body, Vector2 localPosition, float localRotation)`, rotation in radians |
| `ChildBody` | `Fomoxa.Networking` | `ChildBody.Of(int index)` and `ChildBody.Of2D(int index)` name an entry of `GetChildBodies` or `GetChildBodies2D`; `Index`, `Is2D`. A negative index throws `ArgumentOutOfRangeException` |

## Scene files

| Type | Description |
|---|---|
| `public interface ISceneFiles` | `bool Knows(uint sceneId)`, `byte[] Read(uint sceneId)` |
| `public sealed class SceneFileDirectory : ISceneFiles` | Reads `<scene id>.fomoxascene` from the folder given to its constructor |
| `SceneFileFormat` (`Fomoxa.Networking.Objects`) | `Read(FomoxaRegistry, ReadOnlyMemory<byte>)` and `Write(FomoxaRegistry, SceneFile)`; `Extension` is `.fomoxascene` |
| `SceneFileGeometry` (`Fomoxa.Networking.Objects`) | Converts between the scene file models and `ColliderDesc`, `BodyDesc` and their 2D forms |

## Layer 1 types the console uses

| Type | Namespace | Description |
|---|---|---|
| `NetworkRuntime` | `Fomoxa.Networking` | `ServerManager`, `ClientManager`, `TimeManager`, `Physics`, `BeginFrame(TimeSpan now, double elapsedSeconds)`, `EndFrame()`. `Version` is the package version. |
| `NetworkSettings` | `Fomoxa.Networking` | The settings that the `NetworkManager` Inspector holds in Unity, as properties with the same defaults, and `PhysicsBackend`. The exception is `StateMarkWarning`, a `TimeSpan` that is zero by default, so the [forgotten state mark check](../advanced/debugging.md#forgotten-state-marks) is off unless you set it |
| `NetworkLog` | `Fomoxa.Networking` | `NetworkLog(Action<Exception> exception, Action<string> warning)`, an overload that adds `Action<string> error`, and `NetworkLog.Console` |
| `EntityBehaviour` | `Fomoxa.Networking` | The base class of console behaviours, with the callbacks and registrations of `NetworkBehaviour`, `SetStateDirty()`, `SyncTransform(TransformSync, ITransformReceiver)` for the pose of the entity, `SyncTransform(TransformSync, ChildBody, ITransformReceiver)` for the pose of a child body relative to the entity and `SyncTransform(TransformSync, ITransformSource, ITransformReceiver)` for another source |
| `TransformSync`, `TransformSyncSettings` | `Fomoxa.Networking` | The send rules of `NetworkTransform`: `TransformSyncSettings(syncPosition, syncRotation, syncScale, positionThreshold, rotationThreshold, scaleThreshold)`, `TransformSync.Teleport()`, and for [letting the owner decide](../synchronization/transform.md#letting-the-owner-decide) `OwnerAuthority`, `OwnerInterpolationTicks`, `OwnerSampleFilter` and `IsOwnerSending` |
| `ITransformWriter`, `OwnerSampleFilter` | `Fomoxa.Networking` | `WriteLocal(in position, in rotation, in scale)`, which the server calls to apply the owner's pose when the owner decides and the source is your own; turning on `OwnerAuthority` for a source without it throws `InvalidOperationException`. `bool OwnerSampleFilter(in TransformSample accepted, in TransformSample incoming, uint ticks)` |
| `ITransformSource`, `ITransformReceiver`, `TransformSample` | `Fomoxa.Networking` | `ReadLocal(out position, out rotation, out scale)` on the server; `ResetReceive()` and `Receive(in TransformSample)` on a client |
| `INetworkEntity`, `EntityRecord` | `Fomoxa.Networking` | The interface the managers spawn, and the record of a spawned entity: `ObjectId`, `OwnerId`, `IsOwner`, `OnServer`, `OnClient`, `Representation` |

## Backend contract

`StandaloneRuntime.Create` builds a `NetworkBackends` from these interfaces. A backend for another engine implements them and passes a `NetworkBackends` to the `NetworkRuntime` constructor itself.

| Interface | Namespace | Role |
|---|---|---|
| `IServerEntityBackend` | `Fomoxa.Networking.Objects` | Validates spawns, gives fingerprints and the network scene instance of an entity, prepares, activates and ends entities on the server |
| `IServerSceneHost` | `Fomoxa.Networking.Objects` | Loads and unloads scene instances on the server, presents boot scene objects, lists the scene objects of an instance |
| `IClientEntityBackend` | `Fomoxa.Networking.Objects` | Creates entities for spawns, places scene objects, ends entities and hides or shows them on a host |
| `ISceneHost` | `Fomoxa.Networking.Objects` | Loads and unloads scene instances on a client |
| `IClientPredictionBackend` | `Fomoxa.Networking.Prediction` | The worlds and histories of predicted entities, proxies, and the start and end of a correction; `EndCorrection(entity, tick)` gets the tick of the corrected state |
| `IPhysicsWorlds`, `IPhysicsScenes`, `IPhysicsMotion` | `Fomoxa.Networking.Simulation` | Physics for the tick loop, physics by scene instance for the console backend, and the optional report of moved entities that lets the server skip resting transforms |

`NetworkRuntime(FomoxaRegistry registry, NetworkSettings settings, ITransportFactory transport, NetworkBackends backends, Func<TimeSpan> clock, NetworkLog log)` is the constructor.
