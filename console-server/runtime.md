# Writing the server

This page writes a console server for the game from [your first project](../getting-started/tutorial/project-setup.md): a capsule per player, a `PlayerStats` state with a jump counter, and a parameterless `Jump` RPC. The `Player` class becomes a shared class that the Unity project and the console project both compile, and Unity clients built from the project connect to the console server as they connect to a Unity server.

## Shared classes

A shared class derives from `NetworkBehaviour` in the namespace `Fomoxa.Networking` and is `partial`. Its main file uses only the server API, .NET and your own code; the console project compiles that file. A second file of the same class holds what only Unity can run, such as drawing, input and sound; only the Unity project compiles it.

The tutorial's `Player` moves its transform and draws a button with `OnGUI`. Split it into two files. `Assets/Network/Player.cs` holds the networked part:

```csharp
using System.Numerics;
using Fomoxa.Networking;

namespace MyGame.Network
{
    [NetworkStateModel("PlayerStats")]
    public sealed partial class Player : NetworkBehaviour
    {
        [NetworkState(OnChanged = nameof(OnJumpsChanged))]
        private uint jumps;

        public override void OnStartClient()
        {
            Log.Info($"player {NetworkObject.ObjectId} spawned, owner {NetworkObject.OwnerId}, mine: {NetworkObject.IsOwner}, jumps: {jumps}");
        }

        [ServerRpc]
        private void Jump()
        {
            NetworkObject.Position += Vector3.UnitY;
            jumps++;
        }

        private void OnJumpsChanged(uint previous, uint current)
        {
            Log.Info($"player {NetworkObject.ObjectId} jumps: {previous} -> {current}");
        }
    }
}
```

`Assets/Network/Player.Unity.cs` holds the button:

```csharp
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class Player
    {
        private void OnGUI()
        {
            if (NetworkObject == null || !NetworkObject.IsOwner)
            {
                return;
            }

            GUILayout.BeginArea(new Rect(10, 70, 160, 30));
            if (GUILayout.Button("Jump"))
            {
                SendJumpServerRpc();
            }

            GUILayout.EndArea();
        }
    }
}
```

What changed against the tutorial:

- `transform.position += Vector3.up` became `NetworkObject.Position += Vector3.UnitY`. `Vector3` is now `System.Numerics.Vector3`, and `NetworkObject.Position` is the pose of the network object: the `Transform` in Unity, the object's own pose on the console.
- `Debug.Log` became `Log.Info`, which goes to the Unity Console in Unity and to standard output on the console.
- `OnGUI` moved to the Unity file. Unity calls it as before.

The state and the RPC stay the same, so the Editor generates the same `PlayerStats` and `PlayerJump` models as before. On the console the source generator adds the same registration code and the same `SendJumpServerRpc` to the class. `OnStartClient` and `OnJumpsChanged` compile on the console but never run there, because the console runs no client.

### Calling Unity code from shared code

When shared code has to trigger something that only Unity does, declare a `partial` method without a body in the shared file and implement it in the Unity file:

```csharp
[ServerRpc]
private void Jump()
{
    NetworkObject.Position += Vector3.UnitY;
    jumps++;
    Jumped();
}

partial void Jumped();
```

```csharp
partial void Jumped()
{
    GetComponent<AudioSource>().Play();
}
```

C# removes the call where no file implements the method, so on the console `Jump` does not call anything. A partial method used this way returns `void` and has no `out` parameters.

### What replaces the Unity API in shared code

| Unity | Server API |
|---|---|
| `transform.position`, `rotation`, `localPosition`, `localRotation`, `localScale` | `NetworkObject.Position`, `Rotation`, `LocalPosition`, `LocalRotation`, `LocalScale` |
| `transform.parent`, `SetParent` | `NetworkObject.Parent`, `SetParent(parent, keepWorldPose)` |
| `GetComponent<T>`, `TryGetComponent` | `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>(list)`, which find the network behaviours of the object |
| `gameObject.SetActive`, `activeInHierarchy` | `NetworkObject.Active`, `ActiveInTree` |
| `Instantiate` | `NetworkManager.Prefabs.Take(prefabId, position, rotation)`, then `ServerManager.Spawn` |
| `Destroy` | `ServerManager.Despawn` |
| `obj == null` for a destroyed object | `NetworkObject.IsSpawned`. On the console a despawned object does not compare equal to `null` |
| `CompareTag` | `TryGetBehaviour<T>` with a behaviour type that marks the object |
| `FindObjectsByType` | `NetworkManager.FindBehaviours<T>(list)` |
| `Time.deltaTime`, `Time.time` in tick code | `TimeManager.TickDelta`, `TimeManager.TickTime` |
| Coroutines, `Invoke`, `WaitForSeconds` | `TimeManager.OnTick` and a [`TickTimer`](reference.md#ticktimer) field |
| `Random.Range`, `Random.value` | A [`SeededRandom`](reference.md#seededrandom) field |
| `Mathf`, `Vector3.MoveTowards`, `Quaternion.LookRotation` | `MathF` and `Math` of .NET, `System.Numerics`, and [`FomoxaMath`](reference.md#fomoxamath) |
| `Debug.Log`, `LogWarning`, `LogError`, `LogException` | `Log.Info`, `Warning`, `Error`, `Exception` |
| `[SerializeField]` fields | Public fields whose initial value is the console's value; the Inspector changes them in Unity |
| `Rigidbody2D`, `Physics2D`, `OnCollisionEnter2D` | The body, world and contact components described in [physics](physics.md) |
| `Animator.SetTrigger`, `SetBool`, `SetFloat` | The same methods of [`NetworkAnimator`](reference.md#built-in-components) |
| `Animator.Play` and animation events that game rules depend on | An [animation timeline](../synchronization/animation-timeline.md) on `NetworkAnimator` |

Angles in the server API are in radians, and rotations follow the conventions of `System.Numerics`. A field with `[SerializeField]` and the attributes `Header`, `Range` or `Tooltip` belongs in the Unity file, because the console does not compile them.

[Converting Unity server code](converting.md) has the full list and an example of a class before and after.

## The program

`Server~/Program.cs`:

```csharp
using System.Numerics;
using Fomoxa.Networking;
using Fomoxa.Networking.Sessions;
using Generated;
using MyGame.Network;

namespace MyGame.Server
{
    public static class Program
    {
        public static int Main(string[] args)
        {
            ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
            options.Registry = new FomoxaRegistry();
            FomoxaAdapters.RegisterAll(options.Registry);

            var runner = new ServerRunner(options);
            NetworkManager manager = runner.NetworkManager;
            manager.Prefabs.Register(FomoxaPrefabs.PlayerId, FomoxaPrefabs.PlayerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Player() });

            manager.ServerManager.OnRemoteConnectionState += connection =>
            {
                if (connection.State == ConnectionState.Started)
                {
                    NetworkObject player = manager.Prefabs.Take(FomoxaPrefabs.PlayerId, new Vector3(connection.PeerId * 2f, 0f, 0f), Quaternion.Identity);
                    manager.ServerManager.Spawn(player, connection.PeerId);
                }
            };

            return runner.Run();
        }
    }
}
```

`ServerRunnerOptions.Parse` reads `-port` and `-logFile` from the command line. `FomoxaAdapters.RegisterAll` registers the generated codecs, which a Unity project does through `FomoxaUnityRegistration`. The `ServerRunner` constructor creates the `NetworkManager`, the prefab registration tells it how to build a player, and the connection handler spawns one player per client, as the tutorial's launcher does. `Run` starts the server and returns its exit code when the server stops.

Run it with `dotnet run -c Release` in `Server~`, start a client from the tutorial, and click **Jump**: the capsule moves up and the Console of the client logs the new count, as with the Unity server.

### ServerRunnerOptions

`Parse` reads three values from the command line. Everything else in `args` stays in `Remaining`, in order, for your own options:

| Member | Meaning |
|---|---|
| `Port` | The value of `-port <number>`, 7777 without it. Port 0 lets the system pick a free port |
| `LogFile` | The value of `-logFile <path>`, or `null` for standard output. Creating the `ServerRunner` creates or overwrites the file |
| `Remaining` | The other arguments |

`Parse` throws `ArgumentException` for an option without a value, an option given twice, and a port that is not a whole number from 0 to 65535.

`Main` sets the rest after `Parse`:

| Member | Default | Meaning |
|---|---|---|
| `Registry` | `null` | The registry that `FomoxaAdapters.RegisterAll` fills. Required |
| `Settings` | `new NetworkSettings()` | The values that the `NetworkManager` Inspector holds in Unity: tick rate, queue sizes, timeouts, prediction and the physics backend. Use the tick rate and physics backend of the clients. The timing mode must be `TimingMode.Tick` |
| `Transport` | `new UdpTransportFactory()` | `UdpTransportFactory`, `TcpTransportFactory`, `WebSocketTransportFactory`, or a `MultiTransportFactory` that listens on several of them |
| `Physics` | `null` | The physics of the server, such as a `RapierScenes`; `null` for none. See [physics](physics.md) |
| `SceneFolder` | `Scenes` next to the executable | Where the scene files are read from, as `<scene id>.fomoxascene` |
| `BootScenes` | empty | Scene ids whose scene objects exist from the start, described [below](#scene-objects-and-boot-scenes) |
| `Listen` | `true` | Whether `Run` starts listening on `Port` |
| `StopOnSignal` | `true` | Whether `SIGTERM` and `SIGINT` stop the server |

### ServerRunner

| Member | Meaning |
|---|---|
| `ServerRunner(ServerRunnerOptions options)` | Creates the `NetworkManager`, its transport and its log from the options. Throws `ArgumentNullException` when `options` or `Registry` is `null`, and `ArgumentException` when the timing mode is not `Tick` |
| `NetworkManager` | The manager of the server. Register prefabs and event handlers on it before `Run` |
| `int Run()` | Starts listening when `Listen` is on, runs the ticks until the server stops, stops listening, and returns 0. When listening fails or a tick throws, it writes the exception to the log, stops listening and returns 1. A second call throws `InvalidOperationException` |
| `void Stop()` | Makes `Run` return after the current frame. Any thread may call it |

`Run` writes `server listening on port <port>` when it starts and `server stopped` when it stops cleanly. Between ticks the process sleeps until the next tick is due, so an idle server uses almost no CPU time.

With `StopOnSignal` on, `SIGTERM` and `SIGINT` call `Stop`, which is what `docker stop`, Kubernetes and Ctrl+C send. Turn it off when your program handles these signals itself, for example to drain players before it stops, and call `Stop` when it is ready. Turn `Listen` off when your program starts listening itself with `manager.ServerManager.StartConnection(port)`, for example once it has registered with a matchmaker. Call it on the thread that runs `Run`, such as from a `TimeManager.OnTick` handler.

### Logging

`NetworkManager.Log` and the `Log` property of every behaviour write lines to standard output, or to the file of `-logFile`. `Info` writes the message as it is; `Warning`, `Error` and `Exception` prefix it with `Warning: `, `Error: ` and `Exception: `. The package writes its own warnings and errors to the same place.

## Prefabs

A Unity client checks a spawn by its prefab id and fingerprint, then gives the message of behaviour index *n* to the *n*-th `NetworkBehaviour` of its prefab. `PrefabRegistry.Register` declares the same prefab on the console:

```csharp
manager.Prefabs.Register(FomoxaPrefabs.PlayerId, FomoxaPrefabs.PlayerFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Player() });
```

- The prefab id and the fingerprint come from the generated `FomoxaPrefabs` constants.
- The function returns new behaviours, one for each `NetworkBehaviour` component of the prefab, in the order the Inspector shows them, children after their parent. `NetworkTransform`, `NetworkAnimator`, `NetworkTrigger2D`, `NetworkCollision2D`, their 3D forms and `ObserverRange` are `NetworkBehaviour` components and count.
- The built-in components take their Inspector values as constructor arguments, for example `new NetworkTransform(syncRotation: false, syncScale: true)`.

{% hint style="warning" %}
Nothing compares this list with the prefab. When the behaviours are in another order than on the prefab, each one receives the RPCs and state of another one, and the server reports no error. Change the list whenever you add, remove or reorder `NetworkBehaviour` components on the prefab.
{% endhint %}

`PrefabOptions` holds the values of the prefab's `NetworkObject` Inspector:

```csharp
manager.Prefabs.Register(FomoxaPrefabs.BulletId, FomoxaPrefabs.BulletFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Bullet() },
    new PrefabOptions { Pooled = true, WarmupCount = 32 });
```

| Option | Default | Inspector field |
|---|---|---|
| `DespawnWithOwner` | `true` | Despawn With Owner |
| `Visibility` | `NetworkVisibility.Rule` | Visibility |
| `ObserverRules` | empty | Observer Rules |
| `LagCompensated` | `false` | Lag Compensated |
| `AllowPredictedSpawn` | `false` | Allow Predicted Spawn |
| `AllowTakeOwnership` | `false` | Allow Take Ownership |
| `Pooled` | `false` | Pooled |
| `WarmupCount` | 0 | Warmup Count |
| `Bodies` | `null` | The `Rigidbody2D` or `Rigidbody` and colliders of the prefab root and of its child GameObjects, described in [physics](physics.md#bodies-of-prefabs) |

`Register` throws `ArgumentOutOfRangeException` for prefab id 0 or a negative `WarmupCount`, and `ArgumentException` when the prefab id is already registered.

### Spawning

`NetworkManager.Prefabs.Take(prefabId, position, rotation, scene)` returns an object of a registered prefab at a pose, not spawned yet. Pass it to `ServerManager.Spawn(networkObject, ownerId)`, which sends it to the clients that observe it. Set `Visibility`, `DespawnWithOwner` and other properties between the two calls, because the spawn message carries them. `Despawn`, `ChangeOwner`, `SetParent` and [`MoveToScene`](../objects/scenes.md#move-an-object-to-another-instance) work as in Unity.

`scene` places the object in a network scene instance that the server has loaded, which limits its observers to the peers that loaded that instance and selects the physics worlds of that instance. `Take` throws `ArgumentException` for a prefab id that is not registered and for a scene that this server has not loaded.

For a pooled prefab, the server creates `WarmupCount` objects when it starts, `Take` reuses a despawned object when one is waiting, and `Despawn` returns the object to the pool. A reused object gets the new pose, a scale of one and reset prediction and animator data; `[NetworkState]` fields, collections and your own fields keep the values of the previous use, as in Unity's [built-in pool](../objects/spawning.md#built-in-pool).

## Raw messages

A [`NetworkMessageBehaviour`](../messaging/messages.md) is shared like a `NetworkBehaviour`. It is not part of a prefab; on the console you create it and give it the manager, which registers its `[ServerMessage]` handlers:

```csharp
var chat = new Chat { NetworkManager = manager };
```

Setting `NetworkManager` back to `null` removes the handlers. On the console `[ClientMessage]` handlers are not registered and `SendServerMessage` returns `SendResult.NotConnected`, because the console runs no client. A shared message class writes its log through `NetworkManager.Log`, since `Debug.Log` does not compile on the console.

## Authentication

A shared [`NetworkAuthenticator`](../connections/authentication.md) is assigned to the server manager instead of the Inspector field:

```csharp
manager.ServerManager.Authenticator = new RoomCodeAuthenticator();
```

Assign it before `Run`.

## Scene objects and boot scenes

A scene object is described by the scene file of its scene: its scene object id, its fingerprint, its pose, the full type names of its behaviours and its bodies. The console creates its behaviours with the factories registered for those types:

```csharp
manager.Prefabs.RegisterSceneBehaviour(() => new Door());
```

The full name of the type, `MyGame.Network.Door` here, is the key, and the shared class has the same full name in both projects. Register every behaviour type that a scene object uses. A type without a factory throws `InvalidOperationException` with `behaviour type ... has no factory; register one with Prefabs.RegisterSceneBehaviour` when the scene loads. Registering the same type twice throws `ArgumentException`.

A network scene that the server loads with `ServerManager.Scenes` reads its file when it loads. The scene that clients open before they connect, such as the game scene of the tutorial, is not loaded through the network. Put its scene id in `BootScenes` when it has scene objects or physics geometry:

```csharp
options.BootScenes = new[] { FomoxaScenes.GameId };
```

The server reads the files of the boot scenes when `ServerRunner` is created, spawns their scene objects when the server starts, and loads their geometry into the physics worlds. Clients match those objects against the scene they already have open, as with a Unity server. The geometry of every boot scene goes into the default physics worlds, which the objects of boot scenes share, and the server sends those objects as objects outside any network scene.

The [physics](physics.md) page adds Rapier, and the [reference](reference.md) lists the server API.
