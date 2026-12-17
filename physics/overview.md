# Physics overview

The package can run Unity's 3D and 2D physics on the network tick. With physics simulation on, the `NetworkManager` steps physics once per tick, a client keeps the bodies it does not predict at their replicated positions, and prediction can roll physics back. Game code reaches a network object's body through the package's own types, `NetworkBody` and `NetworkBody2D`, which take and return Unity's vector types.

<figure><img src="../.gitbook/assets/diagrams/physics-stack.svg" alt="Eight levels from top to bottom. Game code, with apply, capture, restore and OnTick. The Unity-typed physics API: NetworkBody, NetworkBody2D and NetworkRayHit, in layer 2, Fomoxa.Unity. The Fomoxa physics API: PhysicsBody, PhysicsBody2D and PhysicsHistory. IPhysicsSimulation: Step, CreateSnapshot, Save and Load. IPhysicsWorld and IPhysicsWorld2D: bodies, forces and queries. These three form layer 1, in Fomoxa.Networking. The physics component, NetworkPhysics and RigidbodyPhysics, and the world implementation, UnityPhysicsWorld and UnityPhysicsWorld2D, are layer 2 as well. At the bottom is Unity with PhysicsScene and PhysicsScene2D. Layer 1 does not reference Unity, so its vectors are System.Numerics types. NetworkBody converts them for game code in Unity."><figcaption><p>How game code reaches Unity physics.</p></figcaption></figure>

Code that uses `NetworkBody` does not depend on Unity's `Rigidbody` API, so it runs unchanged under the [Rapier backend](../rapier/overview.md).

## Turning it on

The Physics field of the `NetworkManager` holds the component that runs physics for it, `RigidbodyPhysics`. A manager whose Physics field is empty adds a `RigidbodyPhysics` to its GameObject when it starts, with physics simulation off.

1. Add `RigidbodyPhysics` to the GameObject of the `NetworkManager`.
2. Check its Simulate Physics field.
3. Drag it into the Physics field of the `NetworkManager`.

Do this for the server and for every client. While at least one manager simulates physics, the package sets `Physics.simulationMode` and `Physics2D.simulationMode` to `Script`, so that Unity no longer steps physics after `FixedUpdate`, and it restores the original modes when the last such manager is destroyed.

From then on, the manager does four things each tick:

1. On a remote client, it places the proxies (described below).
2. It applies input.
3. It steps the 3D and 2D physics world of every loaded scene once, by `TimeManager.TickDelta`.
4. It queries contacts for the [contact components](contacts.md).

`FixedUpdate` still runs at Unity's fixed timestep, but physics no longer advances there, so forces and velocity changes that should be networked belong in `OnApplyInput` or a tick event.

Set the tick rate to the rate your game's physics was tuned for. A project tuned for a 0.02 s fixed timestep, for example, matches 50 ticks per second.

## One world, one owner

A world is one Unity physics scene, either the 3D `PhysicsScene` or the 2D `PhysicsScene2D` of the scenes that use it. Several scenes share one world unless they are loaded with their own local physics. A [network scene instance](../objects/scenes.md#physics-of-an-instance) loaded with `ScenePhysics.Own` has its own 3D and 2D worlds, so two rooms of the same map in one server do not collide. With `Shared`, the default, the instance joins the default world.

Each world has one simulation state and is stepped by exactly one `NetworkManager`, exactly once per tick. The first manager that steps a world owns it, and any other manager in the same process leaves it alone, so a server manager and a client manager in one process never step the same physics twice.

## Predicted and interpolated bodies in one world

<figure><img src="../.gitbook/assets/diagrams/body-roles.svg" alt="The physics world on client A holds A's own player, which is simulated, and the body of B, another player, which is kinematic and placed at its NetworkTransform position. A collides with B where client A shows it. Predicted bodies are the objects client A owns and predicts: simulated, saved every tick and rolled back on corrections. Proxies are every other networked body: kinematic, placed before each step and excluded from snapshots."><figcaption><p>Proxies let a predicted body collide with other objects where the client shows them.</p></figcaption></figure>

On a remote client, a networked object's body plays one of two roles:

| Role | Objects | What the client does |
|---|---|---|
| Predicted | Objects the client owns and predicts | Simulates the body; rolls it back on corrections |
| Proxy | Every other networked object with a body | Makes the body kinematic and places it at its `NetworkTransform` position before each step |

Proxies let predicted bodies collide with other players' objects at the positions the client shows. When an object stops being a proxy, for example because the client becomes its owner, its original body settings come back. The server and the host simulate every body normally.

## Bodies

`NetworkObject.Body` returns a `NetworkBody` for the object's `Rigidbody`, and `NetworkObject.Body2D` a `NetworkBody2D` for its `Rigidbody2D`. The body component must be on the same GameObject as the `NetworkObject`. [NetworkBody](physics-body.md) describes both types, and [physics queries](queries.md) covers rays, shape casts, overlaps and contact points.

## Several bodies

A ragdoll or a vehicle with wheels has a `Rigidbody` on several GameObjects under one `NetworkObject`. `NetworkObject.Bodies` and `Bodies2D` list all of them:

- every `Rigidbody` (or `Rigidbody2D`) under the GameObject of the `NetworkObject` whose GameObjects up to it are active, in hierarchy order, so the body on the root comes first. A `Rigidbody2D` with Simulated turned off is left out, and so are the colliders attached to it, as in Box2D. A ragdoll whose bones stay off until the character dies therefore adds no bodies;
- the list is fixed the first time the physics component needs it, such as the first read of `Bodies` or the first time a client places the object's proxies. Adding or removing a `Rigidbody`, activating a GameObject or turning Simulated on later does not change it until the object spawns again;
- the list is empty before the object spawns or without a physics component.

The bodies of children follow these rules on a remote client:

| GameObject of the body | What the client does |
|---|---|
| Has a `NetworkTransform` | The server sends its pose. The body is a proxy like the root body, placed at the replicated pose before each step |
| Has no `NetworkTransform` | The client simulates the body itself, for example a ragdoll limb that follows the replicated root through its joints |

A `NetworkTransform` on a child with a body syncs that body's pose. Under the Rapier backend, the server reads it only when the body moved, as it does for the root body.

A console server has no GameObjects, so it gets the bodies of a scene object from the scene file and the bodies of a prefab from its registration, in the same order; see [several bodies](../console-server/physics.md#several-bodies).

## Geometry and bodies added at runtime

A level built at runtime can hand its geometry to the physics component. `NetworkPhysics.AddStatic(Scene, IReadOnlyList<ColliderDesc>)` and `AddStatic2D` add a group of static colliders to a scene, `AddStatic(GameObject)` and `AddStatic2D(GameObject)` add the colliders under a GameObject, and `RemoveStatic` removes a group again. `AddBody` and `AddBody2D` add a body that belongs to no network object, such as a platform that every peer moves the same way from the tick number, and `RemoveBody` and `RemoveBody2D` remove it. `BodyDescriptions.TryDescribe` and `TryDescribe2D` build a `BodyDesc` or `BodyDesc2D` from a GameObject's colliders and `Rigidbody` or `Rigidbody2D`.

With `RigidbodyPhysics`, a static group is a hidden GameObject in the scene with one child per collider. `AddStatic(GameObject)` returns an empty group, because Unity's physics already has the colliders of that GameObject. A dynamic body added with `AddBody` is saved and restored with its world, while a kinematic one is not.

## Physics backend

The server tells each client which physics backend it uses, and a client with a different backend stops with `StopReason.PhysicsBackendMismatch` and does not reconnect. Give the server and the clients the same physics component.

## Without physics simulation

With Simulate Physics off, Unity steps physics on its own fixed timestep, independently of ticks. The server's bodies still move and `NetworkTransform` still replicates them, but a client's copies of dynamic bodies keep simulating on their own between updates. There are no proxies, and prediction cannot roll physics back.

## Limitations

Unity physics is not deterministic across machines, and a saved state does not include contact data, so rollback is approximate, as [rollback with physics](../prediction/rollback.md) explains. Joints, character controllers and wheel colliders are not saved or restored. The [Rapier backend](../rapier/overview.md) saves the whole world, joints included.

The [NetworkBody](physics-body.md) and [contact events](contacts.md) pages cover what game code uses, and [physics architecture](architecture.md) describes the interfaces underneath.
