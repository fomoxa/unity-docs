# Architecture overview

Top of this document: [documentation home](../README.md) · Next: [backend.md](backend.md)

This section explains how the pieces fit together and where each one lives in the repository. Read it before changing code. The other pages cover one component each: [backend](backend.md), [database and matchmaking](database-and-matchmaking.md), [game server](game-server.md), [Unity client](client-code.md), [RPC interface](rpc-api.md) and [development guide](development.md).

## Components

| Component | Where | Language | Job |
|---|---|---|---|
| Unity client | `MyGame/` | C# (Unity 6) | login, lobby, the match, the UI |
| Backend | `MyGame.Backend/` | C# (.NET 10) | the only server clients talk to for accounts, rooms, friends and scores |
| Directory | `gateway/` (built from the Rust source) | Rust | registry of game server pods, hands out tickets, tracks drains |
| Gateway | `gateway/` | Rust | UDP entry point that forwards encrypted game traffic to the right pod |
| Game server (pod) | `MyGame/Server~/` | C# (.NET 10) | runs one room, simulates movement and jumping |
| Postgres | `deploy/k8s/postgres.yaml` | | accounts, lobby and matchmaking of the backend. [Three YugabyteDB nodes](../deploy/high-availability.md) can take its place |
| TLS proxy | `deploy/k8s/tls-proxy.yaml` | nginx | terminates TLS in front of the backend ([details](../deploy/traffic-and-tls.md)) |
| Agones | installed with Helm | Go | game server lifecycle: `Ready`, `Allocated`, `Shutdown` |
| Mock cluster | `tools/MockCluster/` | C# (.NET 10) | stands in for directory, backend and pods on one machine |

## Ports

| Port | Protocol | Who listens | Who connects |
|---|---|---|---|
| 9600 | TCP, fRPC | backend | clients (plain) and the TLS proxy |
| 9601 | WebSocket, fRPC | backend | browser clients |
| 9643 | TCP, TLS | TLS proxy | clients |
| 7777 | UDP | gateway | clients (game traffic) |
| 7778 | UDP | each game server pod | the gateway |
| 9602 | TCP, fRPC | backend, cluster internal | game server pods |
| 9500 | TCP, fRPC | directory | backend, gateway, pods |
| 9501 | TCP, fRPC | directory | admin tools |
| 5432 | TCP, SQL | Postgres, cluster internal | backend |
| 9610, 9611 | HTTP | backend, pods | Prometheus (`/metrics`) |

A client only ever reaches TCP 9600 or 9643 and UDP 7777. Everything else stays inside the cluster.

## From login to playing

```mermaid
sequenceDiagram
    participant C as Unity client
    participant B as Backend
    participant S as Postgres
    participant D as Directory
    participant G as Gateway
    participant P as Game server pod
    C->>B: Accounts.Login
    B->>S: check the password
    B-->>C: AccountSession (login ticket)
    C->>B: Players.Login (login ticket, on a new connection)
    B-->>C: PlayerWelcome
    C->>B: Lobby.JoinRoom (RoomKey, Version)
    B->>S: pair two players in one transaction
    B->>D: ask for a connect token for the room
    D-->>B: address, port, token
    B-->>C: RoomTicket
    C->>G: UDP with the connect token
    G->>P: forward to the pod that holds the room
    P-->>C: spawn the player, simulation starts
    P->>B: ReportRoom and ReportScores (every 1 to 2 s)
```

In words:

1. The client opens a first connection to the backend and logs in with the password. The backend checks it against the database and answers with a signed login ticket.
2. The client opens its main connection with that ticket. The backend checks the signature in memory, without asking the database. If this connection drops later, the client comes back with the same ticket ([login tickets](backend.md#login-tickets)).
3. The client asks to join a room. For `auto` the backend pairs two waiting players and gives them the room with the fewest players. For a named room such as `arena:1` the player goes in at once if someone is already playing there, and otherwise waits for a second player.
4. The backend asks the directory for a connect token for the pod that holds the room.
5. The client sends UDP packets with the token to the gateway. The gateway forwards them to that pod. All game traffic is encrypted with keys derived from the token.
6. The pod reports player counts and scores to the backend over port 9602, which feeds the room list, the scoreboard and the records.

## Who is trusted with what

Every connection between components authenticates with a key from `deploy/secrets` ([list](../reference.md#3-secrets)). Each key opens only one door.

| Key | Used between | Purpose |
|---|---|---|
| `directory/root` | the directory itself | its root key; 64 hex characters |
| `directory/backend` | backend and directory | the backend asks the directory for tickets |
| `directory/gateway` | gateway and directory | the gateway asks the directory where to forward |
| `directory/pod` | game server and directory | the pod registers and claims a room |
| `directory/admin` | admin tools and directory | directory administration (`Drain`, `ReadPods`) |
| `backend-pod` | game server and backend | `ReportRoom` and `ReportScores` on port 9602 |
| `ticket` | every backend | signs and checks the login tickets |
| `database/password` | backend and database | the SQL connection |

A game server pod holds only `pod` and `backend-pod`. If a pod were compromised, it could not issue tickets or read accounts.

## What is stored where

Everything that must survive, or that two backends must agree on, is in the database. The [tables](database-and-matchmaking.md#tables) have the details.

| Data | Lifetime |
|---|---|
| Accounts, password and recovery hashes, records, friends | permanent |
| Who is online | 20 seconds without a ping |
| Player counts of the rooms | 10 seconds without a report |
| Scoreboards | 15 seconds without a report |
| Invitations | 2 minutes |
| Failed password attempts | 60 seconds |
| Players searching for a match | 3 seconds without a sign of life |
| Revoked login tickets | until the ticket would have expired |

The backend keeps only copies in memory, so you can restart it or run several. The directory is different: it keeps the list of rooms and pods in memory and learns it again from the pods after a restart ([settle time](../deploy/high-availability.md#the-directory)).
