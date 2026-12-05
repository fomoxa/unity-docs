# Parents and nested objects

A networked object can sit under another networked object. There are two ways to get there: the server re-parents a spawned object at run time with `ServerManager.SetParent`, or a prefab (or a scene) already contains a `NetworkObject` below another one. In both cases the child stays a full network object with its own object id, its own behaviours and its own owner, and the clients rebuild the same hierarchy.

## Re-parent at run time

```csharp
manager.ServerManager.SetParent(sword, player);
manager.ServerManager.SetParent(sword, null, worldPositionStays: true);
```

`SetParent(child, parent, worldPositionStays = true)` works like `Transform.SetParent`: with `worldPositionStays` on, the child keeps its place in the world; with it off, it keeps its local position, rotation and scale under the new parent. A `null` parent removes the parent. It returns `false` when the child is not spawned on this server, and `true` when the parent was already the same.

The parent must be a `NetworkObject` that is spawned on this server. To attach an object to a bone or a socket, put a nested `NetworkObject` on that bone in the prefab and use it as the parent (see [Nested objects](#nested-objects)).

`SetParent` throws:

| Exception | When |
|---|---|
| `ArgumentNullException` | `child` is `null` |
| `ArgumentException` | the parent is not spawned on this server, the parent is the child or lies below it, the parent is in another scene, the child is a scene object, or the child is a nested object |
| `InvalidOperationException` | the parent is not `null` and the child has a dynamic body |

Only the server changes parents. Calling `transform.SetParent` yourself on a spawned object is not replicated, and the next transform update brings local values that no longer match.

### What the clients see

The change reaches every observer of the child with a reliable message, after the messages sent before it. A client re-parents its own instance and keeps the world pose, and the child's `NetworkTransform` components then send a settle with the new local values, so clients do not interpolate between the old parent's space and the new one.

A child is only visible to peers that observe its parent, and this holds for its owner too. When a peer stops observing the parent, it receives a despawn of the parent's children first, leaves first; when a peer starts observing the parent, it receives the parent's spawn first and the children after it. If re-parenting moves a child under a parent that a peer does not observe, that peer receives a despawn of the child.

A client that predicts the child stops predicting it at the tick of the change and starts again from the first reconcile state at or after that tick, as after [moving the object to another scene instance](scenes.md#move-an-object-to-another-instance).

### Despawn and scenes

Despawning a parent despawns its whole subtree first, leaves first, as `Destroy` does for a hierarchy. Each child is destroyed or returned to its [pool](spawning.md#built-in-pool), and a pooled child is detached from the parent before it goes back.

`MoveToScene` on a parent moves the whole tree, and every child is moved as well. `MoveToScene` on an object that has a parent throws `ArgumentException`; remove the parent first.

## Nested objects

A `NetworkObject` that sits below another `NetworkObject` in the same prefab is a nested object. Its parent is the closest `NetworkObject` above it. Each nested object has its own object id, owner and behaviours; the 256-behaviour limit and the behaviour indexes count the behaviours of each `NetworkObject` on its own.

### Spawn

`Spawn(root, owner)` spawns the root and then every nested object whose `GameObject` is active, parents before children, all with the same owner and in the same call:

```csharp
NetworkObject tank = Instantiate(tankPrefab, position, rotation);
manager.ServerManager.Spawn(tank, peerId);
```

A client creates the whole prefab once, disables every nested object of the new instance, and enables each one when its spawn arrives.

A nested object that is inactive when the root spawns stays unspawned. Spawn it later with `Spawn(turret, owner)` once its parent is spawned; that call activates it. Calling `Spawn` on a nested object whose parent is not spawned throws `ArgumentException`.

### Despawn

`Despawn` on a nested object whose parent is still spawned despawns the nested object's own subtree, then deactivates its `GameObject` instead of destroying it, so the instance keeps the shape of the prefab. A later `Spawn` brings it back with a new object id. Clients do the same.

Despawning the root despawns every nested object first and then the root; the nested objects are not deactivated, destroyed or pooled on their own. Destroying a nested object directly despawns it. A root that is missing one of its nested objects is destroyed at despawn instead of going back to its pool, and a root taken from a pool gets back the nested objects that an earlier despawn deactivated.

### Hierarchy rules

A nested object cannot be re-parented: `SetParent` with a nested object as the child throws `ArgumentException`, so an instance always has the shape of its prefab. A nested object can be the parent of other objects, which is how an object is attached to a bone.

The prefab fingerprint covers the whole tree, so a client whose prefab has different nested objects fails at the root's spawn with `PrefabMismatch` (`IncompatiblePrefab`). A prefab without nested objects keeps the fingerprint it had before nesting was supported.

### Nested scene objects

Scene objects can be nested too. Every `NetworkObject` in the scene keeps its own scene object id, and the server spawns parents before children. A client checks that the scene object it finds lies under its parent's instance, and stops with `ObjectMismatch` (`InvalidSpawn`) if it does not. A prefab with nested objects placed in a scene becomes such a tree of scene objects.

## Physics

The Rigidbody backend follows Unity: a child's colliders without their own `Rigidbody` belong to the parent's body. A child with its own dynamic body cannot be attached (`SetParent` throws), and a nested object with a dynamic `Rigidbody` simulates on its own. With [Rapier](../rapier/overview.md), a child's colliders are not merged into the parent's body.

## Console server

`StandaloneEntity` has `Parent` and `SetParent(parent, worldPositionStays = true)`, like a `Transform`. With a parent, `Position` and `Rotation` stay world values and `LocalPosition`, `LocalRotation` hold the pose relative to the parent. Calling `SetParent` on the entity directly is not replicated; use `ServerManager.SetParent`. A factory builds nested entities with `AddNested(child)` before the root is spawned, and `Nested` lists them in order. See [console server](../console-server/runtime.md).
