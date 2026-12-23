# Spawning

Spawning makes an object exist on the network. The server spawns an instance, every client that observes it creates its own instance from the same prefab, and despawning removes the object everywhere again. Objects placed in a scene are spawned as well, only without instantiating anything.

<figure><img src="../.gitbook/assets/diagrams/spawn-flow.svg" alt="Three columns. In the Editor, saving a prefab gives it a Prefab Id from its GUID, and the Editor writes FomoxaPrefabList.asset and FomoxaPrefabs.cs. On the server, Awake registers the prefabs from that list, your code instantiates the prefab, places it and sets its state, and Spawn(instance, owner) gives it an object id and calls OnStartServer. The server sends a reliable, ordered spawn message with the object id, prefab id, fingerprint, owner, position, rotation, scale and state. Each observing client has registered the same prefabs in Awake, looks up the prefab id, compares the fingerprint, instantiates the prefab, applies the state and calls OnStartClient."><figcaption><p>A prefab's path from the Editor to every client that observes it.</p></figcaption></figure>

## Prefab ids and the prefab registry

The server and the clients identify a prefab by its prefab id, a 32-bit number stored in its `NetworkObject`. The Editor computes the id from the prefab's asset GUID whenever the prefab is saved, when you choose Tools > Fomoxa > Assign Prefab Ids, and before every player build, and it reports two prefabs with the same id as an error.

To keep a fixed id, for example when a prefab's GUID is going to change, turn on Explicit Prefab Id and type the id yourself. Prefab id 0 is not allowed.

Alongside the ids, the Editor writes `FomoxaPrefabList.asset`, which lists every prefab with a `NetworkObject` under `Assets`, and `FomoxaPrefabs.cs`, which holds a pair of constants per prefab, such as `PlayerId` and `PlayerFingerprint`.

A `NetworkManager` can only spawn prefabs registered in its `Prefabs` registry. In `Awake` it registers the prefabs of its Prefabs list, and those of Collected Prefabs as long as Collect Prefabs is on. You can also register a prefab at run time, before its first spawn:

```csharp
manager.Prefabs.Register(bulletPrefab);
```

Registering the same prefab twice does nothing, but registering a different prefab under an id that is already taken throws.

## Spawn

Spawning happens on the server:

```csharp
NetworkObject player = Instantiate(playerPrefab, spawnPoint, Quaternion.identity);
manager.ServerManager.Spawn(player, peerId);
```

`Spawn(networkObject, ownerId = 0)` needs a started server and throws `the server is not started` otherwise. The object must be an instance in a scene rather than the prefab asset, must not be spawned already, and must have a registered prefab id. The owner must be 0 or a connected peer in the `Started` state.

The spawn message carries the object's world position and rotation, its local scale and the initial state of each behaviour as they are at the moment of `Spawn`, so place the object and set its state before calling it. A client instantiates the prefab at that position and rotation, sets the scale and calls `OnStartClient`.

## Despawn

```csharp
manager.ServerManager.Despawn(player);
```

`Despawn` calls `OnStopServer`, tells the observers and destroys the instance, or returns false when this server did not spawn the object. Destroying a spawned `GameObject` on the server despawns it as well.

The server also despawns objects on its own: those owned by a client that disconnects, unless Despawn With Owner is off, those in a network scene that the server unloads, and all of them when the server stops.

## Spawning from a client

A client can spawn an object itself, so that a rocket or a placed building appears at once instead of one round trip later. The client shows the object right away and the server decides whether it stays.

Spawns from clients need three settings:

- Predicted Spawn Ids on the server's `NetworkManager`, above 0. The server keeps that many object ids for each client and sends them when the client connects. With the default 0, clients cannot spawn.
- Allow Predicted Spawn on the prefab's `NetworkObject`. The client checks it before sending, and the server checks it again on its own instance.
- Optionally, `ServerManager.PredictedSpawnFilter`, which decides each spawn with the sender's peer id and the server's instance.

On the client, instantiate the prefab, set its state and call `ClientManager.Spawn`:

```csharp
NetworkObject rocket = Instantiate(rocketPrefab, muzzle.position, muzzle.rotation);
manager.ClientManager.Spawn(rocket);
```

The object spawns on the client at once with one of the kept ids, and the client owns it: `IsOwner` is true and `OnStartClient` runs. If the object has an input model, the client predicts it from the next tick. The client sends the object's pose and state to the server, which creates its own instance of the prefab at that pose, applies the state and calls the filter:

```csharp
manager.ServerManager.PredictedSpawnFilter = (peerId, networkObject) => ammo.TryTake(peerId);
```

The filter may also change the instance's state, for example to correct a value the client sent.

When the server accepts, it spawns the object with the client as owner, as `ServerManager.Spawn` does, and the other observers receive an ordinary spawn. The client receives the same spawn as the confirmation. Where the server's state differs from the client's, the state's change callback runs, and a collection whose content differs is replaced with a `Reset` callback.

When the server refuses, the client despawns the object as usual, with `OnStopClient`, then raises `ClientManager.OnPredictedSpawnRejected` with the object. The server logs a warning for a spawn that breaks the rules: a prefab without Allow Predicted Spawn, an id the server did not keep for that client, an unregistered prefab or a state that does not match. A filter that returns false logs nothing.

After each spawn it answers, the server sends the client a new id, so `PredictedSpawnIdsLeft` climbs back to Predicted Spawn Ids. `Spawn` throws `InvalidOperationException` when no id is left. A client that spawns several objects within one round trip needs as many kept ids.

A client spawns only prefab instances without a parent: a scene object, a nested object or a prefab with nested `NetworkObject` components throws. A client cannot despawn an object it spawned; it asks the server with an RPC. On a host, `ClientManager.Spawn` runs the same checks and the filter, then spawns the object on the server at once.

## Scene objects

A `NetworkObject` placed directly in a scene is a scene object. The Editor gives it a scene object id when the scene is saved and checks the ids before a build. In Play Mode an unsaved scene object gets a temporary id and the package logs a warning, so save the scene to make every build use the same ids.

The server spawns scene objects automatically: those in the loaded scenes when it starts, and those in a [network scene](scenes.md) when that scene finishes loading. On a client, scene objects are deactivated when the connection starts and activated when their spawn arrives. A despawn deactivates a scene object instead of destroying it, and `ServerManager.Spawn` accepts a despawned scene object to spawn it again.

The client must have the same scene open, with scene objects that have the same ids and the same behaviours. Otherwise it stops with `PrefabMismatch` (`UnknownSceneObject` or `IncompatibleSceneObject`).

## Spawning into a network scene

An object spawned in a network scene only reaches the peers that have loaded that scene instance. To spawn one there, move the object into the instance's `Scene` before calling `Spawn`. `arenaInstance` is the `NetworkScene` that `LoadGlobal` or `Load` returned:

```csharp
if (manager.ServerManager.Scenes.TryGetScene(arenaInstance, out Scene arena))
{
    NetworkObject enemy = Instantiate(enemyPrefab, position, Quaternion.identity);
    SceneManager.MoveGameObjectToScene(enemy.gameObject, arena);
    manager.ServerManager.Spawn(enemy);
}
```

Each client then puts its copy of the object into its own copy of that instance. After the spawn, move the object to another instance with [`MoveToScene`](scenes.md#move-an-object-to-another-instance), which tells the clients as well.

## Factories and pooling

### Built-in pool

Turn on Pooled on the prefab's `NetworkObject` to keep its instances for reuse on the server and on the clients. Warmup Count sets how many instances each side creates in advance: the server when it starts, a client each time its connection starts. Each side destroys its pooled instances when it stops. There is no upper limit; a pool that is empty creates a new instance.

On the server, take an instance from the pool instead of calling `Instantiate`, then spawn it:

```csharp
NetworkObject bullet = manager.Prefabs.Take(bulletPrefab, muzzle.position, muzzle.rotation);
manager.ServerManager.Spawn(bullet, peerId);
```

`Take(prefab, position, rotation, scene = default)` returns an inactive instance placed at that pose in the active scene, or in the Unity scene of the given network scene instance; `Spawn` activates it. An instance that you took but do not spawn goes back with `manager.Prefabs.Return(instance)`. `Take` throws `ArgumentException` for a prefab that is not registered or not pooled, and for a network scene instance that this server does not have, and `InvalidOperationException` for one that is still loading. `Return` throws `InvalidOperationException` for an instance that is spawned.

When a pooled object despawns, after `OnStopServer` or `OnStopClient`, the instance goes back to its side's pool instead of being destroyed. A client takes instances from its pool when spawns of the prefab arrive. Instances created with `Instantiate` also go back to the pool when they despawn. Waiting instances are inactive children of a `Fomoxa Pool` object under the `NetworkManager`.

When an instance is reused, the package resets its position and rotation to the new pose, its scale to the prefab's, the velocity and angular velocity of its `Rigidbody` and `Rigidbody2D` components, and the internal state of the package's components (`NetworkTransform`, `NetworkAnimator`, prediction history). Fields marked `[NetworkState]`, collections and your own fields keep the values of the previous use, so reset them in `OnStopServer` and `OnStopClient`.

A pooled prefab cannot also have a factory: `SetFactory` and `Register` with a factory throw `ArgumentException` for it.

### Factories

A prefab can instead have a factory that creates and releases its instances on clients, for example a pool of your own:

```csharp
using System.Collections.Generic;
using Fomoxa.Unity;
using UnityEngine;

public sealed class BulletPool : MonoBehaviour
{
    [SerializeField] private NetworkManager manager;
    [SerializeField] private NetworkObject bulletPrefab;

    private readonly Stack<NetworkObject> idle = new Stack<NetworkObject>();

    private void Start()
    {
        manager.Prefabs.SetFactory(bulletPrefab, Take, Return);
    }

    private NetworkObject Take(Vector3 position, Quaternion rotation)
    {
        NetworkObject bullet = idle.Count > 0 ? idle.Pop() : Instantiate(bulletPrefab);
        bullet.transform.SetPositionAndRotation(position, rotation);
        bullet.gameObject.SetActive(true);
        return bullet;
    }

    private void Return(NetworkObject bullet)
    {
        bullet.gameObject.SetActive(false);
        idle.Push(bullet);
    }
}
```

The client calls `Take` when a spawn of the bullet prefab arrives and `Return` when the object despawns. `Take` must return an instance that is not spawned.

`SetFactory` reads the prefab id and the fingerprint from the prefab. The prefab can already be in Collected Prefabs or in the Prefabs field, and `SetFactory` works the same whether it runs before or after the `NetworkManager`'s `Awake`. A prefab has at most one factory: calling `SetFactory` again with a different factory throws `<prefab> already has a factory`.

The factory only applies on clients. On the server, `Spawn` still takes an instance you created, and `Despawn` destroys it unless the prefab is pooled.

If the client has no reference to the prefab, for example because it loads the prefab later from Addressables, register the factory by id: `manager.Prefabs.Register(FomoxaPrefabs.BulletId, FomoxaPrefabs.BulletFingerprint, Take, Return)`. The constants come from `FomoxaPrefabs.cs`, and the fingerprint must match the prefab the server spawns. A prefab registered by id this way cannot also be in Collected Prefabs or the Prefabs field.

## Limitations

Each `NetworkManager` has its own prefab registry. Apart from [spawning from a client](#spawning-from-a-client), clients ask the server to spawn objects with an RPC. Prefabs with nested `NetworkObject` components and re-parenting at run time are described in [parents and nested objects](parenting.md).

For the object being spawned, see [NetworkObject](network-object.md), [ownership](ownership.md) and [observers](observers.md). The [ServerManager reference](../reference/server-manager.md) lists the spawning members, and [editor integration](../advanced/editor-integration.md) describes how the Editor assigns ids.
