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
        new PrefabOptions { Body2D = RunnerBody.Description });
    return runner.Run();
}
```

`RapierScenes` is in the namespace `Fomoxa.Networking.Rapier`. Use the gravity of the clients' `RapierPhysics`. `NetworkSettings.PhysicsBackend` must be `Rapier`, because the server tells each client its backend and a client with `RapierPhysics` stops with `PhysicsBackendMismatch` otherwise. `ServerRunner` does not own the physics: dispose the `RapierScenes` after `Run` returns, as the `using` block does, to free the native worlds.

`RapierScenes` keeps one world per scene instance and dimension. When the server loads a network scene instance, the scene file of its scene adds its static colliders, its layer collision matrices and the [2D effectors](../rapier/effectors.md) of its static colliders to the worlds of that instance, so two rooms of one map get two worlds, and unloading the instance disposes them. Boot scenes and objects outside network scenes use the default worlds, which play the part of Unity's default physics world: the files of all boot scenes add their geometry to them. The layer collision matrices come from the project settings, so every scene file of one build carries the same ones.

## Bodies of prefabs

In Unity a prefab's body comes from its `Rigidbody2D` or `Rigidbody` and colliders. On the console the prefab registration gives it, as a `BodyDesc2D` or `BodyDesc` in `PrefabOptions`. Keep the description in a shared static class, so that the console registration and a Unity test use the same value:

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
    }
}
```

When the object spawns, the console adds the body at the object's pose to the worlds of the object's scene instance, or to the default worlds. `NetworkObject.PhysicsBody2D` then returns the body, and `Position` and `Rotation` read and write it, so `NetworkTransform` and your code see the simulated pose. Despawning removes the body. `ServerManager.MoveToScene` moves the body to the worlds of the new instance with its position, rotation, velocity, angular velocity, kind and `Enabled` flag.

The description has to match the prefab, or the server and a predicting client simulate different bodies. Nothing checks this at spawn. `BodyDescriptions.Compare(prefab, body2D, body)` in the namespace `Fomoxa.Unity` lists the differences, so an EditMode test in the Unity project can check it:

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
        IReadOnlyList<string> differences = BodyDescriptions.Compare(prefab, RunnerBody.Description, null);
        Assert.That(differences, Is.Empty, string.Join("\n", differences));
    }
}
```

`Compare` compares the kind, mass, motion and every collider in order: shape, position, rotation, material, layer and trigger flag. It does not compare the position and rotation of the body itself. Numbers match when they differ by at most `1e-5 × max(1, |a|, |b|)`. A `null` description means that the prefab has no body of that dimension. Each line of the result names one difference as `<path>: prefab <value>, description <value>`.

Layers are numbers from 0 to 31 that your code declares, such as `PlayerLayer` above; the server API has no layer names. In Unity, `Compare` checks them against the layers of the prefab's colliders.

## Several bodies

A Unity prefab or scene object with a `Rigidbody` on several GameObjects has [several bodies](../physics/overview.md#several-bodies). On the console only scene objects can have them: the scene file carries the child bodies that the Editor wrote from the `Rigidbody` components under each scene object, and the console creates them with the root body. `NetworkObject.PhysicsBodies2D` and `PhysicsBodies` list the root body first, if there is one, followed by the children in hierarchy order.

A behaviour of a scene object whose GameObject carries a child body works with that body: a `NetworkTransform` there sends the pose of the child body relative to the object, and a contact component there watches it. A `NetworkTransform` on a child body must be created with `syncScale: false`, because a body has no scale.

A prefab registered on the console has at most its root body. A prefab with several bodies cannot run on the console.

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

`NetworkManager.TryGetObject` finds the network object of a body. It returns `false` for a static body of the level and for a body of a world that does not belong to this manager.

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
