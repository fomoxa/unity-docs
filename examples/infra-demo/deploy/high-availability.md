# 03.11 High availability: three backends and three database nodes

Up to the index: [03-DEPLOY-KUBERNETES](README.md) · Previous: [traffic-and-tls.md](traffic-and-tls.md)

The normal setup has one copy of everything, which is easy to follow and fits on a laptop. This page starts a cluster with three backends and three database nodes, and shows what players notice when a part of it stops.

## Start it

You need about 8 GB of memory for Docker. Delete a cluster that is already running first, because the number of machines is fixed when k3d creates it.

```bash
./scripts/k8s-down.sh
HA=1 ./scripts/k8s-up.sh            # Windows: scripts\k8s-up.ps1 -HA
```

Add `--build` when you have not built the images yet. Without it, the start took about 4 minutes on the machine where these pages were tested.

| | Normal | `HA=1` |
|---|---|---|
| k3d machines (containers that act as Kubernetes nodes) | 1 | 3 |
| Backend | 1 | 3, on different machines |
| Database | Postgres | [YugabyteDB](https://www.yugabyte.com/), 3 nodes, 3 copies of every row |
| Directory | 1 | 1, moved to another machine when its own is gone |
| Gateway | 1 | 1 |
| Game servers | 4 | 4 |

**Check:** three `backend` pods and three `yugabyte` pods are `Running`, and `yugabyte-database` is `Completed`:

```bash
kubectl get pods -n fomoxa -o wide
./scripts/test-pairs.sh
```

The manifests are in `deploy/k8s-ha/`. They reuse `deploy/k8s/backend.yaml`, so a change there counts for both setups. To see the result without applying it:

```bash
kubectl kustomize --load-restrictor LoadRestrictionsNone deploy/k8s-ha
```

## What players notice

| What stops | The lobby | Running matches |
|---|---|---|
| A backend | reconnects to another backend with the [login ticket](../architecture/backend.md#login-tickets), without a password | go on |
| A database node | calls can take a few seconds while another node takes over. Data the backend has confirmed stays | go on |
| The directory | joining waits until the directory is back | go on |
| A game server | | the match on it is lost |
| The gateway | | game traffic stops until the gateway is back |
| A whole machine | all of the above for what ran on it | see below |

Three machines on one computer survive the loss of one of them, but not the loss of the computer. For that you need three real machines.

## Try it

### Stop a backend

Log in with a client, then replace the backends one after the other:

```bash
kubectl rollout restart deployment/backend -n fomoxa
```

The lobby says that it is reconnecting and comes back by itself. A match that is running does not stop.

### Stop a database node

```bash
kubectl delete pod yugabyte-1 -n fomoxa --grace-period=0 --force
./scripts/test-pairs.sh
```

Pairing still works. `fomoxa_database_retries_total` in the [metrics of a backend](../operations/04-monitoring.md#103-fomoxas-metrics) counts the work it had to repeat.

### Stop a whole machine

Find the machine that runs the directory, and stop it. Do not stop `k3d-fomoxa-server-0`: it is the only one that runs the control plane, and without it Kubernetes cannot move anything.

```bash
kubectl get pods -n fomoxa -o wide
docker kill k3d-fomoxa-agent-0          # the machine with the directory, if it is not server-0
kubectl get pods -n fomoxa -o wide -w
```

In our test that machine held the directory, one backend and one database node, and two clients were playing:

| Time after the stop | What happened |
|---|---|
| at once | both clients lost the lobby connection and reconnected with their login tickets |
| about 20 seconds | one client lost its match, the other played on |
| 54 seconds | the directory ran on another machine |
| 10 seconds later | the directory gave out rooms again, and new pairs found a match in 1 second |

The client that lost its match was not on the stopped machine. k3d spreads incoming UDP traffic over all machines, and this client's packets went through the one that stopped. On a real cluster, whether this happens depends on the load balancer in front of it.

Until Kubernetes marks the machine as gone, about 45 seconds here, a new connection can still be sent to the backend on it and time out. The client tries again by itself.

Start the machine again with `docker start k3d-fomoxa-agent-0`. Its database node catches up by itself.

## The directory

The directory keeps the list of rooms in memory, and there is only one. After a restart it knows no rooms until the game servers register again, which takes them a second or two. A room that players are in could be given to another game server in that time.

`settle_seconds = 10` in `directory.yaml` prevents that. For 10 seconds after its start the directory gives out no new room. It answers `UNAVAILABLE`, and the backend asks again for up to 14 seconds, so a player only waits a little longer. Rooms whose game server has already registered are answered at once.

The manifest also tells Kubernetes to move the directory 5 seconds after it finds that the machine is gone. The default is 5 minutes.

## The database

Each `yugabyte-N` pod is one node, with its own volume. Every row has three copies, and a write is confirmed when two of them have it, so one node can be away.

The backend names all three nodes in its connection string and moves on to another when one does not answer. A job, `yugabyte-database`, sets the password from the secret `fomoxa-database` and creates the database `fomoxa`.

To back it up:

```bash
mkdir -p backups
PASSWORD=$(kubectl get secret fomoxa-database -n fomoxa -o jsonpath='{.data.password}' | base64 -d)
kubectl exec -n fomoxa yugabyte-0 -c tserver -- env PGPASSWORD="$PASSWORD" \
    postgres/bin/ysql_dump -h 127.0.0.1 -p 5433 -U yugabyte fomoxa > "backups/fomoxa-$(date +%Y%m%d-%H%M).sql"
```

The two setups do not share data. Going from Postgres to three nodes starts with empty accounts.

## Test it without Kubernetes

`./scripts/test-ha.sh` and `./scripts/test-directory-restart.sh` break the same parts on one machine and check the result by themselves ([06, section 8](../testing.md#8-failures)). In one run of `test-ha.sh`, 40 players made 231 searches while a backend and then a database node were killed. Every search found a match, the longest wait was 8.3 seconds, and 115 of the 116 matches had both players. Nobody had to type the password again, and all 275 confirmed accounts were there.

## Common errors

| Symptom | Fix |
|---|---|
| A `yugabyte` pod stays in `Init:0/1` | It waits for the other two nodes before its first start. Look at why they do not start: `kubectl describe pod yugabyte-0 -n fomoxa` |
| A `yugabyte` pod is `Pending` or `OOMKilled` | Not enough memory. Give Docker 8 GB or more |
| `yugabyte-database` does not complete | `kubectl logs job/yugabyte-database -n fomoxa`. It waits until the nodes accept connections |
| The cluster has only one machine | It was created without `HA=1`. Run `./scripts/k8s-down.sh` and start again |
