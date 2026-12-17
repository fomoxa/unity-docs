# Physics API reference

The first four sections cover the types in `Fomoxa.Unity` that game code uses, with UnityEngine vectors. Unless stated otherwise, the other types on this page are in the namespace `Fomoxa.Networking.Simulation` and the assembly `Fomoxa.Networking`, and their vectors and quaternions are `System.Numerics` types. The [physics overview](../physics/overview.md), [NetworkBody](../physics/physics-body.md) and [physics architecture](../physics/architecture.md) guides explain how they are used.

## NetworkBody

`public readonly struct NetworkBody` in `Fomoxa.Unity`, with the constructor `NetworkBody(PhysicsBody core)`. Its vectors and quaternions are UnityEngine types; each member converts them and calls `Core`.

| Member | Type | Description |
|---|---|---|
| `IsValid` | `bool` | The world exists and contains the body |
| `Handle` | `BodyHandle` | The body's handle in its world |
| `Core` | `PhysicsBody` | The same body with `System.Numerics` types |
| `Position` | `Vector3` | Get and set |
| `Rotation` | `Quaternion` | Get and set |
| `Velocity` | `Vector3` | Get and set; written only to a dynamic body |
| `AngularVelocity` | `Vector3` | Radians per second. Get and set; written only to a dynamic body. |
| `Mass` | `float` | |
| `IsKinematic` | `bool` | |
| `State` | `NetworkBodyState` | Get and set all four at once |
| `AddForce(Vector3 force)`, `AddImpulse(Vector3 impulse)`, `AddTorque(Vector3 torque)`, `AddTorqueImpulse(Vector3 torqueImpulse)`, `AddForceAtPoint(Vector3 force, Vector3 point)`, `AddImpulseAtPoint(Vector3 impulse, Vector3 point)` | `void` | As on `PhysicsBody` |
| `GetContactPoints(BodyHandle other, List<NetworkContactPoint> into)` | `int` | Clears `into`, adds the contact points with `other` (`default` for static geometry) and returns their number; an overload takes `in QueryFilter filter` before `into`. Throws `ArgumentNullException` for a null list |

## NetworkBody2D

`public readonly struct NetworkBody2D` in `Fomoxa.Unity`, with the constructor `NetworkBody2D(PhysicsBody2D core)`. It has the same members as `NetworkBody`, but with `Vector2` positions, velocities, forces and points, a `float` rotation in radians, a `float` angular velocity in radians per second, `float` torques, `NetworkBodyState2D`, `NetworkContactPoint2D` and a `PhysicsBody2D` `Core`.

## Unity state, hit and shape types

| Type | Members |
|---|---|
| `public struct NetworkBodyState` | Fields `Vector3 Position`, `Quaternion Rotation`, `Vector3 Velocity`, `Vector3 AngularVelocity` |
| `public struct NetworkBodyState2D` | Fields `Vector2 Position`, `float Rotation`, `Vector2 Velocity`, `float AngularVelocity` |
| `public readonly struct NetworkRayHit` | `BodyHandle Body`, `int ColliderIndex`, `Vector3 Point`, `Vector3 Normal`, `float Distance` |
| `public readonly struct NetworkRayHit2D` | `BodyHandle Body`, `int ColliderIndex`, `Vector2 Point`, `Vector2 Normal`, `float Distance` |
| `public static class NetworkShapes` | `BodyShape Box(Vector3 halfExtents)`, `BodyShape2D Box2D(Vector2 halfExtents)` |

All five are in `Fomoxa.Unity`. [`NetworkContactPoint` and `NetworkContactPoint2D`](components.md#contact-components) are described with the contact components.

## Query extensions

`public static class NetworkPhysicsQueries` in `Fomoxa.Unity` adds the queries of `IPhysicsWorld` and `IPhysicsWorld2D` with UnityEngine types, so they work with every world, Rapier's included:

| Method on `IPhysicsWorld` | Description |
|---|---|
| `bool Raycast(Vector3 origin, Vector3 direction, float maxDistance, in QueryFilter filter, out NetworkRayHit hit)` | First hit along a ray; an overload without `filter` uses `QueryFilter.All` |
| `bool ShapeCast(in BodyShape shape, Vector3 position, Quaternion rotation, Vector3 direction, float maxDistance, in QueryFilter filter, out NetworkRayHit hit)` | First hit of a box, sphere or capsule moving along a direction |
| `int Overlap(in BodyShape shape, Vector3 position, Quaternion rotation, in QueryFilter filter, BodyHandle[] results)` | Bodies overlapping a box, sphere or capsule; returns how many were written |
| `int Overlap(Vector3 center, float radius, BodyHandle[] results)` | Bodies overlapping a sphere, with `QueryFilter.All` |

The methods on `IPhysicsWorld2D` take `Vector2` values, a `float` rotation, `BodyShape2D` and `NetworkRayHit2D`; the radius overload uses a circle.

## PhysicsBody

`public readonly struct PhysicsBody`, with the constructor `PhysicsBody(IPhysicsWorld world, BodyHandle handle)`.

| Member | Type | Description |
|---|---|---|
| `IsValid` | `bool` | The world exists and contains the body |
| `Handle` | `BodyHandle` | The body's handle in its world |
| `Position` | `Vector3` | Get and set |
| `Rotation` | `Quaternion` | Get and set |
| `Velocity` | `Vector3` | Get and set; written only to a dynamic body |
| `AngularVelocity` | `Vector3` | Radians per second. Get and set; written only to a dynamic body. |
| `Mass` | `float` | |
| `IsKinematic` | `bool` | |
| `State` | `BodyState` | Get and set all four at once |
| `AddForce(Vector3 force)` | `void` | Force over the next step |
| `AddImpulse(Vector3 impulse)` | `void` | Velocity change of `impulse / Mass`; ignored by kinematic bodies |
| `AddTorque(Vector3 torque)` | `void` | Torque in world axes over the next step |
| `AddTorqueImpulse(Vector3 torqueImpulse)` | `void` | Angular velocity change through the world inertia tensor |
| `AddForceAtPoint(Vector3 force, Vector3 point)` | `void` | Force at a world point over the next step |
| `AddImpulseAtPoint(Vector3 impulse, Vector3 point)` | `void` | Impulse at a world point |
| `GetContactPoints(BodyHandle other, List<ContactPointInfo> into)` | `int` | Contact points with `other` (`default` for static geometry); an overload takes `in QueryFilter filter` before `into` |

## PhysicsBody2D

`public readonly struct PhysicsBody2D`, with the constructor `PhysicsBody2D(IPhysicsWorld2D world, BodyHandle handle)`. It has the same members as `PhysicsBody`, but with `Vector2` positions, velocities, forces and points, a `float` rotation in radians, a `float` angular velocity in radians per second, `float` torques, `BodyState2D` and `ContactPointInfo2D`.

## State types

| Type | Fields |
|---|---|
| `public struct BodyState` | `Vector3 Position`, `Quaternion Rotation`, `Vector3 Velocity`, `Vector3 AngularVelocity` |
| `public struct BodyState2D` | `Vector2 Position`, `float Rotation`, `Vector2 Velocity`, `float AngularVelocity` |

## Interfaces

```csharp
public interface IPhysicsSimulation
{
    PhysicsBackend Backend { get; }
    void Step(float seconds);
    PhysicsSnapshot CreateSnapshot();
    void Save(PhysicsSnapshot into);
    void Load(PhysicsSnapshot from);
}
```

`IPhysicsWorld : IPhysicsSimulation` adds these members:

| Member | Description |
|---|---|
| `BodyHandle CreateBody(in BodyDesc desc)` | Creates a body |
| `bool RemoveBody(BodyHandle body)` | Removes a body; false when unknown |
| `bool Contains(BodyHandle body)` | Whether the body exists |
| `BodyState GetBody(BodyHandle body)`, `void SetBody(BodyHandle body, in BodyState state)` | Read and write the state |
| `BodyKind GetKind(BodyHandle body)`, `float GetMass(BodyHandle body)` | Kind and mass |
| `void SetKind(BodyHandle body, BodyKind kind)` | Changes the kind of a body. A 3D `Rigidbody` has no static kind: `UnityPhysicsWorld` throws `ArgumentException` for `BodyKind.Static` |
| `void SetRewindable(BodyHandle body, bool rewindable)` | Includes or excludes the body from snapshots |
| `void AddForce(BodyHandle body, Vector3 force)`, `void AddImpulse(BodyHandle body, Vector3 impulse)` | Forces |
| `void AddTorque(BodyHandle body, Vector3 torque)`, `void AddTorqueImpulse(BodyHandle body, Vector3 torqueImpulse)` | Torques |
| `void AddForceAtPoint(BodyHandle body, Vector3 force, Vector3 point)`, `void AddImpulseAtPoint(BodyHandle body, Vector3 impulse, Vector3 point)` | Forces at a world point |
| `bool Raycast(Vector3 origin, Vector3 direction, float maxDistance, in QueryFilter filter, out RayHit hit)` | First hit along a ray |
| `bool ShapeCast(in BodyShape shape, Vector3 position, Quaternion rotation, Vector3 direction, float maxDistance, in QueryFilter filter, out RayHit hit)` | First hit of a box, sphere or capsule moving along a direction |
| `int Overlap(in BodyShape shape, Vector3 position, Quaternion rotation, in QueryFilter filter, BodyHandle[] results)` | Bodies overlapping a box, sphere or capsule; returns how many were written |
| `int GetContactPoints(BodyHandle body, BodyHandle other, in QueryFilter filter, List<ContactPointInfo> into)` | Contact points between two bodies, or with static geometry when `other` is `default` |
| `void SetQueryPose(BodyHandle body, Vector3 position, Quaternion rotation)` | Puts the body at a pose that the queries see until `ClearQueryPose`, for [lag compensation](../physics/lag-compensation.md). `ServerManager.Rewind` clears every query pose before it returns, so a step never sees one. |
| `void ClearQueryPose(BodyHandle body)` | Gives the queries the body's real pose back; does nothing when no query pose is set |

`IPhysicsWorld2D : IPhysicsSimulation` has the same members with `BodyDesc2D`, `BodyState2D`, `Vector2`, a `float` rotation, `float` torques, `BodyShape2D` (box, circle or capsule for queries), `RayHit2D` and `ContactPointInfo2D`.

`UnityPhysicsWorld` moves the `Rigidbody` itself for a query pose and restores its position, rotation and sleep in `ClearQueryPose`. Rapier keeps the query pose apart from the simulation.

The server reaches the poses through two interfaces in `Fomoxa.Networking`, which a [console server](../console-server/runtime.md) entity or a custom object type can implement:

| Interface | Members |
|---|---|
| `IRewindTargets` | `bool LagCompensated { get; }`, whether the server keeps a history; `void CollectRewindTargets(List<IRewindTarget> targets)`, which adds the object's targets |
| `IRewindTarget` | `void ReadPose(out Vector3 position, out Quaternion rotation)`, the world pose recorded each tick; `void SetQueryPose(Vector3 position, Quaternion rotation)` and `void ClearQueryPose()`, called by `ServerManager.Rewind` |

`public static class PhysicsQueries` keeps the overloads without a filter as extension methods: `Raycast(origin, direction, maxDistance, out hit)`, `Overlap(center, radius, results)` with a sphere or circle, and `GetContactPoints(body, other, into)`. They pass `QueryFilter.All`. [Physics queries](../physics/queries.md) describes the rules of every query.

## Data types

| Type | Members |
|---|---|
| `public enum PhysicsBackend : byte` | `Rigidbody = 1`, `Rapier = 2`; the [Rapier backend](../rapier/overview.md) is a separate package |
| `public enum BodyKind` | `Dynamic`, `Kinematic`, `Static` |
| `public readonly struct BodyHandle` | `int Value`, `bool IsValid` (false for 0) |
| `public readonly struct BodyShape` | `Box(Vector3 halfExtents)`, `Sphere(float radius)`, `Capsule(float radius, float halfHeight)`, `ConvexHull(IReadOnlyList<Vector3> points)` (at least 4 points), `TriangleMesh(IReadOnlyList<Vector3> vertices, IReadOnlyList<int> triangles)`; `Kind`, `HalfExtents`, `Radius`, `HalfHeight`, `Points`, `Triangles` |
| `public readonly struct BodyShape2D` | `Box(Vector2 halfExtents)`, `Circle(float radius)`, `Capsule(float radius, float halfHeight)`, `ConvexPolygon(IReadOnlyList<Vector2> points)` (at least 3 points), `Polyline(IReadOnlyList<Vector2> points)` (at least 2 points, static geometry only) |
| `public enum CombineRule` | `Average`, `Minimum`, `Multiply`, `Maximum`, `Mean` |
| `public readonly struct ColliderMaterial` | `ColliderMaterial(float friction, float restitution, CombineRule frictionCombine, CombineRule restitutionCombine)`; `Default` is friction 0.6, restitution 0, both `Average` |
| `public readonly struct ColliderDesc` | `ColliderDesc(BodyShape shape, Vector3 position, Quaternion rotation, ColliderMaterial material, int layer, bool isTrigger)`; position and rotation are relative to the body |
| `public readonly struct ColliderDesc2D` | `ColliderDesc2D(BodyShape2D shape, Vector2 position, float rotation, ColliderMaterial material, int layer, bool isTrigger)` |
| `[Flags] public enum BodyLocks` | `None`, `PositionX`, `PositionY`, `PositionZ`, `RotationX`, `RotationY`, `RotationZ` |
| `[Flags] public enum BodyLocks2D` | `None`, `PositionX`, `PositionY`, `Rotation` |
| `public readonly struct BodyMotion` | `BodyMotion(BodyLocks locks, bool useGravity, float linearDamping, float angularDamping)` and an overload with `bool continuousCollision` at the end; `ContinuousCollision`; `Default` has no locks, gravity on, no damping and continuous collision off |
| `public readonly struct BodyMotion2D` | `BodyMotion2D(BodyLocks2D locks, float gravityScale, float linearDamping, float angularDamping)` and an overload with `bool continuousCollision`; `Default` has no locks, gravity scale 1, no damping and continuous collision off |
| `public readonly struct BodyDesc` | `BodyDesc(BodyKind kind, BodyShape shape, Vector3 position, Quaternion rotation, float mass)`, and constructors that take `IReadOnlyList<ColliderDesc> colliders` instead of one shape, optionally followed by `in BodyMotion motion` |
| `public readonly struct BodyDesc2D` | The same with `BodyShape2D`, `ColliderDesc2D`, `Vector2`, a `float` rotation and `BodyMotion2D` |
| `public readonly struct StaticGroup` | `NetworkScene Scene` (the instance whose world holds the group, `default` for the default world), `int Id`, `int FirstIndex`, `int Count`, `bool IsValid` (false for the default value); a group of static colliders added at runtime |
| `public readonly struct RayHit` | `RayHit(BodyHandle body, int colliderIndex, Vector3 point, Vector3 normal, float distance)`; `Body`, `ColliderIndex`, `Point`, `Normal`, `Distance`. `ColliderIndex` is the position of the hit collider in the `Colliders` of the body's description, or `-1` when the collider belongs to no body or the backend has no index |
| `public readonly struct RayHit2D` | The same with `Vector2` values |
| `public sealed class PrefabBodies` | The root body and the child bodies of a prefab on a console server; see the [console reference](../console-server/reference.md#prefabbodies) |
| `public readonly struct QueryFilter` | `QueryFilter(int layerMask, BodyHandle excludeBody, bool includeTriggers)`; `LayerMask`, `ExcludeBody`, `IncludeTriggers`; `All` and `default` consider every layer and triggers and skip no body |
| `public readonly struct ContactPointInfo` | `Vector3 Point`, `Vector3 Normal` (from the other side towards the body asked about), `float Depth` (positive when overlapping) |
| `public readonly struct ContactPointInfo2D` | `Vector2 Point`, `Vector2 Normal`, `float Depth` |
| `public abstract class PhysicsSnapshot` | Base class of a backend's snapshots |

A capsule's `HalfHeight` is half the distance between the centers of its two end spheres.

## PhysicsHistory

`public sealed class PhysicsHistory`, with the constructor `PhysicsHistory(IPhysicsSimulation world, int capacity)`, where the capacity is at least 1.

| Member | Description |
|---|---|
| `int Capacity` | Ring size |
| `void Save(uint tick)` | Saves the world for a tick |
| `bool Has(uint tick)` | Whether the tick is in the ring |
| `bool Load(uint tick)` | Restores the tick; false when absent |
| `void Clear()` | Forgets every tick |

`PhysicsHistories` keeps one `PhysicsHistory` per world: `PhysicsHistory Of(IPhysicsSimulation world, int capacity)` returns the history of a world and creates a new one when the capacity changed, and `Forget(world)` drops it.

## Physics components

`public abstract class NetworkPhysics : MonoBehaviour, IPhysicsWorlds` in `Fomoxa.Unity` is the type of the Physics field of the `NetworkManager`. Members a game uses:

| Member | Description |
|---|---|
| `PhysicsBackend Backend` | The backend the component implements |
| `bool Simulates` | Whether the manager steps physics with this component |
| `void WorldsOf(Scene scene, List<IPhysicsSimulation> worlds)` | The worlds of a scene |
| `PhysicsBody BodyOf(NetworkObject)`, `PhysicsBody2D Body2DOf(NetworkObject)` | The bodies that `NetworkObject.Body` and `Body2D` wrap |
| `IReadOnlyList<PhysicsBody> BodiesOf(NetworkObject)`, `IReadOnlyList<PhysicsBody2D> Bodies2DOf(NetworkObject)` | The bodies that `NetworkObject.Bodies` and `Bodies2D` wrap |
| `PhysicsBody BodyOf(Transform part)`, `PhysicsBody2D Body2DOf(Transform part)` | The body the backend built for that GameObject of a network object, or `default` if it has none |
| `StaticGroup AddStatic(Scene scene, IReadOnlyList<ColliderDesc> colliders)`, `AddStatic2D(Scene, IReadOnlyList<ColliderDesc2D>)` | Adds a group of static colliders to a scene |
| `StaticGroup AddStatic(GameObject root)`, `AddStatic2D(GameObject root)` | Adds the colliders under a GameObject |
| `void RemoveStatic(StaticGroup group)` | Removes a group; removing it twice does nothing |
| `PhysicsBody AddBody(Scene scene, in BodyDesc body)`, `PhysicsBody2D AddBody2D(Scene, in BodyDesc2D)` | Adds a body that no network object owns; `new NetworkBody(…)` views it with Unity types |
| `void RemoveBody(PhysicsBody body)`, `void RemoveBody2D(PhysicsBody2D body)` | Removes such a body |

The other abstract members (`Begin`, `Release`, `HistoryOf`, `PlaceProxy`, `EndProxy`, `ForgetDestroyedProxies`, `WorldsToStep`, `TrackerOf`) are called by the `NetworkManager`.

`public sealed class RigidbodyPhysics : NetworkPhysics` in `Fomoxa.Unity` runs Unity's PhysX and Box2D. Its `Backend` is `PhysicsBackend.Rigidbody`, and `Simulates` returns its Simulate Physics field. `AddStatic(GameObject)` and `AddStatic2D(GameObject)` return an empty group, because Unity's physics already has those colliders.

## Unity worlds

`UnityPhysicsWorld : IPhysicsWorld` and `UnityPhysicsWorld2D : IPhysicsWorld2D` are in `Fomoxa.Unity`.

| Member | Description |
|---|---|
| Constructor `(Scene scene)` | A world for the scene's physics scene; throws for an invalid scene |
| `PhysicsScene` | The Unity `PhysicsScene` or `PhysicsScene2D` |
| `Scenes` | The Unity scenes that use this world |
| `Register(Rigidbody)` / `Register(Rigidbody2D)` | Handle of an existing body |
| `Backend` | Always `PhysicsBackend.Rigidbody` |

`public static class BodyDescriptions` in `Fomoxa.Unity` turns Unity colliders into descriptions:

| Member | Description |
|---|---|
| `bool TryDescribe(GameObject root, out BodyDesc desc)`, `TryDescribe2D(GameObject root, out BodyDesc2D desc)` | Describes the body of a GameObject from its colliders and its `Rigidbody` or `Rigidbody2D`; false when there is no collider. Overloads also return the source colliders. |
| `StaticColliders(Scene scene, List<Collider> into)`, `StaticColliders2D(Scene, List<Collider2D>)` | The colliders of a scene that belong to no body, in a fixed order |
| `StaticColliders(GameObject root, List<Collider> into)`, `StaticColliders2D(GameObject, List<Collider2D>)` | The same under one GameObject |
| `IReadOnlyList<string> Compare(GameObject prefab, PrefabBodies bodies)` | The differences between the bodies of a prefab and the descriptions a console server registers for it, one line each; see [bodies of prefabs](../console-server/physics.md#bodies-of-prefabs) |
| `DescribeStatic(Collider collider, Transform space, List<ColliderDesc> into)`, `DescribeStatic2D(Collider2D, Transform, List<ColliderDesc2D>)` | Adds the description of a static collider, relative to `space` or to the world when `space` is null |

A collider type the descriptions cannot represent throws `NotSupportedException`.

## Backend contract

`IPhysicsWorlds` is what the tick loop needs from a physics backend: its `Backend`, `WorldsToStep(List<IPhysicsSimulation>)` and `TrackerOf(IPhysicsSimulation)`, which returns the contact tracker of a world or null. `IPhysicsScenes : IPhysicsWorlds` adds what the [console backend](../console-server/physics.md) needs: loading a scene file into the worlds of a scene instance, bodies per entity and per instance, static groups, the worlds of an entity, histories and proxies. Its `BodiesAttached(INetworkEntity entity, Vector3 position, Quaternion rotation)` runs after the root body and every child body of an entity have been added, at spawn and after a move to another instance; `RapierScenes` creates the [joints of the prefab](../rapier/joints.md#joints-of-prefabs-on-a-console-server) there. A backend can also implement `IPhysicsMotion`: `ReportsMotion(INetworkEntity)` says whether it tracks the movement of every body of an entity, and `CollectMoved(List<INetworkEntity>)` adds the entities whose bodies moved since the last call. The server calls it once per tick, after the tick callbacks, and reads the transforms of those entities only when they move. `RapierPhysics` and `RapierScenes` implement it. `IContactTracker`, `IContactSource<TContact>`, `ContactTracker<TContact>` and `ContactSet<TContact>` track contacts per tick and restore them during a replay.

`NetworkObject.Body` and `Body2D` are listed in the [NetworkObject reference](network-object.md), and the Physics field of the `NetworkManager` in [configuration](configuration.md#networkmanager).
