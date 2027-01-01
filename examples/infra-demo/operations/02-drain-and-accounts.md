# 05.2 Safe shutdown (drain) and player accounts

Top of this document: [05-OPERATIONS](README.md) · Previous: [01-status-and-updates.md](01-status-and-updates.md) · Next: [03-tls-and-keys.md](03-tls-and-keys.md)

## 6. Shutting down a game server safely (drain)

Goal: stop or replace a game server without cutting off players.

How it works (implemented in `MyGame/Server~/Program.cs`): when the pod gets `SIGTERM` (Kubernetes sends it when a pod is deleted), the game server calls `RequestDrain` on the directory. The directory stops assigning new players and rooms to that pod, and the pod waits until no players remain, releases its rooms, and exits. It waits at most `drain_seconds = 300`, after which the directory forces it to stop. Kubernetes gives the pod `terminationGracePeriodSeconds: 360` before `SIGKILL`, and 360 must stay larger than 300. A second `SIGTERM` makes it exit at once.

To try it:

```bash
# Find a GameServer that has players (STATE=Allocated)
kubectl get gs -n fomoxa
GS=<gameserver-name>

# Delete it and watch the log
kubectl delete gs "$GS" -n fomoxa --wait=false
kubectl logs -n fomoxa "$GS" -c fomoxa-server -f --tail=5
```

Expected output:

```
[Pod] SIGTERM: requesting drain, waiting for players to leave (send the signal again to exit immediately)
...(players keep playing normally)...
[Pod] drain: no players left, exiting
[Pod] released arena:1
```

For a pod with no players (`Ready`) the last two lines appear almost immediately, and the Fleet creates a replacement GameServer.

## 7. Accounts and player data

Accounts, passwords (hashed with PBKDF2-SHA256, 120,000 iterations, a separate salt each), recovery codes (only the hash is stored), records and friends are rows in the [database](../architecture/database-and-matchmaking.md#tables).

Players handle their own accounts in the game: register, change the password (Account tab), recover a forgotten password (Forgot password tab with the recovery code), add friends, and invite friends to a room.

An administrator can look an account up with SQL. The key `principal` is the lowercase name:

```bash
kubectl exec -it -n fomoxa deploy/postgres -- psql -U postgres -d fomoxa
```

```sql
select name, created_at, best_steps, matches from accounts where principal = 'ana';
select principal, other, state from friendships where principal = 'ana';
```

Brute-force protection: five wrong passwords in a row lock that name for 60 seconds. Watch the metric `fomoxa_logins_total{result="fail"}` and the `HighLoginFailures` alert.

A player who loses both the password and the recovery code cannot be reset by any tool. As a workaround, delete the account so that they can register the name again. Their record is lost:

```sql
delete from accounts where principal = 'ana';
delete from friendships where principal = 'ana' or other = 'ana';
```

A client that is logged in to the deleted account keeps its login ticket for up to 12 hours.

## Under the hood: the clock of one drain

The numbers come from `deploy/k8s/directory.yaml` and `fleet.yaml`:

```
t = 0      kubectl delete gs ... (or a rollout): Kubernetes sends SIGTERM
t = 0      the pod calls RequestDrain: the directory stops assigning new players and rooms to it
t = 0..300 the pod waits for current players to leave (drain_seconds = 300)
t = 300    the directory forces a stop if players remain
t = 360    Kubernetes sends SIGKILL (terminationGracePeriodSeconds = 360)
```

Why 360 is larger than 300: if the two were equal, Kubernetes could kill the pod just as the directory is still closing the room. The 60 second gap gives the pod time to report `Shutdown` to Agones and exit cleanly.

Watch the states during a drain in another window:

```bash
kubectl get gs -n fomoxa -w
```

The old GameServer moves from `Allocated` to `Shutdown`, and the Fleet creates a new one that goes `Starting` then `Ready`. New players arriving meanwhile are placed on another pod, so the `Ready` count dips by one for a while.

### When a drain does not finish

| Sign | Common cause | What to do |
|---|---|---|
| Pod stays `Terminating` for exactly six minutes, then vanishes | players did not leave; SIGKILL after the deadline | expected; next time lower `drain_seconds` or warn players |
| No `requesting drain` line in the log | the process never received SIGTERM (wrapped in a shell) | check the image `ENTRYPOINT` runs the binary directly |
| Pod disappears at once and players are dropped | `--grace-period=0` or `--force` was used | do not use those flags on pods with players |
