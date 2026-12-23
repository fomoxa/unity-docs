# Converting Unity server code

This page is for a game whose server already runs in Unity with `com.fomoxa.networking`. You convert your server code yourself, one class at a time, into [shared classes](runtime.md#shared-classes) that Unity and the console project both compile. A converted class still runs in Unity, so the Unity server and its clients keep working between two classes, and you can compare the console server with the Unity server after each one.

## The order of the work

1. List the classes that the server runs: the `NetworkBehaviour` classes on your prefabs and scene objects, and the game code they call. Classes that only clients run, such as the user interface, cameras and effects, stay as they are.
2. For each class, make it `partial` if it is not already, move what only Unity runs into a second file named after the class, such as `CoinSpawner.Unity.cs`, and replace the Unity API in the main file with the [tables](#correspondence-tables) below.
3. Add the main file to the `Compile` items of the [console project](project.md#the-project-file), and register the class in `Program.cs`: [`Prefabs.Register`](runtime.md#prefabs) for a prefab, [`RegisterSceneBehaviour`](runtime.md#scene-objects-and-boot-scenes) for a scene object.
4. Build the console project. Each compiler error names a Unity type or member that the main file still uses.
5. Run the console server, connect a Unity client, and play the part of the game that the class drives.

The server API does not promise the results of the Unity functions it replaces. `FomoxaMath.SmoothDamp`, `SeededRandom` and the other replacements follow the formulas in the [reference](reference.md#helpers), so values computed with them can differ from those of the Unity server. Check game rules that depend on such values by playing.

## Example: a coin spawner

A scene object of the game scene spawns a coin every two seconds at a random place around it, keeps at most five coins, removes each coin after six seconds, and plays a sound on the clients for each new coin. The coin prefab has a `NetworkTransform` and a `Coin` behaviour without code of its own. Before the conversion, `Assets/Network/CoinSpawner.cs` is:

```csharp
using System.Collections;
using Fomoxa.Networking;
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner : NetworkBehaviour
    {
        [SerializeField] private NetworkObject coinPrefab;
        [SerializeField] private float interval = 2f;
        [SerializeField] private float coinLifetime = 6f;
        [SerializeField] private int maxCoins = 5;
        [SerializeField] private float halfWidth = 8f;
        [SerializeField] private float halfHeight = 4f;
        [SerializeField] private AudioSource spawnSound;

        public override void OnStartServer()
        {
            StartCoroutine(SpawnCoins());
        }

        private IEnumerator SpawnCoins()
        {
            while (true)
            {
                yield return new WaitForSeconds(interval);
                if (FindObjectsByType<Coin>().Length >= maxCoins)
                {
                    continue;
                }

                Vector3 position = transform.position + new Vector3(Random.Range(-halfWidth, halfWidth), Random.Range(-halfHeight, halfHeight), 0f);
                NetworkObject coin = Instantiate(coinPrefab, position, Quaternion.identity);
                NetworkManager.ServerManager.Spawn(coin);
                StartCoroutine(RemoveLater(coin));
                SendCoinSpawnedObserversRpc();
                Debug.Log($"coin {coin.ObjectId} at {position}, {Time.time:F1} s");
            }
        }

        private IEnumerator RemoveLater(NetworkObject coin)
        {
            yield return new WaitForSeconds(coinLifetime);
            if (coin != null && coin.IsSpawned)
            {
                NetworkManager.ServerManager.Despawn(coin);
            }
        }

        [ClientRpc]
        private void CoinSpawned()
        {
            spawnSound.Play();
        }
    }
}
```

After the conversion, `Assets/Network/CoinSpawner.cs` is the shared file:

```csharp
using System;
using System.Collections.Generic;
using System.Numerics;
using Fomoxa.Networking;
using Generated;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner : NetworkBehaviour
    {
        public float Interval = 2f;
        public float CoinLifetime = 6f;
        public int MaxCoins = 5;
        public float HalfWidth = 8f;
        public float HalfHeight = 4f;

        private readonly List<Coin> coins = new List<Coin>();
        private readonly List<(NetworkObject Coin, TickTimer Removal)> removals = new List<(NetworkObject Coin, TickTimer Removal)>();
        private TimeManager time;
        private SeededRandom random;
        private TickTimer nextCoin;

        public override void OnStartServer()
        {
            time = NetworkManager.TimeManager;
            random = new SeededRandom((ulong)DateTime.UtcNow.Ticks);
            nextCoin = TickTimer.FromSeconds(time, Interval);
            time.OnTick += SpawnCoins;
        }

        public override void OnStopServer()
        {
            time.OnTick -= SpawnCoins;
        }

        private void SpawnCoins()
        {
            RemoveExpiredCoins();
            if (!nextCoin.Expired(time))
            {
                return;
            }

            nextCoin = TickTimer.FromSeconds(time, Interval);
            NetworkManager.FindBehaviours(coins);
            if (coins.Count >= MaxCoins)
            {
                return;
            }

            Vector3 position = NetworkObject.Position + new Vector3(random.Range(-HalfWidth, HalfWidth), random.Range(-HalfHeight, HalfHeight), 0f);
            NetworkObject coin = NetworkManager.Prefabs.Take(FomoxaPrefabs.CoinId, position, Quaternion.Identity);
            NetworkManager.ServerManager.Spawn(coin);
            removals.Add((coin, TickTimer.FromSeconds(time, CoinLifetime)));
            SendCoinSpawnedObserversRpc();
            Log.Info($"coin {coin.ObjectId} at {position}, {time.TickTime:F1} s");
        }

        private void RemoveExpiredCoins()
        {
            for (int index = removals.Count - 1; index >= 0; index--)
            {
                (NetworkObject coin, TickTimer removal) = removals[index];
                if (!removal.Expired(time))
                {
                    continue;
                }

                removals.RemoveAt(index);
                if (coin.IsSpawned)
                {
                    NetworkManager.ServerManager.Despawn(coin);
                }
            }
        }

        [ClientRpc]
        private void CoinSpawned()
        {
            PlaySpawnSound();
        }

        partial void PlaySpawnSound();
    }
}
```

`Assets/Network/CoinSpawner.Unity.cs` keeps the sound:

```csharp
using UnityEngine;

namespace MyGame.Network
{
    public sealed partial class CoinSpawner
    {
        [SerializeField] private AudioSource spawnSound;

        partial void PlaySpawnSound()
        {
            spawnSound.Play();
        }
    }
}
```

What changed:

- **The coroutines** became a `TimeManager.OnTick` handler with two kinds of `TickTimer`: `nextCoin` for the interval, and one per coin in `removals` for its lifetime. `OnStopServer` removes the handler. A timer counts whole ticks, so a time in seconds is rounded up to the next tick.
- **`Instantiate` and the coin prefab field** became `NetworkManager.Prefabs.Take` with the generated constant `FomoxaPrefabs.CoinId`. `Take` returns an object that is not spawned yet, as `Instantiate` did, so `Spawn` stays.
- **`FindObjectsByType<Coin>`** became `NetworkManager.FindBehaviours(coins)`, which fills a list that the class keeps, with the `Coin` behaviours of the spawned objects.
- **`Random.Range`** became a `SeededRandom` field. It is seeded from the clock here, so each run gives other positions; a fixed seed gives the same positions in every run.
- **`transform.position`, `Vector3` and `Quaternion.identity`** became `NetworkObject.Position` and the `System.Numerics` types.
- **`coin != null`** was dropped: `IsSpawned` is the check that works on both sides.
- **`Debug.Log` and `Time.time`** became `Log.Info` and `TimeManager.TickTime`.
- **The `[SerializeField]` fields** became public fields whose initial values are the console's values. In Unity the Inspector still sets them, but under their new names, so set them again on the scene object. The `AudioSource` field is in the Unity file, because only Unity has the type.
- **The RPC** keeps its name, so the Editor generates the same model and the clients need no change. Its body calls the partial method `PlaySpawnSound`, which only the Unity file implements.

`Coin` uses no Unity API, so it is a shared class as it is. The console project compiles `Coin.cs` and `CoinSpawner.cs`, but not `CoinSpawner.Unity.cs`, and `Program.cs` registers both classes and reads the game scene, where the spawner is a scene object:

```csharp
options.BootScenes = new[] { FomoxaScenes.GameId };

var runner = new ServerRunner(options);
NetworkManager manager = runner.NetworkManager;
manager.Prefabs.Register(FomoxaPrefabs.CoinId, FomoxaPrefabs.CoinFingerprint, () => new NetworkBehaviour[] { new NetworkTransform(), new Coin() });
manager.Prefabs.RegisterSceneBehaviour(() => new CoinSpawner());
```

## Example: the Red Runner player

[Step 14](../examples/redrunner/rapier-and-console/step-14-server-api.md) of the Red Runner example converts a real game this way, in commit [`39d292a`](https://github.com/fomoxa/RedRunner/commit/39d292a8efc627fc9b4f33231e8c39952daa470f). `NetworkPlayer` keeps its rules in `Networking/NetworkPlayer.cs` and moves the character's animations, the keys and the start screen to `Networking/Unity/NetworkPlayer.Unity.cs`. Before, its input step ran the character's own motion code:

```csharp
protected override void OnApplyInput(InputContext context)
{
    float tickDelta = (float)NetworkManager.TimeManager.TickDelta;
    bool fresh = !context.Repeated;
    float axis = context.RepeatedTicks > m_MaxRepeatedTicks ? 0f : move;
    m_Character.Simulate(axis, fresh && jump, fresh && roll, tickDelta, !context.Replaying);
    HoldWhileDead();
}
```

After, in the shared file:

```csharp
protected override void OnApplyInput(InputContext context)
{
    PhysicsBody2D body = NetworkObject.PhysicsBody2D;
    if (!body.IsValid || !TryGetLevel(out CataloguePlayer player))
    {
        return;
    }

    float tickDelta = (float)NetworkManager.TimeManager.TickDelta;
    bool fresh = !context.Repeated;
    float axis = context.RepeatedTicks > player.MaxRepeatedTicks ? 0f : move;
    bool jumping = fresh && jump;
    RunnerActions actions = m_Motion.Simulate(body, SettingsOf(player), axis, jumping, fresh && roll, jumping && Grounded(), dead, tickDelta);
    if (!dead)
    {
        Vector3 scale = NetworkObject.LocalScale;
        scale.X = m_Motion.Facing;
        NetworkObject.LocalScale = scale;
    }

    Simulated(actions, !context.Replaying);
    HoldWhileDead();
}
```

- **The Inspector values,** `m_MaxRepeatedTicks` and the run settings of `RedCharacter`, are read from the level catalogue, which the game already exports from the player prefab. The Unity file keeps the `m_MaxRepeatedTicks` field so that the export can read it.
- **The motion** runs on the object's Rapier body, `NetworkObject.PhysicsBody2D`, with the game's `RunnerMotion` class, and the facing direction is the X scale of `NetworkObject.LocalScale`.
- **The jump and roll effects** go through the partial method `Simulated`, which the Unity file implements with `RedCharacter.Present`.

## Example: the infra demo player

The [infra demo](../examples/infra-demo/README.md) converts its `Player` class the same way, in commit [`c7c64ff`](https://github.com/fomoxa/fomoxa-infra-demo/commit/c7c64ff5ffe66aae166e566a7c63d564ce32921f). `MyGame/Assets/Network/Player.cs` is compiled by the Unity client and by the [pod](../examples/infra-demo/architecture/game-server.md), and `Player.Unity.cs` keeps the keyboard and bot input, the client's spawn log and the `[Pos]` trace. The pod's `PlayerEntity.cs`, a second copy of the movement code, is removed. Before, the input step used the Unity transform and math types:

```csharp
protected override void OnApplyInput(InputContext context)
{
    Vector3 direction = Vector3.ClampMagnitude(new Vector3(x, 0f, z), 1f);
    if (direction.sqrMagnitude > 0.0001f)
    {
        transform.rotation = Quaternion.LookRotation(direction, Vector3.up);
    }

    Vector3 position = transform.position;
    float positionX = position.x;
    float positionZ = position.z;
    float feet = position.y - Course.HalfHeight;
    Course.Simulate(ref positionX, ref feet, ref positionZ, ref verticalSpeed, direction.x, direction.z, jump, (float)NetworkManager.TimeManager.TickDelta);
    transform.position = new Vector3(positionX, feet + Course.HalfHeight, positionZ);
```

After, in the shared file:

```csharp
protected override void OnApplyInput(InputContext context)
{
    Vector3 direction = FomoxaMath.ClampLength(new Vector3(x, 0f, z), 1f);
    if (direction.LengthSquared() > 0.0001f)
    {
        NetworkObject.Rotation = FomoxaMath.LookRotation(direction, Vector3.UnitY);
    }

    Vector3 position = NetworkObject.Position;
    float positionX = position.X;
    float positionZ = position.Z;
    float feet = position.Y - Course.HalfHeight;
    Course.Simulate(ref positionX, ref feet, ref positionZ, ref verticalSpeed, direction.X, direction.Z, jump, (float)NetworkManager.TimeManager.TickDelta);
    NetworkObject.Position = new Vector3(positionX, feet + Course.HalfHeight, positionZ);
```

- **`transform`** became `NetworkObject.Position` and `NetworkObject.Rotation`, which the pod's `NetworkTransform` sends.
- **`Vector3.ClampMagnitude` and `Quaternion.LookRotation`** became `FomoxaMath.ClampLength` and `FomoxaMath.LookRotation` on `System.Numerics` types.
- **`OnGatherInput`** stays in the shared file and calls the partial method `GatherInput`, which `Player.Unity.cs` implements with the keys, the camera yaw or the bot.

## Correspondence tables

Each row gives a Unity type or member that server code uses and what replaces it in a shared file. "Unity file" means that the code moves to the file that only Unity compiles, and the shared file reaches it through a `partial` method, as `PlaySpawnSound` does above. The [reference](reference.md) lists the members of the server API.

### Objects and spawning

| Unity | Shared code |
|---|---|
| `transform`, `gameObject` | `NetworkObject`. Objects without a `NetworkObject` do not exist on the console |
| `transform.position`, `rotation` | `NetworkObject.Position`, `Rotation`, in world space |
| `localPosition`, `localRotation`, `localScale` | `NetworkObject.LocalPosition`, `LocalRotation`, `LocalScale` |
| `SetLocalPositionAndRotation` | `NetworkObject.SetLocalPose(position, rotation)` |
| `eulerAngles` | `FomoxaMath.ToYawPitchRoll(rotation)`, in radians; back with `Quaternion.CreateFromYawPitchRoll` |
| `transform.parent`, `SetParent` | `NetworkObject.Parent`, `SetParent(parent, keepWorldPose)`. The parent is a network object; `null` removes it |
| `GetComponent<T>`, `TryGetComponent`, `GetComponents<T>` | `GetBehaviour<T>`, `TryGetBehaviour<T>`, `GetBehaviours<T>(list)`, which search the network behaviours of the object. `T` can be an interface |
| `GetComponentInParent<T>` | `NetworkObject.Parent?.GetBehaviour<T>()` |
| `CompareTag` | `TryGetBehaviour<T>` with a behaviour type that marks the object. There are no tags |
| `gameObject.SetActive`, `activeInHierarchy` | `NetworkObject.Active`, `ActiveInTree` |
| `gameObject.scene` | `NetworkObject.Scene`, the network scene instance; `ServerManager.MoveToScene` moves the object |
| `gameObject.layer` | The layer numbers of the colliders in the body description; see [physics](#physics) |
| `Instantiate` | `NetworkManager.Prefabs.Take(prefabId, position, rotation)`, then `ServerManager.Spawn`. The id is a `FomoxaPrefabs` constant |
| `Destroy(gameObject)` | `ServerManager.Despawn(NetworkObject)`. A pooled object goes back to its pool |
| `Destroy(gameObject, delay)` | A `TickTimer`, then `Despawn` |
| `obj == null`, `obj != null` for a destroyed object | `IsSpawned`. On the console a despawned object does not become `null` |
| `FindObjectsByType<T>` | `NetworkManager.FindBehaviours<T>(list)`, ordered by object id, then behaviour index |
| `AddComponent`, `new GameObject` | Not on the console: objects come from registered prefabs and scene files |
| `DontDestroyOnLoad`, `Object.name` | Not on the console. Log `ObjectId` and `PrefabId` instead of the name |
| `enabled` of a component | Not on the console. Use a field of your class for logic that can be switched off, and `PhysicsBody2D.Enabled` for a body |
| `StartCoroutine`, `Invoke`, `WaitForSeconds` | `TimeManager.OnTick` and `TickTimer` fields |
| `WaitForEndOfFrame`, `WaitForSecondsRealtime` | Unity file |

### Math

| Unity | Shared code |
|---|---|
| `Vector2`, `Vector3`: `x`, `y`, `z`, operators, `magnitude`, `sqrMagnitude`, `normalized`, `Distance`, `zero` | `System.Numerics.Vector2`, `Vector3`: `X`, `Y`, `Z`, operators, `Length()`, `LengthSquared()`, `Vector3.Normalize(v)`, `Vector3.Distance(a, b)`, `Vector3.Zero` |
| `Vector3.up`, `forward`, `right` | `Vector3.UnitY`, `UnitZ`, `UnitX` |
| Implicit conversion between `Vector3` and `Vector2` | `FomoxaMath.XY(v)`, `FomoxaMath.WithZ(v, z)` |
| `Vector3.Lerp`, `Mathf.Lerp` | `FomoxaMath.Lerp(from, to, t)`, which clamps `t` to [0, 1] |
| `LerpUnclamped` | `Vector3.Lerp` of `System.Numerics`, which does not clamp |
| `MoveTowards` | `FomoxaMath.MoveTowards(current, target, maxDistance)` |
| `ClampMagnitude` | `FomoxaMath.ClampLength(value, maxLength)` |
| `SmoothDamp` | `FomoxaMath.SmoothDamp(current, target, ref velocity, smoothTime, maxSpeed, deltaTime)`, with `(float)TimeManager.TickDelta` as `deltaTime` in tick code |
| `Quaternion.identity`, `Inverse`, `Slerp`, `rotation * vector` | `Quaternion.Identity`, `Quaternion.Inverse`, `Quaternion.Slerp`, `Vector3.Transform(vector, rotation)` |
| `Quaternion.Euler` | `Quaternion.CreateFromYawPitchRoll(yaw, pitch, roll)`, in radians; in 2D, `FomoxaMath.FromAngle2D(angle)` |
| `Quaternion.LookRotation` | `FomoxaMath.LookRotation(forward, up)` |
| `Vector3.Angle`, `Vector2.SignedAngle` | `FomoxaMath.Angle(from, to)`, `FomoxaMath.SignedAngle2D(from, to)`, in radians |
| `Mathf.Deg2Rad`, `Rad2Deg` | `FomoxaMath.DegreesToRadians(degrees)`, `RadiansToDegrees(radians)` |
| `Mathf.Abs`, `Min`, `Max`, `Sin`, `Cos`, `Exp`, `Log10`, `Round`, `PI` | `MathF` and `Math` of .NET. `MathF.Round` rounds a value halfway between two integers to the even one |
| `Mathf.Clamp`, `CeilToInt` | `Math.Clamp`, `(int)MathF.Ceiling(value)` |
| `Mathf.Sign` | `FomoxaMath.Sign(value)`: 1 for zero, as for positive values. `MathF.Sign` returns 0 for zero |
| `Mathf.Approximately` | `FomoxaMath.Approximately(a, b, tolerance)`, with a tolerance that you choose |
| `Mathf.Repeat` | `FomoxaMath.Repeat(value, length)` |
| `Bounds` | `BoundingBox`, `BoundingBox2D`; the box of a body is `GetBounds` of its world |
| `Color` | Unity file |

### Time, logging, random numbers and data

| Unity | Shared code |
|---|---|
| `Time.deltaTime` in tick code | `TimeManager.TickDelta` |
| `Time.time` | `TimeManager.TickTime`, the tick count times the tick length |
| `Time.unscaledTime`, `realtimeSinceStartup` | `System.Diagnostics.Stopwatch` or `DateTime.UtcNow` of .NET |
| `Debug.Log`, `LogWarning`, `LogError`, `LogException` | `Log.Info`, `Warning`, `Error`, `Exception` of the behaviour, or `NetworkManager.Log` |
| `Debug.DrawRay`, `Gizmos` | Unity file |
| `Random.Range`, `Random.value` | A `SeededRandom` field: `Range(min, max)`, `NextFloat()` |
| `[SerializeField]` fields | Public fields whose initial value is the console's value. Fields of Unity types and the attributes `Header`, `Range`, `Tooltip` go to the Unity file |
| `[RequireComponent]`, `[DisallowMultipleComponent]` | Unity file. On the console the prefab registration lists the behaviours |
| `ScriptableObject` settings | A plain C# class that your code creates |
| `TextAsset.bytes` | A `byte[]` that the shared code receives: the Unity file reads it from the asset, the console program from a file |
| `UnityEvent` | A C# `event Action` |
| `RuntimeInitializeOnLoadMethod` | Unity file. A console process starts with fresh static fields |
| `SceneManager.LoadScene` for a level of the game | `ServerManager.Scenes`, which loads [network scenes](../objects/scenes.md) |
| `Application.Quit` | `ServerRunner.Stop()` in your program |
| `Application.isEditor`, `targetFrameRate`, `version` | Not on the console. Keep the game version as a constant |
| Input, audio, particles, cameras, renderers, user interface | Unity file |

### Network behaviours

The shared classes keep the callbacks, RPCs, state, input and prediction members of `NetworkBehaviour`. What a Unity project sets in the Inspector, the console project sets in code:

| Unity | Console project |
|---|---|
| The `NetworkBehaviour` components of a prefab | The function given to `Prefabs.Register`, which creates them in the same order |
| The `NetworkObject` fields of a prefab: Despawn With Owner, Visibility, Observer Rules, Lag Compensated, Pooled, Warmup Count | `PrefabOptions` |
| The fields of `NetworkTransform`, `NetworkAnimator`, `ObserverRange` | Constructor arguments, such as `new NetworkTransform(syncScale: true)` |
| The `Animator` controller of a `NetworkAnimator` | An `AnimatorLayout` with the parameters in the order of the controller |
| A scene object | `RegisterSceneBehaviour` for each behaviour type, and the scene id in `BootScenes` or a network scene that the server loads |
| `NetworkHitboxes` | Not on the console: the bodies of a lag-compensated object are its hitboxes |

### Physics

The console simulates physics with [Rapier](physics.md), and the client uses `RapierPhysics`.

| Unity | Shared code |
|---|---|
| `Rigidbody2D.position`, `linearVelocity`, `angularVelocity`, `AddForce` | `NetworkObject.PhysicsBody2D`: `Position`, `Velocity`, `AngularVelocity`, `AddForce`, `AddImpulse` |
| `Rigidbody2D.MovePosition` on a kinematic body | `PhysicsBody2D.Velocity = (target - PhysicsBody2D.Position) / (float)TimeManager.TickDelta` |
| `Rigidbody2D.bodyType` | `PhysicsWorld2D.SetKind(body, kind)` |
| `Rigidbody2D.simulated`, `Collider2D.enabled` | `PhysicsBody2D.Enabled`, for the whole body |
| `Physics2D.IgnoreCollision` | `PhysicsWorld2D.SetCollisionIgnored(a, b, ignored)`, for a pair of bodies |
| `Collider2D.bounds` | `PhysicsWorld2D.GetBounds(body)` |
| `Collider2D.offset`, `BoxCollider2D.size`, `isTrigger`, the layer of the GameObject | The `BodyDesc2D` that the shared code declares for the prefab in its `PrefabBodies`, with one `ColliderDesc2D` per collider |
| A `Rigidbody2D` on a child GameObject of a prefab | A child body in `PrefabBodies`, and `OnBody(ChildBody.Of2D(index))` for the behaviours on that GameObject; see [several bodies](physics.md#several-bodies) |
| `OnTriggerEnter2D`, `OnTriggerExit2D` | `NetworkTrigger2D.OnContactEnter`, `OnContactExit` |
| `OnCollisionEnter2D`, `OnCollisionExit2D`, `Collision2D.contacts` | `NetworkCollision2D.OnContactEnter`, `OnContactExit`, `GetContactPoints(contact, list)` |
| `Collision2D.collider`, `.gameObject` | `NetworkContact.Body`, `NetworkContact.Object` (`null` for the level) |
| `Physics2D.Raycast`, `OverlapCircleAll`, `OverlapBoxAll` | `NetworkObject.PhysicsWorld2D`: `Raycast`, `Overlap` with a `BodyShape2D` |
| `RaycastHit2D.collider` | `RayHit2D.Body` and `RayHit2D.ColliderIndex`, and `NetworkManager.TryGetObject(world, body, out networkObject)` |
| `LayerMask.GetMask`, `NameToLayer` | `1 << layer` with layer constants of your code, in a `QueryFilter` |
| `HingeJoint2D` and other joints of a prefab | `RapierScenes.SetPrefabJoints`; see [joints of prefabs](../rapier/joints.md#joints-of-prefabs-on-a-console-server) |
| `OnJointBreak2D` | `RapierScenes.JointBroken`; see [joints that break](../rapier/joints.md#joints-that-break) |

The 3D forms work the same way with `PhysicsBody`, `PhysicsWorld`, `NetworkTrigger`, `NetworkCollision` and `BodyDesc`.

### Animator

| Unity | Shared code |
|---|---|
| `Animator.SetTrigger`, `ResetTrigger`, `SetBool`, `SetFloat`, `SetInteger`, `speed`, `SetLayerWeight` | The same members of `NetworkAnimator`, found with `GetBehaviour<NetworkAnimator>()` |
| `GetBool`, `GetFloat`, `GetInteger` | The same members of `NetworkAnimator` |
| `Animator.Play`, `CrossFade`, `GetCurrentAnimatorStateInfo` for states that game rules depend on | `NetworkAnimator.Play`, `GetCurrentState`, `GetNormalizedTime`, `IsFinished` with an [animation timeline](../synchronization/animation-timeline.md) |
| Animation events that game rules depend on | Events of the animation timeline, received in `OnAnimatorEvent` |
| Root motion | Movement in shared code, see [root motion](#root-motion) |
| States and animation events that only serve the display | Unity file. The console runs no animation controller |

## Root motion

With root motion, Mecanim moves the object by the motion stored in its clips. The console runs no animation controller, so a game that relies on root motion moves the object in shared code: it gives each moving state a speed, reads the current state of the [animation timeline](../synchronization/animation-timeline.md) every tick and moves the object by that speed. Turn off Apply Root Motion on the `Animator`, so that the Unity server and the clients do not move the object a second time.

The `Knight` on the animation timeline page lunges forward during its slash. Its shared file moves it in a `TimeManager.OnTick` handler, which runs after the timeline has advanced in the same tick. `UseMoves` is the method from that page that sets the timeline:

```csharp
private const float LungeSpeed = 2.5f;

public override void OnStartServer()
{
    UseMoves();
    NetworkManager.TimeManager.OnTick += Lunge;
}

public override void OnStopServer()
{
    NetworkManager.TimeManager.OnTick -= Lunge;
}

private void Lunge()
{
    if (animator.GetCurrentState() != "Base Layer.Slash" || animator.IsFinished())
    {
        return;
    }

    float distance = LungeSpeed * animator.Speed * (float)NetworkManager.TimeManager.TickDelta;
    NetworkObject.Position += Vector3.Transform(Vector3.UnitZ, NetworkObject.Rotation) * distance;
}
```

`Vector3` here is `System.Numerics.Vector3`. The speed in the code replaces the motion of the clip, so measure the distance the clip covers in Unity and divide it by the length of the state. A clip whose speed changes during the state needs a speed that depends on `GetNormalizedTime`.
