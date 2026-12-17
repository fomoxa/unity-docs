# Physics architecture

This page describes the physics interfaces in layer 1 and the Unity physics component in layer 2. Game code normally only needs [`NetworkBody`](physics-body.md), so read on if you want to understand how rollback works or to use the interfaces directly.

## Layers

<figure><img src="../.gitbook/assets/diagrams/physics-stack.svg" alt="Eight levels from top to bottom. Game code, with apply, capture, restore and OnTick. The Unity-typed physics API: NetworkBody, NetworkBody2D and NetworkRayHit, in layer 2, Fomoxa.Unity. The Fomoxa physics API: PhysicsBody, PhysicsBody2D and PhysicsHistory. IPhysicsSimulation: Step, CreateSnapshot, Save and Load. IPhysicsWorld and IPhysicsWorld2D: bodies, forces and queries. These three form layer 1, in Fomoxa.Networking. The physics component, NetworkPhysics and RigidbodyPhysics, and the world implementation, UnityPhysicsWorld and UnityPhysicsWorld2D, are layer 2 as well. At the bottom is Unity with PhysicsScene and PhysicsScene2D. Layer 1 does not reference Unity, so its vectors are System.Numerics types. NetworkBody converts them for game code in Unity."><figcaption><p>The physics layers and the assemblies they live in.</p></figcaption></figure>

Layer 1 does not reference Unity, so its vectors are `System.Numerics` types, and the Unity worlds map them to Unity's physics. Layer 2 puts Unity types on top for game code: `NetworkBody`, `NetworkBody2D` and their states, `NetworkRayHit` and `NetworkRayHit2D`, `NetworkShapes`, and the query extension methods in `NetworkPhysicsQueries`. They convert each value and call layer 1.

## The rule of a world

<figure><img src="../.gitbook/assets/diagrams/world-rule.svg" alt="One world, which is one PhysicsScene, has one state that is saved and loaded whole, one owner that is the first manager to step it, and one Step per tick, with more only during a replay. Rollback therefore works per world and per group of worlds, never per object."><figcaption><p>The rule every physics backend follows.</p></figcaption></figure>

A world is one simulation state of the physics engine. With `RigidbodyPhysics` that is one `PhysicsScene` or one `PhysicsScene2D`, shared by every Unity scene that uses it. One `NetworkManager` owns the stepping of a world, and no other manager in the process steps it.

Only the physics mode of a load decides which world a scene's bodies join. A network scene instance loaded with `ScenePhysics.Own` gets `LocalPhysicsMode.Physics3D | LocalPhysicsMode.Physics2D` and so its own worlds; every other scene joins the default worlds. Observer rules and groups only filter which peers receive an object, and objects that sit in one world collide whatever group they are in. When Simulate Physics is off, Unity steps the default worlds and the `NetworkManager` steps the worlds of the `Own` instances it loaded, as [network scenes](../objects/scenes.md#physics-of-an-instance) describes.

The owner steps the world once per tick. A replay steps it again, but only after loading an earlier state. Rollback therefore works per world and per group of worlds, never per object, as described under [rollback groups](../prediction/rollback.md#rollback-groups).

## IPhysicsSimulation

`IPhysicsSimulation` is the part of a world that the tick loop and rollback need:

| Member | Meaning |
|---|---|
| `Backend` | The `PhysicsBackend` of the world |
| `Step(float seconds)` | Advances the world by one step |
| `CreateSnapshot()` | Creates an empty snapshot object for this backend |
| `Save(PhysicsSnapshot into)` | Writes the current state into a snapshot |
| `Load(PhysicsSnapshot from)` | Restores a saved state |

A snapshot does not know which tick it belongs to; `PhysicsHistory` keeps track of that.

## IPhysicsWorld and IPhysicsWorld2D

Both interfaces extend `IPhysicsSimulation`. They are separate because their states differ: a 3D rotation is a quaternion, while a 2D rotation is an angle.

| Member | 3D | 2D |
|---|---|---|
| Create a body | `CreateBody(in BodyDesc)` | `CreateBody(in BodyDesc2D)` |
| Remove, test | `RemoveBody(BodyHandle)`, `Contains(BodyHandle)` | same |
| Read | `GetBody` returns `BodyState`, `GetKind`, `GetMass` | `GetBody` returns `BodyState2D`, `GetKind`, `GetMass` |
| Write | `SetBody(BodyHandle, in BodyState)`, `SetKind(BodyHandle, BodyKind)` | `SetBody(BodyHandle, in BodyState2D)`, `SetKind(BodyHandle, BodyKind)` |
| Exclude from snapshots | `SetRewindable(BodyHandle, bool)` | same |
| Forces | `AddForce`, `AddImpulse`, `AddTorque`, `AddTorqueImpulse`, `AddForceAtPoint`, `AddImpulseAtPoint` with `Vector3` | with `Vector2`, and a `float` torque |
| Queries | `Raycast`, `ShapeCast` and `Overlap` with a `QueryFilter` | same, with `RayHit2D` |
| Contact points | `GetContactPoints(body, other, filter, List<ContactPointInfo>)` | with `ContactPointInfo2D` |

The interfaces use a small set of data types. `BodyHandle` is an opaque id whose `IsValid` is false for the default value. `BodyKind` is one of `Dynamic`, `Kinematic` and `Static`. The shapes are `BodyShape` (`Box`, `Sphere`, `Capsule`, `ConvexHull`, `TriangleMesh`) and `BodyShape2D` (`Box`, `Circle`, `Capsule`, `ConvexPolygon`, `Polyline`). A `ColliderDesc` or `ColliderDesc2D` places a shape with a `ColliderMaterial`, a layer and a trigger flag, and `BodyDesc` and `BodyDesc2D` describe a new body by kind, colliders, position, rotation, mass and a `BodyMotion` or `BodyMotion2D` (axis locks, gravity, damping, continuous collision). The remaining types are `BodyState` and `BodyState2D`, `RayHit` and `RayHit2D` (with the index of the hit collider in its body), `QueryFilter`, and `ContactPointInfo` and `ContactPointInfo2D`. [Physics queries](queries.md) describes the rules every backend follows for queries and contact points. The [physics API reference](../reference/physics.md) lists their members.

`PhysicsBody` and `PhysicsBody2D` wrap a world and a handle, so code does not have to deal with handles. `NetworkBody` and `NetworkBody2D` wrap them again with Unity types, and their `Core` property returns the layer 1 body.

## PhysicsHistory

`PhysicsHistory(world, capacity)` keeps snapshots of one world in a ring of `capacity` ticks:

| Member | Meaning |
|---|---|
| `Save(uint tick)` | Saves the world's current state for a tick, reusing the slot's snapshot |
| `Has(uint tick)` | The tick is still in the ring |
| `Load(uint tick)` | Restores the tick; returns false when it is not in the ring |
| `Clear()` | Forgets every tick |
| `Capacity` | The ring size |

The client keeps one history per predicted world, with Prediction History as its capacity.

## NetworkPhysics

`NetworkPhysics` is the abstract component that the Physics field of a `NetworkManager` holds, and `RigidbodyPhysics` is the one the package provides. The manager asks it which worlds to step, which worlds an object belongs to, for the body of a `NetworkObject` and for the history of a world. `WorldsOf(Scene, List<IPhysicsSimulation>)` returns the worlds of a scene, and the `AddStatic` and `AddBody` members described in the [physics overview](overview.md#geometry-and-bodies-added-at-runtime) add geometry and bodies at runtime.

## The Unity worlds

`UnityPhysicsWorld` and `UnityPhysicsWorld2D` implement the interfaces on a Unity physics scene. `RigidbodyPhysics` creates them for the scenes it steps, and you can also construct one yourself from a `Scene` to use the interfaces outside the network loop, for example in tests.

| Behavior | 3D | 2D |
|---|---|---|
| `Step` | `PhysicsScene.Simulate(seconds)` | `PhysicsScene2D.Simulate(seconds)` |
| Snapshot contents | Every dynamic `Rigidbody` that is not excluded: position, rotation, velocity, angular velocity, sleep | Same for `Rigidbody2D` |
| `Register(rigidbody)` | Returns the handle of an existing `Rigidbody` | Same for `Rigidbody2D` |
| `CreateBody` | Creates a GameObject named `FomoxaBody` with its colliders and a `Rigidbody` in the world's first loaded scene, and applies the body's motion settings; `Static` creates a kinematic body | Creates `FomoxaBody2D` with its colliders and a `Rigidbody2D`; `Static` creates a kinematic body |
| Units | Angular velocity in radians per second | Rotation in radians, angular velocity in radians per second |

Contact data is not part of a snapshot, which makes a replay an approximation. Proxies are excluded from snapshots with `SetRewindable(handle, false)`.

For how the package uses these interfaces, see the [physics overview](overview.md). The [physics API reference](../reference/physics.md) lists every member, and [architecture](../concepts/architecture.md) describes the layers as a whole.
