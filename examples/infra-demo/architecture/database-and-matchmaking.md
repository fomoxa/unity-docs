# Database and matchmaking

Top of this document: [documentation home](../README.md) · Previous: [backend.md](backend.md) · Next: [game-server.md](game-server.md)

The backend keeps its data in one SQL database and talks to it directly. The normal setup uses one Postgres. With `HA=1` the same SQL runs on [three YugabyteDB nodes](../deploy/high-availability.md), which speak the same protocol as Postgres.

The code is in `MyGame.Backend/MyGame.Backend/Data/`. The backend needs a database to work. To run the game without one, use the [mock cluster](../getting-started/quickstart-mock-cluster.md).

## Tables

The backend creates its tables when it starts, from `Data/schema.sql`. Starting again, or starting three backends at once, changes nothing.

| Table | One row for each | Expires after |
|---|---|---|
| `accounts` | account, with the password and recovery hashes and the records | never |
| `friendships` | player and friend, or open request | never |
| `wrong_answers` | name with failed attempts | 60 seconds |
| `revoked_tickets` | login ticket that was logged out | the life of the ticket |
| `invites` | invitation to a room | 2 minutes |
| `online_players` | player who is online | 20 seconds |
| `scores` | player in a room | 15 seconds |
| `rooms` | room a pod reported | 10 seconds |
| `match_seekers` | player who is searching | 3 seconds while searching, 5 seconds after a match |

Rows with an expiry time are compared with the clock of the database, so the clocks of the backends do not matter. Every query skips expired rows, and each backend deletes them once a minute.

To look at a table in the cluster:

```bash
kubectl exec -n fomoxa deploy/postgres -- psql -U postgres -d fomoxa -c "select name, best_steps, matches from accounts"
```

## Matchmaking

Any backend can pair any two players. There is no backend with a special role, and nothing is lost when one stops.

`Lobby.JoinRoom` puts the player into `match_seekers` and then asks every 0.3 to 0.7 seconds, for up to 15 seconds. Each time, one transaction does this:

1. Renew the player's own row. If another backend has already put a room into it, return that room.
2. Find the player who has waited longest for the same room, and lock that row. Rows that another backend has locked are skipped, so backends do not wait for each other.
3. For `auto`, take the room with the fewest players that has two free seats, and hold the seats for 15 seconds while the players arrive.
4. Write the room into both rows and commit.

The player is the primary key of `match_seekers`, so nobody can be in two matches.

| The player asks for | Result |
|---|---|
| `auto` | waits for any other player who asked for `auto` |
| a room where someone is playing, with a free seat | goes in at once |
| a room that is full | refused at once |
| an empty room | waits for a second player who asks for the same room |

With three backends and 300 players who searched at the same moment, every player got a match and half of them waited less than 0.4 seconds. That was one machine, with everything on it.

## When the database refuses or disappears

Postgres and YugabyteDB can refuse a transaction for a moment, for example when two of them touch the same row. The connection can also drop before the answer to a commit arrives, and then the backend cannot know whether the work was done.

`Database.cs` handles both in the same way: it runs the work again, with growing pauses, for up to 8 seconds. That is safe because every statement is written so that a second run changes nothing more. There are two exceptions. A wrong password can count twice. And when the database is away for more than about a minute while a match is running, that match can count twice in the record of its players.

After 8 seconds the call fails with `UNAVAILABLE` and the client can try again. The metric `database_retries_total` shows how often work ran again.

## Settings

| Setting | Meaning |
|---|---|
| `Fomoxa__Database__Connection` | [Npgsql connection string](https://www.npgsql.org/doc/connection-string-parameters.html). Name several nodes in `Host`, separated by commas |
| `Fomoxa__Database__Password__File` or `Fomoxa__Database__Password__Env` | reads the password from a file or from an environment variable |

Each backend opens at most 20 connections. Add `Maximum Pool Size` to the connection string to change that, and keep the sum over all backends below `max_connections` of the database.

## Changing the tables

`schema.sql` only creates what is missing (`create table if not exists`). It does not change a table that exists. To change one:

1. Edit `schema.sql` and the SQL that uses the table. Keep to SQL that both Postgres and YugabyteDB accept.
2. Delete the data of your test database: `docker compose -f deploy/compose.yaml down -v`, or remove the volume claim in the cluster.
3. Run `./scripts/test-real-backend.sh`. For YugabyteDB, run `./scripts/test-ha.sh` too.

A system with real accounts needs migrations instead of step 2. The demo has none.
