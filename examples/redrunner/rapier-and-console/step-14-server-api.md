# Step 14: Server API

## Goal

This step moves the online game to the server API of `com.fomoxa.networking` 0.9.0. `NetworkPlayer` and `NetworkLevel` become shared classes that compile in Unity and in the console server, so the server rules for a player and for the level are written once. `Server~/` keeps only its entry point, and a Dockerfile builds it as a Native AOT container image.

## Starting point

The console server of step 13 on `com.fomoxa.networking` 0.8.0 and Rapier 0.5.0, commit `5f7f273`.

## Problem

After step 13 the server rules exist twice. In Unity, `NetworkPlayer` applies input with `RunnerMotion`, kills the player on hazards and below `y = 0`, respawns them after a delay and sends them back from the end block. In `Server~/`, `PlayerBehaviour` does the same with its own fields, its own logging and its own access to the body. `NetworkLevel` and the console's `LevelBehaviour` and `ServerGame` both pick the seed, build the level and move the hazards. A change to a rule has to be made in both copies, and `PathCheck` and the other console checks are there to catch the copies drifting apart.

The console server is written on types that 0.9.0 makes internal, so it no longer compiles against the new package.

## Fomoxa concepts

- [Writing the server](../../../console-server/runtime.md), in particular [shared classes](../../../console-server/runtime.md#shared-classes), [calling Unity code from shared code](../../../console-server/runtime.md#calling-unity-code-from-shared-code), [the program](../../../console-server/runtime.md#the-program) and [prefabs](../../../console-server/runtime.md#prefabs)
- [The project](../../../console-server/project.md), in particular [game code shared with Unity](../../../console-server/project.md#game-code-shared-with-unity) and [publishing](../../../console-server/project.md#publishing)
- [Converting Unity server code](../../../console-server/converting.md)

## Design

Each class has a shared file in `Networking/` and a Unity file in `Networking/Unity/`. Both declare `partial class`, so they form one class in Unity. `Server~/RedRunner.Server.csproj` compiles `Networking/*.cs` and leaves out `Networking/Unity/`, so in the console server the class is the shared file alone.

| File | Compiled by | Contents |
|---|---|---|
| `Networking/NetworkPlayer.cs` | Unity and the console server | Network fields, input, prediction and reconcile, hazards, falls, respawn, end block, logging |
| `Networking/NetworkLevel.cs` | Unity and the console server | Seed, building the level with `BuiltLevel.Build`, moving the hazards each tick, spawning a player for each peer |
| `Networking/Unity/NetworkPlayer.Unity.cs` | Unity | Reading the keys, the ground sensor, `RedCharacter` effects and death animations, the local player of `NetworkGame` |
| `Networking/Unity/NetworkLevel.Unity.cs` | Unity | `TerrainGenerator`, the `PathFollower` components of the blocks, the Rapier world of the scene |
| `Networking/Unity/NetworkGame.cs` | Unity | Start screen, host, join, leave, `-server`; moved from `Networking/` with its `.meta`, so scenes keep their references |

The shared file calls `partial void` methods where the game needs Unity. The Unity file implements them. In the console server they have no body, and the compiler removes the calls.

| Class | Method | Unity implementation |
|---|---|---|
| `NetworkPlayer` | `GatherInput` | Reads the axis and the buttons latched in `Update` while the game runs |
| | `FindClientLevel(ref NetworkLevel)` | `FindFirstObjectByType<NetworkLevel>()` on a client, where `NetworkManager.FindBehaviours` finds nothing |
| | `StartedOnServer`, `StartedOnClient`, `StoppedOnClient` | Item collection, the life display, the local player of `NetworkGame` |
| | `Simulated(RunnerActions, bool effects)` | `RedCharacter.Present`: facing, jump and roll effects |
| | `Died`, `Respawned`, `LifeChanged` | `RedCharacter.Die`, `Reset`, the life display |
| `NetworkLevel` | `BuildingLevel` | Builds `TerrainGenerator` from the seed, finds the path followers, sets `LevelPhysics` to the scene's `RapierPhysics` |
| | `LevelBuilt` | Attaches the path followers to the movers of `BuiltLevel` |
| | `LevelMoved(uint tick, float tickDelta)` | `PathFollower.FollowTick` |

Both sides read the player's settings from the catalogue's `CataloguePlayer`, as the console server did before. The online game runs on Rapier only: the shared classes get the world from `NetworkObject.PhysicsWorld2D` and the body from `NetworkObject.PhysicsBody2D`, and the Unity `NetworkLevel` throws `InvalidOperationException` when the `Network Manager` has no `RapierPhysics`. The offline game keeps its Unity physics.

## Files

```
Assets/Scripts/RedRunner/Networking/NetworkPlayer.cs
Assets/Scripts/RedRunner/Networking/NetworkLevel.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkPlayer.Unity.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkLevel.Unity.cs
Assets/Scripts/RedRunner/Networking/Unity/NetworkGame.cs
Assets/Scripts/RedRunner/Characters/RedCharacter.cs
Assets/Editor/RedRunner/Networking/LevelCatalogueExport.cs
Server~/Program.cs
Server~/RedRunner.Server.csproj
Server~/Dockerfile
Server~/Dockerfile.dockerignore
Tools/unity-windows.sh
Tools/README.md
Tools/PortChecks/Editor/PortSetup.cs
```

`Server~/ServerGame.cs`, `Server~/LevelBehaviour.cs` and `Server~/PlayerEntity.cs` are removed.

## Implementation

### The player

The death check of the server tick is the same rule in both copies of step 13. Before, Unity:

```csharp
if (!m_Character.IsDead.Value && transform.position.y < 0f)
{
    m_Character.Die(DeathCause.Fall);
}

if (m_Character.IsDead.Value)
{
    dead = true;
    cause = (byte)m_Character.DeathCause;
    m_RespawnTick = time.Tick + (uint)Mathf.CeilToInt(m_RespawnDelay * time.TickRate);
    Debug.Log($"[RedRunner] player {NetworkObject.OwnerId} died: {m_Character.DeathCause}");
}
```

Before, `PlayerBehaviour` in `Server~/PlayerEntity.cs`:

```csharp
if (!dead && body.Position.Y < 0f)
{
    Die(DeathCause.Fall);
}

if (dead)
{
    state.Dead = true;
    state.Cause = cause;
    respawnTick = time.Tick + (uint)Math.Ceiling(game.Catalogue.Player.RespawnDelay * time.TickRate);
    game.Log($"[RedRunner] player {Entity.Record.OwnerId} died: {(DeathCause)cause}");
}
```

After, once in `Networking/NetworkPlayer.cs`:

```csharp
if (!dead && physicsBody.IsValid && physicsBody.Position.Y < 0f)
{
    Die(PlayerDeath.Fall);
}

if (dead)
{
    m_RespawnTick = time.Tick + (uint)Math.Ceiling(player.RespawnDelay * time.TickRate);
    Log.Info($"[RedRunner] player {NetworkObject.OwnerId} died: {Cause}");
    Died();
}
```

`dead` and `cause` are the `[NetworkState]` fields of the class on both sides, `Log` is the behaviour's `NetworkLog`, and `Died()` lets the Unity file play the death animation. The death causes are a `PlayerDeath` enum in the shared file, in the order of the game's `DeathCause`, so the byte on the wire does not change; `DeathCause` lives in `Characters/`, which the console server does not compile.

`OnApplyInput` runs `RunnerMotion.Simulate` on `NetworkObject.PhysicsBody2D`, then calls `Simulated(actions, !context.Replaying)`. `RedCharacter` drops its own `RunnerMotion` and `Simulate`, and `RedCharacter.Present(RunnerActions, int facing, bool effects)` only shows the result. `OnGatherInput` is overridden in the shared file and calls `GatherInput`: the `[NetworkInput]` fields are declared there, and the generator reports `FOMOXA021` for a class with such fields that does not override `OnGatherInput`.

On the server, `NetworkPlayer` finds the level with `NetworkManager.FindBehaviours`, which only returns behaviours of objects spawned on the server. On a client it calls `FindClientLevel`.

### The level

`NetworkLevel.OnStartServer` picks the seed, logs `[RedRunner] level seed <seed>`, builds the level and subscribes to `ServerManager.OnRemoteConnectionState`. Spawning players moves here from `NetworkGame`, which only exists in Unity:

```csharp
private void SpawnPlayer(ConnectionStateArgs args)
{
    if (args.State != ConnectionState.Started)
    {
        return;
    }

    CataloguePlayer player = Catalogue.Player;
    var at = new System.Numerics.Vector3(player.SpawnX, player.SpawnY, 0f);
    NetworkObject spawned = NetworkManager.Prefabs.Take(FomoxaPrefabs.RedRunnerId, at, System.Numerics.Quaternion.Identity);
    NetworkManager.ServerManager.Spawn(spawned, args.PeerId);
    Log.Info(FormattableString.Invariant($"[RedRunner] spawned a player for peer {args.PeerId} at ({player.SpawnX:F2}, {player.SpawnY:F2})"));
}
```

`NetworkGame` loses its `m_PlayerPrefab` field, and `PortSetup.Joining` no longer sets it.

### The program

Before, `ServerGame` created the runtime from console types, and `PlayerEntity`, `PlayerTransform`, `PlayerBehaviour` and `LevelBehaviour` repeated the Unity components (step 13). After, `Program.Main` fills `ServerRunnerOptions` and registers the shared classes:

```csharp
ServerRunnerOptions options = ServerRunnerOptions.Parse(args);
LevelCatalogue catalogue = NetworkLevel.Read(File.ReadAllBytes(Path.Combine(AppContext.BaseDirectory, "LevelCatalogue.bytes")));
using (var physics = new RapierScenes(new Vector3(0f, -9.81f, 0f)))
{
    options.Registry = new FomoxaRegistry();
    FomoxaAdapters.RegisterAll(options.Registry);
    options.Settings = new NetworkSettings { TickRate = TickRate, PhysicsBackend = PhysicsBackend.Rapier };
    options.Physics = physics;
    options.BootScenes = new[] { FomoxaScenes.PlayId };
    var runner = new ServerRunner(options);
    NetworkManager manager = runner.NetworkManager;
    manager.Prefabs.Register(
        FomoxaPrefabs.RedRunnerId,
        FomoxaPrefabs.RedRunnerFingerprint,
        () => new NetworkBehaviour[] { new NetworkTransform(syncRotation: false, syncScale: true), new NetworkPlayer() },
        new PrefabOptions { Body2D = PlayerBody(catalogue.Player) });
    manager.Prefabs.RegisterSceneBehaviour(() => new NetworkLevel { Catalogue = catalogue, LevelPhysics = new ConsoleLevelPhysics(physics) });
    if (options.Remaining.Contains("-log-paths"))
    {
        LogPaths(manager);
    }

    return runner.Run();
}
```

The prefab's behaviours are listed in the order of the prefab's components, `NetworkTransform` with the settings of the prefab's `NetworkTransform`. `PlayerBody` turns the catalogue's `CataloguePlayer.Body` into a `BodyDesc2D` with `SceneFileGeometry.TryGetBody2D`. `ConsoleLevelPhysics` adds the level's colliders and bodies to the default world of `RapierScenes`. `-log-paths` logs a `PORT-PATH` line every 10 ticks for `PathCheck`, as `ServerGame` did. `ServerRunner` reads `-port` and `-logFile`, logs `server listening on port <port>`, and stops on Ctrl+C or `SIGTERM`.

### The project

`RedRunner.Server.csproj` imports `Standalone~/Fomoxa.Networking.Console.props` from the package, which compiles the package's code for the console server, and sets `FomoxaRapier` so that the same file compiles the Rapier backend and copies its native libraries. It compiles `Networking/*.cs` without subfolders, `Networking/Models`, `Networking/Generated` without `Generated/UnityCodecs`, and `Simulation`. It still copies `LevelCatalogue.bytes` and the scene files next to the executable. `Core` and `Rapier` default to the clones next to the RedRunner folder, as in step 13.

### The container image

`Server~/Dockerfile` builds the server with `dotnet publish -r linux-x64 -p:PublishAot=true` on the .NET 8 SDK image and copies the executable, `libfomoxa_rapier.so`, `LevelCatalogue.bytes` and `Scenes/` onto the `runtime-deps` image. The build context is the folder that holds `RedRunner` and the two package clones. `Server~/Dockerfile.dockerignore` lets in only the folders the build needs.

### Line counts

Counted on `Networking/` and `Server~/`, without `.meta` files.

| | Before (`5f7f273`) | After |
|---|---:|---:|
| Hand-written classes in `Networking/` | 714 | 849 (shared: `NetworkLevel` 104, `NetworkPlayer` 311; Unity: `NetworkGame` 135, `NetworkLevel.Unity` 162, `NetworkPlayer.Unity` 137) |
| `Server~/` | 570 (`PlayerEntity` 314, `ServerGame` 131, `LevelBehaviour` 30, `Program` 48, `.csproj` 47) | 182 (`Program` 112, `.csproj` 33, `Dockerfile` 22, `Dockerfile.dockerignore` 15) |
| Total | 1284 | 1031 |

The game's C# code in these folders goes from 1237 to 961 lines. The server rules exist once, in the 415 lines of the shared files.

## Running it

You need the .NET 8 SDK on Windows x64 or Linux x64. Clone the three repositories next to each other, the two packages at the tags that Red Runner's `Packages/manifest.json` installs:

```
git clone --branch 0.12.1 https://github.com/fomoxa/com.fomoxa.networking.git
git clone --branch 0.7.5 https://github.com/fomoxa/networking-rapier.git
git clone https://github.com/fomoxa/RedRunner.git
```

Then start the server from the `RedRunner/Server~` folder, where [its own `global.json`](../../../console-server/project.md#the-net-sdk-version) applies:

```
dotnet run -c Release -- -port 7777 -logFile server.log
```

The log shows `[RedRunner] level seed <seed>`, then `server listening on port 7777`. Start the game in the Unity Editor or a player build, type the server's address on the start screen and press Play. With the packages elsewhere, pass their folders as absolute paths with `-p:Core=<folder>` and `-p:Rapier=<folder>`.

To run it in a container instead, build the image from the folder that holds the three clones, then run it:

```
docker build -f RedRunner/Server~/Dockerfile -t redrunner-server .
docker run --rm -p 7777:7777/udp redrunner-server -port 7777
```

## Test

The six Play Mode checks that join a separate server run against the console server with `Tools/unity-windows.sh play-console <check>` and against the container with `Tools/unity-windows.sh play-docker <check>`: `JoinCheck`, `MoveCheck`, `LifeCheck`, `PathCheck`, `CrowdCheck` and `CrashCheck`. `play-docker` builds the image with Docker Desktop on Windows, runs the container with `-p 7777:7777/udp`, waits for `server listening` in its log, runs the check and removes the container. `Tools/README.md` describes both modes.

## Expected result

- `dotnet run` builds without warnings, and the server listens on UDP port 7777.
- A client joins, runs, jumps, dies in water and respawns at the start as with the Unity server.
- Two clients see each other's characters, and the hazards are at the same place on both at the same tick.
- The container image starts and stops the same way.

## Commit

```
Commit: 39d292a
Message: Move the online game to the Fomoxa server API: shared NetworkPlayer and NetworkLevel, Server~ reduced to its entry point, AOT Dockerfile and play-docker checks
```

View [`39d292a`](https://github.com/fomoxa/RedRunner/commit/39d292a8efc627fc9b4f33231e8c39952daa470f) on GitHub. The commit after it moves `Packages/manifest.json` from local package folders to the `0.9.0` and `0.6.0` tags. A later commit moves the manifest to the `0.11.0` and `0.7.1` tags. In `Server~/Program.cs` it also replaces `Body2D`, which 0.10.0 removed from `PrefabOptions`, with `Bodies = new PrefabBodies(body2D: PlayerBody(catalogue.Player))`; see [upgrading from 0.9.0](../../../release-notes.md#upgrading-from-090). The commit after that moves the manifest to the `0.11.1` and `0.7.2` tags and prepares the project for Unity 7: it adds `Server~/global.json` and deletes `Assets/SaveGameFree`, which the online game no longer uses and which does not compile on Unity 7. The latest commit moves the manifest to the `0.12.1` and `0.7.5` tags and generates the network code again, because 0.12.1 [fixes how generated code reads arrays](../../../release-notes.md#0121); the game code does not change. This is the last step of the example.
