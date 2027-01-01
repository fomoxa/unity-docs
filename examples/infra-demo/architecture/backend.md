# Backend

Top of this document: [documentation home](../README.md) · Previous: [overview.md](overview.md) · Next: [database-and-matchmaking.md](database-and-matchmaking.md)

The backend (`MyGame.Backend/MyGame.Backend/`) is the only server a client talks to for everything except the game itself. It accepts fRPC connections, authenticates players, applies the account and lobby rules, talks to the database and the directory, and receives reports from game servers. The same lobby code also runs inside the mock cluster, so the client behaves the same against both.

## File map

| File | What it does |
|---|---|
| `Program.cs` | reads settings, starts the backend, waits for Ctrl+C or SIGTERM |
| `BackendSettings.cs` | configuration from `appsettings.json` and `Fomoxa__...` environment variables |
| `Backend.cs` | starts the three fRPC listeners (players TCP and WebSocket, pods TCP) and the metrics endpoint, and prepares the database |
| `Services.cs` | the service interfaces: `Accounts`, `Players`, `Lobby`, `Pods`, `PodGate` ([RPC interface](rpc-api.md)) |
| `Players.cs` | the implementation of `Lobby`: joining a room, and the calls it hands to `LobbyCore` |
| `Pods.cs` | `Pods.Login` and the `PodGate` calls that game servers make |
| `DirectoryLink.cs` | the client connection to the directory, used to request tickets |
| `Data/SqlStore.cs`, `Data/schema.sql` | accounts, friends, presence and scores as SQL, and the tables |
| `Data/Matchmaking.cs` | the queue, the rooms and the transaction that pairs two players |
| `Data/Database.cs` | the connection pool, and repeating work that the database refused for a moment |
| `Data/Upkeep.cs` | deletes expired rows and counts players and rooms for the metrics |
| `Accounts/AccountService.cs` | registration, password check, recovery codes, change password |
| `Accounts/AccountDesk.cs` | the `Accounts` service, and the check of the login ticket when a connection opens |
| `Accounts/LoginTickets.cs` | signs and reads login tickets |
| `Accounts/Revocations.cs` | the revoked tickets, loaded from the database every 5 seconds |
| `Accounts/LobbyCore.cs` | profile, friends, invitations, scoreboard, shared by the real backend and the mock cluster |
| `Accounts/IGameStore.cs` | what the account and lobby code needs from storage. `SqlStore` implements it here, and `MemoryStore` in the mock cluster |
| `Accounts/Metrics.cs` | Prometheus text output without an external library |
| `Models/*.cs` | the network messages ([listed here](rpc-api.md#messages)) |
| `Generated/` | code produced by `fomoxac`; do not edit by hand |

## Login

Passwords go over a connection of their own, to the `Accounts` service:

| Method | Behaviour |
|---|---|
| `Register` | creates the account, stores a PBKDF2-SHA256 hash of the password (120,000 rounds, its own salt) and returns a recovery code once |
| `Login` | checks the password. Names are case-insensitive. Five wrong attempts in a row lock that name for 60 seconds |
| `Recover` | checks the recovery code, sets the new password and returns a new code. The old code stops working |
| `Guest` | needs only a name of 1 to 24 characters, which must not belong to an account. Guests with the same name are the same player to the backend |

Each of them answers with an `AccountSession`: the player name, a login ticket and, after `Register` and `Recover`, the recovery code. Only the hash of the recovery code is stored, so a lost code cannot be shown again.

### Login tickets

The client then opens its main connection with `Players.Login`, which carries the ticket. The ticket names the player, expires after 12 hours and is signed with a key that every backend has. Checking it needs no database, so a backend that starts can take back many players at once, and any backend can do it.

When the main connection drops, the client waits a random time that grows with each attempt and connects again with the same ticket. Nobody types a password, and a match that is running goes on, because the game server does not need the backend for it. Closing the game forgets the ticket.

Changing or recovering a password revokes every older ticket of the account, and `Accounts.Logout` revokes one ticket. The other backends learn about it within 5 seconds. A revoked ticket cannot open a new connection; a connection that is already open stays open.

The settings are `Fomoxa__Tickets__Key__File`, `Fomoxa__Tickets__AcceptedKey__File`, `Fomoxa__Tickets__Lifetime` and `Fomoxa__Tickets__RevocationInterval`. [Changing the signing key](../operations/03-tls-and-keys.md#the-ticket-key) shows how to replace the key without logging players out.

The session carries a principal, which is the lowercase player name. Every `Lobby` call reads it from `context.Session.Principal`.

## Accounts storage

An account is one row in the `accounts` table, and its name in lowercase is the primary key. Two registrations of the same name at the same moment therefore cannot both succeed. A password change updates the row only when nobody else has changed it in between.

`AccountService` and `LobbyCore` talk to an interface, `IGameStore`. The real backend always uses SQL. The mock cluster keeps the same data in memory, and writes it to a JSON file with `--data`. [Database and matchmaking](database-and-matchmaking.md) describes the tables.

## Joining a room

`Lobby.JoinRoom` does two things:

1. `Matchmaking.FindRoomAsync` decides the room. It answers at once when someone is already playing in the requested room and a seat is free, refuses at once when that room is full, and otherwise waits up to 15 seconds for a second player ([how pairing works](database-and-matchmaking.md#matchmaking)). Asking again within 5 seconds returns the same room, so a client that lost the answer can retry.
2. `DirectoryLink.Ticket` asks the directory for the connect token of that room, and the backend returns it as a `RoomTicket`. While the directory restarts, the backend asks again for up to 14 seconds.

`RoomTicket.RoomKey` names the room, because a client that asked for `auto` does not know it yet.

## What pods report

Game servers call `PodGate.ReportRoom` and `PodGate.ReportScores` about every 2 seconds on port 9602.

| Report | Used for |
|---|---|
| `ReportRoom(RoomKey, Players, Capacity)` | the room list (`ListRooms`), the choice of a room for `auto`, and the `rooms_reported` and `room_players` metrics |
| `ReportScores(Room, [Player, Steps])` | the room scoreboard, each player's best record and their match count |

The first report that names a player in a room counts one match for that player. Later reports update the steps, and save a new best when the steps exceed the stored one. A player who leaves the report and comes back later starts a new match.

## Online list, friends and invitations

`Lobby.Presence(Room)` marks the caller as online in a given room and returns everyone who is online, on any backend. Clients call it every few seconds, including during a match, because their backend connection stays open. A player not seen for 20 seconds counts as offline.

A friendship is two rows, one for each player. A request is stored as outgoing for one and incoming for the other, and `accept` turns both into a friendship. Two players who ask each other become friends at once. An invitation (`Lobby.Invite`) is allowed only between friends and stays in the recipient's `Social` result for 2 minutes, or until they dismiss it.

## Metrics

The backend serves Prometheus text on `Fomoxa__Metrics__Listen` (port 9610 in the cluster).

| Metric | Type | Meaning |
|---|---|---|
| `logins_total{mode,result}` | counter | logins with a password, registrations, recoveries and guests |
| `tickets_total{result}` | counter | connections opened with a login ticket |
| `database_up` | gauge | 1 when this backend reaches the database |
| `database_retries_total` | counter | database work that ran again |
| `joins_total{result}` | counter | rooms joined |
| `password_changes_total` | counter | password changes |
| `friend_requests_total` | counter | friend requests sent |
| `room_invites_total` | counter | invitations sent |
| `score_reports_total` | counter | score reports received from pods |
| `online_players` | gauge | players seen in the last 20 seconds, on all backends |
| `rooms_reported` | gauge | rooms the pods have reported, on all backends |
| `room_players` | gauge | players in those rooms |

The last three gauges are the same on every backend, so take the maximum of them, not the sum. Each metric is exported with the prefix `fomoxa_` (for example `fomoxa_logins_total`). See [monitoring](../operations/04-monitoring.md) for the dashboard and the alert rules built on them.

## Running it

| Way | Command |
|---|---|
| With the mock cluster (no Docker) | `./scripts/run-mock-cluster.sh` |
| The real backend against Postgres in docker compose | `./scripts/test-real-backend.sh` (see [testing](../testing.md)) |
| In the cluster | `kubectl apply -f deploy/k8s/backend.yaml` ([manifest walkthrough](../deploy/manifest-walkthrough.md)) |
