# Ownership

Every spawned object has an owner, which is either the peer id of one client or 0 when the server owns the object. The owner is the client the object belongs to, typically the player whose character it is. Ownership does not move authority to that client, as [authority](../concepts/authority.md) explains.

## What the owner gets

The owner may call the object's server RPCs, while other clients may only call those declared with `RequireOwnership = false`. If the object has an input model, the owner predicts it, and the server accepts input for the object only from the owner.

The owner also always observes the object, whatever the observer rule says, as long as it has loaded the object's network scene. With a [`DistanceRule`](observers.md#distancerule), the objects a peer owns are the points from which it observes everything else.

## Setting the owner

You give the owner when spawning:

```csharp
manager.ServerManager.Spawn(player, peerId);
```

To change it later, call `ChangeOwner` on the server:

```csharp
bool changed = manager.ServerManager.ChangeOwner(car, driverPeerId);
```

`ChangeOwner` returns false when this server did not spawn the object or when the new owner is not a connected peer in the `Started` state. Passing 0 gives the object to the server.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Server
    participant Old as Previous owner
    participant New as New owner
    participant Others as Other observers
    Code->>Server: ChangeOwner(car, driverPeerId)
    Server->>Others: owner change
    Server->>Old: owner change, or a despawn if the rule no longer lets it observe
    Server->>New: owner change, or a spawn if it did not observe the object yet
    Note over Server: drops the input buffered for the object<br/>OnOwnerChangedServer(previousOwnerId)
    Note over Old,Others: OnOwnerChangedClient(previousOwnerId)<br/>on each client that received the owner change
```

After a change, the server calls `OnOwnerChangedServer(previousOwnerId)` and every observing client calls `OnOwnerChangedClient(previousOwnerId)`. The new owner starts observing the object if it was not already, and a previous owner that no longer passes the observer rule stops observing it.

A change of owner also resets prediction. The server discards the input it buffered for the object, the previous owner stops predicting it, and the new owner starts predicting once the server has sent it the first state. A client that [takes ownership](#taking-ownership-from-a-client) itself starts predicting at once.

## Taking ownership from a client

A client can make itself the owner of an object without waiting for the server, for example when the player picks up a ball. Turn on Allow Take Ownership on the prefab's `NetworkObject`, then call `TakeOwnership` on the client:

```csharp
ball.TakeOwnership();
```

The client becomes the owner at once: `IsOwner` turns true and `OnOwnerChangedClient` runs. If the object has an input model, the client starts predicting it right away. Input that reaches the server before it accepts the request is dropped and raises `ServerManager.OnInputRejected`, and the client treats the first state it receives from the server as a correction.

The server checks Allow Take Ownership on its own instance, checks that the client observes the object, then calls `ServerManager.OwnershipRequestFilter`:

```csharp
manager.ServerManager.OwnershipRequestFilter = (peerId, networkObject) => !lockedObjects.Contains(networkObject);
```

When the server accepts, it changes the owner with `ChangeOwner`, and the other clients see an ordinary owner change. When it refuses, the client goes back to the owner the server knows, with another `OnOwnerChangedClient`, then raises `ClientManager.OnOwnershipRejected`. The server logs a warning for a request that breaks the rules; a filter that returns false logs nothing.

While a request waits for its answer, the client records owner changes from the server without showing them. When the last answer arrives, it shows the server's owner and calls `OnOwnerChangedClient` only if that owner differs from the one shown. On a host, `TakeOwnership` asks the server directly.

## Reading the owner

| Member | Where | Meaning |
|---|---|---|
| `NetworkObject.OwnerId` | Server and clients | The owner's peer id, 0 for the server |
| `NetworkObject.IsOwner` | Clients | True on the owner's client, including a host's client |
| `ClientManager.LocalPeerId` | Clients | The client's own peer id, to compare with `OwnerId`; 0 before the server accepts the client |

## When the owner disconnects

By default the server despawns every object owned by a peer that disconnects. To keep the object instead, turn off Despawn With Owner on the `NetworkObject` or set `DespawnWithOwner = false` from code. The object then becomes owned by the server, and `OnOwnerChangedServer` runs with the old owner as `previousOwnerId`.

```csharp
public override void OnOwnerChangedServer(ulong previousOwnerId)
{
    if (NetworkObject.OwnerId == 0)
    {
        Debug.Log($"{name} lost its owner {previousOwnerId} and stays in the world");
    }
}
```

Ownership is a property of the [NetworkObject](network-object.md), and the [RPC](../messaging/rpc.md) and [input](../prediction/input.md) guides describe the ownership checks in more detail.
