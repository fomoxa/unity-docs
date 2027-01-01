# 03.7 Test the matchmaking

Top of this document: [03-DEPLOY-KUBERNETES](README.md) · Previous: [06-verify-cluster.md](06-verify-cluster.md) · Next: [08-test-client-and-cleanup.md](08-test-client-and-cleanup.md)

## Step 12. Test the matchmaking

Goal: show that the backend pairs players, gives each pair a room of its own, and gives no room to a player who is alone. You do not need Unity for this, but you need the .NET 10 SDK ([01, Step 7](../getting-started/prepare-environment.md#step-7-install-the-net-10-sdk)).

```bash
./scripts/test-pairs.sh
```

The script opens real fRPC connections to `127.0.0.1:9600`, as a client does. Four guests log in and ask for `auto` at the same moment. Then a fifth guest asks for a room where nobody is and waits 15 seconds in vain. For a cluster on another machine, pass its address: `./scripts/test-pairs.sh 203.0.113.42:9600`.

Expected output:

```
[lobby] OK   4 players searching at once are all matched 
[lobby] OK   Every match has two players and a room of its own (2 rooms)
[lobby] wait for a match: median 0.54 s, 95% 0.57 s, longest 0.57 s
[lobby] OK   A player alone gets no room 
[lobby] ALL PASSED
```

See what the backend did:

```bash
kubectl logs deploy/backend -n fomoxa --tail=20 | grep -E "Match|Lobby"
```

```
[Match] p4f2c6b1 + p4f2c6b0 -> arena:1
[Lobby] p4f2c6b0 asked for auto -> arena:1 at 127.0.0.1:7777
```

The names are random. Each `[Match]` line is one transaction that put two players into one room, and each `[Lobby]` line is the answer one player got. `127.0.0.1:7777` is the gateway, as set by `public_address`.

[How pairing works](../architecture/database-and-matchmaking.md#matchmaking) explains the steps, and shows how to read the tables.

To test the game servers and the gateway too, send in two bots:

```bash
./scripts/test-bots.sh
```

They are matched with each other, play for 25 seconds over encrypted UDP through the gateway, and check that the database has their records. The last line of each bot is `[bot] ALL PASSED`.

Common errors:

| Symptom | Fix |
|---|---|
| `the database is not responding` | Postgres is not up yet, or the backend cannot log in to it: `kubectl logs deploy/backend -n fomoxa \| grep Database` |
| `no match found for auto within 15 seconds` | No pod has reported a free room. Check that the GameServers are `Ready` and their log says `[Backend] connected` |
| The connection is refused | Nothing forwards port 9600. Check [Step 11](06-verify-cluster.md#step-11-check-from-the-clients-side) |
