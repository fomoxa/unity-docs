# Console server

A console server is a .NET program that runs the server of a game without the Unity Engine. Unity clients connect to it as they connect to a Unity server: the same transports, the same handshake and the same messages. The host only needs the .NET runtime, and the server process carries nothing of Unity's player.

You write the server logic once, as `NetworkBehaviour` classes, and compile the same files in the Unity project and in the console project. The package has two implementations of the classes these files use, `NetworkBehaviour`, `NetworkObject`, `NetworkManager` and the built-in components: in Unity they are components on GameObjects, and in a console project they run on the engine-independent Core of the package. This set of types is the server API. It uses `System.Numerics` for vectors and rotations and has its own names and rules, so a shared class does not call `transform`, `Rigidbody2D` or `Debug.Log`.

The server API covers what a game server needs: the pose and tree of network objects, spawning, RPCs, state, input, physics through [Rapier](../rapier/overview.md), animator parameters and animation timelines, timers, random numbers and logging. Code that draws, plays sound or reads input stays in a second file of the same `partial` class, which only Unity compiles.

Choose a console server when the server's logic can be written against the server API and a smaller, faster-starting server process is worth that work. Otherwise run the server as a Unity player, as described in [dedicated server](../deploy/dedicated-server.md); then the server code can use any Unity API.

## What it is made of

<figure><img src="../.gitbook/assets/diagrams/console-stack.svg" alt="Five levels. Your server program: Main, ServerRunner and the prefab registrations, in Server~. Shared game code: NetworkBehaviour classes that the Unity project compiles too, in Assets. The server API for the console: ServerRunner, NetworkManager, NetworkObject, NetworkBehaviour, in com.fomoxa.networking/Standalone~ as source. Core, Fomoxa.Networking, as source in Runtime/Core. The libraries Fomoxa.Net and Fomoxa.Attributes in Runtime/Plugins. The Unity project stays the source of the models, the prefab ids and fingerprints, and the scene files."><figcaption><p>A console server compiles the shared classes and the generated code of the Unity project against the console implementation of the server API.</p></figcaption></figure>

The package ships the console implementation as source in `Standalone~`, a folder that Unity does not import. A project file in that folder builds it together with Core into an assembly named `Fomoxa.Networking`, and your console project references it through `Fomoxa.Networking.Console.props`. Your project compiles the shared classes, the generated code of the Unity project and its own `Program.cs`. The Unity project stays the source of the models, the prefab ids and fingerprints, and the scene files.

| In Unity | In a console server |
|---|---|
| `NetworkManager` in the scene | `ServerRunner.NetworkManager`, created by a [`ServerRunner`](runtime.md#the-program) from `ServerRunnerOptions` |
| A prefab with a `NetworkObject` | A prefab id registered with [`PrefabRegistry.Register`](runtime.md#prefabs) and a function that creates its behaviours |
| The fields of `NetworkObject` in the Inspector | `PrefabOptions` |
| A `NetworkBehaviour` component | The same class, compiled from the same file |
| `NetworkTransform`, `NetworkAnimator`, `ObserverRange` with Inspector values | The same classes, created with constructor arguments |
| Scene objects | Scene files that the Editor exports, and a factory per behaviour type registered with [`RegisterSceneBehaviour`](runtime.md#scene-objects-and-boot-scenes) |
| `RigidbodyPhysics` | No Unity physics. [Rapier](physics.md) runs the physics, and the clients use `RapierPhysics` |
| `Debug.Log` | `NetworkManager.Log`, written to standard output or to the file given with `-logFile` |

## Requirements

- The .NET 10 SDK, or a later SDK together with the .NET 10 runtime.
- A Unity project with `com.fomoxa.networking` that has generated its code and exported its [scene files](../advanced/editor-integration.md#scene-files). The Editor writes `FomoxaStamp.cs` into the generated folder when it exports them; the console project does not build without it.
- A copy of `com.fomoxa.networking` on disk at the same version as the Unity project, such as a clone of its Git repository at the release tag. The console implementation builds into `Build~` inside that folder, so the folder must be writable.
- C# 9. Core and the server API are written for the C# version that Unity compiles, so the console project uses `LangVersion` 9.0.
- For physics, the `com.fomoxa.networking.rapier` package on disk at the version that matches the Unity project.

## Limitations

- The console implementation of the server API runs a server only. It has no client and no host mode.
- A shared class compiles in the console project only if it uses the server API, .NET and your own code. Anything else goes into the file that only Unity compiles, as described in [writing the server](runtime.md#shared-classes).
- The console project lists the behaviours of each prefab in code. Nothing checks that list against the prefab: behaviours in the wrong order receive each other's messages without an error, as described in [prefabs](runtime.md#prefabs).
- The console project declares the [bodies](physics.md#bodies-of-prefabs) of each prefab and its [joints](../rapier/joints.md#joints-of-prefabs-on-a-console-server) in code. Nothing checks them against the prefab at spawn; an Editor test compares them with `BodyDescriptions.Compare` and `JointDescriptions.Compare`.
- `NetworkAnimator` on the console stores and sends parameters, speed and layer weights, and runs the [animation timeline](../synchronization/animation-timeline.md) that holds the states and events game rules depend on. It has no animation controller and no [root motion](converting.md#root-motion). Nothing checks the timeline against the controller at run time; an Editor test compares them with `AnimatorDescriptions.Compare`.
- `NetworkHitboxes` exists only in Unity. On the console, the bodies of a lag-compensated object are its hitboxes.
- The server API does not promise the results of the Unity functions it replaces. The [reference](reference.md#fomoxamath) gives the formula of every math function.

Continue with [the project](project.md).
