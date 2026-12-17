# Physics

A console server has no Unity physics. It simulates physics with the [Rapier backend](../rapier/overview.md): `RapierScenes` on the server, `RapierPhysics` on the Unity clients, so both sides run the same Rapier worlds from the same scene files and the same body descriptions. A project that has a console server therefore uses Rapier on its clients too.

Shared classes reach the bodies and worlds through the server API: `NetworkObject.PhysicsBody2D`, `PhysicsWorld2D`, the contact components and the queries of `IPhysicsWorld2D`, and their 3D forms. The same code then runs against `RapierPhysics` in Unity and `RapierScenes` on the console.

## Adding Rapier to the project

Set the property `FomoxaRapier` to the folder of the `com.fomoxa.networking.rapier` package before the `Import` of the props file:

```xml
<PropertyGroup>
  <Rapier Condition="'$(Rapier)' == ''">$(Game)/../networking-rapier/com.fomoxa.networking.rapier</Rapier>
  <FomoxaRapier>$([MSBuild]::NormalizeDirectory('$(MSBuildProjectDirectory)', '$(Rapier)'))</FomoxaRapier>
</PropertyGroup>

<Import Project="$(Core)/Standalone~/Fomoxa.Networking.Console.props" />
```

Here `$(Rapier)` is a clone of [networking-rapier](https://github.com/fomoxa/networking-rapier) next to the other folders, checked out at the version the Unity project uses. With `FomoxaRapier` set, the props file builds the assembly `Fomoxa.Networking.Rapier` from `Runtime/Rapier` of that package and copies the native library next to the executable. It picks the library of the runtime identifier you publish for, or of the machine that builds: Windows x64 and arm64, Linux x64 and arm64, or macOS.

## Creating the physics

```csharp
ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
using (var physics = new RapierScenes(new Vector3(0f, -9.81f, 0f)))
{
    options.Registry = new FomoxaRegistry();
    FomoxaAdapters.RegisterAll(options.Registry);
    options.Settings = new NetworkSettings { TickRate = 50, PhysicsBackend = PhysicsBackend.Rapier };
    options.Physics = physics;
    options.BootScenes = new[] { FomoxaScenes.PlayId };
    var runner = new ServerRunner(options);
    NetworkManager manager = runner.NetworkManager;
    manager.Prefabs.Register(FomoxaPrefabs.RunnerId, FomoxaPrefabs.RunnerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Runner() },
        new PrefabOptions { Bodies = RunnerBody.Bodies });
    return runner.Run();
}
```

`RapierScenes` is in the namespace `Fomoxa.Networking.Rapier`. Use the gravity of the clients' `RapierPhysics`. `NetworkSettings.PhysicsBackend` must be `Rapier`, because the server tells each client its backend and a client with `RapierPhysics` stops with `PhysicsBackendMismatch` otherwise. `ServerRunner` does not own the physics: dispose the `RapierScenes` after `Run` returns, as the `using` block does, to free the native worlds.

`RapierScenes` keeps one world per scene instance and dimension. When the server loads a network scene instance, the scene file of its scene adds its static colliders, its layer collision matrices and the [2D effectors](../rapier/effectors.md) of its static colliders to the worlds of that instance, so two rooms of one map get two worlds, and unloading the instance disposes them. Boot scenes and objects outside network scenes use the default worlds, which play the part of Unity's default physics world: the files of all boot scenes add their geometry to them. The layer collision matrices come from the project settings, so every scene file of one build carries the same ones.

## Bodies of prefabs

In Unity a prefab's body comes from its `Rigidbody2D` or `Rigidbody` and colliders. On the console the prefab registration gives it in `PrefabOptions.Bodies`, a `PrefabBodies` that holds a `BodyDesc2D` or `BodyDesc` for the root body and the [child bodies](#several-bodies) of the prefab. Keep the descriptions in a shared static class, so that the console registration and a Unity test use the same value:

```csharp
using System.Numerics;
using Fomoxa.Networking.Simulation;

namespace MyGame.Network
{
    public static class RunnerBody
    {
        public const int PlayerLayer = 8;

        public static readonly BodyDesc2D Description = new BodyDesc2D(
            BodyKind.Dynamic,
            new[] { new ColliderDesc2D(BodyShape2D.Capsule(0.3f, 0.4f), Vector2.Zero, 0f, ColliderMaterial.Default, PlayerLayer, false) },
            Vector2.Zero,
            0f,
            1f,
            new BodyMotion2D(BodyLocks2D.Rotation, 1f, 0f, 0f));

        public static readonly PrefabBodies Bodies = new PrefabBodies(body2D: Description);
    }
}
```

`new PrefabBodies(body2D, body, childBodies2D, childBodies)` takes every part as an optional parameter; a `null` root body means that the prefab has no root body of that dimension. The position and rotation of a root body description are not used.

When the object spawns, the console adds the body at the object's pose to the worlds of the object's scene instance, or to the default worlds. `NetworkObject.PhysicsBody2D` then returns the body, and `Position` and `Rotation` read and write it, so `NetworkTransform` and your code see the simulated pose. Despawning removes the body. `ServerManager.MoveToScene` moves the body to the worlds of the new instance with its position, rotation, velocity, angular velocity, kind and `Enabled` flag.

The description has to match the prefab, or the server and a predicting client simulate different bodies. Nothing checks this at spawn. `BodyDescriptions.Compare(prefab, bodies)` in the namespace `Fomoxa.Unity` lists the differences, so an EditMode test in the Unity project can check it:

```csharp
using System.Collections.Generic;
using Fomoxa.Unity;
using MyGame.Network;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

public sealed class RunnerBodyTest
{
    [Test]
    public void TheConsoleBodyMatchesThePrefab()
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prefabs/Runner.prefab");
        IReadOnlyList<string> differences = BodyDescriptions.Compare(prefab, RunnerBody.Bodies);
        Assert.That(differences, Is.Empty, string.Join("\n", differences));
    }
}
```

`Compare` compares the kind, mass, motion and every collider in order: shape, position, rotation, material, layer and trigger flag. It does not compare the position and rotation of the root body. It then compares the number of child bodies of each dimension, and each child body with the same index: its position and rotation relative to the root, and the same fields as the root body. Numbers match when they differ by at most `1e-5 × max(1, |a|, |b|)`. Each line of the result names one difference as `<path>: prefab <value>, description <value>`, where the path of a child body starts with `ChildBodies2D[i]` or `ChildBodies[i]` and the name of its GameObject.

Layers are numbers from 0 to 31 that your code declares, such as `PlayerLayer` above; the server API has no layer names. In Unity, `Compare` checks them against the layers of the prefab's colliders.

## Several bodies

A Unity prefab or scene object with a `Rigidbody` on several GameObjects has [several bodies](../physics/overview.md#several-bodies). On the console, a scene object gets them from the scene file, which carries the child bodies that the Editor wrote from the `Rigidbody` components under each scene object. A prefab declares them in the `childBodies2D` and `childBodies` lists of its `PrefabBodies`. In both cases the console creates the child bodies with the root body, and `NetworkObject.PhysicsBodies2D` and `PhysicsBodies` list the root body first, if there is one, followed by the children.

The child bodies of a prefab follow the order that Unity uses: every `Rigidbody` or simulated `Rigidbody2D` under the prefab other than the root, on an active GameObject, that belongs to the prefab's own `NetworkObject` and not to a nested one, in hierarchy order. The position and rotation of each description are relative to the root, without scale. `BodyDescriptions.Compare` checks the order and the poses.

A behaviour whose GameObject carries a child body works with that body: a `NetworkTransform` there sends the pose of the child body relative to the object, and a contact component there watches it. A scene object gets this placement from the scene file. In the behaviour list of a prefab, place the behaviour with `OnBody`, which returns the behaviour itself. A lantern on a kinematic hook, with its 2D lamp as a child body:

```csharp
using System.Numerics;
using Fomoxa.Networking;
using Fomoxa.Networking.Simulation;

var lanternBodies = new PrefabBodies(
    body2D: new BodyDesc2D(BodyKind.Kinematic, BodyShape2D.Box(new Vector2(0.4f, 0.1f)), Vector2.Zero, 0f, 1f),
    childBodies2D: new[] { new BodyDesc2D(BodyKind.Dynamic, BodyShape2D.Circle(0.25f), new Vector2(0f, -1f), 0f, 2f) });

manager.Prefabs.Register(FomoxaPrefabs.LanternId, FomoxaPrefabs.LanternFingerprint,
    () => new NetworkBehaviour[] { new NetworkTransform(), new NetworkTransform().OnBody(ChildBody.Of2D(0)) },
    new PrefabOptions { Bodies = lanternBodies });
```

`ChildBody.Of2D(index)` and `ChildBody.Of(index)` name a child body by its index in `ChildBodies2D` or `ChildBodies`. Creating an instance throws an `InvalidOperationException` when a behaviour names a child body that the prefab does not have, and when a behaviour registered with `RegisterSceneBehaviour` calls `OnBody`, because the scene file places the behaviours of scene objects. A `NetworkTransform` on a child body must keep `syncScale` off, which is its default on the console, because a body has no scale.

The [joints](../rapier/joints.md#joints-of-prefabs-on-a-console-server) between the bodies of a prefab are declared to `RapierScenes` with `SetPrefabJoints`.

## Contacts

`NetworkTrigger2D`, `NetworkCollision2D`, `NetworkTrigger` and `NetworkCollision` report the contacts of a body. They are `NetworkBehaviour` components: put them on the prefab in Unity and in the behaviour list of the console registration, at the same index. On the console they watch the body of their object, or the child body of their GameObject on a scene object. The trigger components report the trigger colliders of that body, the collision components the other colliders.

```csharp
using Fomoxa.Networking;

namespace MyGame.Network
{
    public sealed partial class Spike : NetworkBehaviour
    {
        private NetworkTrigger2D trigger;

        public override void OnStartServer()
        {
            trigger = GetBehaviour<NetworkTrigger2D>();
            trigger.OnContactEnter += Touched;
        }

        public override void OnStopServer()
        {
            trigger.OnContactEnter -= Touched;
        }

        private void Touched(NetworkContact contact)
        {
            if (contact.Object != null && contact.Object.TryGetBehaviour(out Runner runner))
            {
                runner.Die();
            }
        }
    }
}
```

`OnContactEnter` runs when another body starts touching the watched colliders, and `OnContactExit` when it touches none of them any more. `NetworkContact.Body` is the other body, and `NetworkContact.Object` is the network object that owns it, or `null` for a static collider of the level. The collision components also return the contact points with `GetContactPoints(contact, list)`. The console reports contacts from `OnStartServer` to `OnStopServer`. [Contacts](../physics/contacts.md) describes the Unity side of these components.

## Queries, switches and level geometry

`NetworkObject.PhysicsWorld2D` and `PhysicsWorld` return the worlds of the object's scene instance, or `null` without a physics backend. The [queries](../physics/queries.md) of these worlds take a `QueryFilter` with a layer mask built from your layer numbers:

```csharp
IPhysicsWorld2D world = NetworkObject.PhysicsWorld2D;
var filter = new QueryFilter(1 << RunnerBody.PlayerLayer, NetworkObject.PhysicsBody2D.Handle, false);
if (world.Raycast(FomoxaMath.XY(NetworkObject.Position), Vector2.UnitX, 5f, filter, out RayHit2D hit)
    && NetworkManager.TryGetObject(world, hit.Body, out NetworkObject other))
{
    Log.Info($"object {other.ObjectId} is {hit.Distance} ahead");
}
```

`NetworkManager.TryGetObject` finds the network object of a body. It returns `false` for a static body of the level and for a body of a world that does not belong to this manager. `hit.ColliderIndex` is the position of the hit collider in the `Colliders` of the body's description, so a body with a head and a torso collider can tell the two apart. A static collider of the level has no body, and its index is `-1`.

The worlds also replace a few `Rigidbody2D` and `Collider2D` members:

| Unity | Server API |
|---|---|
| `Rigidbody2D.simulated`, `Collider2D.enabled` | `PhysicsBody2D.Enabled`, or `world.SetEnabled(body, enabled)`. A disabled body does not move, collide or appear in queries |
| `Physics2D.IgnoreCollision` | `world.SetCollisionIgnored(a, b, ignored)`, for a pair of bodies |
| `Collider2D.bounds` | `world.GetBounds(body)`, the box around every collider of the body |
| `Rigidbody2D.bodyType` | `world.SetKind(body, kind)` |
| `Rigidbody2D.MovePosition` on a kinematic body | `PhysicsBody2D.Velocity = (target - PhysicsBody2D.Position) / (float)TimeManager.TickDelta` |

Level geometry that the game builds at run time, such as a generated level, goes through `RapierScenes`: `AddStatic2D(scene, colliders)`, `AddBody2D(scene, body)` and their 3D forms, with `default(NetworkScene)` for the default worlds. Shared code cannot see the `RapierScenes` of `Main`, so give it an interface that the console implements with `RapierScenes` and Unity with `RapierPhysics`, as the [Red Runner example](../examples/redrunner/README.md) does with its level. Build runtime geometry in the same order on the server and on the clients.

## Lag compensation

Set `LagCompensated` in `PrefabOptions` for the prefabs that a shot can hit. `ServerManager.Rewind` then moves their bodies back as described in [lag compensation](../physics/lag-compensation.md); on the console those bodies are the hitboxes.
