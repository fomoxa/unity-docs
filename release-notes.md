# Release notes

## 0.15.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.15.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.15.0` |
| `com.fomoxa.rpc` | 0.1.25; needs `com.fomoxa.networking` 0.15.0 or a later 0.15 patch | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.25` |
| `com.fomoxa.networking.rapier` | 0.7.11; needs `com.fomoxa.networking` 0.15.0 or a later 0.15 patch | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.11` |
| `com.fomoxa.networking.steam` | 0.1.19; needs `com.fomoxa.networking` 0.15.0 or a later 0.15 patch, and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.19` |
| `Fomoxa.Backend.Templates` | 0.1.4 | `dotnet new install Fomoxa.Backend.Templates::0.1.4` |

The directory and the gateway have no new version.

### Upgrading from 0.14.0

1. Update `com.fomoxa.rpc` to 0.1.25, `com.fomoxa.networking.rapier` to 0.7.11 and `com.fomoxa.networking.steam` to 0.1.19 together with the package. They accept every later 0.15 patch, so a patch of the package no longer needs new versions of them.
2. Let the Editor generate, and commit the result. Only `FomoxaStamp.cs` changes.
3. If you have a console server, install the .NET 10 SDK, change `TargetFramework` in the server's `.csproj` to `net10.0`, change the version in `Server~/global.json` to `10.0.100`, and use the `10.0` Docker images. Support for .NET 8 ended on November 10, 2026. See [the project](console-server/project.md).

Builds of 0.14.0 and 0.15.0 connect and play together. This was tested in both directions in .NET, with spawning, state, RPCs and input.

This change can affect your code:

- 55 types of layer 1 are now `internal`. They were public only for tests, and the API index marked most of them as "building block": the queues, the reliable channel, the sessions, the object tables, the clocks and the protocol classes such as `SessionProtocol`. Game code uses the managers and components and is not affected. Custom transports and physics backends keep their API.

### Added

- The page [versions and compatibility](getting-started/versions.md) says what a version number means, which builds play together and what 1.x will keep.
- `NetworkRuntime.IsCompatible` tells whether a package built for one version of `com.fomoxa.networking` works with another.

### Changed

- The console server and the backend template run on .NET 10.
- CI compares the public API with the last release, and plays the last release against the new code.

The release was tested in the Editor on Windows with Unity 6000.3.31f1 and 6000.5.7f1, and in .NET 10 console servers on Linux, trimmed and with Native AOT. IL2CPP and WebGL builds were not built again, because the runtime code changed only in the access of types and in one new method. macOS and Linux Editors were not tested.

## Companion releases after 0.14.0

`com.fomoxa.networking` stays at 0.14.0. These parts have a new version:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.rpc` | 0.1.24; needs `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.24` |
| `Fomoxa.Backend.Templates` | 0.1.3 | `dotnet new install Fomoxa.Backend.Templates::0.1.3` |
| Directory and gateway | tag `0.2.2`, source only | `https://github.com/fomoxa/gateway` |

### Upgrading

Nothing in your code changes, and old and new versions can talk to each other.

A backend you already made from the template keeps its copy of fRPC. To update it, copy `fomoxa-rpc/Fomoxa.Rpc/Context.cs` and `fomoxa-rpc/Fomoxa.Rpc/RpcCore.cs` from a backend made with 0.1.3.

### Added

- The directory has a setting `settle_seconds`. For that long after a start it gives out no new room, so the pods can register again and name the rooms they hold. Without it, a directory that restarted could send players to another pod while their room was occupied. The default is 0, which keeps the old behaviour. See [running the parts](deploy/cluster.md#running-the-parts).

### Fixed

- A connection whose handler waited for a `Task` woke up 5,000 times a second to look at it. That did not matter for short calls, but a call that waits for a match can take seconds. In a test with 300 players searching at once on three backends, half of them now wait less than 0.4 seconds, down from 3.7, and a backend uses about a seventh of the CPU time. This concerns servers made with `RpcServer`. Unity clients and pods run fRPC from their own loop and did not have the problem.

## 0.14.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.14.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.14.0` |
| `com.fomoxa.rpc` | 0.1.23; needs `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.23` |
| `com.fomoxa.networking.rapier` | 0.7.10; needs `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.10` |
| `com.fomoxa.networking.steam` | 0.1.18; needs `com.fomoxa.networking` 0.14.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.18` |

`Fomoxa.Backend.Templates`, the directory and the gateway have no new version.

### Upgrading from 0.13.0

1. Update `com.fomoxa.rpc` to 0.1.23, `com.fomoxa.networking.rapier` to 0.7.10 and `com.fomoxa.networking.steam` to 0.1.18 together with the package. The older versions report an error with the 0.14.0 package.
2. Let the Editor generate, and commit the result. It rewrites `FomoxaStamp.cs`. In a project with `[NetworkData]` classes it also adds `DataModels/` to the Generated Folder and removes `FomoxaDataModels/`, `EnumCodecs/` and the adapter files of those classes. A project without data classes gets no other change in its generated files.
3. After that, change numbers to enums where you want to. Doing both at once leaves compiler errors that the Editor clears by itself, but Unity in batch mode stops at them.

If a `[NetworkData]` class of yours has an enum field, rebuild the server and the clients together. The bytes are the same as in 0.13.0, but the fingerprint of that class is not, so builds of the two versions fail each other's handshake. Without such a class they pass it, because the messages of the package have not changed. Mixed versions were not tested.

These changes can affect your code:

- The generated `<Class>NetCodec` of a data class now takes the generated model instead of your class. Use the adapter `<Class>NetAdapter.Instance`, which still takes your class.
- A `[NetworkState]` field that holds a data class gets a new object with every update. Before, the update changed the object already in the field, so a reference that you kept to it changed too, and its `[NetworkIgnore]` fields kept their values. Keep local data outside such a class.
- A list of lists in a data class is now an error in the Console. It never worked, because `fomoxac` rejected it with a less clear message.
- The members of the public Editor classes `FomoxaDataScanner` and `DataDeclaration` changed. Only code that calls the generator from an Editor script is affected.
- A console server project that compiles files one by one needs the file of every data class and enum it uses, as before. Remove `FomoxaDataModels/` from it if you had excluded that folder.

### Added

- Enums work as RPC and message parameters, in authentication messages, in `[NetworkState]`, `[NetworkInput]` and `[NetworkReconcile]` fields, in `NetworkList` and `NetworkSet`, and as keys and values of `NetworkDictionary`. They need no attribute, do not have to be `public`, and travel as their underlying integer type. See [enums](messaging/models.md#enums).
- `List<T>` of an enum works in a data class.
- `NetworkState.UseEnum` registers an enum for collections in code that calls the registration API itself.

### Changed

- `[NetworkData]` classes and their enums can be in any runtime script under `Assets`, not only in the Models Folder. They can be `partial`, implement interfaces and use type aliases.
- Renaming, moving or deleting a data class, a field or an enum no longer causes a failed compilation, because the generated files do not name your types. The package's source generator writes the code that copies between your class and the generated model.
- A build whose data classes do not match their generated models stops with the compile error `FOMOXA036`.

### Fixed

- Turning an explicit `[Network]` model into a `[NetworkData]` class and changing its field types in the same edit left compiler errors that a new generation did not remove. The Editor now clears them.

The release was tested in the Editor on Windows with Unity 6000.3.31f1 and 6000.5.7f1, in a Windows player with IL2CPP and high managed stripping, and in .NET console servers on Linux, trimmed and with Native AOT. Data classes and enums were not tested in a WebGL build, and macOS and Linux Editors were not tested.

## 0.13.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.13.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.13.0` |
| `com.fomoxa.rpc` | 0.1.22; needs `com.fomoxa.networking` 0.13.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.22` |
| `com.fomoxa.networking.rapier` | 0.7.9; needs `com.fomoxa.networking` 0.13.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.9` |
| `com.fomoxa.networking.steam` | 0.1.17; needs `com.fomoxa.networking` 0.13.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.17` |

`Fomoxa.Backend.Templates`, the directory and the gateway have no new version.

### Upgrading from 0.12.4

Update `com.fomoxa.rpc` to 0.1.22, `com.fomoxa.networking.rapier` to 0.7.9 and `com.fomoxa.networking.steam` to 0.1.17 together with the package. The older versions report an error with the 0.13.0 package.

The Editor rewrites `FomoxaStamp.cs` with the new package version. Commit it. Your code and the other generated files do not change.

The messages of the package are the same as in 0.12.4, so builds of the two versions pass each other's handshake. Mixed versions were not tested.

You can turn your `[Network]` models into the new data classes one file at a time. [Explicit models](messaging/models.md#explicit-models) describes the steps and what keeps older builds connected.

### Added

- `[NetworkData]` on a class in the Models Folder replaces the wire type on every field. The package works the types out from the C# types and sends every `public` field and `{ get; set; }` property, and `[NetworkIgnore]` keeps one local. The generated codec, message id and fingerprint are the same as for an explicit model with the same names and types. See [data classes](messaging/models.md#data-classes).
- Data classes can hold enums, which travel as their underlying integer type. This follows version 1.2.0 of the Fomoxa specification.
- `[NetworkType("...")]` also goes on a field or property of a data class.

### Fixed

- Renaming a model class used by an RPC, a state field or a message left the project with compiler errors that a new generation did not remove, because the generated model kept the old name. The Editor now leaves that declaration out until the project compiles again.
- The documentation used `"f16"` as an example of a wire type, but `fomoxac` has no such type. The examples now use `"Array<u32>"`.

The data classes were tested in the Editor on Windows, and in .NET console servers on Linux, trimmed and with Native AOT. macOS and Linux Editors were not tested.

## 0.12.4

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.12.4 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.4` |
| `com.fomoxa.rpc` | 0.1.21; needs `com.fomoxa.networking` 0.12.4 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.21` |
| `com.fomoxa.networking.rapier` | 0.7.8; needs `com.fomoxa.networking` 0.12.4 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.8` |
| `com.fomoxa.networking.steam` | 0.1.16; needs `com.fomoxa.networking` 0.12.4 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.16` |

`Fomoxa.Backend.Templates`, the directory and the gateway have no new version.

### Upgrading from 0.12.3

Update `com.fomoxa.rpc` to 0.1.21, `com.fomoxa.networking.rapier` to 0.7.8 and `com.fomoxa.networking.steam` to 0.1.16 together with the package. The older versions report an error with the 0.12.4 package.

The Editor rewrites `FomoxaStamp.cs` with the new package version. Commit it. The API and the other generated files do not change.

The messages of the package are the same as in 0.12.3, so builds of the two versions pass each other's handshake. Mixed versions were not tested.

An imported Quickstart sample keeps its old prefab. To get the fix, delete the sample's folder under `Assets/Samples` and import the sample again.

### Fixed

- The capsule of the Quickstart sample was magenta in projects that use URP, because its prefab used the default material of the Built-in Render Pipeline. The prefab now has its own unlit material, and the capsule is orange in both pipelines. HDRP was not tested.

## 0.12.3

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.12.3 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.3` |
| `com.fomoxa.rpc` | 0.1.20; needs `com.fomoxa.networking` 0.12.3 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.20` |
| `com.fomoxa.networking.rapier` | 0.7.7; needs `com.fomoxa.networking` 0.12.3 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.7` |
| `com.fomoxa.networking.steam` | 0.1.15; needs `com.fomoxa.networking` 0.12.3 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.15` |

`Fomoxa.Backend.Templates`, the directory and the gateway have no new version.

### Upgrading from 0.12.2

Update `com.fomoxa.rpc` to 0.1.20, `com.fomoxa.networking.rapier` to 0.7.7 and `com.fomoxa.networking.steam` to 0.1.15 together with the package. The older versions report an error with the 0.12.3 package.

The Editor rewrites `FomoxaStamp.cs` with the new package version. Commit it. The API and the other generated files do not change.

The messages of the package are the same as in 0.12.2, so builds of the two versions pass each other's handshake. Mixed versions were not tested.

### Changed

- The four Unity packages now install on Unity 6000.3 (Unity 6.3 LTS) or later. Until now they needed 6000.5. They were tested on Windows with Unity 6000.3.31f1. Android, iOS and macOS builds were not tested with 6000.3.

## 0.12.2

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.12.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.2` |
| `com.fomoxa.rpc` | 0.1.19; needs `com.fomoxa.networking` 0.12.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.19` |
| `com.fomoxa.networking.rapier` | 0.7.6; needs `com.fomoxa.networking` 0.12.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.6` |
| `com.fomoxa.networking.steam` | 0.1.14; needs `com.fomoxa.networking` 0.12.2 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.14` |

`Fomoxa.Backend.Templates`, the directory and the gateway have no new version.

### Upgrading from 0.12.1

Update `com.fomoxa.rpc` to 0.1.19, `com.fomoxa.networking.rapier` to 0.7.6 and `com.fomoxa.networking.steam` to 0.1.14 together with the package. The older versions report an error with the 0.12.2 package.

The Editor rewrites `FomoxaStamp.cs` with the new package version. Commit it. The API and the other generated files do not change.

The messages of the package are the same as in 0.12.1, so builds of the two versions pass each other's handshake. Mixed versions were not tested. The fix is in the client, so players need a new build to get it.

### Fixed

- When a client called `StopConnection`, the server could report `TransportError` instead of `PeerClosed`. This happened over WebSocket and TCP, mostly behind a proxy. On a test network that delivers packets in clumps, it affected 69 of 960 leaves. With this release it affected none of 2,880. A player who quits the game behind a proxy can still show up as `TransportError`. See [Peers](connections/server.md#peers).

### Changed

- After `StopConnection` over TCP or WebSocket, the client keeps the old socket open until the server closes its side, for up to two seconds. The client is still `Stopped` as soon as the call returns and can connect again at once. A transport that you wrote yourself is kept the same way, so its `Receive` has to return `Closed` once the other side has closed.

## 0.12.1

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.12.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.1` |
| `com.fomoxa.rpc` | 0.1.18; needs `com.fomoxa.networking` 0.12.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.18` |
| `com.fomoxa.networking.rapier` | 0.7.5; needs `com.fomoxa.networking` 0.12.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.5` |
| `com.fomoxa.networking.steam` | 0.1.13; needs `com.fomoxa.networking` 0.12.1 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.13` |
| `Fomoxa.Backend.Templates` | 0.1.2 | `dotnet new install Fomoxa.Backend.Templates::0.1.2` |
| Directory and gateway | tag `0.2.1`, source only | `https://github.com/fomoxa/gateway` |

This release fixes the way generated code reads arrays from the network. Update public servers.

### Upgrading from 0.12.0

Update `com.fomoxa.rpc` to 0.1.18, `com.fomoxa.networking.rapier` to 0.7.5 and `com.fomoxa.networking.steam` to 0.1.13 together with the package. The older versions report an error with the 0.12.1 package.

The fix is in the generated code, so updating the package is not enough. The next code generation rewrites every generated file, and the Editor rewrites `FomoxaStamp.cs` with the new package version. Commit both, then rebuild the server and the clients.

The bytes on the wire and the fingerprints did not change, so 0.12.0 and 0.12.1 builds pass each other's handshake. Mixed versions were not tested.

If you wrote a codec by hand, `reader.ReadArrayCount()` now takes the smallest number of bytes that one element can use. Pass 1 when you do not know it. Models and components do not change.

A backend made from an older template keeps its old `fomoxac`. Copy `tools/fomoxac/` from a backend made with 0.1.2, set `fomoxac = "0.2.4"` in both `fomoxa.toml` files, and build again.

### Fixed

- A short message could claim an array with millions of elements, and generated code created them all. In a test, a 4-byte message made the decoder allocate more than 1 GB. The count is now compared with the bytes left in the message before anything is allocated.
- A message with models nested very deeply could overflow the stack and stop the process. A model can now be nested 64 levels deep at most. Encoding a deeper one throws `InvalidOperationException`.
- When a model nested in a field or an array ended early, its missing fields were read as zero, or as the bytes of the next element. Now only the message itself can end before its last fields, and anything else is an error.

### Changed

- Code generation stops with an error for two kinds of model that could not work: an array of a model that has no bytes on the wire, and a model that contains itself without an array in between.

### fomoxac 0.2.4

The package bundles `fomoxac` 0.2.4 for Windows x64, Linux x64 and macOS.

### Fomoxa.Backend.Templates 0.1.2

The template bundles the same `fomoxac` and the fRPC code that `com.fomoxa.rpc` has had since 0.1.6, described under [com.fomoxa.rpc 0.1.6](#comfomoxarpc-016).

## 0.12.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.12.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.0` |
| `com.fomoxa.rpc` | 0.1.17; needs `com.fomoxa.networking` 0.12.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.17` |
| `com.fomoxa.networking.rapier` | 0.7.4; needs `com.fomoxa.networking` 0.12.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.4` |
| `com.fomoxa.networking.steam` | 0.1.12; needs `com.fomoxa.networking` 0.12.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.12` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.11.2

Update `com.fomoxa.rpc` to 0.1.17, `com.fomoxa.networking.rapier` to 0.7.4 and `com.fomoxa.networking.steam` to 0.1.12 together with the package. Only the package version they accept changed, and the older versions report an error with the 0.12.0 package.

The package has three new messages of its own: `ObjectIdGrant`, `OwnershipRequest` and `OwnershipAnswer`. The first code generation after the update writes their code. After the next compilation the Editor rewrites `FomoxaStamp.cs` with the new version and schema; commit both, or a console build fails with `FOMOXA035`. In batch mode, run the generation twice, because the first run writes the code and the second one writes `FomoxaStamp.cs`:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

The messages that 0.11.2 already had did not change, so a 0.11.2 build and a 0.12.0 build pass each other's handshake. A server sends `ObjectIdGrant` only when Predicted Spawn Ids is above 0, and a client sends the other two only when it calls `TakeOwnership`. Before you use either, rebuild the server and the clients together. Mixed versions were not tested.

Code that uses the package's components does not change. The backend contract has two new members for objects that a client spawns: `IServerEntityBackend.CreatePredicted` and `IClientEntityBackend.PreparePredicted`. Only a backend other than the Unity and console backends of the package is affected.

### Added

- A `NetworkObject` can list its own Observer Rules. When the list is not empty, it replaces the Observer Rule of the `NetworkManager` for that object, and a peer observes the object only when every rule in the list says so. The periodic recalculation only visits objects with a rule that rebuilds periodically. See [rules of one object](objects/observers.md#rules-of-one-object).
- RPC options: `ExcludeOwner` skips the owner in an observers RPC, `RunLocally` also runs the method on the side that sends it, and `BufferLast` keeps the last observers call for clients that start observing the object later. See [options](messaging/rpc.md#options).
- `[NetworkStateModel(Readers = StateReaders.Owner)]` sends the state and the collections of a behaviour only to the owner of the object, and `SendInterval` sends them every few ticks. See [sending state to the owner only](synchronization/state.md#sending-state-to-the-owner-only) and [sending state less often](synchronization/state.md#sending-state-less-often).
- A client can spawn an object with `ClientManager.Spawn` and predict it at once. The server keeps a number of object ids for each client (Predicted Spawn Ids on the `NetworkManager`), the prefab must have Allow Predicted Spawn on, and `ServerManager.PredictedSpawnFilter` can refuse a spawn. See [spawning from a client](objects/spawning.md#spawning-from-a-client).
- A client can take ownership of an object with `ClientManager.TakeOwnership` or `NetworkObject.TakeOwnership()` and predict it before the server answers. The prefab must have Allow Take Ownership on, and `ServerManager.OwnershipRequestFilter` can refuse the request. See [taking ownership from a client](objects/ownership.md#taking-ownership-from-a-client).

## 0.11.2

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.11.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.2` |
| `com.fomoxa.rpc` | 0.1.16; needs `com.fomoxa.networking` 0.11.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.16` |
| `com.fomoxa.networking.rapier` | 0.7.3; needs `com.fomoxa.networking` 0.11.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.3` |
| `com.fomoxa.networking.steam` | 0.1.11; needs `com.fomoxa.networking` 0.11.2 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.11` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.11.1

Update `com.fomoxa.rpc` to 0.1.16, `com.fomoxa.networking.rapier` to 0.7.3 and `com.fomoxa.networking.steam` to 0.1.11 together with the package. Only the package version they accept changed, and the older versions report an error with the 0.11.2 package.

Your code does not change. The Editor rewrites `FomoxaStamp.cs` with the new package version; commit it, or a console build fails with `FOMOXA035`. The messages of the package are the same as in 0.11.1, so builds of the two versions pass each other's handshake. Mixed versions were not tested.

### Servers now listen on IPv6

After the update, a server that uses UDP, encrypted UDP, TCP or WebSocket also accepts clients over IPv6, on the same port number as before. A firewall that only has IPv4 rules does not filter that traffic. Before you update a public server, check its IPv6 firewall rules, and open or block the port there. The package has no setting to turn IPv6 off; to keep a server on IPv4 only, block the port for IPv6 or turn off IPv6 on the machine.

An encrypted UDP server now fails to start when another program already uses its port over IPv6. The other transports accept IPv4 only in that case and log it.

IPv6 was tested on Windows and Linux. macOS, Android, iOS, networks that translate IPv6 to IPv4 (NAT64), and IPv6 through `fomoxa-gateway` and the backend were not tested.

### Added

- Servers accept IPv4 and IPv6 clients on one port. See [IPv4 and IPv6](connections/transports/README.md#ipv4-and-ipv6).

### Fixed

- A UDP or encrypted UDP client always used the first address of a host name, so it could not connect from a network that only has IPv6 when the name also had an IPv4 address. It now uses the first address that the operating system has a route to. If no address has a route, it stops at once with `TransportError`.
- A server that uses `MultiNetworkTransport` kept a few bytes for every connection it had accepted until it stopped.

## 0.11.1

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.11.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.1` |
| `com.fomoxa.rpc` | 0.1.15; needs `com.fomoxa.networking` 0.11.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.15` |
| `com.fomoxa.networking.rapier` | 0.7.2; needs `com.fomoxa.networking` 0.11.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.2` |
| `com.fomoxa.networking.steam` | 0.1.10; needs `com.fomoxa.networking` 0.11.1 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.10` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.11.0

Update `com.fomoxa.rpc` to 0.1.15, `com.fomoxa.networking.rapier` to 0.7.2 and `com.fomoxa.networking.steam` to 0.1.10 together with the package. Only the package version they accept changed, and the older versions report an error with the 0.11.1 package.

Your code does not change. The Editor rewrites `FomoxaStamp.cs` with the new package version; commit it, or a console build fails with `FOMOXA035`. The messages of the package are the same as in 0.11.0, so builds of the two versions pass each other's handshake. Mixed versions were not tested.

### Fixed

- A WebGL build on Unity 7 stopped in `il2cpp.exe` with an error about `ECDsa::ExportParameters`. During a build on Unity 7, the package now keeps one method of .NET's `ECDsa` class, which avoids the error. An `Assets/link.xml` that you added only for this error is no longer needed. [Troubleshooting](getting-started/troubleshooting.md#webgl-build-fails-on-unity-7) has the full message and the fix for 0.11.0.

### Unity 7

The package was tested with the Unity 7 beta 7000.0.0b2 on Windows: the EditMode tests, and a WebGL build that connected from the browser with and without encryption. Android, iOS, macOS and Linux were not tested on Unity 7.

Unity 7 writes a `global.json` to the root of the project, which can stop the `dotnet` commands of a console server inside the project. Give the console project [its own `global.json`](console-server/project.md#the-net-sdk-version).

## 0.11.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.11.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.0` |
| `com.fomoxa.rpc` | 0.1.14; needs `com.fomoxa.networking` 0.11.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.14` |
| `com.fomoxa.networking.rapier` | 0.7.1; needs `com.fomoxa.networking` 0.11.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.1` |
| `com.fomoxa.networking.steam` | 0.1.9; needs `com.fomoxa.networking` 0.11.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.9` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.10.0

Update `com.fomoxa.rpc` to 0.1.14, `com.fomoxa.networking.rapier` to 0.7.1 and `com.fomoxa.networking.steam` to 0.1.9 together with the package. Only the package version they accept changed. With the 0.11.0 package, `com.fomoxa.rpc` 0.1.13 reports an error when it generates code, Rapier 0.7.0 throws a version error when it creates its worlds, and Steam 0.1.8 throws one when the `NetworkManager` creates the transport.

The package's own message `AnimatorState` has a new last field, `LayerStarts`. The first code generation after the update rewrites the generated code of `AnimatorState` and reports it as `COMPATIBLE: append-only field`. After the next compilation the Editor rewrites `FomoxaStamp.cs` with the new version and schema; commit both, or a console build fails with `FOMOXA035`. In batch mode, run the generation twice, because the first run writes the code and the second one writes `FomoxaStamp.cs`:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

Because the new field comes last, a 0.10.0 build and a 0.11.0 build pass each other's handshake. A 0.10.0 client ignores `LayerStarts` and applies layer states only when an object appears, so it does not show the states that an [animation timeline](synchronization/animation-timeline.md) starts with `Play`. Once you use a timeline, rebuild the server and the clients together. Mixed versions were not tested.

When an object without an animation timeline appears on a client, its `NetworkAnimator` now plays the current state of each layer after `OnStartClient` has run on every behaviour of the object. Code that reads the state of the `Animator` in the `OnStartClient` of another behaviour sees the entry state; read it later, for example in `Update`.

### Added

- An `AnimatorTimeline`, declared in shared code, lists the states of an Animator Controller with their lengths and events. The server runs it every tick, on a Unity server and on a console server: `NetworkAnimator.Play` starts a state, `GetCurrentState`, `GetNormalizedTime` and `IsFinished` read it, and `OnAnimatorEvent` on every behaviour of the object receives its events. Clients play every state that the server starts, including a restart of the same state. See [animation timeline](synchronization/animation-timeline.md).
- `AnimatorDescriptions.Compare(controller, timeline)` in `Fomoxa.Unity.Editor` compares the states, lengths, loop flags and events of a timeline with the controller in an EditMode test. See [check the timeline against the controller](synchronization/animation-timeline.md#check-the-timeline-against-the-controller).
- [Converting Unity server code](console-server/converting.md#root-motion) shows how to replace root motion with movement in shared code that reads the timeline.

## 0.10.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.10.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.10.0` |
| `com.fomoxa.rpc` | 0.1.13; needs `com.fomoxa.networking` 0.10.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.13` |
| `com.fomoxa.networking.rapier` | 0.7.0; needs `com.fomoxa.networking` 0.10.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.0` |
| `com.fomoxa.networking.steam` | 0.1.8; needs `com.fomoxa.networking` 0.10.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.8` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.9.0

Update `com.fomoxa.rpc` to 0.1.13, `com.fomoxa.networking.rapier` to 0.7.0 and `com.fomoxa.networking.steam` to 0.1.8 together with the package. With the 0.10.0 package, `com.fomoxa.rpc` 0.1.12 reports an error when it generates code, Steam 0.1.7 throws a version error when the `NetworkManager` creates the transport, and Rapier 0.6.0 does not compile, because its `RapierScenes` lacks the new member `BodiesAttached` of `IPhysicsScenes`.

The Editor generates the same models and codecs as 0.9.0. After the first compilation with 0.10.0 it rewrites `FomoxaStamp.cs` with the new version; commit it, or a console build fails with `FOMOXA035`. System messages did not change, so the schema fingerprint of a project stays the same and a 0.9.0 build and a 0.10.0 build pass each other's handshake. Mixed versions were not tested.

The `NetworkManager` has a new field, Run In Background, which is on by default. When the server or the client of the manager starts, it sets `Application.runInBackground` to `true`, so a game whose player setting was off now keeps running while its window is in the background. Turn the field off to keep the player setting in charge. See [troubleshooting](getting-started/troubleshooting.md#the-game-stops-while-its-window-is-in-the-background).

Other changes that can need code:

- Console server: `PrefabOptions.Body2D` and `PrefabOptions.Body` are replaced by `PrefabOptions.Bodies`, a `PrefabBodies`. Write `Bodies = new PrefabBodies(body2D: ...)` or `new PrefabBodies(body: ...)`. See [bodies of prefabs](console-server/physics.md#bodies-of-prefabs).
- Editor tests: `BodyDescriptions.Compare(prefab, body2D, body)` is now `BodyDescriptions.Compare(prefab, bodies)`, with the same `PrefabBodies` that the console code registers.
- A physics backend of your own: the constructors of `RayHit` and `RayHit2D` take the index of the hit collider after the body, and `IPhysicsScenes` has `BodiesAttached`, which runs after the root body and every child body of an object were added. The constructors of `NetworkRayHit` and `NetworkRayHit2D` take the collider index too. See the [physics API](reference/physics.md#interfaces).
- Rapier joints in code: `JointKind` is gone, and a `JointDesc` or `JointDesc2D` describes each axis. Replace `NetworkJoints.Create(JointKind.Revolute, ...)` with `NetworkJoints.Revolute(...)`, and likewise for the other kinds. `WithLimit(limit)`, `WithSwingLimits(y, z)` and `WithMotor(motor)` become `WithLimit(axis, min, max)` and `WithMotor(axis, motor)`; `WithLength` is gone, so create a rope with `Rope(anchorA, anchorB, maxLength)`. The properties `Kind`, `Limit`, `SwingLimitY`, `SwingLimitZ`, `Motor`, `Length`, `Stiffness` and `Damping` are replaced by `MotionOf`, `LimitOf` and `MotorOf`: the length of a rope is the upper limit of `JointAxis.LinearX`, and the stiffness and damping of a spring are in the motor of that axis. See [joints from code](rapier/joints.md#joints-from-code).

### Added

- **Tools > Fomoxa > Setup** opens a window that creates the settings asset and both folders and runs code generation, adds a `NetworkManager` with a UDP transport to the open scene, and assigns the generated prefab and scene lists to the managers of the open scene. See [installation](getting-started/installation.md#create-the-settings-asset).
- The Quickstart sample, the game that the tutorial builds, with a `NetworkStatsDisplay`. Import it from the Package Manager. See [the Quickstart sample](getting-started/installation.md#the-quickstart-sample).
- The tutorial moves the player with the arrow keys through input fields, and the server applies the input.
- Prefabs on a console server can have child bodies: `PrefabBodies` declares the root body and the child bodies, and `BehaviourPlacement.OnBody` puts a behaviour on a child body. `BodyDescriptions.Compare` checks the child bodies against the prefab. See [several bodies](console-server/physics.md#several-bodies).
- `ColliderIndex` on the hits of raycasts and shape casts tells which collider of a body was hit, in Unity and on a console server. See [physics queries](physics/queries.md#raycast-and-shapecast).
- Rapier supports joints of prefabs on a console server, declared with `SetPrefabJoints`, `PrefabJoint` and `PrefabJoint2D` and compared with the prefab by `JointDescriptions.Compare`. See [joints of prefabs](rapier/joints.md#joints-of-prefabs-on-a-console-server).
- Rapier joints can break. A joint component with a finite Break Force or Break Torque breaks when the force or torque that holds it is above the threshold. In code, `WithBreak` and `WithBreakReport` set the thresholds, and `IsBroken`, `CollectBrokenJoints` and the event `RapierScenes.JointBroken` report the joints that broke. See [breaking joints](rapier/joints.md#breaking-joints).
- Rapier converts `ConfigurableJoint`, with its Motion settings, limits and drives per axis. See [ConfigurableJoint](rapier/joints.md#configurablejoint).

## 0.9.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.9.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.9.0` |
| `com.fomoxa.rpc` | 0.1.12; needs `com.fomoxa.networking` 0.9.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.12` |
| `com.fomoxa.networking.rapier` | 0.6.0; needs `com.fomoxa.networking` 0.9.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.6.0` |
| `com.fomoxa.networking.steam` | 0.1.7; needs `com.fomoxa.networking` 0.9.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.7` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.8.0

Update `com.fomoxa.rpc` to 0.1.12, `com.fomoxa.networking.rapier` to 0.6.0 and `com.fomoxa.networking.steam` to 0.1.7 together with the package. With the 0.9.0 package, `com.fomoxa.rpc` 0.1.11 reports an error when it generates code, Steam 0.1.6 throws a version error when the `NetworkManager` creates the transport, and Rapier 0.5.0 does not compile, because its `RapierPhysics` lacks the new abstract members of `NetworkPhysics`.

`NetworkManager`, `NetworkObject`, `NetworkBehaviour`, `NetworkMessageBehaviour`, `NetworkAuthenticator`, `NetworkTransform`, `NetworkAnimator`, `NetworkCollision`, `NetworkTrigger`, `NetworkCollision2D`, `NetworkTrigger2D`, `ObserverRange` and `PrefabRegistry` moved from the namespace `Fomoxa.Unity` to `Fomoxa.Networking`, so that a class that uses them compiles in Unity and in a console server. They stay in the assembly `Fomoxa.Unity`, and the other types of `Fomoxa.Unity`, such as the transports, `NetworkBody` and `RigidbodyPhysics`, keep their namespace. The message attributes `[ServerMessage]`, `[ClientMessage]`, `[ServerAuthenticationMessage]` and `[ClientAuthenticationMessage]` moved from `Fomoxa.Unity` to `Fomoxa.Networking` too, into the assembly `Fomoxa.Networking`. A file that reaches these types through `using Fomoxa.Unity;` alone stops compiling with CS0246; add `using Fomoxa.Networking;`. The [API index](reference/api.md) lists every type with its namespace and assembly.

`Fomoxa.Networking` has new types: `FomoxaMath`, `BoundingBox`, `BoundingBox2D`, `TickTimer`, `SeededRandom` and `NetworkContact`. If a file also imports a type of the same name from another namespace, the compiler reports CS0104; write the full name of the one you mean.

The Editor generates the same models and codecs as 0.8.0. After the first compilation with 0.9.0 it also writes `FomoxaStamp.cs` into the generated folder; commit it with the rest of the generated code. Only a build outside Unity checks the file.

System messages did not change, so the schema fingerprint of a project stays the same and a 0.8.0 build and a 0.9.0 build pass each other's handshake. Mixed versions were not tested.

`EntityBehaviour`, `StandaloneEntity`, `StandalonePrefabs`, `StandaloneBehaviours` and `StandaloneRuntime` are internal now, so a console server written on them does not compile. Write it on the server API instead, with the behaviour classes that the Unity project already has, as [writing the server](console-server/runtime.md) describes. A console build fails with `FOMOXA034` when the generated code has no `FomoxaStamp.cs`, and with `FOMOXA035` when the file comes from another package version or schema; open the Unity project once or run **Tools > Fomoxa > Generate**. See [generated code](console-server/project.md#generated-code).

Other changes that can need code:

- A physics backend of your own must implement the new members. `IPhysicsWorld` and `IPhysicsWorld2D` have `SetEnabled`, `IsEnabled`, `SetCollisionIgnored` and `GetBounds`; `IPhysicsScenes` has `WorldOf`, `WorldOf2D`, `EntityOf`, `SetContactTracker` and `CollectTouching`; `NetworkPhysics` has the abstract members `WorldOf`, `WorldOf2D`, `ObjectOf` and `ForgetBodies`. See the [physics API](reference/physics.md#interfaces).
- `INetworkEntity.EntityBehaviours` is gone. The managers reach the behaviours of an object through an internal interface, so only the Unity and console backends of the package can spawn objects.

### Added

- The server API: one `NetworkBehaviour` class compiles in Unity and in a console server that runs without Unity. On the console, `ServerRunner` and `ServerRunnerOptions` start the server, `Listen` and `StopOnSignal` let a program start listening and handle stop signals itself, and `Prefabs.Register` and `Prefabs.RegisterSceneBehaviour` give it the prefabs and scene objects. See [console server](console-server/overview.md) and [writing the server](console-server/runtime.md).
- Members that shared code uses, in Unity too: the pose, parent and behaviour lookups of `NetworkObject`, `NetworkBehaviour.Log`, `NetworkManager.FindBehaviours` and `TryGetObject`, `Prefabs.Take` with a prefab id, `TimeManager.TickTime`, `NetworkLog.Info`, and `OnContactEnter` and `OnContactExit` with a `NetworkContact` on the contact components. See [shared types](console-server/reference.md#shared-types).
- `FomoxaMath`, `BoundingBox`, `BoundingBox2D`, `TickTimer` and `SeededRandom`, for code that runs on both sides. See [helpers](console-server/reference.md#helpers).
- A console server can be trimmed and compiled with Native AOT. See [publishing](console-server/project.md#publishing).
- A page on [converting Unity server code](console-server/converting.md) to shared classes, with an example and tables of what replaces each Unity API.
- The console errors about a prefab or a scene behaviour that has no factory name `Prefabs.Register` and `Prefabs.RegisterSceneBehaviour`.

## 0.8.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.8.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.8.0` |
| `com.fomoxa.rpc` | 0.1.11; needs `com.fomoxa.networking` 0.8.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.11` |
| `com.fomoxa.networking.rapier` | 0.5.0; needs `com.fomoxa.networking` 0.8.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.5.0` |
| `com.fomoxa.networking.steam` | 0.1.6; needs `com.fomoxa.networking` 0.8.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.6` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.7.0

Update `com.fomoxa.rpc` to 0.1.11, `com.fomoxa.networking.rapier` to 0.5.0 and `com.fomoxa.networking.steam` to 0.1.6 together with the package. With the 0.8.0 package, `com.fomoxa.rpc` 0.1.10 reports an error when it generates code, Steam 0.1.5 throws a version error when the `NetworkManager` creates the transport, and Rapier 0.4.1 does not compile, because its worlds lack the query poses that lag compensation needs.

New messages carry parent changes, nested objects, the owner's animation and runs of reliable object messages, and the field of `ObjectFrame` that holds the items is now called `Items` instead of `Data`. A 0.7.0 build and a 0.8.0 build refuse each other with `HandshakeFailure.SchemaConflict`, so update the server and every client build at the same time.

The first code generation after the update rewrites the generated code of `ObjectFrame` and adds the code of the new messages; commit it and build your console servers from it. Code that 0.7.0 generated still compiles with 0.8.0, with warning CS0618 because it uses `ObjectFrame.Data`. `ObjectFrame.Data` stays as an obsolete name for `Items` and is not sent; the next minor version removes it. In batch mode, run the generation once:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

`TransformFrame.Data`, the obsolete name that 0.7.0 kept, is gone. A project whose generated code still comes from 0.6.0 does not compile with 0.8.0: generate once with 0.7.0 first, or change `Data` to `Items` in its `TransformFrameNetCodec.cs`.

Other changes that can need code:

- A `NetworkTransform` shows remote objects a fixed Interpolation Ticks behind `TimeManager.ViewTick` once the client's clock is synchronized. Before, the delay varied between 0 and Interpolation Ticks, so remote objects can now appear slightly later than before. See [client behavior](synchronization/transform.md#client-behavior).
- A client drops a reconcile state that arrives after a newer one was handled for the same behaviour. See [reconciliation](prediction/reconciliation.md).
- `IPhysicsWorld` and `IPhysicsWorld2D` have two new members, `SetQueryPose` and `ClearQueryPose`, so a physics backend of your own must implement them. See the [physics API](reference/physics.md#interfaces).
- The backend contract has new members for parents and nested objects: `IClientEntityBackend.PlaceNested` and `SetParent`, a parent argument on `PlaceSceneObject`, and `HasDynamicBody`, `SetParent`, `NestedParentOf`, `CollectNestedToSpawn` and `EndNested` on `IServerEntityBackend`. Only a backend other than the Unity and console backends of the package is affected.

### Added

- [Nested objects](objects/parenting.md#nested-objects): a prefab or a scene can have `NetworkObject` components below its root, each with its own object id, owner and behaviours.
- `ServerManager.SetParent` re-parents a spawned object under another one, and the clients follow. See [re-parent at run time](objects/parenting.md#re-parent-at-run-time).
- A [built-in pool](objects/spawning.md#built-in-pool): Pooled and Warmup Count on the `NetworkObject`, and `Prefabs.Take` and `Return` on the server.
- [Lag compensation](physics/lag-compensation.md): Lag Compensated on the `NetworkObject`, `NetworkHitboxes`, `TimeManager.ViewTick` and `ServerManager.Rewind`. The Rapier backend gives its worlds query poses for it.
- Owner Authority on `NetworkAnimator`, with `OwnerStateFilter`. See [letting the owner decide](synchronization/animator.md#letting-the-owner-decide).
- `ClientManager.LocalPeerId` and `OnLocalPeerAssigned` give a client its own peer id. See [client](connections/client.md#objects-and-timing).
- The components of the packages show the Fomoxa logo as their icon in the Inspector.

### Bandwidth

- Reliable object messages with the same message id that follow each other in a flush, such as one RPC sent to many objects in a row, travel in one `ReliableObjectFrame` with one sequence number and one acknowledgement. A reliable RPC with 4 bytes of arguments takes 6 bytes per object instead of 8 when the ids of the objects are close together. See [send queue and bundles](concepts/networking-model.md#send-queue-and-bundles).

## 0.7.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.7.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.7.0` |
| `com.fomoxa.rpc` | 0.1.10; needs `com.fomoxa.networking` 0.7.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.10` |
| `com.fomoxa.networking.rapier` | 0.4.1; needs `com.fomoxa.networking` 0.7.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.4.1` |
| `com.fomoxa.networking.steam` | 0.1.5; needs `com.fomoxa.networking` 0.7.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.5` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.6.0

Update `com.fomoxa.rpc` to 0.1.10, `com.fomoxa.networking.rapier` to 0.4.1 and `com.fomoxa.networking.steam` to 0.1.5 together with the package. Only the package version they accept changed. With the 0.7.0 package, `com.fomoxa.rpc` 0.1.9 reports an error when it generates code, Rapier 0.4.0 throws a version error when it creates its worlds, and Steam 0.1.4 throws one when the `NetworkManager` creates the transport.

Transform updates use a new byte layout, and a new message, `ObjectFrame`, carries object messages that share a message id. The field of `TransformFrame` that holds the updates is now called `Items` instead of `Data`, so a 0.6.0 build and a 0.7.0 build refuse each other with `HandshakeFailure.SchemaConflict`. Update the server and every client build at the same time.

The first code generation after the update rewrites the generated code of `TransformFrame` and adds the code of `ObjectFrame`; commit it and build your console servers from it. The code that 0.6.0 generated still compiles with 0.7.0, with warning CS0618 because it uses `TransformFrame.Data`, so you do not need to edit it. The Editor generates after it compiles the project. In batch mode, run the generation once:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

`TransformFrame.Data` stays as an obsolete name for `Items` and is not sent. The next minor version removes it, so code of your own that reads it should use `Items`.

### Bandwidth

- A transform update leaves out the position axes that did not change. An axis that has stopped changing is still included in the position updates of the next 2 ticks, in case one is lost. When the ids of the objects are close together, an update of an object that moves along one axis takes 5 bytes instead of 13. See [how it works](synchronization/transform.md#how-it-works).
- The items of a `TransformFrame` and of an `ObjectFrame` name their object with one byte when its id is 1 to 255 above the id of the previous item, and leave out a behaviour index of 0. Transform items also leave out a generation of 0.
- Object messages with the same message id in one flush travel in one `ObjectFrame`, see [send queue and bundles](concepts/networking-model.md#send-queue-and-bundles). A reliable RPC with 4 bytes of arguments, called on many objects whose ids are close together, takes 8 bytes per object instead of 19. The [traffic counters](advanced/debugging.md#traffic-counters) still count each message in the row of its own id.

## 0.6.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.6.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.6.0` |
| `com.fomoxa.rpc` | 0.1.9; needs `com.fomoxa.networking` 0.6.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.9` |
| `com.fomoxa.networking.rapier` | 0.4.0; needs `com.fomoxa.networking` 0.6.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.4.0` |
| `com.fomoxa.networking.steam` | 0.1.4; needs `com.fomoxa.networking` 0.6.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.4` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.5.0

Update `com.fomoxa.rpc` to 0.1.9, `com.fomoxa.networking.rapier` to 0.4.0 and `com.fomoxa.networking.steam` to 0.1.4 together with the package. With the 0.6.0 package, `com.fomoxa.rpc` 0.1.8 reports an error when it generates code, Rapier 0.3.0 does not compile, and Steam 0.1.3 throws a version error when the `NetworkManager` creates the transport.

Three of the package's own messages changed: `SceneLoad` names scene instances, and `ObjectSpawn` and `ObjectSceneSpawn` carry the instance an object is in. A new message, `ObjectSceneMove`, moves an object between instances, and transforms of moving objects now travel in a new message, `TransformFrame`, which replaces `TransformUpdate`. The fields of `SceneLoad` no longer match those of 0.5.0, so a 0.5.0 build and a 0.6.0 build refuse each other with `HandshakeFailure.SchemaConflict`. Update the server and every client build at the same time. The first code generation after the update rewrites the generated code of these messages and removes the files of `TransformUpdate`; commit it and build your console servers from it.

Unity in batch mode stops before that generation, because the generated code of 0.5.0 no longer compiles and batch mode exits on compiler errors. If your project is only ever built in batch mode, open it in the Editor once, or run the generation twice:

```
Unity -batchmode -nographics -ignorecompilererrors -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

The first run exits with code 0 although the compilation failed. Your scripts did not compile, so it cannot see your behaviours: it reports the models that come from your scripts as `BREAKING: message removed` and deletes their generated code. The second run compiles cleanly, writes those models back and reports them as `COMPATIBLE: new message`. Commit the result of the second run. The second run creates the generated files of those models again, so their `.meta` files have new GUIDs. Generated code contains no components, so no scene or prefab refers to those GUIDs.

The server can now hold several instances of one scene asset, and every scene call except loading names an instance, a `NetworkScene`, see [instances](objects/scenes.md#instances). Scene ids still name the asset, and the load calls still take them. Replace the scene calls as follows:

| 0.5.0 | 0.6.0 |
|---|---|
| `ServerManager.Scenes.LoadGlobal(sceneIds)`, which returned nothing | The same call, which returns the `NetworkScene` of each instance |
| `UnloadGlobal(sceneIds)` | `UnloadGlobal(scenes)`, with the instances that `LoadGlobal` returned |
| `LoadForPeers(sceneId, peerIds)`, which added peers to a scene that was already loaded | `Load(sceneId, peerIds)`, which creates a new instance every time and returns it. `AddPeers(scene, peerIds)` gives an existing instance to more peers |
| `UnloadForPeers(sceneId, peerIds)` | `RemovePeers(scene, peerIds)` |
| `Unload(sceneId)` | `Unload(scene)` |
| `Global`, `Contains`, `IsGlobal`, `HasLoaded`, `PeersOf`, `OnLoaded` and `OnLoadFailed` with scene ids | The same members with `NetworkScene`. `SceneIdOf(scene)` returns the scene id of an instance, and `InstancesOf(sceneId)` the instances of an asset |
| `ServerManager.Scenes.TryGetScene(sceneId, out Scene scene)` | `TryGetScene(networkScene, out Scene scene)`, on `ServerManager.Scenes` and on the new `ClientManager.Scenes` |
| `ISceneLoader.Load(loaded, failed)` | `Load(SceneLoadRequest request, Action<float> progress, Action<Scene> loaded, Action<Exception> failed)`. Load with `request.Physics` and pass `loaded` the `Scene` of this load, see [custom loaders](objects/scenes.md#custom-loaders) |
| `ObjectMismatchArgs.SceneId` | `ObjectMismatchArgs.Scene` |
| Console server: `StandaloneEntity.SceneId` | `StandaloneEntity.Scene` |

Every instance is loaded with `ScenePhysics.Shared` unless you pass `ScenePhysics.Own`, and a scene asset can have only one `Shared` instance at a time, so a second `Shared` instance of the same asset throws `ArgumentException`. Load rooms of one map with `Own`, see [physics of an instance](objects/scenes.md#physics-of-an-instance).

Code that implements the package's contracts itself changes as well. A scene host takes the `NetworkScene`, its `ScenePhysics` and a progress callback in `TryLoad`, and the `NetworkScene` in `Unload`. `IServerEntityBackend.SceneIdOf` became `SceneOf`, which returns a `NetworkScene`, and `IServerEntityBackend` and `IClientEntityBackend` have a new `MoveToScene`. A physics backend implements `IPhysicsScenes` with `NetworkScene` arguments (`LoadScene(scene, file)`, `UnloadScene(scene)`, `AddStatic`, `AddBody`) and the new abstract `NetworkPhysics.MoveBodies`. With Rapier, `RapierScenes.WorldOf` and `WorldOf2D` take a `NetworkScene`; `TryGetNetworkScene(gameObject.scene, out NetworkScene scene)` on `ServerManager.Scenes` or `ClientManager.Scenes` finds it from a Unity scene.

### Added

- Several instances of one scene asset at the same time, for example one per match, each reaching only the peers that loaded it. See [network scenes](objects/scenes.md#instances).
- `ScenePhysics.Own` gives an instance its own 3D and 2D physics worlds, so rooms of one map do not collide. The Rapier backend gives every instance its own Rapier worlds. See [physics of an instance](objects/scenes.md#physics-of-an-instance).
- `ServerManager.MoveToScene` moves a spawned object to another instance, and its behaviours get `OnSceneChangedServer` and `OnSceneChangedClient`. See [moving an object to another instance](objects/scenes.md#move-an-object-to-another-instance).
- `ClientManager.Scenes` with load events and `OnLoadProgress`, `TryGetNetworkScene` on both sides, and the server events `OnUnloaded` and `OnPeerLoaded`. See [server events and queries](objects/scenes.md#server-events-and-queries).
- [Multiple rooms on one server](deploy/multiple-rooms.md) builds a lobby and rooms on one headless server and shows how to measure what a room costs.

### Bandwidth

- A `NetworkTransform` sends the updates of one tick to a client in one message and rounds them: position and scale to 0.01 units, rotation to within about 0.2 degrees. An axis beyond ±327.67 is sent as an exact `float`, and the settle message keeps exact values. An update with position and rotation takes 17 bytes instead of 51 when the position is within that range. See [how it works](synchronization/transform.md#how-it-works).

### Fixed

- The package lists `com.unity.modules.imgui` among its dependencies. `NetworkStatsDisplay` uses IMGUI, and a project without that module could not compile the package.

## 0.5.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.5.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.5.0` |
| `com.fomoxa.rpc` | 0.1.8; needs `com.fomoxa.networking` 0.5.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.8` |
| `com.fomoxa.networking.rapier` | 0.3.0; needs `com.fomoxa.networking` 0.5.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.3.0` |
| `com.fomoxa.networking.steam` | 0.1.3; needs `com.fomoxa.networking` 0.5.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.3` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.4.0

Update `com.fomoxa.rpc` to 0.1.8, `com.fomoxa.networking.rapier` to 0.3.0 and `com.fomoxa.networking.steam` to 0.1.3 together with the package. With the 0.5.0 package, `com.fomoxa.rpc` 0.1.7 reports an error when it generates code, Rapier 0.2.6 does not compile, and Steam 0.1.2 throws a version error when the `NetworkManager` creates the transport.

The package has a new message of its own, `TransformAuthority`. The handshake accepts a message that only one side knows, so 0.4.0 and 0.5.0 builds of a game whose own models did not change still connect to each other. Owner Authority needs 0.5.0 on both sides. The first code generation after the update adds the new message to `FomoxaAdapters.cs`, adds `MessageModels` to the `src` list of `fomoxa.toml` and creates the `MessageModels` folder in the Generated Folder, with a `.gitkeep` file. Commit these files and build your console servers from them. A console server built with the old generated code stops as it starts, with `no TransformAuthority codec is registered`.

Game code in Unity now handles physics with UnityEngine types. `NetworkObject.Body` and the related properties return new types, so code that uses them with `System.Numerics` vectors no longer compiles. Replace it as follows:

| 0.4.0 | 0.5.0 |
|---|---|
| `NetworkObject.Body` and `Body2D`, of type `PhysicsBody` and `PhysicsBody2D` | [`NetworkBody` and `NetworkBody2D`](physics/physics-body.md), with `Vector3`, `Quaternion` and `Vector2` |
| `NetworkObject.Bodies` and `Bodies2D`, lists of `PhysicsBody` and `PhysicsBody2D` | Lists of `NetworkBody` and `NetworkBody2D` |
| `BodyState` and `BodyState2D` from `body.State` | `NetworkBodyState` and `NetworkBodyState2D` |
| `Raycast`, `ShapeCast` and `Overlap` with `System.Numerics` values, returning `RayHit` and `RayHit2D` | The same calls with Unity values, returning `NetworkRayHit` and `NetworkRayHit2D`, see [physics queries](physics/queries.md) |
| `BodyShape.Box` and `BodyShape2D.Box` with a `System.Numerics` vector | `NetworkShapes.Box` and `NetworkShapes.Box2D` |
| Rapier: `MoveCharacter`, `CreateJoint` and `AddEffector` with a `PhysicsBody` or `PhysicsBody2D` | The same calls with a `NetworkBody` or `NetworkBody2D` and Unity vectors, see [character controller](rapier/character-controller.md) and [effectors](rapier/effectors.md) |
| Rapier: the `JointDesc` constructor, `JointDesc.Rope` and `JointDesc.Spring` with `System.Numerics` values | `NetworkJoints.Create`, `Rope` and `Spring`, and `Create2D`, `Rope2D` and `Spring2D`, see [joints](rapier/joints.md) |

`body.Core` returns the `PhysicsBody` inside a `NetworkBody` for code that you share with a console server, and `new NetworkBody(physicsBody)` goes the other way. The methods of `IPhysicsWorld` and `IPhysicsWorld2D` keep their `System.Numerics` types, and so does a console server.

A physics backend written outside the package has new members to implement: `SetKind` on `IPhysicsWorld` and `IPhysicsWorld2D`, and `BodyOf(Transform)` and `Body2DOf(Transform)` on `NetworkPhysics`. Code that constructs a `TransformProtocol` itself passes the codec of `TransformAuthority` as the new `authorityCodec` argument; `TransformProtocol.From(registry)` did not change.

Authenticators that register hand-written models, like the `JoinRequest` of the earlier authentication page, keep working, because `server.On` and `context.Send` did not change. Declaring their messages as methods, described below, is optional.

### Added

- A `NetworkTransform` with Owner Authority turned on takes its pose from the owner's client. The server interpolates the owner's samples, writes them into the object and forwards them to the other clients, and `OwnerSampleFilter` lets it reject a sample, for example one that moves too far. See [letting the owner decide](synchronization/transform.md#letting-the-owner-decide). An object whose behaviours predict cannot use it.
- [Raw messages](messaging/messages.md) can be declared as `[ServerMessage]` and `[ClientMessage]` methods of a `NetworkMessageBehaviour`, and the generator writes their send methods. Without the component, `ClientManager.Send<T>`, `ServerManager.Send<T>` and `ServerManager.Broadcast<T>` send a model with its codec, `MessageDispatcher.Register<T>` hands the handler a decoded model, and `MessageDispatcher.Unregister` removes a handler.
- An authenticator declares its messages the same way, with [`[ServerAuthenticationMessage]` and `[ClientAuthenticationMessage]`](connections/authentication.md#declare-messages) methods.
- `NetworkObject.NetworkManager` and `NetworkBehaviour.NetworkManager` return the manager that spawned the object, and `ServerManager.StartedPeers` lists the peers that have started.
- `ServerManager.OnInputRejected` and `OnServerRpcRejected` report input and server RPCs that the server dropped because the sender does not own the object, see [message events](reference/callbacks.md#message-events). The warning that the server logged for them in 0.4.0 now appears only while nothing is subscribed.
- `PrefabRegistry.SetFactory` gives a prefab that is already in the list a factory, whether it runs before or after `NetworkManager.Awake`. See [factories and pooling](objects/spawning.md#factories-and-pooling).

## 0.4.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.4.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.4.0` |
| `com.fomoxa.rpc` | 0.1.7; needs `com.fomoxa.networking` 0.4.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.7` |
| `com.fomoxa.networking.rapier` | 0.2.6; needs `com.fomoxa.networking` 0.4.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.6` |
| `com.fomoxa.networking.steam` | 0.1.2; needs `com.fomoxa.networking` 0.4.0 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.2` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.5

Update `com.fomoxa.rpc` to 0.1.7, `com.fomoxa.networking.rapier` to 0.2.6 and `com.fomoxa.networking.steam` to 0.1.2 together with the package. With the 0.4.0 package, `com.fomoxa.rpc` 0.1.6 reports an error when it generates code, Rapier 0.2.5 throws a version error when it creates its worlds, and Steam 0.1.1 throws one when the `NetworkManager` creates the transport.

A `NetworkBehaviour` now declares its state and input as fields and its RPC arguments as parameters, and the package generates the models. Code that registers models on a `NetworkBehaviour` no longer compiles. Replace it as follows:

| 0.3.5 | 0.4.0 |
|---|---|
| `OnRegisterState` with `state.Use(adapter, instance, onChanged)` | [`[NetworkState]` fields](synchronization/state.md), with `OnChanged` naming the callback |
| `state.Use(..., onlyWhenDirty: true)` | `[NetworkStateModel(OnlyWhenDirty = true)]` on the class |
| `state.Use(index, collection, ...)` | A [collection field](synchronization/collections.md) with `[NetworkState(Index = n)]` |
| `OnRegisterInput` with `input.Use(adapter, gather, apply)` | [`[NetworkInput]` fields](prediction/input.md), `OnGatherInput` and `OnApplyInput` |
| `input.Reconcile(adapter, capture, restore, matches)` | [`[NetworkReconcile]` fields](prediction/reconciliation.md), `OnCaptureState` and `OnRestoreState`; `Tolerance` on the attribute takes the place of `matches` |
| `OnRegisterRpcs` and `[NetworkRpc]` methods | `[ServerRpc]` and `[ClientRpc]` methods |
| `SendServerRpc(adapter, model)`, `SendObserversRpc(adapter, model)`, `SendTargetRpc(peerId, adapter, model)` | The generated [send methods](messaging/rpc.md#sending), such as `SendFireServerRpc(direction, weapon)` |

An RPC whose only parameter is a model now sends a generated model that holds it, on `ReliableOrdered` unless the attribute names another channel. In 0.3.5 it sent the model itself, on the model's `[NetworkChannel]`.

The Editor writes the generated models to the `StateModels` and `RpcModels` subfolders of the Generated Folder and blocks Play mode and player builds while one is missing or out of date.

The protocol and the package's own messages did not change, but your game's messages change with the generated models. Update the server and the clients of your game together, because a build made with 0.3.5 may not connect to one made with 0.4.0. A [console server](console-server/runtime.md) still registers models on `EntityBehaviour` as in 0.3.5; if it shares a behaviour with Unity clients, it uses the models that the Editor generates.

### Declaring with fields

- A state field can be any type that has a wire type, including a model. Collections are fields too, so one behaviour can hold state fields and collections side by side.
- An RPC takes any number of parameters. The generator writes a typed send method for each RPC, and sending by name takes the values as one argument or a tuple: `SendServerRpc(nameof(Fire), (direction, weapon))`.
- When the package generates a model whose fields changed, the Console shows a `[Fomoxa]` warning with a verdict. `COMPATIBLE` means older builds of the game still connect, and `BREAKING` means they do not. [Changing the fields](synchronization/state.md#changing-the-fields) lists which changes keep older builds connected.

## 0.3.5

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.5 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.5` |
| `com.fomoxa.rpc` | 0.1.6; needs `com.fomoxa.networking` 0.3.5 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.6` |
| `com.fomoxa.networking.rapier` | 0.2.5; needs `com.fomoxa.networking` 0.3.5 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.5` |
| `com.fomoxa.networking.steam` | 0.1.1; needs `com.fomoxa.networking` 0.3.5 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.1` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.4

Update `com.fomoxa.rpc` to 0.1.6, `com.fomoxa.networking.rapier` to 0.2.5 and `com.fomoxa.networking.steam` to 0.1.1 together with the package. With the 0.3.5 package, `com.fomoxa.rpc` 0.1.5 reports an error when it generates code, Rapier 0.2.4 throws a version error when it creates its worlds, and Steam 0.1.0 throws one when the `NetworkManager` creates the transport.

The wire protocol, the fingerprints, the scene file format and the generated code did not change, so 0.3.4 and 0.3.5 peers connect to each other and you do not need to generate code again.

`HandlerExceptionArgs` is now a class instead of a struct, with the same constructor and properties. Your source code compiles without changes, but an assembly compiled against 0.3.4 has to be compiled again.

In the Editor and in Development builds, the server now logs a warning when a state registered with `onlyWhenDirty: true` changes and `SetStateDirty()` is not called. Set State Mark Warning Seconds on the `NetworkManager` to 0 to turn the check off.

### Errors

- A subscriber to `ServerManager.OnHandlerException` can set `HandlerExceptionArgs.Disconnect` to `false` to keep the client connected after a server message handler threw. The server then delivers the rest of the bundle and the messages after it.
- In the Editor and in Development builds, the server warns once per object when a state registered with `onlyWhenDirty: true` has differed from what it last sent for State Mark Warning Seconds (2 by default) without a call to `SetStateDirty()`. A console server turns the check on with `NetworkSettings.StateMarkWarning`.
- The new [Errors](concepts/error-handling.md) page lists which failures end a connection, which only drop a message, and why.

### com.fomoxa.rpc 0.1.6

- When the server rejects the credential in `ConnectOptions.Credential`, `ConnectException.Status` now carries the decoded detail if the authentication method declares its type.
- A transport can implement `IPeerAddress` to give `RpcServer` the address of the peer it accepted, for example when it reads the client's address from a proxy. A `TcpTransport` still gives the address of its socket.

## com.fomoxa.networking.steam 0.1.0

A new package adds a Steam transport. The other parts have no new version.

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking.steam` | 0.1.0; needs `com.fomoxa.networking` 0.3.4 and Steamworks.NET 2025.165.0 or later | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.0` |

`SteamNetworkTransport` connects players by SteamID through Steam. When two computers cannot reach each other directly, Steam sends the traffic through Valve's relay network, so a player can host from behind NAT without opening a port. It runs in Windows, Linux and macOS standalone builds with the Steam client, and has no dedicated or console server. The transport does not start Steam: your game starts it and runs its callbacks every frame. [Steam](connections/transports/steam.md) explains the setup.

## 0.3.4

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.4 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.4` |
| `com.fomoxa.rpc` | 0.1.5; needs `com.fomoxa.networking` 0.3.4 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.5` |
| `com.fomoxa.networking.rapier` | 0.2.4; needs `com.fomoxa.networking` 0.3.4 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.4` |

`Fomoxa.Backend.Templates` 0.1.1 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.3

Update `com.fomoxa.rpc` to 0.1.5 and `com.fomoxa.networking.rapier` to 0.2.4 together with the package. With the 0.3.4 package, `com.fomoxa.rpc` 0.1.4 reports an error when it generates code, and Rapier 0.2.3 throws a version error when it creates its worlds.

The wire protocol, the fingerprints and the scene file format did not change, so 0.3.3 and 0.3.4 peers connect to each other.

`IClientPredictionBackend.EndCorrection` now takes the tick of the corrected state: `EndCorrection(INetworkEntity entity, uint tick)`. Only a backend for another engine implements this interface, and the Unity and console backends in the package already do.

The next code generation rewrites `FomoxaAdapters.cs`, which now records the name of every message. Commit the regenerated file. Code generated by 0.3.3 still compiles, and `FomoxaRegistry.NameOf` returns null until you regenerate.

### Debug tools

- Collect Statistics on the `NetworkManager` turns on traffic counters for bundles and for each message, in `ClientManager.Statistics` and `ServerManager.Statistics`, with message names from `FomoxaRegistry.NameOf`.
- `NetworkStatsDisplay` shows connection, traffic, tick and prediction numbers in a corner of the Game view.
- `SimulatedNetworkTransport` adds latency, jitter, packet loss, duplicates and reordering to another transport in the Editor and in Development builds, and `SimulatedTransportFactory` does the same on a console server.
- `NetworkTransform.OnCorrected` and `LastCorrection` report how far each prediction correction moves the object, and Draw Corrections shows the jumps in the Scene view.
- `ServerManager.DroppedInputs` counts the dropped inputs of every client.

[Debugging](advanced/debugging.md) and [network simulation](connections/transports/simulated.md) explain them.

## 0.3.3

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.3 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.3` |
| `com.fomoxa.rpc` | 0.1.4; needs `com.fomoxa.networking` 0.3.3 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.4` |
| `com.fomoxa.networking.rapier` | 0.2.3; needs `com.fomoxa.networking` 0.3.3 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.3` |
| `Fomoxa.Backend.Templates` | 0.1.1 | `dotnet new install Fomoxa.Backend.Templates::0.1.1` |

The directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.2

Update `com.fomoxa.rpc` to 0.1.4 and `com.fomoxa.networking.rapier` to 0.2.3 together with the package. With the 0.3.3 package, `com.fomoxa.rpc` 0.1.3 reports an error when it generates code, and Rapier 0.2.2 throws a version error when it creates its worlds.

The next code generation rewrites every generated file, because each one records the `fomoxac` version and now carries a `// <auto-generated/>` line. Commit the regenerated folder. The wire protocol, the fingerprints, the API and the scene file format did not change, so 0.3.2 and 0.3.3 peers connect to each other.

### fomoxac 0.2.3

The package bundles `fomoxac` 0.2.3 for Windows x64, Linux x64 and macOS, the same version as the backend template, the gateway and the directory. Generated C# files are marked as generated code, so a project with nullable reference types and warnings as errors compiles them without warnings.

### Backend template 0.1.1

The template now bundles `fomoxac` for macOS too, so a backend built on macOS generates its codecs. A backend made from 0.1.0 can copy `tools/fomoxac/osx/` from the new package and add the `OSX` line to its `.csproj`.

## 0.3.2

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.2` |
| `com.fomoxa.rpc` | 0.1.3; needs `com.fomoxa.networking` 0.3.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.3` |
| `com.fomoxa.networking.rapier` | 0.2.2; needs `com.fomoxa.networking` 0.3.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.2` |

`Fomoxa.Backend.Templates` 0.1.0 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.1

Update `com.fomoxa.rpc` to 0.1.3 and `com.fomoxa.networking.rapier` to 0.2.2 together with the package. With the 0.3.2 package, `com.fomoxa.rpc` 0.1.2 reports an error when it generates code, and Rapier 0.2.1 throws a version error when it creates its worlds.

The API, the wire protocol, the handshake schema and the scene file format did not change, so 0.3.1 and 0.3.2 peers connect to each other, and generated code and exported scene files need no change.

### Code generation on macOS

The package now bundles `fomoxac` for the macOS Editor, next to the Windows x64 and Linux x64 builds. It is one binary for Apple silicon and Intel and needs macOS 11 or later. All three are `fomoxac` v0.2.2, so they generate the same code.

## 0.3.1

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.1` |
| `com.fomoxa.rpc` | 0.1.2; needs `com.fomoxa.networking` 0.3.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.2` |
| `com.fomoxa.networking.rapier` | 0.2.1; needs `com.fomoxa.networking` 0.3.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.1` |

`Fomoxa.Backend.Templates` 0.1.0 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.3.0

Update the server before the clients, or at the same time. Over UDP, encrypted UDP and WebSocket, a 0.3.1 client sends the handshake of a schema with 63 messages or more in several packets. A 0.3.0 server drops those packets, and the client stops with `HandshakeFailed` and `Timeout`. The count includes the package's own messages. A 0.3.0 client can still join a 0.3.1 server, and TCP and TLS connections did not change.

- Update `com.fomoxa.rpc` to 0.1.2 and `com.fomoxa.networking.rapier` to 0.2.1 together with the package. With the 0.3.1 package, `com.fomoxa.rpc` 0.1.1 reports an error when it generates code, and Rapier 0.2.0 throws a version error when it creates its worlds.
- A console server compiles `Standalone~` and references `Runtime/Plugins/Fomoxa.Net.dll` from the package, so rebuild it from the 0.3.1 package.

The API, the handshake schema and the scene file format are the same as in 0.3.0, so generated code and exported scene files need no change.

### Large handshakes

In 0.3.0 the handshake went out in one packet that grew by 14 bytes for each message of the schema. Over plain UDP it passed 1200 bytes at 84 messages, sooner with encryption, and a network that drops IP fragments dropped it, so the client could not connect over that network. The package now ships Fomoxa.Net 0.1.4, which splits a handshake longer than 900 bytes into parts, one per packet. With encryption, each datagram stays within 1200 bytes for tickets of up to 249 bytes. As in 0.2.0, the package's build of Fomoxa.Net carries the fix for sends under Unity's Mono (see [Fomoxa.Net](#fomoxanet) under 0.2.0).

## 0.3.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.3.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.0` |
| `com.fomoxa.rpc` | 0.1.1; needs `com.fomoxa.networking` 0.3.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.1` |
| `com.fomoxa.networking.rapier` | 0.2.0; needs `com.fomoxa.networking` 0.3.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.0` |

`Fomoxa.Backend.Templates` 0.1.0 and the directory and gateway at tag `0.2.0` have no new version.

### Upgrading from 0.2.0

A 0.3.0 server does not accept a 0.2.0 client, and a 0.2.0 client cannot join a 0.3.0 server. The package's scene file models gained fields, so the handshake sees a different schema. Update the server and every client build at the same time.

- Update `com.fomoxa.rpc` to 0.1.1 and `com.fomoxa.networking.rapier` to 0.2.0 together with the package. With the 0.3.0 package, `com.fomoxa.rpc` 0.1.0 reports an error when it generates code, and Rapier 0.1.1 throws a version error when it creates its worlds.
- The package rejects scene files written by 0.2.0. Export them again with Tools > Fomoxa > Export Network Scene Files and copy the new files to your console servers. Before a player build, the package rewrites the files it cannot read.
- Data that your game encoded with the package's scene file models can fail to decode with `MessageDecodeException`, for example a level catalogue that holds an array of `SceneFileCollider2D` values. Encode it again.
- A console server compiles `Standalone~` from the package, so rebuild it from the 0.3.0 package.
- Under `RigidbodyPhysics`, `Raycast` without a filter and `Overlap` with a radius now use `QueryFilter.All`. They consider every layer, Ignore Raycast included, and hit triggers, and a query that starts inside a collider hits it at distance 0. Pass a [`QueryFilter`](physics/queries.md#filters) to leave layers or triggers out.
- In 0.2.0 a remote client placed only the body on the GameObject of a network object as a proxy. Bodies on child GameObjects now follow the rules of [several bodies](physics/overview.md#several-bodies): a child body whose GameObject has a `NetworkTransform` is a proxy too, and the client simulates a child body without one. A `Rigidbody2D` with Simulated turned off is not a body.

### Physics

- [Physics queries](physics/queries.md): every query takes a `QueryFilter` with a layer mask, a body to skip and whether triggers count. Worlds add `ShapeCast` and `Overlap` with a shape, and `NetworkPhysics.WorldsOf` returns the worlds of a scene.
- [PhysicsBody](physics/physics-body.md) adds `AddTorque`, `AddTorqueImpulse`, `AddForceAtPoint` and `AddImpulseAtPoint`. [Continuous collision](physics/physics-body.md#continuous-collision) is set through `BodyMotion.ContinuousCollision`, which `BodyDescriptions` takes from the Collision Detection field.
- `PhysicsBody.GetContactPoints` lists where two bodies touch after the last step, and [`NetworkCollision.GetContactPoints`](physics/contacts.md#contact-points) lists the points of a collision event. Through `PhysicsBody`, `RigidbodyPhysics` returns no points for 3D bodies.
- `NetworkObject.Bodies` and `Bodies2D` list the [bodies](physics/overview.md#several-bodies) of a ragdoll or a vehicle, and a `NetworkTransform` on a child GameObject with a body syncs that body.

### Console servers and scene files

- An entity declares child bodies with `GetChildBodies` and `GetChildBodies2D`, and sends their poses with `SyncTransform(sync, ChildBody.Of(index), receiver)`. See [several bodies](console-server/physics.md#several-bodies).
- Scene files carry the child bodies of scene objects, the body each behaviour sits on and the 2D effectors of static colliders. The `BehaviourSite` overload of `StandaloneBehaviours.Register` tells a behaviour which body its GameObject carries. See [scene files](advanced/editor-integration.md#scene-files).

### Rapier backend 0.2.0

- Besides Windows x64 and Linux x64, the package now has native libraries for Windows arm64, Linux arm64, macOS, Android `arm64-v8a` and `armeabi-v7a`, iOS and Web. A build workflow compares their hashes with a reference list, and Windows players under Mono and IL2CPP, Web players and Android players give the same hashes. See [platforms](rapier/setup.md#platforms) and [checked platforms](rapier/determinism.md#checked-platforms).
- The queries, forces, torques, continuous collision, contact points and several bodies listed above work with the same API as under `RigidbodyPhysics`, and Rapier returns contact points for 3D bodies too.
- [Joints](rapier/joints.md) from Unity's joint components and from code.
- `MoveCharacter`, a [character controller](rapier/character-controller.md) for kinematic bodies.
- The five 2D [effectors](rapier/effectors.md) of Unity.

## 0.2.0

This release ships these parts together:

| Part | Version | Install |
|---|---|---|
| `com.fomoxa.networking` | 0.2.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.2.0` |
| `com.fomoxa.rpc` | 0.1.0, first release; needs `com.fomoxa.networking` 0.2.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.0` |
| `com.fomoxa.networking.rapier` | 0.1.1; needs `com.fomoxa.networking` 0.2.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.1.1` |
| `Fomoxa.Backend.Templates` | 0.1.0, first release | `dotnet new install Fomoxa.Backend.Templates::0.1.0` |
| `fomoxa-directory`, `fomoxa-gateway` | 0.2.0, first release, as source | [fomoxa/gateway](https://github.com/fomoxa/gateway) at tag `0.2.0`; build with Cargo |

### Upgrading from 0.1.0

A 0.2.0 server does not accept a 0.1.0 client, and a 0.2.0 client cannot join a 0.1.0 server. The package added system models, so the handshake sees a different schema, and every UDP datagram now carries a session id. Update the server and every client build at the same time.

- Update `com.fomoxa.networking.rapier` to 0.1.1 together with the package. Version 0.1.0 of the Rapier backend reports a version error with the 0.2.0 package.
- The package now ships `BouncyCastle.Cryptography.dll` and `Fomoxa.Net.WebSockets.dll` in `Runtime/Plugins`. If your project has its own copy of either assembly, remove it.
- A console server compiles `Standalone~` from the package, so rebuild it from the 0.2.0 package.
- A client that the server closes with a notice no longer reconnects. The server sends the notice on `Kick`, on a [server transfer](connections/transfer.md), and when a server handler throws; in 0.1.0 a handler exception dropped the connection and the client reconnected. The client stops with `StopReason.ServerClosed`, or `Transferred` after a transfer. The [ClientManager reference](reference/client-manager.md) lists every reason the client does not retry after.
- Objects that no peer observes no longer send state or transform updates. A peer that starts observing one still receives its current state.

### Connections

- [Authentication](connections/authentication.md): a peer passes a new `Authenticating` state before `Started`. `IServerAuthenticator` and `IClientAuthenticator`, or the `NetworkAuthenticator` component, exchange messages with the client, accept it or reject it with a reason, and can check asynchronously with a cancellation token.
- `ServerManager.Kick(peerId)` tells the client why it is being closed and flushes what is queued first, within Close Timeout Seconds. See [server](connections/server.md#peers).
- [Server transfer](connections/transfer.md): `ServerManager.Transfer` sends a client to another server with a ticket. The client connects there by itself and raises `OnTransferring`. `TransferTickets` issues and checks HMAC-SHA256 tickets with an expiry and a one-time nonce.
- [Encrypted UDP](connections/transports/encrypted-udp.md), off by default: `EncryptedUdpNetworkTransport` encrypts every datagram with keys made per connection. Your login service issues grants with `ConnectTokens`, and the client passes one to `StartConnection(address, port, connection)`.
- [Client TLS](connections/transports/tls.md), off by default: native clients connect over TLS on TCP and with `wss://` on WebSocket. The package checks certificates against the Mozilla roots it ships. A rejected certificate stops the client with `StopReason.TlsRejected`.
- [Encrypted WebSocket](connections/transports/encrypted-websocket.md): the encrypted UDP datagrams carried over WebSocket, so WebGL clients reach the same pods through a gateway.
- An encrypted UDP listener can run [behind a gateway](connections/transports/encrypted-udp.md#behind-a-gateway). `ServerManager.ArrivedOverWebSocket(peerId)` tells which way a peer came in.

### Messages and synchronization

- Reliable messages larger than one bundle are split and joined again, up to 1 MiB. A larger send returns `SendResult.TooLargeForReassembly`. See [channels](messaging/channels.md#message-size).
- [Collections](synchronization/collections.md): `NetworkList<T>`, `NetworkDictionary<TKey, TValue>` and `NetworkSet<T>` send the operations made on them. A client that misses operations asks for the whole collection again.
- [State](synchronization/state.md#marking-changes) can be sent only when you mark it changed, with `state.Use(..., onlyWhenDirty: true)` and `SetStateDirty()`.
- [Observers](objects/observers.md): `ServerManager.Groups` keeps groups of peers for an observer rule, and a rule whose answer changes only when the game changes something can turn off the periodic recalculation with `RebuildsPeriodically`.
- A transform is read only when its source reports a change: `IPhysicsMotion` for physics backends, and `SyncTransform(sync, receiver)` for entities of the console server.

### Performance

The server does less work per tick. It looks up observers in hash sets, visits only objects that have input, and skips objects nobody observes. The Fomoxa.Net runtime looks up peers by id in a hash table.

### Fomoxa.Net

The package ships a temporary build of Fomoxa.Net 0.1.3 with one fix: a TCP or WebSocket send no longer blocks under Unity's Mono on Windows when the socket's send buffer is full. [Installation](getting-started/installation.md) explains the parts that work around Mono, and a later version for Unity on CoreCLR drops them.

### fRPC: `com.fomoxa.rpc` 0.1.0

The new package adds fRPC services to a Unity project. You declare a service as a C# interface, and its client calls the backend over TCP, or over WebSocket in WebGL. The package also holds the pod side of the directory, `DirectoryPod`: it registers a game server with the directory, takes rooms, reports load, and tells the game when the pod is drained so the game can move its rooms. See its [README](https://github.com/fomoxa/com.fomoxa.rpc).

### Cluster

The [cluster](deploy/cluster.md) page shows how the new parts fit together. A game backend made from the `fomoxa-backend` template logs players in and asks the directory for a room. The directory places rooms on pods and issues grants, the gateway gives the pods one public UDP address and a WebSocket endpoint, and a drained pod moves its players to another pod.

The directory and the gateway are released as source only. There are no prebuilt binaries or container images yet.

### Rapier backend 0.1.1

- Reports the bodies that moved in each step through `IPhysicsMotion`, so `NetworkTransform` reads only those.
- On Linux the native library needs glibc 2.34 or later.
