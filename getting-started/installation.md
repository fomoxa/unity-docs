# Installation

This page adds the package to a Unity project and sets up code generation. When you finish, the project compiles together with the generated code and is ready for the [tutorial](tutorial/README.md).

## Requirements

- Unity 6000.3 (Unity 6.3 LTS) or later. The package was tested on Windows with 6000.3.31f1, 6000.5.7f1 and the Unity 7 beta 7000.0.0b2.
- A Windows x64, Linux x64 or macOS Editor. The `fomoxac` code generator is bundled for all three. On macOS it is one binary for Apple silicon and Intel, and it needs macOS 11 or later.

The package depends on the built-in Physics, Physics 2D and Animation modules. It declares them as dependencies, so Package Manager enables them for you.

Unity 6 runs scripts on Mono, and the package works around three gaps in it. `AesGcm` does not work under Mono, so [encrypted UDP](../connections/transports/encrypted-udp.md) uses BouncyCastle, which ships in the package. Mono's `X509Chain` has no root store, so [client TLS](../connections/transports/tls.md) checks certificates with BouncyCastle against the package's own roots. On Windows, `Socket.Send` on a non-blocking socket blocks when the send buffer is full, so each TCP and WebSocket send first checks that the socket can take more data. Unity 7 moves scripts from Mono to CoreCLR. Encrypted UDP stays on BouncyCastle there, because `AesGcm` does not work in Unity 7 WebGL builds. A later version of the package will check certificates on CoreCLR with .NET's `X509Chain`, and the check before each send stays until the package drops Unity 6.

## Add the package

### From a Git URL

1. In Unity, open **Window > Package Manager**.
2. Click the **+** button and choose **Install package from git URL**.
3. Enter the URL and click **Install**:

```
https://github.com/fomoxa/com.fomoxa.networking.git
```

To pin a version, add a branch, tag or commit after `#`, for example `https://github.com/fomoxa/com.fomoxa.networking.git#<tag>`.

### From a local folder

To work against a local copy, choose **Install package from disk** in the same menu and select the package's `package.json`. Package Manager then adds a `file:` entry to `Packages/manifest.json`. You can also write that entry yourself. A path relative to the project's `Packages` folder works on every machine with the same folder layout:

```json
"com.fomoxa.networking": "file:../../com.fomoxa.networking"
```

## Create the settings asset

The package needs to know where your models are and where to write the generated code. Both folders are set in a `FomoxaSettings` asset.

Choose **Tools > Fomoxa > Setup**. The window proposes `Assets/Network/Models` and `Assets/Network/Generated`, the folders the tutorial uses. Click **Setup**. It creates both folders, an empty `.gitkeep` file in the models folder and `Assets/FomoxaSettings.asset` with the two paths, then runs code generation once. Afterwards the window shows the path of the settings asset, and **Setup** stays off while the project has one.

<figure><img src="../.gitbook/assets/screenshots/setup-window-install.png" alt="The Fomoxa Setup window in a new project. It says that the project has no FomoxaSettings asset. Models Folder is Assets/Network/Models, Generated Folder is Assets/Network/Generated, and the Setup button below them is on." width="460"><figcaption><p>The setup window before the click.</p></figcaption></figure>

To use other folders, change the two paths before you click **Setup**. To change them later, select the asset and edit its fields in the Inspector.

<figure><img src="../.gitbook/assets/screenshots/fomoxa-settings-inspector.png" alt="The Inspector of a FomoxaSettings asset with Models Folder set to Assets/Network/Models and Generated Folder set to Assets/Network/Generated." width="460"><figcaption><p>The settings asset used in the tutorial.</p></figcaption></figure>

| Field | Proposed by the window | Meaning |
|---|---|---|
| Models Folder | `Assets/Network/Models` | The folder `fomoxac` reads your models from |
| Generated Folder | `Assets/Network/Generated` | The folder the package writes codecs, adapters and lists to |

Keep exactly one `FomoxaSettings` asset in the project. With two, the package logs `more than one FomoxaSettings asset exists; keep exactly one` and generates nothing.

Commit the `.gitkeep` file. `fomoxac` stops when the models folder is missing, and Git does not keep empty folders. Unity ignores files whose names start with a dot.

## The Quickstart sample

The package has one sample, Quickstart: the game the [tutorial](tutorial/README.md) builds, with a `NetworkStatsDisplay` in the top-right corner that shows the connection, the tick and the traffic. It brings no settings asset and no generated code, so create the settings asset first.

1. Open **Window > Package Manager**, select Fomoxa Networking, open **Samples** and click **Import** next to Quickstart. Unity copies it under `Assets/Samples`, and the package generates the code for its player script.
2. Open the sample's `Scenes/Game.unity` and add it to the **Scene List** in **File > Build Profiles**.
3. In **Tools > Fomoxa > Setup**, click **Assign generated lists to the open scene**, then save the scene.
4. Enter Play Mode and click **Host**. Walk the capsule with the arrow keys and click **Jump**.

A second player needs a player build, as in [part 3 of the tutorial](tutorial/clients.md#3-add-a-second-client). The player script reads the keys with the Input Manager, so **Active Input Handling** in **Project Settings > Player > Other Settings** must be **Input Manager (Old)** or **Both**.

The sample uses the same classes and model names as the tutorial: `MyGame.Network.Player`, `MyGame.Network.Launcher`, `PlayerStats`, `PlayerInput` and `PlayerJump`. In a project that already has the tutorial's scripts, Unity reports the classes twice and the package reports the models twice, so delete the tutorial's `Player.cs` and `Launcher.cs` before you import the sample.

## How code generation works

The package generates code after every script compilation. You can also run it with **Tools > Fomoxa > Generate**.

<figure><img src="../.gitbook/assets/diagrams/code-generation.svg" alt="Your models, the package's system models, the RPC and state models and the message models of message and authenticator methods go into fomoxac. fomoxac writes codecs, NetSchema.cs, Handshake.cs and Runtime.cs. The package then writes codecs for Unity types, adapters, FomoxaAdapters.cs and FomoxaUnityRegistration.cs. The prefab and scene steps write the prefab and scene lists. At startup FomoxaUnityRegistration fills FomoxaRegistry.Default, which NetworkManager reads in Awake."><figcaption><p>What one generation reads and writes, and how the result reaches a NetworkManager.</p></figcaption></figure>

A generation goes through these steps:

1. The package copies its own models, such as the spawn and transform messages, into `FomoxaSystemModels/` at the project root, so that your models and its models form one schema.
2. For every RPC, it writes a model into `RpcModels/` inside the Generated Folder, for every behaviour with state or input fields, it writes their models into `StateModels/`, and for every message declared on a `NetworkMessageBehaviour` or a `NetworkAuthenticator`, it writes a model into `MessageModels/`. For every `[NetworkData]` class in the Models Folder, it writes an explicit model into `FomoxaDataModels/` at the project root.
3. It writes `fomoxa.toml` from the settings asset and runs `fomoxac`, which writes a codec for every model, `NetSchema.cs` with the message ids and fingerprints, `Handshake.cs` and `Runtime.cs`.
4. It writes codecs for the Unity types your models use, such as `Vector3`, into `UnityCodecs/`. The folder only appears once a model uses a Unity type. The codecs of the enums in your data classes go into `EnumCodecs/` in the same way.
5. It writes an adapter for every codec, `FomoxaAdapters.cs`, which registers them, and `FomoxaUnityRegistration.cs`, which runs that registration when Play Mode or a player starts.

The prefab and scene lists come from two separate steps, which run when you save a prefab, change a scene or the Build Profiles scene list, and before every player build. The [tutorial](tutorial/project-setup.md#3-make-the-player-prefab) shows when they matter. [Editor integration](../advanced/editor-integration.md) describes every step and every generated file.

You never call the registration yourself. When Play Mode or a player starts, `FomoxaUnityRegistration` registers the schema and the codecs in `FomoxaRegistry.Default`, and every `NetworkManager` reads them from there in `Awake`.

## Files to commit

| Path | Contents |
|---|---|
| `fomoxa.toml` | The `fomoxac` configuration, written from the settings asset. Edit the asset, not this file. |
| `FomoxaSystemModels/` | The package's own models. The folder is outside `Assets`, so Unity does not compile it. |
| `FomoxaDataModels/` | An explicit model for each `[NetworkData]` class, also outside `Assets`. It only appears once the project has such a class. |
| `.fomoxa/` | The schema files that `fomoxac` writes, such as `schema.json`. |
| Generated Folder | Everything listed above, plus the prefab list, the scene list, their constants and a scene file for each network scene. |

Commit all of them, so that a fresh clone compiles before the generator has run.

## Check the result

After Unity finishes compiling:

- The Console shows no error that starts with `[Fomoxa]`.
- The Generated Folder contains `NetSchema.cs`, `FomoxaAdapters.cs`, `FomoxaUnityRegistration.cs` and adapters such as `MessageBundleNetAdapter.cs`.

Whenever the schema changes, for example after you add a model, the package logs a `[Fomoxa]` warning that lists each change, such as `+ new message`, and whether it is compatible with builds made before it. This warning is expected and is not an error.

If generation failed, see [troubleshooting](troubleshooting.md#code-generation-fails).

The generated code lives in a namespace named after the last folder of the Generated Folder path. For `Assets/Network/Generated` that namespace is `Generated`, which is why the examples in this documentation start with `using Generated;`.

Continue with the [tutorial](tutorial/README.md).
