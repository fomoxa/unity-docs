# Client

`ClientManager`, which you reach through `NetworkManager.ClientManager`, connects to a server and keeps the connection alive, reconnecting when it drops. It also holds the objects the server has spawned on this client.

## Connect and disconnect

```csharp
manager.ClientManager.StartConnection("game.example.com", 7777);

manager.ClientManager.StopConnection();
```

`StartConnection(address, port)` accepts a host name or an IP address. Host names are resolved without blocking the main thread, and [IPv4 addresses are tried first](transports/README.md#ipv4-and-ipv6). With a WebSocket transport the address may also be a `ws://` URL, as described in [WebSocket](transports/websocket.md). Calling `StartConnection` on a running client throws `the client is already running`.

On an [encrypted UDP](transports/encrypted-udp.md) transport, the client connects with the grant your login service issued, through `StartConnection(address, port, grant)`. `StartConnection(address, port)` then throws `InvalidOperationException`, and a grant on a transport that does not encrypt throws `ArgumentException`.

If the same `NetworkManager` is running a server, `StartConnection` ignores the address and port and connects through the in-process connection instead. This is [host mode](host-mode.md).

`StopConnection()` sends a leave message to the server, closes the connection, despawns every object on the client and cancels any pending reconnect. The client is `Stopped` when the call returns, and you can connect again at once. Over TCP and WebSocket, the old socket stays open for up to two seconds while the server closes its side.

## Connection states

After the handshake, the client is `Authenticating` until the server lets it in, which happens at once when the server has no [authenticator](authentication.md).

`State` is a `ConnectionState`, one of `Stopped`, `Starting`, `Authenticating` and `Started`, and `OnClientConnectionState` reports each change with a `ConnectionStateArgs`:

| Field | Meaning |
|---|---|
| `State` | The new state |
| `Reason` | Why the connection stopped; `None` in the other states |
| `Failure` | The handshake failure when `Reason` is `HandshakeFailed` |
| `DiscardedMessages` | Messages still queued that were dropped when the connection stopped |
| `WillRetry` | True when the client will start again after the reconnect interval, or at once after a [transfer](transfer.md) |

```csharp
manager.ClientManager.OnClientConnectionState += args =>
{
    if (args.State == ConnectionState.Stopped && !args.WillRetry)
    {
        Debug.Log($"disconnected for good: {args.Reason} {args.Failure}");
    }
};
```

## Reconnection

When the connection stops, the client decides whether to start again:

```mermaid
flowchart TD
    stop["Connection stopped"] --> reason{"Is the reason one<br/>that ends it for good?"}
    reason -- yes --> done["Stays Stopped<br/>WillRetry = false"]
    reason -- no --> left{"Retries left?<br/>Max Reconnect Retries"}
    left -- no --> done
    left -- yes --> wait["Waits Reconnect Interval Seconds<br/>WillRetry = true"]
    wait --> start["Starting again"]
    start -- handshake succeeds,<br/>server accepts --> started["Started<br/>retry count back to 0"]
```

After a connection fails or drops, the client starts again after Reconnect Interval Seconds (0.5 by default), up to Max Reconnect Retries times (by default -1, which means without limit). The retry count resets whenever a connection reaches `Started`.

Some stop reasons end the connection for good. The client does not retry after `LocalStop`, which means your code called `StopConnection`, or after `HandlerException`, which means a message handler on the client threw. It also stays stopped after `PrefabMismatch` or `ObjectMismatch`, when it could not apply an object message, after `PhysicsBackendMismatch`, when the server uses another physics backend, after `InvalidFragment`, when the server sent fragments that do not fit together, after `ServerClosed`, when the server closed the connection on purpose and said why in `CloseReason`, after `UnauthenticatedMessage`, when the server broke the rules of [authentication](authentication.md#messages-outside-the-authentication), after `TlsRejected`, when the client refused the server's TLS certificate or the server ended the TLS handshake with an alert (see [client TLS](transports/tls.md)), and after `HandshakeFailed` with any failure other than `Timeout`. A host's in-process client never retries. [Errors](../concepts/error-handling.md) explains why each of these failures ends the connection.

Every reconnect is a new connection. The client despawns all objects when the connection stops, before it reports `Stopped`, and the server spawns them again once the new connection has started.

A client that the server moves to another server with `ServerManager.Transfer` stops with `Transferred` and connects to the new server at once. Its retries then go to the new address. When the transfer does not carry the grant that the client's transport needs, the client logs an error and stops with `Transferred` and `WillRetry` false. [Server transfer](transfer.md) describes the whole sequence.

On an encrypted transport, every retry reuses the grant of the last `StartConnection` or transfer. After the grant expires, the server ignores the client, so get a new grant and call `StartConnection` again.

## Objects and timing

| Member | Purpose |
|---|---|
| `Spawned` | Objects spawned on this client, by object id. The values are `INetworkEntity`; in Unity each one is a `NetworkObject`. |
| `Rtt` | Round-trip time to the server; 0 for a host's client |
| `IsReplaying` | True while the client replays input during reconciliation |
| `LocalPeerId` | The client's own peer id; 0 before the server accepts it |

`NetworkObject.IsOwner` tells whether this client owns an object. `ClientManager.LocalPeerId` is the peer id the server gave this client, the same value the server sees as the client's `peerId` and as `OwnerId` of its objects. It is 0 until the server accepts the client and again after the client stops; `OnLocalPeerAssigned` reports the new value. A transfer or a reconnection can give the client another peer id.

## Messages

`Send(messageId, payload)` and `SendToObject(...)` send messages that are not RPCs, and `Dispatcher` registers handlers for incoming ones, as shown in [raw messages](../messaging/messages.md).

## Errors

A message handler that throws, such as a client RPC, stops the client with `HandlerException` and raises `OnHandlerException`. When a handler on the server throws on one of this client's messages, the client sees something else: it stops with `ServerClosed` and a `CloseReason` of `HandlerException`, and `OnHandlerException` is raised on the server, not on the client. An object message the client cannot apply stops it with `PrefabMismatch` or `ObjectMismatch` and raises `OnObjectMismatch`. In both cases the package logs the problem itself when nothing subscribes, for a mismatch with the message `Fomoxa stopped the client: object mismatch ...`. A message that fails to decode only gets dropped and raises `OnReceiveDropped`. [Troubleshooting](../getting-started/troubleshooting.md#client-connects-then-stops-with-prefabmismatch-or-objectmismatch) explains what each mismatch kind means.

The [ClientManager reference](../reference/client-manager.md) lists every member, [lifecycle](../concepts/lifecycle.md) gives the order of client events, and [transports](transports/README.md) describes what the client connects through.
