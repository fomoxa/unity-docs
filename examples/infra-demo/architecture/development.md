# Development guide

Top of this document: [documentation home](../README.md) · Previous: [frpc-add-a-method.md](frpc-add-a-method.md)

Recipes for the changes people make most often. Each one lists the files to touch and the checks to run. The checks are described in [testing](../testing.md).

## Set up

```bash
git clone https://github.com/fomoxa/fomoxa-infra-demo.git
cd fomoxa-infra-demo
./scripts/run-mock-cluster.sh --selftest
```

You need the .NET 10 SDK ([prepare the environment](../getting-started/prepare-environment.md#step-7-install-the-net-10-sdk)). The command builds the game server and the mock cluster and runs the selftest. If it ends with `ALL PASSED`, the toolchain works.

## Where the code lives

| Area | Path |
|---|---|
| Backend | `MyGame.Backend/MyGame.Backend/` ([backend](backend.md)) |
| Game server | `MyGame/Server~/` ([game server](game-server.md)) |
| Unity client and shared gameplay | `MyGame/Assets/Network/` ([client code](client-code.md)) |
| Mock cluster | `tools/MockCluster/` |
| Tables and matchmaking | `MyGame.Backend/MyGame.Backend/Data/` ([database and matchmaking](database-and-matchmaking.md)) |
| Kubernetes manifests | `deploy/k8s/` ([walkthrough](../deploy/manifest-walkthrough.md)) |
| Monitoring | `deploy/monitoring/` |
| Scripts | `scripts/` ([list](../reference.md#4-scripts-and-their-manual-equivalents)) |
| CI | `.github/workflows/ci.yml` |

## Add or change an RPC

[Add an fRPC method](frpc-add-a-method.md) walks through these steps with a working example.

1. Add or edit the message in `MyGame.Backend/MyGame.Backend/Models/*.cs`. Mark the class `[Network]` and `[Codec("rpc")]`, and each property with `[Network("<type>")]` and `[Codec("rpc")]`.
2. Declare the method in `Services.cs` on the right service. Use `Requires = Roles.Player` for lobby calls.
3. Implement it in `Players.cs` (for `Lobby`) or `Pods.cs` (for `PodGate`). Put logic shared with the mock cluster in `Accounts/LobbyCore.cs`.
4. Mirror the same model and service in the Unity tree: `MyGame/Assets/Network/Models/Backend/*.cs` and `MyGame/Assets/Network/Rpc/Services.cs`.
5. Regenerate both trees ([next section](#regenerate-the-code)).
6. If the mock cluster should support it, implement it in `tools/MockCluster/MockBackend.cs`.
7. Add a step to `--selftest` in `tools/MockCluster/Program.cs`.
8. Update the [RPC interface](rpc-api.md) page in both languages.

## Regenerate the code

The backend and Unity each have their own generated tree, and they must match. `fomoxac` reads the models and writes the codecs.

```bash
FOMOXAC=$PWD/MyGame.Backend/tools/fomoxac/linux-x64/fomoxac
chmod +x "$FOMOXAC"
( cd MyGame.Backend/MyGame.Backend && "$FOMOXAC" generate )
( cd MyGame && "$FOMOXAC" generate )
```

Then run **Tools > Fomoxa > Generate** in Unity and wait for the compilation. It rewrites `FomoxaStamp.cs`; without that the game server does not build (`FOMOXA035`).

CI runs `generate --check` on both and fails when a committed file is out of date. Commit the generated files together with the change.

## Change the gameplay

The rules live in `MyGame/Assets/Network/Models/Course.cs` and are shared by the client and the server. After changing a constant:

1. Rebuild the scene in Unity: **Tools > Demo > Rebuild Scene** (it redraws the platforms).
2. Rebuild the game server image: `./scripts/build-images.sh`, then `k3d image import` and recreate the Fleet ([updates](../operations/01-status-and-updates.md)).
3. Check with `./scripts/run-mock-cluster.sh --bot-test`. The bot should still climb the platforms. If you made the jump harder, expect fewer steps.

## Add a room

Rooms are listed in `FOMOXA_ROOM` of `deploy/k8s/fleet.yaml` (`arena:1` to `arena:16`). To add more, extend the list and raise `maxReplicas` in `fleet-autoscaler.yaml` so the pod count and the room count stay equal. A pod without a free room waits and retries every 2 seconds.

`auto` picks from the rooms that pods report, so it finds the new rooms by itself.

## Change a table or the matchmaking

See [changing the tables](database-and-matchmaking.md#changing-the-tables). The mock cluster has its own storage in `tools/MockCluster/MemoryStore.cs`. Change it too when `IGameStore` changes.

## Add a metric

In the backend, call `Metrics?.Count("name")` for a counter or `metrics.Gauge("name", "help", () => value)` for a gauge. In the game server, use the `Metrics("fomoxa_pod")` instance in `Program.cs`. Add a panel to the dashboard in `deploy/monitoring/30-grafana.yaml` and, if needed, an alert in `10-prometheus.yaml`. Then validate with `promtool` ([monitoring](../operations/04-monitoring.md)).

## Before you push

```bash
./scripts/run-mock-cluster.sh --selftest
./scripts/run-mock-cluster.sh --bot-test
```

Add `./scripts/test-real-backend.sh` when you changed accounts, matchmaking or SQL (it needs Docker). The CI jobs are listed at the end of [testing](../testing.md#how-this-maps-to-ci-github-actions).

These pages are part of the Fomoxa for Unity documentation in [fomoxa/unity-docs](https://github.com/fomoxa/unity-docs). Its [documentation](../../../contributing/documentation.md) page has the rules for changing them.
