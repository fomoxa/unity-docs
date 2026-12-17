# Lag compensation

A client sees other players where they were a little while ago: their data needs time to arrive, and the client shows them [Interpolation Ticks](../synchronization/transform.md#client-behavior) behind on top of that. When the player fires at what is on the screen, the server checks the shot against the world as it is now, and the target has moved on. Lag compensation lets the server put the targets back where that client saw them, run the hit test, and put them back.

The package keeps the history and moves the targets. You send the moment the player saw, call `ServerManager.Rewind` on the server, and query physics inside the callback with the API of your physics backend.

## Choose the objects

Turn on Lag Compensated on the `NetworkObject` of every object a shot can hit. The server then records the pose of its targets at the end of every tick:

- Without anything else, the targets are the object's [bodies](physics-body.md). This needs a [physics component](overview.md) on the `NetworkManager` (`RigidbodyPhysics` or Rapier), and the queries go through that backend.
- With a `NetworkHitboxes` component on the same GameObject, the targets are the transforms in its Hitboxes list instead, for example the bones that carry the colliders of a character. Hitboxes do not need a physics component of Fomoxa; the queries go through Unity's physics.

Objects without Lag Compensated have no history, and `NetworkHitboxes` on such an object does nothing.

The history covers Lag Compensation History Seconds on the `NetworkManager` (1 second by default). It should cover the highest round trip you accept plus the interpolation delay; a client that reports an older moment gets the oldest pose kept.

## Send the moment the client saw

`TimeManager.ViewTick` is the client's estimate of the server tick that its newest data carries, with a fraction. Read it when the player fires and send it with the shot, for example as a parameter of a server RPC. On the server, rewind for the peer that fired and cast the ray inside the callback:

```csharp
using Fomoxa.Networking;
using Fomoxa.Unity;
using UnityEngine;

public sealed partial class Shooter : NetworkBehaviour
{
    [SerializeField] private float range = 100f;

    public void Fire()
    {
        SendShootServerRpc(NetworkManager.TimeManager.ViewTick, transform.position, transform.forward);
    }

    [ServerRpc]
    private void Shoot(ulong peerId, double viewTick, Vector3 origin, Vector3 direction)
    {
        NetworkManager.ServerManager.Rewind(peerId, viewTick, () =>
        {
            if (Physics.Raycast(origin, direction, out RaycastHit hit, range))
            {
                Debug.Log($"peer {peerId} hit {hit.collider.name}");
            }
        });
    }
}
```

A real game checks `origin` against the shooter's own position before it trusts it, as [errors](../concepts/error-handling.md#validate-client-data-in-server-handlers) describes, and `Rewind` already limits how far back `viewTick` reaches.

For each object, the server subtracts the Interpolation Ticks of the object's first `NetworkTransform` from the view tick, because the client draws remote objects that far behind `ViewTick`. With the same Interpolation Ticks on both sides, the rewound pose is the pose the client drew, between two ticks if the view tick has a fraction.

## What Rewind does

`ServerManager.Rewind(peerId, viewTick, callback)`:

- moves the targets of every lag-compensated object that the peer observes, except the objects that peer owns, because the owner sees its own objects where it predicts or moves them;
- leaves an object spawned after that moment where it is, and uses the newest pose for a moment later than the current tick;
- calls `callback`, then puts every target back, also when the callback throws; the exception then continues to the caller;
- calls `callback` without moving anything when the peer is the host's own client, which sees the server's world as it is.

It throws `InvalidOperationException` when the server is not started (and so on a client) and when it is called again from inside a callback, `ArgumentNullException` for a `null` callback, and `ArgumentOutOfRangeException` for a view tick that is not a finite number.

Rewinding never changes the simulation. Velocities, sleep and contacts stay as they were, and the next tick runs as if nothing had happened.

## Queries per target type

| Targets | How they move | Query with |
|---|---|---|
| Bodies, `RigidbodyPhysics` | `Rigidbody.position` and `rotation`, restored afterwards with the body's sleep | `Physics.Raycast` and the other Unity queries, or the world's `Raycast`, `ShapeCast`, `Overlap` |
| Bodies, Rapier | A pose used only by queries; the simulation does not see it | The world's `Raycast`, `ShapeCast`, `Overlap` ([queries](queries.md)) |
| Hitboxes | `Transform.SetPositionAndRotation`, then `Physics.SyncTransforms` and `Physics2D.SyncTransforms` | `Physics.Raycast` and the other Unity queries |

A custom physics backend takes part by implementing `SetQueryPose` and `ClearQueryPose` of `IPhysicsWorld` and `IPhysicsWorld2D` ([physics reference](../reference/physics.md)).

## Console server

On a console server, turn on `LagCompensated` in the `PrefabOptions` of the prefab, or on its `NetworkObject` before `Spawn`; the targets are the object's bodies, [child bodies](../console-server/physics.md#several-bodies) included. `ServerManager.Rewind` works the same way, and the queries go through the physics world of the object's scene.

## Limitations

- The rewind is only as good as the view tick the client sends. A client can send an older moment on purpose; the history length limits how far back that reaches.
- Contacts and contact points are not rewound.
- An object with several `NetworkTransform` components uses the Interpolation Ticks of the first one.
- Moving a hitbox transform under a `Rigidbody` can make Unity recompute that body's mass properties.
