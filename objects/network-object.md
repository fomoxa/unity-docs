# NetworkObject

`NetworkObject` marks a GameObject as an object that exists on the network. The server assigns it an object id when it spawns, and every client that observes it creates or activates a matching instance. Every `NetworkBehaviour` on the GameObject and on its children belongs to it, except those under a [nested](parenting.md#nested-objects) `NetworkObject`, which belong to that one.

## When to use it

Put a `NetworkObject` on the root of every prefab that the server spawns, such as players, projectiles or pickups, and on objects placed in a scene that the server should control, such as doors or moving platforms. Objects that never change, or that every client can compute on its own, do not need one.

## Basic usage

1. Add `NetworkObject` to the root of a prefab.
2. Add `NetworkBehaviour` components to the prefab, on the root or on children.
3. Save the prefab. The package assigns a prefab id.
4. Make sure the prefab is registered with the `NetworkManager`, through Collected Prefabs or the Prefabs list.
5. On the server, instantiate the prefab and call `ServerManager.Spawn`.

[Spawning](spawning.md) covers the last two steps in detail.

## Fields

<figure><img src="../.gitbook/assets/screenshots/network-object-inspector.png" alt="The Inspector of a NetworkObject: Prefab Id 172953456, Explicit Prefab Id off, Scene Object Id 0, Despawn With Owner on, Visibility set to Rule, an empty Observer Rules list, Pooled off, Warmup Count 0, and Lag Compensated, Allow Predicted Spawn and Allow Take Ownership off." width="460"><figcaption><p>The NetworkObject of the tutorial's Player prefab.</p></figcaption></figure>

| Field | Default | Meaning |
|---|---|---|
| Prefab Id | assigned | The id that server and clients use for this prefab. The Editor fills it from the prefab's asset GUID. |
| Explicit Prefab Id | off | Keeps a hand-written Prefab Id instead of the one derived from the GUID |
| Scene Object Id | assigned | The id of an object placed in a scene. The Editor fills it when the scene is saved. Prefab assets have 0. |
| Despawn With Owner | on | The server despawns the object when its owner disconnects. Off: the object stays and becomes owned by the server. |
| Visibility | Rule | `Rule`: the Observer Rules of the object decide, or the `NetworkManager`'s Observer Rule when that list is empty. `Everyone`: every client observes it. `OwnerOnly`: only the owner does. See [observers](observers.md). |
| Observer Rules | empty | The object's own observer rules. When the list is not empty, it replaces the `NetworkManager`'s Observer Rule for this object. See [rules of one object](observers.md#rules-of-one-object). |
| Pooled | off | Instances of this prefab are kept in a pool on the server and on the clients instead of being destroyed. See [built-in pool](spawning.md#built-in-pool). |
| Warmup Count | 0 | How many pooled instances each side creates in advance |
| Lag Compensated | off | The server keeps a history of this object's pose for [lag compensation](../physics/lag-compensation.md) |

`DespawnWithOwner`, `Visibility` and `LagCompensated` can also be set from code, and the server reads their current values at the moment it needs them. Setting `ObserverRules` from code recalculates the object's observers by itself. After you change `Visibility` on a spawned object, call `ServerManager.RebuildObservers(networkObject)` to apply it. Otherwise the change waits for the next recalculation of that object, and without an observer rule that [recalculates periodically](observers.md#when-observers-are-recalculated) that can take a long time.

## Properties

| Property | Meaning |
|---|---|
| `ObjectId` | The id the server assigned; 0 while not spawned |
| `PrefabId` | The prefab id |
| `SceneObjectId` | The scene object id; 0 for prefab instances |
| `OwnerId` | The owner's peer id; 0 when the server owns it or when not spawned |
| `IsOwner` | True on the client that owns the object, including a host's client |
| `IsSpawned` | True while spawned on the server or on a client of this process |
| `Behaviours` | The object's `NetworkBehaviour` components, in behaviour index order |
| `Body`, `Body2D` | The object's physics body, see [NetworkBody](../physics/physics-body.md) |
| `Bodies`, `Bodies2D` | Every body of the object, the body on this GameObject first |
| `Pooled`, `WarmupCount` | The pool settings of the prefab |
| `LagCompensated` | Whether the server keeps a pose history of the object |
| `NetworkManager` | The `NetworkManager` that spawned the object, or `null` |

`IsOwner` can only be true on a client. On a dedicated server it is always false, even for objects the server owns.

## How it works

<figure><img src="../.gitbook/assets/diagrams/behaviour-index.svg" alt="A Player prefab with NetworkObject, NetworkTransform and PlayerMovement on the root, a child Weapon with WeaponBehaviour, and a child Model with only a MeshRenderer. GetComponentsInChildren returns the NetworkBehaviours in order: 0 NetworkTransform, 1 PlayerMovement, 2 WeaponBehaviour. Messages to a behaviour carry the object id and this index. The fingerprint is an FNV-1a hash of the full type names joined in this order and is sent with every spawn. A client whose prefab gives a different list stops with PrefabMismatch."><figcaption><p>Behaviour indexes follow the hierarchy, and the fingerprint checks that both sides agree on them.</p></figcaption></figure>

When the object spawns, the package collects every `NetworkBehaviour` under the GameObject, including inactive ones, with `GetComponentsInChildren`, leaves out those that belong to a nested `NetworkObject`, and the position of a behaviour in that list becomes its behaviour index. Messages to the object carry the object id and the behaviour index, so the list must be identical on the server and on the clients.

The package checks this with a fingerprint, a hash of the full type names of the behaviours in order. For a prefab with nested objects, the hash also covers the behaviours of each nested object in hierarchy order. The server sends the fingerprint with each spawn, and a client whose prefab has a different list stops with `PrefabMismatch`.

## Limitations

On a prefab, the root must have a `NetworkObject`; more of them can sit lower in the hierarchy as [nested objects](parenting.md#nested-objects). A scene object may sit anywhere in the hierarchy. One object can have at most 256 `NetworkBehaviour` components of its own.

Destroying the `GameObject` on the server despawns the object. Destroying it on a client without a despawn from the server only drops it from the client's objects, with a warning.

The scripts that belong to the object are described in [NetworkBehaviour](network-behaviour.md). [Spawning](spawning.md), [ownership](ownership.md) and [observers](observers.md) cover what the server does with the object, and the [NetworkObject reference](../reference/network-object.md) lists every member.
