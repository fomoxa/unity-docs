# Deployment

This page lists what a server host and its network need. Hosting, matchmaking and relay services are not part of the package.

<figure><img src="../.gitbook/assets/diagrams/deploy-topology.svg" alt="A desktop client with UdpNetworkTransport reaches the server host over UDP on port 7777, which must be open for inbound traffic and is entry 0 of a MultiNetworkTransport, on the port passed to StartConnection. A browser client loads its page over HTTPS and connects with wss:// to a reverse proxy that terminates TLS, and the proxy forwards ws:// to entry 1 of the server, port 8080 with Path /play. Clients reach the server over IPv4 or IPv6, Allowed Origins lists the origins that serve the page, and server and clients must be built from the same models, prefabs and scenes."><figcaption><p>One server for desktop and browser clients, with the pieces this page covers.</p></figcaption></figure>

## Ports and protocols

| Transport | Protocol to open | Port |
|---|---|---|
| UDP | UDP inbound | The port passed to `StartConnection` |
| TCP | TCP inbound | The port passed to `StartConnection` |
| WebSocket | TCP inbound | The port passed to `StartConnection`, or the proxy's port |
| Multiple | Each entry's protocol | The first entry on the port passed to `StartConnection`, the others on their configured ports |

Servers accept IPv4 and IPv6 on the same port. Many firewalls and cloud networks have separate rules for the two, so open the port in both when clients use IPv6. Give clients a host name instead of an IP address, with an IPv6 address in DNS only when the server can be reached over IPv6; [IPv4 and IPv6](../connections/transports/README.md#ipv4-and-ipv6) explains which address a client uses.

## Browser clients

A page served over HTTPS can only open `wss://` connections, so run a reverse proxy that terminates TLS and forwards WebSocket upgrades to the server's `ws://` port. The server's WebSocket Path must match the path the proxy forwards to. Set Allowed Origins on the `WebSocketNetworkTransport` to the origins that serve your game. [WebSocket](../connections/transports/websocket.md) describes these settings.

Desktop and mobile clients can use the same proxy with `wss://`, or TLS over TCP through a proxy that forwards TCP. The client checks the proxy's certificate against Mozilla's roots, so a certificate from a public authority works as it is. [Client TLS](../connections/transports/tls.md) covers private authorities.

## Versions

The handshake compares the models of the client and the server and refuses the connection with `SchemaConflict` when they differ, unless the only difference is fields added at the end of a model; [state](../synchronization/state.md#changing-the-fields) lists the changes that keep older builds connected. Prefabs and scene objects must match as well, or clients stop with `PrefabMismatch` when objects spawn. When you release a new version, update the server and the clients together, or run the old and the new server side by side on different ports.

## Timeouts

| Setting | Default | Effect |
|---|---|---|
| Handshake Timeout Seconds | 5 | A client that does not finish the handshake in time fails and retries |
| Heartbeat Interval Seconds | 5 | Silence after which a connection sends a probe |
| Heartbeat Timeout Seconds | 15 | Time a probe may go unanswered before the connection stops |

With the defaults, the server removes a client that vanished without closing about 20 seconds after its last message, and despawns its objects. Lower values free resources sooner, but they also disconnect players on poor networks sooner.

## Server load

The server's work grows with the number of objects, observers and peers. You can lower it with an [observer rule](../objects/observers.md), small state models and a tick rate no higher than the game needs, as [performance](../advanced/performance.md) explains in more detail.

To build the server itself, see [dedicated server](dedicated-server.md). The [transports overview](../connections/transports/README.md) compares the transports whose ports you open.
