# Troubleshooting

This page is organized by symptom. Each entry goes through the checks in order and quotes the exact message the package logs or throws, so you can search the page for the text you see. For the full list of stop reasons and mismatch kinds, see [errors and stop reasons](../reference/errors.md).

## Code generation fails

Generation errors and warnings appear in the Console with the prefix `[Fomoxa]`.

| Message | Cause and fix |
|---|---|
| `the fomoxac binary for this editor platform is missing` | The Editor runs on a platform without a bundled `fomoxac`. Only Windows x64, Linux x64 and macOS are bundled. |
| `no FomoxaSettings asset; create one with Assets > Create > Fomoxa > Settings` | Create the settings asset with **Tools > Fomoxa > Setup**, see [installation](installation.md#create-the-settings-asset). |
| `more than one FomoxaSettings asset exists; keep exactly one` | Delete the extra asset. |
| `the FomoxaSettings asset needs both a models folder and a generated folder` | Fill both fields of the settings asset. |
| `fomoxac generate exited with ...` | `fomoxac` rejected a model or a path. The rest of the message is `fomoxac`'s own output. A missing models folder is a common cause; create the folder. |
| `... was not written by com.fomoxa.networking; remove it ...` | A file the package manages, such as `fomoxa.toml` or a file in `FomoxaSystemModels`, was written by someone else. Remove it and generate again. |
| `[NetworkData] ... has the type ...` | A field of a [data class](../messaging/models.md#data-classes) has a type that cannot travel. The message says what to use instead. To keep the field local, mark it `[NetworkIgnore]`. |
| `[NetworkData] ... uses ... of the assembly ..., which the assembly ... of the Generated Folder does not reference` | The class or an enum in it is in an assembly that the generated code cannot see. Add the reference to the assembly definition that covers the Generated Folder, or move the type. |
| `two network classes are named ...` | Rename one of the two classes. The message id comes from the class name without its namespace. |
| `[NetworkData] ... has no generated code yet; run Tools > Fomoxa > Generate` | Thrown when a data class is sent or received before its model exists. Generate, and fix any generation error in the Console. |
| `error FOMOXA036: [NetworkData] ... does not match its generated model in this build` | The class changed after the last generation, or a `#if` adds or removes one of its members in this build. Run **Tools > Fomoxa > Generate** and commit the generated files, and keep `#if` away from the members that travel. |
| `the field type ... is neither a model nor a Unity type com.fomoxa.networking knows` | Logged as a warning. A model field uses a type the package has no codec for. Write its codec by hand or register the type, as described in [custom codecs](../advanced/custom-codecs.md). |
| `error CS0234: The type or namespace name 'TransformUpdate' does not exist in the namespace 'Fomoxa.Networking.Messaging'` after an update to 0.6.0 | The generated code of 0.5.0 is still in the project. In the Editor, the generation that runs after the failed compilation replaces it. Unity in batch mode exits on the compiler error before it generates anything; [upgrading from 0.5.0](../release-notes.md#upgrading-from-050) gives the two batch mode runs that replace it. |
| A warning that lists changes such as `+ new message` | Not a problem. After a generation the package lists every change to the schema and marks whether each change is compatible. |

## NetworkManager throws when the scene starts

The exception reads `no Fomoxa schema is registered; FomoxaAdapters.RegisterAll has not run`, or `no ... codec is registered; FomoxaAdapters.RegisterAll has not run`.

1. Check that the Generated Folder contains `FomoxaAdapters.cs` and `FomoxaUnityRegistration.cs`, and run Tools > Fomoxa > Generate if it does not.
2. Check that the project compiles. The registration runs from generated code, so a compile error anywhere else prevents it.
3. If you assign `NetworkManager.Registry` yourself, call the generated `FomoxaAdapters.RegisterAll(registry)` on that registry first.

## Client cannot connect

The client's `OnClientConnectionState` reports `Stopped` with a `Reason`, and `WillRetry` tells whether the client will try again. Work through these checks in order.

1. The server is running, that is, its `ServerManager.State` is `Started`.
2. The client uses the server machine's address. `127.0.0.1` only reaches a server on the same machine.
3. The client's port is the one the server reports in `ServerManager.Port`.
4. Both sides use the same transport. A UDP client cannot reach a TCP or WebSocket listener, and a server with a [`MultiNetworkTransport`](../connections/transports/multi-transport.md) listens on a separate port for each transport.
5. The firewall lets the transport's protocol, UDP or TCP, through on the server's port.
6. If the `Reason` is `HandshakeFailed`, it comes with a `Failure` that narrows the cause down.
   - `SchemaConflict` means a model differs between the client and the server in a way older builds cannot accept, such as a field inserted or retyped. The Console marked that change `BREAKING:` when the package generated the model. Generate code once and build both from the same project state.
   - `VersionMismatch` means the two sides speak different Fomoxa protocol versions, for example because they were built with different versions of the package.
   - `Timeout` means the handshake did not finish within Handshake Timeout Seconds. Over UDP a server that does not answer also shows up this way, because UDP has no connection step before the handshake.
7. A `Reason` of `TransportError` means the transport itself failed, for example on a refused TCP connection, a host name that does not resolve, or an address without a route from the client's network. An IPv4 address cannot be reached from a network that only has IPv6; [give clients a host name](../connections/transports/README.md#ipv4-and-ipv6) instead.

The client does not retry after `LocalStop`, `HandlerException`, `PrefabMismatch`, `ObjectMismatch`, `PhysicsBackendMismatch`, `InvalidFragment`, `ServerClosed`, `UnauthenticatedMessage`, or a `HandshakeFailed` other than `Timeout`. `ServerClosed` means the server ended the connection on purpose, and `CloseReason` tells you why: `Kicked` if the server called `Kick`, `HandlerException` if a server handler threw on one of this client's messages, `AuthenticationFailed` if the server's [authenticator](../connections/authentication.md) rejected the client, and `AuthenticationTimeout` if it did not accept the client within Authentication Timeout Seconds. A client that stays `Authenticating` has not been accepted by the server's authenticator yet, and it stops with `ServerClosed` once Authentication Timeout Seconds have passed. `UnauthenticatedMessage` usually means that the client and the server were built from different versions of your authenticator. A `PhysicsBackendMismatch` means the server's and the client's `NetworkManager` use different physics backends in their Physics field.

## Client connects, then stops with PrefabMismatch or ObjectMismatch

In this case the client logs `Fomoxa stopped the client: object mismatch <kind>, object <id>, prefab 0x..., scene object 0x...`, and the kind tells you what to check.

| Kind | Check |
|---|---|
| `UnknownPrefab` | The client has no prefab with that prefab id. Assign Collected Prefabs on the client's `NetworkManager`, and build client and server from the same project state. |
| `IncompatiblePrefab` | The prefab exists but its list of `NetworkBehaviour` components, or its nested `NetworkObject` components, differ between server and client. Rebuild both. |
| `UnknownSceneObject` | The client's scene has no object with that scene object id. Save the scene after adding a `NetworkObject` to it, and rebuild. |
| `IncompatibleSceneObject` | The scene object's `NetworkBehaviour` list differs between the builds. |
| `UnknownScene` | The client could not load a network scene the server asked for. Check the scene is in the build and in Collected Scenes. |
| `InvalidSpawn`, `InvalidMessage`, `DuplicateObject`, `UnknownObject` | The client received an object message it could not apply, such as initial state that does not decode. Check that both sides run the same build. |

## Object does not spawn

Start on the server.

1. The code calls `ServerManager.Spawn` only after the server has started; before that, the call throws `the server is not started`.
2. The argument is an instance in a scene. Passing the prefab asset throws `<name> is a prefab asset; spawn an instance of it`.
3. The prefab is registered. `prefab id 0x... of <name> is not registered` means it is in neither Collected Prefabs nor the Prefabs list of the `NetworkManager`; see step 4 of [the tutorial](tutorial/project-setup.md#4-give-the-networkmanager-the-generated-lists).
4. The prefab has a prefab id. A prefab with Prefab Id 0 cannot be registered, so run Tools > Fomoxa > Assign Prefab Ids.
5. The owner is a connected client. `owner <id> is not a started peer` means it is not; pass 0 for an object without an owner.

If the server spawns the object but a client does not show it, continue on the client.

1. The client only receives objects it observes. Check the object's Visibility field, the Observer Rule of the `NetworkManager`, and `ServerManager.IsObserver(networkObject, peerId)`. With a [`DistanceRule`](../objects/observers.md#distancerule), a peer that owns no object observes nothing except what it owns.
2. An object in a network scene only reaches peers that have loaded that scene.
3. If the client stopped with a mismatch, see the previous section.

## RPC does nothing

1. If the server logs `Fomoxa dropped server RPC 0x... to object <id> from peer <id>, which does not own the object`, the caller is not the owner. Call the RPC from the owner's client, or set `RequireOwnership = false`.
2. `<name> is not spawned on the server` or `on the client` means the object is not spawned on the side that sends.
3. `<Type>.<Method> has no generated RPC model for its parameters; run Tools > Fomoxa > Generate` or `has no generated parameterless RPC model` means the generated model is missing. Let the generation finish, then try again.
4. Compile errors `FOMOXA001` to `FOMOXA011` and `FOMOXA022` describe a wrong RPC declaration; see [RPCs](../messaging/rpc.md#compile-errors).
5. An RPC declared with `Channel = Channel.Unreliable` can be lost.
6. `Send<Method>TargetRpc` returns `SendResult.NotObserver` when the target peer does not observe the object.

## State does not update

1. Only the server sends state. A change made on a client stays local and is overwritten by the next change from the server.
2. A field without `[NetworkState]` is not sent. If Play Mode does not start and the Console shows `[NetworkState] fields of <Type>: the source generator of com.fomoxa.networking has not registered them`, the class or one of its base classes is not `partial`, or the Console shows `FOMOXA` errors; fix those first.
3. `OnChanged` runs only for changes after the spawn. The initial value is already in place in `OnStartClient`, and it does not trigger the callback.
4. With `[NetworkStateModel(OnlyWhenDirty = true)]`, a change is sent only after `SetStateDirty()`.

## Remote objects jitter, lag or do not move

1. The prefab needs a `NetworkTransform`.
2. Movements below the position, rotation or scale threshold are not sent until the object stops.
3. Clients show remote objects Interpolation Ticks behind the newest position. Lower the value for less delay, or raise it for smoother movement over a lossy network.
4. A dynamic `Rigidbody` or `Rigidbody2D` on a client keeps simulating unless Simulate Physics is on in the `RigidbodyPhysics` of the `NetworkManager`. With it on, the client turns the bodies it does not predict into kinematic bodies that follow `NetworkTransform`; see [physics](../physics/overview.md).

## The game stops while its window is in the background

A Windows, macOS or Linux player stops running when its window loses focus, unless Run In Background is on. A stopped player neither sends nor reads messages. When the host stops, every remote client stops getting state and its game freezes. When a client stops, the server keeps running without that client's input. If the pause lasts longer than Heartbeat Timeout Seconds (15 by default), a client that kept running stops with `Timeout`, and the client reconnects once both sides run again.

When its server or its client starts, a `NetworkManager` sets `Application.runInBackground` to `true`, unless its own **Run In Background** field is off. The field is on by default. With the field off, the game runs in the background only if Run In Background is on in **Project Settings > Player > Resolution and Presentation** or your code turns it on. Code that sets `Application.runInBackground` back to `false` stops the game in the background again. Keep the field on, or turn the player setting on, in every build that hosts or joins a game. A player started with `-batchmode` has no window, and the [console server](../console-server/overview.md) is not a Unity player, so neither stops this way.

## Prediction keeps correcting

Each time the client corrects a prediction, it calls `OnReconciled` and increments `NetworkBehaviour.ReconcileCount`. If the count keeps growing while the player does nothing special, the client and the server are computing different results.

1. `OnApplyInput` must move by `TimeManager.TickDelta`, never by `Time.deltaTime`.
2. Per-frame input, such as a button press, must be stored in `Update` and written to an input field in `OnGatherInput`, so that a short press is not lost.
3. `OnApplyInput` must read only the input fields, the behaviour's own state and the tick length. Reading other objects, frame time or unseeded random numbers makes the two sides differ.
4. With physics, Simulate Physics must be on in the `RigidbodyPhysics` of the `NetworkManager` so that the package steps and rolls back physics per tick. Even then, rollback of Unity physics is approximate; see [rollback](../prediction/rollback.md).
5. The `[NetworkReconcile]` fields must contain everything `OnApplyInput` depends on. A value that carries over between ticks, such as a damping velocity, belongs in them.
6. Without a `Tolerance` on any reconcile field, the package compares the encoded bytes exactly, so float noise counts as a mismatch. Give the float and vector fields a `Tolerance`.

Input that the server could not use also causes corrections. Input that arrives too late or too far ahead is dropped, the server repeats the last input for that tick, and `ServerManager.DroppedInputsOf(peerId)` counts these cases.

The message `<Type> registers an input model, but its NetworkManager uses the Variable timing mode; prediction needs the Tick timing mode` means the Timing Mode field must be set to Tick.

## Warnings about dropped messages

`Fomoxa dropped message 0x... (N bytes) to peer <id>: TooLarge` means a single message did not fit the transport. `Fomoxa dropped N received bytes from peer <id>: a message bundle, or a model in it, could not be read` means a received bundle failed to decode. Both warnings are logged by default and can be turned off with Log Send Dropped and Log Receive Dropped, and [debugging](../advanced/debugging.md) shows how to subscribe to the same events.

## WebGL build fails on Unity 7

With package version 0.11.0 or earlier, a WebGL build on Unity 7 stops in `il2cpp.exe` with `Found a method reference we cannot resolve to a method definition: System.Security.Cryptography.ECParameters System.Security.Cryptography.ECDsa::ExportParameters(System.Boolean)`. The call comes from the BouncyCastle library that ships in the package. Code stripping leaves .NET's `ECDsa` class without a method of its own, and `il2cpp.exe` then fails to resolve the call.

Update the package to 0.11.1 or later, which keeps one method of `ECDsa` during a Unity 7 build. To stay on 0.11.0, save this as `Assets/link.xml`, or add its `assembly` element to the file you have:

```xml
<linker>
  <assembly fullname="System.Security.Cryptography">
    <type fullname="System.Security.Cryptography.ECDsa">
      <method name="Create" />
    </type>
  </assembly>
</linker>
```

## WebGL build fails to connect

`UdpNetworkTransport cannot run in a browser` or `TcpNetworkTransport cannot run in a browser` means the build uses the wrong transport: a WebGL build needs a `WebSocketNetworkTransport`, alone or inside a `MultiNetworkTransport`. `a server cannot listen in a browser; WebGL builds are clients only` means the build tried to start a server or a host, which a WebGL build cannot do. See [WebGL](../deploy/webgl.md).

## Getting help

If nothing on this page helps, ask in the Fomoxa [Discussions](https://github.com/fomoxa/community/discussions). Report bugs in the [issues of `com.fomoxa.networking`](https://github.com/fomoxa/com.fomoxa.networking/issues), with the package version, the Unity version and the steps that show the problem.
