# Transports overview

A transport moves bytes between a client and a server. The package's protocol, reliability and objects work the same on every transport, so a game chooses its transport by adding a component to the `NetworkManager`, without changing its code.

| Component | Protocol | Server | Client | Browser (WebGL) client |
|---|---|---|---|---|
| [`UdpNetworkTransport`](udp.md) | UDP datagrams | Yes | Yes | No |
| [`EncryptedUdpNetworkTransport`](encrypted-udp.md) | UDP datagrams encrypted with ChaCha20-Poly1305 | Yes | Yes, with a grant from your login service | No |
| [`EncryptedWebSocketNetworkTransport`](encrypted-websocket.md) | Encrypted UDP datagrams as WebSocket messages, through `fomoxa-gateway` | No; the pod runs encrypted UDP behind the gateway | Yes, with a grant | Yes |
| [`TcpNetworkTransport`](tcp.md) | TCP stream | Yes | Yes | No |
| [`WebSocketNetworkTransport`](websocket.md) | WebSocket (RFC 6455) over TCP | Yes | Yes | Yes |
| [`MultiNetworkTransport`](multi-transport.md) | Several of the above on one server | Yes | Yes, through its first transport | Yes, through its WebSocket entry |
| [`SteamNetworkTransport`](steam.md) | Steam networking, through Valve's relay when needed; in the `com.fomoxa.networking.steam` package | Only in a game running with the Steam client, usually in host mode | Yes, by the host's SteamID | No |

Whatever the transport, a host's own client always uses the in-process [loopback](loopback.md) connection. To test on a bad network, wrap any of these in [`SimulatedNetworkTransport`](simulated.md).

## Capabilities

| | UDP | TCP | WebSocket |
|---|---|---|---|
| Connection model | Connectionless; the Fomoxa handshake establishes the session | TCP connection, then handshake | TCP connection, HTTP upgrade, then handshake |
| Reliability of the transport | None | Reliable | Reliable |
| Ordering of the transport | None | Ordered | Ordered |
| Frame budget for bundles | 1200 bytes | Largest Fomoxa frame | Largest Fomoxa frame |
| Addressing | Host name or IP, and port | Host name or IP, and port | Host name, IP, or `ws://` or `wss://` URL, and port |
| Server listens on | All IPv4 and IPv6 interfaces | All IPv4 and IPv6 interfaces | All IPv4 and IPv6 interfaces |
| Encryption | None; [encrypted UDP](encrypted-udp.md) adds it | [Client TLS](tls.md) with Use Tls, through a proxy | [Client TLS](tls.md) for `wss://` URLs, through a proxy |

Encrypted UDP behaves like UDP, with a frame budget of 1175 bytes.

The package's own channels behave the same on every transport, with `ReliableOrdered` messages acknowledged and resent and `Unreliable` messages not. Over a reliable transport, unreliable messages are not lost in practice, but the package does not rely on that.

## Non-blocking operation

The package does not create threads. Instead it polls the transport each tick. A client resolves host names with `Dns.GetHostAddressesAsync` and checks the result on later ticks. TCP and WebSocket clients connect with non-blocking sockets, and listeners accept connections without blocking.

## IPv4 and IPv6

A server accepts IPv4 and IPv6 clients on the same port over UDP, encrypted UDP, TCP and WebSocket. When the machine cannot open an IPv6 socket, the server accepts IPv4 only and logs `Fomoxa: the server accepts IPv4 only, because opening the IPv6 socket failed (<error>)`.

A client that connects to a host name with both kinds of address tries IPv4 first:

- TCP and WebSocket clients try each address in turn until one connects.
- UDP and encrypted UDP clients use the first address that the operating system has a route to. The check sends no packet, so a client does not switch to IPv6 when a firewall on the way drops its IPv4 packets. If no address has a route, the client stops at once with `TransportError` and retries.

In a browser, the browser picks the address.

Give clients a host name instead of an IP address. An IPv4 address such as `203.0.113.10` cannot be reached from a network that only has IPv6, and the package does not translate it. For a host name with an IPv6 address, the client uses that address on such a network.

IPv6 was tested on Windows and Linux. macOS, Android, iOS and networks that translate IPv6 to IPv4 (NAT64) were not tested. In a [cluster](../../deploy/cluster.md), `fomoxa-gateway` and the backend listen on the addresses in their settings, and IPv6 was not tested there either.

## Choosing a transport

```mermaid
flowchart TD
    web{"Do you ship a WebGL build?"} -- no --> blocked{"Is UDP blocked where<br/>your players connect from?"}
    blocked -- no --> udp["UdpNetworkTransport"]
    blocked -- yes --> tcp["TcpNetworkTransport<br/>or WebSocketNetworkTransport"]
    web -- yes --> native{"Desktop or console<br/>builds as well?"}
    native -- no --> ws["WebSocketNetworkTransport"]
    native -- yes --> multi["MultiNetworkTransport<br/>with UDP and WebSocket entries"]
```

UDP has the lowest latency under packet loss, because a lost unreliable message does not hold back the ones after it, which makes it the choice for desktop and console games. TCP works where UDP is blocked, but a lost packet delays everything behind it. WebSocket is required for WebGL clients and also works where only HTTP ports are open. With `MultiNetworkTransport`, one server can accept desktop clients over UDP and browser clients over WebSocket at the same time.

## How a transport plugs in

`NetworkTransport` is an abstract `MonoBehaviour` with one method:

```csharp
public abstract ITransportFactory CreateFactory();
```

The `NetworkManager` calls it once in `Awake`. The returned `ITransportFactory`, in `Fomoxa.Networking.Transports`, creates listeners for the server and connectors for the client:

| Member | Meaning |
|---|---|
| `FrameBudget` | The largest frame the package should build for this transport |
| `CreateListener(ushort port, out ushort boundPort)` | Opens a listener and reports the port it bound |
| `CreateConnector(string address, ushort port)` | Starts a connection; the client polls it until it connects or fails |

A transport that needs a grant to connect, such as encrypted UDP, also implements `IConnectionTransportFactory`, which adds `RequiresConnection`, `CanUseConnection(connection)` and `CreateConnector(address, port, connection)`. [Custom transport](custom-transport.md) shows how to write your own.

The transport is used by the [client](../client.md) and the [server](../server.md), [lifecycle](../../concepts/lifecycle.md) gives the order of connection events, and [deployment](../../deploy/deployment.md) covers ports and firewalls on a real server.
