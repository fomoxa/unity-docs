# 06: Kiểm thử

Danh sách các bài kiểm thử của repo: mỗi bài kiểm cái gì, chạy thế nào (lệnh tay + script), kết quả mong đợi, và phần nó không bao phủ.

## Bản đồ kiểm thử <a href="#map-of-the-tests" id="map-of-the-tests"></a>

| # | Bài | Kiểm gì | Cần | Thời gian | Ghi chú |
|---|---|---|---|---|---|
| 1 | [`--selftest` cụm giả](#1-selftest-of-the-mock-cluster) | tài khoản, phòng, bạn bè, lời mời, bảng điểm, kỷ lục, TLS qua fRPC thật | .NET 10 | ~30 s | không cần Docker |
| 2 | [`--bot-test`](#2-bot-test-a-bot-climbs-the-platforms-over-real-udp) | ticket → UDP mã hoá → pod → nhảy/đáp bục → bảng điểm → kỷ lục | .NET 10 | ~40 s | gần người chơi thật nhất mà không cần Unity |
| 3 | [Ghép cặp trên cụm đang chạy](#3-pairs-on-a-running-cluster) | ghép cặp, mỗi cặp một phòng, một mình thì không có phòng | .NET 10 và một backend đang chạy | ~20 s | |
| 4 | [Backend thật với Postgres thật](#4-real-backend-with-a-real-postgres) | mọi chức năng của backend thật với pod thật, backend bị giết khi client đang nối, ba backend chung một cơ sở dữ liệu | Docker, .NET 10 | ~1 phút | CI chạy bài này |
| 5 | [Kiểm tra tĩnh](#5-static-checks-generated-code-yaml-shell-monitoring-config) | mã sinh khớp model, YAML, shell, cấu hình giám sát | tuỳ | vài giây | |
| 6 | [`test-p5.sh`](#6-test-p5-gameservers-on-kubernetes-and-agones-needs-the-unity-player) | Agones: `Ready` → `Allocated`, ghép cặp 4 client | cụm K8s + `MyGame.exe` | ~1 phút | |
| 7 | [Kịch bản thử tay trong Unity](#7-manual-script-in-unity) | giao diện, camera, nhảy, bạn bè | Unity | 10 phút | |
| 8 | [Sự cố](#8-failures) | backend, một node cơ sở dữ liệu hoặc directory dừng khi người chơi đang hoạt động | Docker, .NET 10, Rust cho directory | mỗi bài 1 đến 2 phút | CI chạy phần directory |

> Mọi bài `--selftest`/`--bot-test` đều dựng cụm giả riêng rồi tắt, vì vậy tắt cụm giả đang chạy (Ctrl+C) trước khi chạy chúng, nếu không sẽ trùng cổng.

## 1. Selftest cụm giả <a href="#1-selftest-of-the-mock-cluster" id="1-selftest-of-the-mock-cluster"></a>

Lệnh tay:

```bash
cd ~/fomoxa-infra-demo
dotnet publish "MyGame/Server~/MyGame.Server.csproj" -c Release -o .mock/server
dotnet publish tools/MockCluster/MockCluster.csproj   -c Release -o .mock/cluster
dotnet .mock/cluster/MockCluster.dll --server=.mock/server/MyGame.Server.dll --pods=2 --selftest
echo "exit code: $?"
```

Hoặc chạy gọn: `./scripts/run-mock-cluster.sh --selftest --pods=2`

Nó làm gì: khởi động directory/backend giả + 2 pod thật, rồi một "client" dùng đúng giao thức fRPC của game thực hiện lần lượt:

| Nhóm | Các kiểm tra |
|---|---|
| Tài khoản | đăng ký trùng tên / mật khẩu yếu / sai mật khẩu / tài khoản không tồn tại đều bị từ chối; đăng nhập không phân biệt hoa-thường; nhận mã khôi phục; khôi phục bằng mã sai bị từ chối, mã đúng thành công; mã cũ hết hiệu lực; mật khẩu cũ không còn dùng được; đổi mật khẩu (mật khẩu cũ sai bị từ chối) |
| Phòng | `ListRooms`, hai người cùng xin phòng "auto", `Presence` (danh sách online), phòng không tồn tại bị từ chối |
| Bảng điểm | pod báo điểm → bảng xếp hạng đúng thứ tự → kỷ lục lưu bậc cao nhất (3, rồi 2, rồi 5 → 5) |
| Xã hội | lời mời kết bạn đến người nhận; chấp nhận → bạn 2 chiều; mời bạn vào phòng; bạn hiện online + đang ở đâu; không mời được người chưa là bạn |
| TLS | nối qua cổng TLS với đúng pin và gọi RPC được; sai pin thì ra `TlsRejected` |
| Nối lại | client của game tự quay lại sau khi backend khởi động lại, bằng cùng vé đăng nhập; vé bị sửa, hết hạn, đã thu hồi hoặc của khoá khác đều bị từ chối; đăng xuất và đổi mật khẩu làm vé cũ hết hiệu lực |

Kết quả mong đợi: các dòng `[selftest] OK ...`, kết thúc bằng:

```
[selftest] ALL PASSED
[selftest] OK   Connect over TLS (correct pin) and call RPC (3 rooms)
[selftest] OK   Wrong pin is rejected (TlsRejected)
[selftest] TLS PASSED
...
[selftest] RECONNECT PASSED
```

và `mã thoát: 0`. Có dòng `FAIL` → mã thoát 3.

Không kiểm: UDP (xem bài 2), cơ sở dữ liệu thật (bài 4), Unity.

## 2. Bot test: bot leo bục qua UDP thật <a href="#2-bot-test-a-bot-climbs-the-platforms-over-real-udp" id="2-bot-test-a-bot-climbs-the-platforms-over-real-udp"></a>

Lệnh tay:

```bash
dotnet .mock/cluster/MockCluster.dll --server=.mock/server/MyGame.Server.dll --pods=2 --bot-test
# put BOT_TRACE=1 in front to print the bot's position
```

Hoặc chạy gọn: `./scripts/run-mock-cluster.sh --bot-test --pods=2`

Nó làm gì: (1) bot đăng ký `botjumper` qua fRPC và xin vào `arena:1` để lấy ticket; (2) dựng một runtime mạng Fomoxa thật (cùng thư viện với Unity), nối UDP mã hoá vào pod bằng ticket;
(3) pod xác thực ticket và biết đây là `botjumper`; (4) bot đọc vị trí server gửi về và tự đi/nhảy lên các bục; (5) sau ~25 giây kiểm bảng điểm và hồ sơ.

Kết quả mong đợi:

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

`steps` là bục cao nhất bot tới được trong 18 bục. Số này khác nhau giữa các lần chạy vì bot đơn giản; ngưỡng kiểm là ≥ 3.

## 3. Ghép cặp trên cụm đang chạy <a href="#3-pairs-on-a-running-cluster" id="3-pairs-on-a-running-cluster"></a>

```bash
./scripts/test-pairs.sh                          # the backend at 127.0.0.1:9600, two pairs
./scripts/test-pairs.sh 203.0.113.42:9600 10     # another backend, ten pairs
```

Script chạy được với mọi backend đang chạy: cụm k3d, hoặc `scripts\start-cluster.ps1` trên Windows. Các khách xin `auto` cùng một lúc và phải vào các phòng hai người, còn khách đi một mình thì không được phòng. [03, Bước 12](deploy/07-test-matchmaking.md#step-12-test-the-matchmaking) có kết quả mẫu và log của backend.

Bản PowerShell: `scripts\test-pairs.ps1`.

## 4. Backend thật với Postgres thật <a href="#4-real-backend-with-a-real-postgres" id="4-real-backend-with-a-real-postgres"></a>

Mục tiêu: chạy đúng mã backend mà cụm thật dùng với một Postgres thật, và các pod thật gửi báo cáo. Chỉ directory là giả. Script có ba phần: selftest, một backend bị giết khi client đang đăng nhập, và ba backend chung một cơ sở dữ liệu trong lúc 60 người tìm trận cùng lúc.

```bash
./scripts/test-real-backend.sh
```

Nếu chưa có Postgres nào chạy, script tự bật một bản riêng trong Docker rồi xoá nó khi xong.

Lệnh tay cho phần đầu:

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

Các tham số:

- `-p:FomoxaGenerate=false` bỏ qua việc chạy `fomoxac` khi build và dùng mã sinh đã commit. CI kiểm phần đó riêng bằng `--check`.
- `Fomoxa__X__Y=...` là cách biến môi trường đặt cấu hình .NET `X:Y` (`__` thay cho `:`).
- `--selftest-target=9600,9602` chạy selftest với backend bên ngoài (người chơi ở 9600, pod ở 9602) thay cho backend giả.
- Tên người chơi trong selftest có đuôi ngẫu nhiên (`st1a2b3c`...), vì tài khoản nằm lại trong cơ sở dữ liệu. Chạy lại không bị lỗi "tên đã có người dùng".

Kết quả mong đợi của script, rút gọn:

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

Không bao phủ: Kubernetes, Agones, gateway, `public_address`, UDP qua k3d.

## 5. Kiểm tra tĩnh: mã sinh, YAML, shell, cấu hình giám sát <a href="#5-static-checks-generated-code-yaml-shell-monitoring-config" id="5-static-checks-generated-code-yaml-shell-monitoring-config"></a>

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

`promtool` và `amtool` kiểm cấu hình giám sát: xem [05, mục Giám sát](operations/04-monitoring.md#104-built-in-alerts).

Kết quả mong đợi: `fomoxac: up to date` hai lần; `ok scripts/...`; `ok deploy/k8s-ha`.

## 6. `test-p5`: GameServer trên K8s + Agones (cần Unity Player) <a href="#6-test-p5-gameservers-on-kubernetes-and-agones-needs-the-unity-player" id="6-test-p5-gameservers-on-kubernetes-and-agones-needs-the-unity-player"></a>

Xem [03, Bước 13](deploy/08-test-client-and-cleanup.md#step-13-test-with-the-unity-client-real-players) để biết script làm gì từng bước.

```bash
./scripts/test-p5.sh                 # four automatic clients, checks exactly 2 Allocated pods
TEST_SCALE=1 ./scripts/test-p5.sh    # also scale the Fleet up by one, then back
```

Điều kiện: cụm k3d đang chạy ([03](deploy/README.md)), có `MyGame/Builds/MyGame.exe` ([04](unity-client.md)), chạy từ WSL2 có `powershell.exe`.
Từ PowerShell thuần: `powershell -ExecutionPolicy Bypass -File scripts\test-p5.ps1`.

## 7. Kịch bản thử tay trong Unity <a href="#7-manual-script-in-unity" id="7-manual-script-in-unity"></a>

Chạy một lần sau mỗi thay đổi lớn ở client (backend: cụm giả cho nhanh).

| # | Thao tác | Kỳ vọng |
|---|---|---|
| 1 | Mở `Lobby.unity`, Play | thấy form đăng nhập; thẻ Đăng nhập / Đăng ký / Quên mật khẩu |
| 2 | Đăng ký mật khẩu < 8 ký tự | thông báo đỏ "mật khẩu phải có ít nhất 8 ký tự" |
| 3 | Đăng ký hợp lệ | hiện mã khôi phục (ô chép được); "Tôi đã lưu mã" → vào sảnh |
| 4 | Đăng xuất, đăng nhập sai mật khẩu | "wrong name or password" |
| 5 | Quên mật khẩu với mã đúng + mật khẩu mới | vào được, hiện mã khôi phục mới |
| 6 | Thẻ Tài khoản: đổi mật khẩu | "Password changed" |
| 7 | Bấm `arena:1` | scene `Game` chỉ tải sau khi có ticket; nhân vật xuất hiện |
| 8 | Camera | đứng sau lưng nhân vật; chuột phải/Q/E xoay; cuộn zoom; W đi về phía camera nhìn |
| 9 | Space trong trận | nhảy; không thoát phòng; HUD ẩn |
| 10 | Nhảy lên bục 1, 2, 3... | đứng được trên mặt bục; đi ngang vào thân bục thì bị chặn |
| 11 | Esc / Tab | hiện menu + bảng điểm (số bậc của bạn); Esc lần nữa ẩn |
| 12 | Hai client, kết bạn nhau, mời vào phòng | lời mời hiện ở thẻ Bạn bè của người kia; "Tham gia" đưa họ vào phòng |
| 13 | "Thoát phòng" | về sảnh, vẫn đăng nhập; kỷ lục trong hồ sơ cập nhật |

## 8. Sự cố <a href="#8-failures" id="8-failures"></a>

```bash
./scripts/test-ha.sh                   # a backend and a database node are killed while 40 players search
./scripts/test-directory-restart.sh    # the directory restarts while players join an occupied room
```

`test-ha.sh` bật ba node YugabyteDB trong Docker (khoảng 3 GB bộ nhớ) và ba backend trên máy bạn. 40 client dùng đúng phần tự nối lại của game để tìm trận, đồng thời có tài khoản được đăng ký và điểm được báo. Script giết một backend, bật lại, rồi giết node cơ sở dữ liệu đang giữ các bảng. Cuối cùng nó kiểm: không ai phải gõ lại mật khẩu, mọi lượt tìm đều có trận, không trận nào quá hai người, mọi tài khoản đã báo thành công vẫn còn, và không trận nào bị đếm hai lần.

`test-directory-restart.sh` cần directory thật, nên nó build `gateway/` bằng Rust. Nó giết directory và giữ chân pod đang có `arena:1`, để pod khác đăng ký trước. Người chơi vẫn phải được đưa tới pod đang giữ phòng. Chạy với `SETTLE=0` để thấy chuyện gì xảy ra khi không có khoảng chờ.

[Tính sẵn sàng cao](deploy/high-availability.md) giải thích các bài này chứng minh được gì và không chứng minh được gì.

## Ánh xạ sang CI (GitHub Actions) <a href="#how-this-maps-to-ci-github-actions" id="how-this-maps-to-ci-github-actions"></a>

File `.github/workflows/ci.yml` chạy tự động trên mỗi push/PR:

| Job | Bước | Bài ở trên |
|---|---|---|
| `build-and-selftest` | `fomoxac generate --check` (2 cây), build backend, build game server, `--selftest`, `--bot-test` | 1, 2, 5 |
| `real-backend` | `./scripts/test-real-backend.sh` | 4 |
| `directory-restart` | `./scripts/test-directory-restart.sh` | 8 |
| `lint-scripts-and-manifests` | `bash -n`, YAML hợp lệ, `deploy/k8s-ha` dựng được, `promtool`/`amtool` | 5 |

Chạy lại cục bộ đúng như CI: các lệnh ở các mục 1-5 là chính nội dung các bước đó.
