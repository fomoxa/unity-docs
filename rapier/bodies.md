# Bodies and colliders

`RapierPhysics` builds a Rapier body for a network object the first time something asks for it: the manager when it steps the world, or game code through `NetworkObject.Body` or `Body2D`. Static geometry comes from the scene file of the network scene. This page lists how Unity components map to Rapier and how game code reaches the worlds.

## Bodies of network objects

The body of a network object is described from the colliders under its GameObject that belong to its own `Rigidbody` or `Rigidbody2D`, with `BodyDescriptions.TryDescribe` and `TryDescribe2D`. The description keeps:

- the kind: dynamic, kinematic when `isKinematic` is set or the `Rigidbody2D` body type is `Kinematic`, and static for a static `Rigidbody2D` or when there is no `Rigidbody`;
- the mass, the axis constraints, gravity (`useGravity` in 3D, `gravityScale` in 2D), the linear and angular damping and [continuous collision](../physics/physics-body.md#continuous-collision) from Collision Detection;
- every enabled collider with its shape, position and rotation relative to the body, its physics material, its layer and its trigger flag.

The body is created in the Rapier world of the object's network scene. The `Rigidbody` is then switched to kinematic and the `Rigidbody2D` body type to `Kinematic`, so Unity's physics no longer moves the object. After every tick, Rapier writes each body's position and rotation back to the object's `Transform`; a 2D body keeps the `Transform`'s Z. When the object despawns, the body is removed and the original `Rigidbody` settings come back.

A collider that the backend cannot represent logs its exception against the object, and the object then has no Rapier body. A `CharacterController` is one of them; use the [character controller](character-controller.md) of the backend with a kinematic body instead.

## Several bodies

Every `Rigidbody` and `Rigidbody2D` under the `NetworkObject` whose GameObjects are active, except a `Rigidbody2D` with Simulated turned off, becomes a Rapier body of its own, described from the colliders that belong to it, as listed under [several bodies](../physics/overview.md#several-bodies). The bodies are created together when the object is first needed, in hierarchy order, and the joint components between them become [Rapier joints](joints.md). After every tick, each body writes its pose back to the `Transform` of its own GameObject.

On a remote client, a child body whose GameObject has a `NetworkTransform` is placed at the replicated pose as a proxy, and the server reads that `NetworkTransform` only when the body moved. A child body without one is simulated by the client.

The scene file carries the child bodies of scene objects, and a prefab registered on a [console server](../console-server/physics.md#several-bodies) declares its child bodies, so the console builds the same bodies for both.

## Supported colliders

| 3D | 2D |
|---|---|
| `BoxCollider`, `SphereCollider`, `CapsuleCollider` | `BoxCollider2D`, `CircleCollider2D`, `CapsuleCollider2D` |
| Convex `MeshCollider`, on any body | `PolygonCollider2D`; a concave one on a moving body is split into convex pieces |
| Non-convex `MeshCollider` and `TerrainCollider`, static geometry only | `EdgeCollider2D`, static geometry only |

A `BoxCollider2D` with auto tiling on a sliced or tiled `SpriteRenderer` is described by the shapes Unity built for it. Meshes used by a body that is created at runtime must have Read/Write enabled.

Friction, bounciness and their combine modes come from the physics material. The layer collision matrices of the project apply as in Unity; the scene file carries them for each scene. Trigger colliders become Rapier sensors, which report what overlaps them and do not push anything.

## Static geometry

When a network scene loads, `RapierPhysics` reads its scene file and adds the scene's static colliders to the scene's worlds, in the order the file lists them. A static collider is an enabled collider on an active GameObject that belongs to no `Rigidbody` or `Rigidbody2D` and to no `NetworkObject`. A collider with its own `Rigidbody` but no `NetworkObject`, such as a moving saw, is not in the file, and neither is geometry that you create at runtime. Add them with the members of `NetworkPhysics`:

| Member | Adds |
|---|---|
| `AddStatic(Scene, IReadOnlyList<ColliderDesc>)`, `AddStatic2D(Scene, IReadOnlyList<ColliderDesc2D>)` | A group of collider descriptions to the worlds of a network scene |
| `AddStatic(GameObject)`, `AddStatic2D(GameObject)` | The static colliders under a GameObject; the contact components on those colliders then report Rapier contacts, and the 2D [effectors](effectors.md) on them act on what they touch |
| `AddBody(Scene, in BodyDesc)`, `AddBody2D(Scene, in BodyDesc2D)` | A body that no network object owns, such as a platform that every peer moves the same way from the tick number |

`RemoveStatic`, `RemoveBody` and `RemoveBody2D` take the result back out. Static groups and unowned bodies are part of the world, so a snapshot saves them and a replay restores them.

## Reading the worlds

`RapierPhysics.Scenes` returns the `RapierScenes` that holds the worlds, or null before the `NetworkManager` has run its `Awake`. `WorldOf(scene)` and `WorldOf2D(scene)` take a `NetworkScene` and return the `RapierWorld` or `RapierWorld2D` of that instance, or of the default world for `default`. Get the instance of a Unity scene with `TryGetNetworkScene`, described in [server events and queries](../objects/scenes.md#server-events-and-queries). The worlds implement `IPhysicsWorld` and `IPhysicsWorld2D` and add a few members of their own:

| Member | Description |
|---|---|
| `void Touching(RapierCollider collider, List<RapierCollider> into)` | Adds every collider that touches or overlaps `collider` after the last step |
| `void SetKind(BodyHandle body, BodyKind kind)` | Changes a body between dynamic, kinematic and static |
| `CreateJoint`, `SetJoint`, `RemoveJoint`, `IsBroken`, `CollectBrokenJoints` | [Joints](joints.md#joints-from-code) |
| `MoveCharacter` | The [character controller](character-controller.md) |
| `AddEffector`, `SetEffector`, `RemoveEffector` (2D) | [Effectors](effectors.md#effectors-from-code) |
| `ulong StateHash` | A hash of the bodies of the world, for comparing two runs |

A `RapierCollider` names one collider of a world. `RapierCollider.OfBody(handle, index)` is the collider at `index` in the body's description, and `RapierCollider.Static(index)` is a static collider, numbered by the scene files and static groups of the world in the order they were added (`StaticGroup.FirstIndex`). An instance's world starts with its scene file; the default world takes the file of each open scene outside network scenes as that scene opens. `IsStatic` tells the two apart.

The overloads of `BodyDescriptions.TryDescribe` and `TryDescribe2D` that take a list return the source collider of each description, so the position of a Unity collider in that list is its index in the body, the same index that `ColliderIndex` of a [query hit](../physics/queries.md#raycast-and-shapecast) gives:

```csharp
using System.Collections.Generic;
using Fomoxa.Networking;
using Fomoxa.Networking.Rapier;
using Fomoxa.Unity;
using Fomoxa.Unity.Rapier;
using UnityEngine;

public sealed class FootSensor : NetworkBehaviour
{
    [SerializeField] private Collider2D foot;

    private readonly List<Collider2D> sources = new List<Collider2D>();
    private readonly List<RapierCollider> touching = new List<RapierCollider>();

    public bool Grounded(RapierPhysics rapier, NetworkScene instance)
    {
        NetworkBody2D body = NetworkObject.Body2D;
        if (!body.IsValid || !BodyDescriptions.TryDescribe2D(gameObject, out _, sources))
        {
            return false;
        }

        touching.Clear();
        rapier.Scenes.WorldOf2D(instance).Touching(RapierCollider.OfBody(body.Handle, sources.IndexOf(foot)), touching);
        return touching.Count > 0;
    }
}
```

`instance` is the scene instance that holds the object. Get it with `TryGetNetworkScene(gameObject.scene, out NetworkScene instance)` on `ServerManager.Scenes` on the server and on `ClientManager.Scenes` on a client, and use `default` when neither has one, which is the case for a scene that Unity opens at startup. Contact sets read this way are part of the simulation, so they are the same on the server and the predicting client, and the same again in a replay. The [Red Runner example](../examples/redrunner/rapier-and-console/step-10-rapier-backend.md) decides grounding and deaths this way.

[Contact events](contacts.md) describes the event components, and the [physics API reference](../reference/physics.md) lists the description types.
