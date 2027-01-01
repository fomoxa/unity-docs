# 06 Testing

The repository's tests: what each one checks, how to run it (manual commands and the script), the expected result, and what it does not cover.

## Map of the tests

| # | Test | What it checks | Needs | Time | Notes |
|---|---|---|---|---|---|
| 1 | [Selftest of the mock cluster](#1-selftest-of-the-mock-cluster) | accounts, rooms, friends, invites, scores, records and TLS over real fRPC | .NET 10 | about 30 s | no Docker needed |
| 2 | [Bot test](#2-bot-test-a-bot-climbs-the-platforms-over-real-udp) | ticket, encrypted UDP, pod, jumping and landing on platforms, scoreboard, record | .NET 10 | about 40 s | the closest thing to a real player without Unity |
| 3 | [Pairs on a running cluster](#3-pairs-on-a-running-cluster) | pairing, rooms of their own, no room for a player alone | .NET 10 and a running backend | about 20 s | |
| 4 | [Real backend with a real Postgres](#4-real-backend-with-a-real-postgres) | every feature of the real backend with real pods, a backend that is killed under a client, three backends on one database | Docker, .NET 10 | about 1 min | CI runs this one |
| 5 | [Static checks](#5-static-checks-generated-code-yaml-shell-monitoring-config) | generated code matches models, YAML, shell, monitoring config | varies | seconds | |
| 6 | [`test-p5.sh`](#6-test-p5-gameservers-on-kubernetes-and-agones-needs-the-unity-player) | Agones: `Ready` to `Allocated`, four clients paired | a K8s cluster and `MyGame.exe` | about 1 min | |
| 7 | [Manual Unity script](#7-manual-script-in-unity) | UI, camera, jumping, friends | Unity | 10 min | |
| 8 | [Failures](#8-failures) | a backend, a database node or the directory stops while players are active | Docker, .NET 10, Rust for the directory | 1 to 2 min each | CI runs the directory part |

The `--selftest` and `--bot-test` modes each build their own mock cluster and then stop it. Stop any running mock cluster (Ctrl+C) before running them, or the ports collide.

## 1. Selftest of the mock cluster

Manual commands:

```bash
cd ~/fomoxa-infra-demo
dotnet publish "MyGame/Server~/MyGame.Server.csproj" -c Release -o .mock/server
dotnet publish tools/MockCluster/MockCluster.csproj   -c Release -o .mock/cluster
dotnet .mock/cluster/MockCluster.dll --server=.mock/server/MyGame.Server.dll --pods=2 --selftest
echo "exit code: $?"
```

Or run it in one go: `./scripts/run-mock-cluster.sh --selftest --pods=2`

It starts a mock directory and backend plus two real pods, and then a "client" using the game's real fRPC protocol runs these checks:

| Group | Checks |
|---|---|
| Accounts | registering a duplicate name, a weak password, a wrong password and an unknown account are all rejected; login ignores case; a recovery code is issued; recovery with a wrong code fails and with the right code succeeds; the old code stops working; the old password stops working; changing the password works (and a wrong old password is rejected) |
| Rooms | `ListRooms`; two players ask for "auto" together; `Presence` (the online list); a nonexistent room is rejected |
| Scores | a pod reports scores; the ranking is in the right order; the record keeps the highest step count (3, then 2, then 5 gives 5) |
| Social | a friend request reaches the recipient; accepting makes the friendship two-way; inviting a friend to a room; the friend shows as online and where; inviting a non-friend is refused |
| TLS | connecting over the TLS port with the right pin and calling an RPC works; a wrong pin gives `TlsRejected` |
| Reconnecting | the client of the game comes back by itself after its backend restarted, with the same login ticket; changed, expired, revoked and foreign tickets are rejected; logging out and changing the password stop old tickets |

Expected output: `[selftest] OK ...` lines, ending with:

```
[selftest] ALL PASSED
[selftest] OK   Connect over TLS (correct pin) and call RPC (3 rooms)
[selftest] OK   Wrong pin is rejected (TlsRejected)
[selftest] TLS PASSED
...
[selftest] RECONNECT PASSED
```

and `exit code: 0`. Any `FAIL` line gives exit code 3.

Not covered: UDP (see test 2), a real database (test 4), Unity.

## 2. Bot test: a bot climbs the platforms over real UDP

Manual command:

```bash
dotnet .mock/cluster/MockCluster.dll --server=.mock/server/MyGame.Server.dll --pods=2 --bot-test
# put BOT_TRACE=1 in front to print the bot's position
```

Or run it in one go: `./scripts/run-mock-cluster.sh --bot-test --pods=2`

What happens: (1) the bot registers `botjumper` over fRPC and asks to join `arena:1` to get a ticket. (2) It builds a real Fomoxa network runtime (the same library Unity uses) and connects to the pod over encrypted UDP with that ticket. (3) The pod checks the ticket and learns that this is `botjumper`. (4) The bot reads the positions the server sends back and walks and jumps up the platforms. (5) After about 25 seconds it checks the scoreboard and the profile.

Expected output:

```
[bot] OK   Got a ticket for arena:1 -> 127.0.0.1:7779
[bot] connection: Starting None
[bot] connection: Authenticating None
[bot] connection: Started None
[bot] OK   Joined the pod (client Started)
[bot] OK   Scoreboard contains the bot's name (botjumper:14/14)
[bot] OK   Bot climbed at least 3 steps (steps=14)
[bot] OK   Personal best is stored (best=14, matches=1)
[bot] ALL PASSED
```

`steps` is the highest of the 18 platforms the bot reached. It varies between runs because the bot is simple. The test needs 3 or more.

## 3. Pairs on a running cluster

```bash
./scripts/test-pairs.sh                          # the backend at 127.0.0.1:9600, two pairs
./scripts/test-pairs.sh 203.0.113.42:9600 10     # another backend, ten pairs
```

The script works on any running backend: the k3d cluster, or `scripts\start-cluster.ps1` on Windows. Guests ask for `auto` at the same moment and must land in rooms of two, and a guest who is alone must get no room. [03, Step 12](deploy/07-test-matchmaking.md#step-12-test-the-matchmaking) shows the output and the log of the backend.

PowerShell version: `scripts\test-pairs.ps1`.

## 4. Real backend with a real Postgres

Goal: run the exact backend code the real cluster uses against a real Postgres, with real pods issuing reports. Only the directory is faked. The script has three parts: the selftest, a backend that is killed while a client is logged in, and three backends that share one database while 60 players search at once.

```bash
./scripts/test-real-backend.sh
```

It starts a Postgres of its own in Docker when none is running, and removes it afterwards.

Manual commands for the first part:

```bash
cd ~/fomoxa-infra-demo
WORK=$PWD/.mock/real-test && mkdir -p "$WORK"

# 1) Postgres (if not already running)
docker compose -f deploy/compose.yaml up -d --wait

# 2) Build the backend, game server and mock cluster
dotnet publish MyGame.Backend/MyGame.Backend/MyGame.Backend.csproj -c Release -p:FomoxaGenerate=false -o "$WORK/backend"
dotnet publish "MyGame/Server~/MyGame.Server.csproj" -c Release -o "$WORK/server"
dotnet publish tools/MockCluster/MockCluster.csproj -c Release -o "$WORK/mock"

# 3) Keys: pod.key is 32 zero bytes (the selftest logs in to the pod port with it)
head -c 32 /dev/urandom > "$WORK/directory.key"
head -c 32 /dev/urandom > "$WORK/ticket.key"
head -c 32 /dev/zero    > "$WORK/pod.key"

# 4) The REAL backend (in the background). It finds the Postgres of compose.yaml by itself
Fomoxa__Directory__Address=127.0.0.1:9500 \
Fomoxa__Directory__Key__File="$WORK/directory.key" \
Fomoxa__Pods__Key__File="$WORK/pod.key" \
Fomoxa__Tickets__Key__File="$WORK/ticket.key" \
Fomoxa__Players__WebSocket="" \
Fomoxa__Metrics__Listen=127.0.0.1:9610 \
    dotnet "$WORK/backend/MyGame.Backend.dll" > "$WORK/backend.log" 2>&1 &
BACKEND_PID=$!
until grep -q "\[Database\] ready" "$WORK/backend.log"; do sleep 1; done

# 5) The mock cluster acts ONLY as directory and pods (its own mock backend moves to another port) and runs the selftest against the real backend
dotnet "$WORK/mock/MockCluster.dll" \
    --players=127.0.0.1:19600 --pods-listen=127.0.0.1:19602 --no-tls --pods=4 \
    --server="$WORK/server/MyGame.Server.dll" \
    --selftest-target=9600,9602 --selftest

# 6) Look at the real backend's metrics, then clean up
curl -s http://127.0.0.1:9610/metrics | grep -E '^fomoxa_(logins_total|joins_total|online_players|database)'
kill $BACKEND_PID
docker compose -f deploy/compose.yaml down -v
```

The parameters:

- `-p:FomoxaGenerate=false` skips running `fomoxac` during the build and uses the committed generated code. CI checks that separately with `--check`.
- `Fomoxa__X__Y=...` is how an environment variable sets the .NET setting `X:Y` (`__` replaces `:`).
- `--selftest-target=9600,9602` runs the selftest against an external backend (players on 9600, pods on 9602) instead of the mock one.
- Player names in the selftest carry a random suffix (`st1a2b3c` and so on), because accounts stay in the database. A rerun does not hit "name already taken".

Expected output of the script, shortened:

```
=== 1. Self test against the real backend ===
[selftest] OK   Registration returns a recovery code (PTA7-MHW9-GPL7-N2KW)
[selftest] OK   ListRooms (auto[0/2] open, arena:1[0/16] open, arena:2[0/16] open, arena:3[0/16] open, arena:4[0/16] open)
[selftest] OK   JoinRoom auto (2 players) -> 127.0.0.1:7778 / 127.0.0.1:7778 (paired by the real backend)
[selftest] OK   Both matched to the same room (arena:1)
[selftest] ALL PASSED
fomoxa_logins_total{mode="login",result="ok"} 6
fomoxa_database_up 1
=== 2. Killing the backend while a client is logged in ===
[selftest] OK   The client notices that the backend is gone
[selftest] OK   The client reconnects by itself (5.5 s without a backend)
[selftest] OK   It is the same player, without a password
=== 3. Three backends on one database ===
[lobby] OK   Players on different backends see each other
[lobby] OK   An invite reaches a friend on another backend
[lobby] OK   60 players searching at once are all matched
[lobby] OK   Every match has two players and a room of its own (30 rooms)
[lobby] ALL PASSED
=== ALL PASSED ===
```

Not covered: Kubernetes, Agones, the gateway, `public_address`, UDP through k3d.

## 5. Static checks: generated code, YAML, shell, monitoring config

```bash
# Is the committed generated code still in step with the models? (non-zero exit if stale)
FOMOXAC=$PWD/MyGame.Backend/tools/fomoxac/linux-x64/fomoxac; chmod +x "$FOMOXAC"
( cd MyGame.Backend/MyGame.Backend && "$FOMOXAC" generate --check )
( cd MyGame && "$FOMOXAC" generate --check )

# Syntax of every bash script
for f in scripts/*.sh; do bash -n "$f" && echo "ok $f"; done

# Every Kubernetes manifest is valid YAML
python3 - <<'PY'
import glob, yaml
for f in sorted(glob.glob("deploy/k8s*/*.yaml") + glob.glob("deploy/monitoring/*.yaml")):
    docs = [d for d in yaml.safe_load_all(open(f)) if d]
    print("ok", f, len(docs), "doc")
PY

# The three-node setup renders
kubectl kustomize --load-restrictor LoadRestrictionsNone deploy/k8s-ha > /dev/null && echo "ok deploy/k8s-ha"
```

`promtool` and `amtool` check the monitoring config: see [05, built-in alerts](operations/04-monitoring.md#104-built-in-alerts).

Expected output: `fomoxac: up to date` twice, `ok scripts/...` lines, and `ok deploy/k8s-ha`.

## 6. `test-p5`: GameServers on Kubernetes and Agones (needs the Unity player)

[03, Step 13](deploy/08-test-client-and-cleanup.md#step-13-test-with-the-unity-client-real-players) shows what the script does step by step.

```bash
./scripts/test-p5.sh                 # four automatic clients, checks exactly 2 Allocated pods
TEST_SCALE=1 ./scripts/test-p5.sh    # also scale the Fleet up by one, then back
```

Requirements: a running k3d cluster ([03](deploy/README.md)), `MyGame/Builds/MyGame.exe` ([04](unity-client.md)), and WSL2 with `powershell.exe`. From plain PowerShell: `powershell -ExecutionPolicy Bypass -File scripts\test-p5.ps1`.

## 7. Manual script in Unity

Run this once after any large client change, with the mock cluster as the backend for speed.

| # | Action | Expected |
|---|---|---|
| 1 | Open `Lobby.unity` and press Play | A login form with Login, Register and Forgot password tabs |
| 2 | Register with a password under 8 characters | A red message saying the password needs at least 8 characters |
| 3 | A valid registration | The recovery code appears (copyable); "I saved the code" takes you to the lobby |
| 4 | Log out, then log in with a wrong password | "wrong name or password" |
| 5 | Forgot password with the right code and a new password | You are in, and a new recovery code is shown |
| 6 | Account tab: change the password | "Password changed" |
| 7 | Click `arena:1` | The `Game` scene loads only after the ticket arrives; the character appears |
| 8 | Camera | Behind the character; right mouse or Q and E rotate; the wheel zooms; W moves toward where the camera looks |
| 9 | Space in a match | Jumps; does not leave the room; the HUD stays hidden |
| 10 | Jump onto platforms 1, 2, 3... | You can stand on top; walking sideways into a platform's body is blocked |
| 11 | Esc or Tab | The menu and scoreboard appear (with your step count); Esc again hides them |
| 12 | Two clients, become friends, invite to a room | The invite shows on the other player's Friends tab; Join takes them to the room |
| 13 | Leave room | Back to the lobby, still logged in; the record in the profile is updated |

## 8. Failures

```bash
./scripts/test-ha.sh                   # a backend and a database node are killed while 40 players search
./scripts/test-directory-restart.sh    # the directory restarts while players join an occupied room
```

`test-ha.sh` starts three YugabyteDB nodes in Docker (about 3 GB of memory) and three backends on your machine. 40 clients with the reconnecting link of the game search for matches, accounts are registered and scores are reported. The script kills a backend, starts it again, then kills the database node that leads the tables. At the end it checks that nobody had to type the password again, that every search found a match, that no match has more than two players, that every confirmed account is there, and that no match was counted twice.

`test-directory-restart.sh` needs the real directory, so it builds `gateway/` with Rust. It kills the directory and holds back the pod that has `arena:1`, so that another pod registers first. Players must still be sent to the pod that holds the room. Run it with `SETTLE=0` to see what happens without the waiting time.

[High availability](deploy/high-availability.md) explains what these tests show and what they do not.

## How this maps to CI (GitHub Actions)

`.github/workflows/ci.yml` runs on every push and pull request:

| Job | Steps | Tests above |
|---|---|---|
| `build-and-selftest` | `fomoxac generate --check` (both trees), build the backend, build the game server, `--selftest`, `--bot-test` | 1, 2, 5 |
| `real-backend` | `./scripts/test-real-backend.sh` | 4 |
| `directory-restart` | `./scripts/test-directory-restart.sh` | 8 |
| `lint-scripts-and-manifests` | `bash -n`, valid YAML, `deploy/k8s-ha` renders, `promtool` and `amtool` | 5 |

To rerun exactly what CI does, use the commands in sections 1 to 5: they are the contents of those steps.
