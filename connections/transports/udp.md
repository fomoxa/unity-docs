# UDP

`UdpNetworkTransport` sends Fomoxa frames as UDP datagrams, using the UDP transport of Fomoxa.Net. It is the default transport, which a `NetworkManager` adds to itself when none is assigned.

## Basic usage

Add `UdpNetworkTransport` to the GameObject of the `NetworkManager` and assign it to the Transport field. The component has no settings of its own.

```csharp
manager.ServerManager.StartConnection(7777);
manager.ClientManager.StartConnection("203.0.113.10", 7777);
```

## Behavior

| | |
|---|---|
| Connection model | UDP has no connection. The client's transport is ready at once, and the Fomoxa handshake establishes the session. |
| Reliability | None at the transport. The package resends `ReliableOrdered` messages; `Unreliable` messages can be lost. |
| Ordering | None at the transport. The package orders `ReliableOrdered` messages. |
| Frame budget | 1200 bytes. A flush packs messages into bundles up to that size. A larger `ReliableOrdered` message is split into fragments of that size, up to 1 MiB in all. A larger `Unreliable` message is sent alone, up to one datagram (a frame of 65499 bytes). See [message size](../../messaging/channels.md#message-size). |
| Session identifier | Every datagram starts with an 8-byte identifier that the server assigns, so a datagram is 8 bytes longer than its frame. A client keeps its session when its source address changes, for example when a phone moves from wifi to mobile data. The identifier is not encrypted and does not authenticate the client; [encrypted UDP](encrypted-udp.md) encrypts and authenticates every datagram. |
| Addressing | A host name or an IP address, and a port. The client uses the first resolved address that has a route, [IPv4 first](README.md#ipv4-and-ipv6). |
| Server | Binds the port on all IPv4 and IPv6 interfaces. Port 0 picks a free port. |
| Peer limit | 1024 IPv4 and 1024 IPv6 source addresses per server, counting clients that are still in the handshake. Datagrams from a new address are dropped while the table of its kind is full, and an address leaves it when its connection closes. |
| Receive queue | 64 datagrams per peer between two receives of the server. When a 65th arrives, the oldest one is dropped. |
| Blocking | Never blocks. |

## Lifecycle

The client's state is `Starting` while it resolves the address and runs the handshake, and becomes `Started` when the handshake succeeds. Because UDP has no connection step, a server that does not answer is only noticed through the handshake timeout (Handshake Timeout Seconds, 5 by default), after which the client retries. An address without a route stops the client at once with `TransportError`, and it retries as well. On the server, a client that disappears is noticed through the heartbeat timeout, while a client that stops normally sends a leave message first.

## Platform limitations

UDP is not available in WebGL builds. Creating the factory in a browser throws `UdpNetworkTransport cannot run in a browser; assign a WebSocketNetworkTransport or a MultiNetworkTransport to the NetworkManager for WebGL builds`. The server's UDP port must be open in the firewall, for IPv6 as well when clients use it.

The [transports overview](README.md) compares UDP with the other transports, and [channels and reliability](../../messaging/channels.md) explains how the package adds reliability on top of it.
