# 1. Set up the project

In this part you set up everything the game needs before it can run: a `NetworkManager` in the scene, a player script with its state and jump logic, and a player prefab. Nothing networks yet at the end of this page; [part 2](server.md) starts the server.

Before you start, complete [installation](../installation.md) and keep the two folders that the setup window proposes, `Assets/Network/Models` and `Assets/Network/Generated`.

## 1. Add a NetworkManager to the scene

The `NetworkManager` runs networking for the scene. It needs a transport, the component that carries the bytes, and this tutorial uses UDP.

1. Create a scene, `Assets/Scenes/Game.unity`, and open it.
2. Open **File > Build Profiles** and add the scene to the **Scene List**. A player build needs the scene there, and the package collects its scenes from that list.
3. Choose **Tools > Fomoxa > Setup**. Under **Project**, the window shows the path of the `FomoxaSettings` asset you created during installation. If it says `The project has no FomoxaSettings asset.`, click **Setup** first.
4. Click **Add NetworkManager to the open scene**, then save the scene.

<figure><img src="../../.gitbook/assets/screenshots/setup-window-add.png" alt="The Fomoxa Setup window. Under Project it shows FomoxaSettings: Assets/FomoxaSettings.asset, and the Models Folder and Generated Folder fields and the Setup button are off. Under Open scene: Game, the button Add NetworkManager to the open scene is on, and the button Assign generated lists to the open scene is off." width="460"><figcaption><p>The setup window with the new scene open.</p></figcaption></figure>

The button adds a GameObject named `Network Manager` to the scene, with a `UdpNetworkTransport` and a `NetworkManager` that uses it.

Leave the fields of the `NetworkManager` at their defaults: **Tick Rate** 30 and **Timing Mode** Tick. [NetworkManager](../../connections/network-manager.md) describes every field.

## 2. Write the player script

Create `Assets/Network/Player.cs`:

```csharp
using Fomoxa.Networking;
using Fomoxa.Unity;
using UnityEngine;

namespace MyGame.Network
{
    [NetworkStateModel("PlayerStats")]
    public sealed partial class Player : NetworkBehaviour
    {
        private const float Speed = 4f;

        [NetworkState(OnChanged = nameof(OnJumpsChanged))]
        private uint jumps;

        [NetworkInput]
        private float x;

        [NetworkInput]
        private float z;

        public override void OnStartClient()
        {
            Debug.Log($"player {NetworkObject.ObjectId} spawned, owner {NetworkObject.OwnerId}, mine: {NetworkObject.IsOwner}, jumps: {jumps}");
        }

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

        protected override void OnGatherInput()
        {
            x = Input.GetAxisRaw("Horizontal");
            z = Input.GetAxisRaw("Vertical");
        }

        protected override void OnApplyInput(InputContext context)
        {
            Vector3 direction = Vector3.ClampMagnitude(new Vector3(x, 0f, z), 1f);
            transform.position += direction * (Speed * (float)NetworkManager.TimeManager.TickDelta);
        }

        [ServerRpc]
        private void Jump()
        {
            transform.position += Vector3.up;
            jumps++;
        }

        private void OnJumpsChanged(uint previous, uint current)
        {
            Debug.Log($"player {NetworkObject.ObjectId} jumps: {previous} -> {current}");
        }
    }
}
```

`[NetworkState]` makes `jumps` part of the player's state. The server sends it whenever it changes, and each client writes the new value into the same field and calls `OnJumpsChanged` with the previous and the current value. `OnStartClient` runs on a client when the object appears there, and by then `jumps` already holds the server's value. `[NetworkStateModel("PlayerStats")]` names the model that carries the state; the [console server](../../console-server/runtime.md) pages use that name.

`[ServerRpc]` marks `Jump` as a method the server runs when a client calls it. By default only the owner may call it. `Jump` runs on the server: it moves the transform, which `NetworkTransform` sends to clients, and changes the state, which the package sends at the end of the tick.

`[NetworkInput]` makes `x` and `z` input fields. On the client that owns the player, the package calls `OnGatherInput` once per tick. It reads the arrow keys or WASD into the fields, and the package sends them to the server tagged with the tick. On the server, the package writes them back into the same fields and calls `OnApplyInput`, which moves the transform. `NetworkTransform` then sends the new position to every client, the owner included. `Vector3.ClampMagnitude` keeps a diagonal step as long as a straight one, and it also stops a client that sends values larger than 1 from moving faster. The owner's capsule moves when the server's position arrives, about one round trip after the key press. [Input](../../prediction/input.md) describes input fields, and [prediction](../../prediction/overview.md) shows how the owner can move its capsule at once.

`OnGUI` draws the Jump button only on the client that owns this player. Clicking it calls `SendJumpServerRpc()`, which asks the server to run `Jump`. You do not write `SendJumpServerRpc`: the package generates it from the `[ServerRpc]` method.

The class is `partial` because the package adds that method and the code that registers the RPC and the state to it. When Unity compiles this file, the package writes the model of the state to `Assets/Network/Generated/StateModels/PlayerStats.cs`, the model of the input fields to `Assets/Network/Generated/StateModels/PlayerInput.cs` and the model of the RPC to `Assets/Network/Generated/RpcModels/PlayerJump.cs`, generates their codecs, and Unity compiles a second time with the new files. If the Console shows a `[Fomoxa]` warning with `+ new message`, that is expected: the package reports every change to the schema.

## 3. Make the player prefab

1. In the scene, create a capsule with **GameObject > 3D Object > Capsule** and name it `Player`.
2. Add three components to it: **Network Object**, **Network Transform** and **Player**.
3. Drag it into `Assets/Prefabs` to make a prefab, then delete it from the scene.
4. Choose **Tools > Fomoxa > Assign Prefab Ids**.

<figure><img src="../../.gitbook/assets/screenshots/player-prefab-inspector.png" alt="The Inspector of the Player prefab with three components. Network Object shows a Prefab Id of 172953456, Explicit Prefab Id off, Scene Object Id 0, Despawn With Owner on, Visibility Rule, an empty Observer Rules list, Pooled off, Warmup Count 0, and Lag Compensated, Allow Predicted Spawn and Allow Take Ownership off. Network Transform shows Sync Position and Sync Rotation on, Sync Scale off, thresholds of 0.01, 0.1 and 0.01, Interpolation Ticks 2, no Visual, Smoothing Time 0.1, Draw Corrections off, Correction Seconds 2, Owner Authority off and Owner Interpolation Ticks 1. Player has no fields." width="460"><figcaption><p>The Player prefab after Assign Prefab Ids. Your Prefab Id will be a different number.</p></figcaption></figure>

The last step gives the prefab a prefab id, which the server and the clients use to agree on what to spawn, and writes `Assets/Network/Generated/FomoxaPrefabList.asset`. Select the prefab and check that **Prefab Id** is not 0. The package also runs this step by itself whenever you save a prefab in the Editor, and before every player build.

The `NetworkObject` must sit on the root of the prefab, and the prefab must not contain a second `NetworkObject`.

## 4. Give the NetworkManager the generated lists

1. Open the `Game` scene if it is not open.
2. In **Tools > Fomoxa > Setup**, click **Assign generated lists to the open scene**.
3. Save the scene.

<figure><img src="../../.gitbook/assets/screenshots/setup-window-assign.png" alt="The Fomoxa Setup window after the click. Under Open scene: Game it says that the open scene already has a NetworkManager, and the button Add NetworkManager to the open scene is off. The message at the bottom reads: Assigned Assets/Network/Generated/FomoxaPrefabList.asset and Assets/Network/Generated/FomoxaSceneList.asset to 1 NetworkManager(s)." width="460"><figcaption><p>The window names the two lists it assigned.</p></figcaption></figure>

If the message says `no list (none generated yet)` in place of a path, create the missing list and click the button again: **Tools > Fomoxa > Assign Prefab Ids** writes the prefab list, and **Tools > Fomoxa > Collect Network Scenes** writes the scene list.

The `NetworkManager` registers every prefab in the list when it starts. A player build assigns both lists during the build, but in the Editor that would happen after the `NetworkManager` has already started, so the scene has to contain them. Without them, spawning fails with `prefab id 0x... of Player(Clone) is not registered`.

## Check your work

- The project compiles without errors.
- `Assets/Network/Generated` contains `StateModels/PlayerStats.cs`, `StateModels/PlayerInput.cs`, `RpcModels/PlayerJump.cs`, `PlayerStatsNetAdapter.cs`, `PlayerInputNetAdapter.cs`, `PlayerJumpNetAdapter.cs`, `FomoxaPrefabList.asset` and `FomoxaPrefabs.cs`.
- `FomoxaPrefabs.cs` has the constants `PlayerId` and `PlayerFingerprint`.
- Entering Play Mode does nothing visible yet, because a `NetworkManager` stays idle until code starts a server or a client.

Continue with [part 2: start a server](server.md).
