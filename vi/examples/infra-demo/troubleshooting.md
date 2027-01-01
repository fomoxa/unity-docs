# 07: Xử lý sự cố

Cách dùng: tìm triệu chứng của bạn → đọc nguyên nhân → chạy cách xử lý. Nếu chưa biết lỗi nằm ở đâu, chạy [bộ lệnh chẩn đoán nhanh](#quick-diagnostic-commands) trước.

Mục lục: [Chẩn đoán nhanh](#quick-diagnostic-commands) · [Docker, k3d, kubectl](#1-docker-k3d-kubectl) · [Pod và image](#2-pods-and-images) · [Agones và game server](#3-agones-and-game-servers) ·
[Cơ sở dữ liệu và ghép trận](#4-database-and-matchmaking) · [Backend và tài khoản](#5-backend-and-accounts) · [Kết nối của client](#6-client-connection) · [TLS](#7-tls) · [Giám sát, NetworkPolicy](#8-monitoring-and-networkpolicy) · [Cụm giả và kiểm thử](#9-mock-cluster-and-tests)

## Bộ lệnh chẩn đoán nhanh <a href="#quick-diagnostic-commands" id="quick-diagnostic-commands"></a>

```bash
kubectl config current-context                       # must be k3d-fomoxa
kubectl get nodes
kubectl get pods -A | grep -vE 'Running|Completed'   # every pod in any namespace that is NOT in a good state
kubectl get pods,svc -n fomoxa
kubectl get fleet,gs -n fomoxa
kubectl get events -n fomoxa --sort-by=.lastTimestamp | tail -15
docker ps --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
docker port k3d-fomoxa-serverlb
free -h
```

Cách đọc: dòng đầu phải ra `k3d-fomoxa`; lệnh thứ ba nên rỗng (hoặc chỉ có pod đang khởi động); `docker port` phải có `7777/udp`, `9600`, `9643`; `free -h` cột `available` dưới ~2 GB là nguy hiểm.

## 1. Docker, k3d, kubectl <a href="#1-docker-k3d-kubectl" id="1-docker-k3d-kubectl"></a>

### `Cannot connect to the Docker daemon` <a href="#cannot-connect-to-the-docker-daemon" id="cannot-connect-to-the-docker-daemon"></a>
- Nguyên nhân: WSL2: Docker Desktop chưa chạy hoặc chưa bật WSL Integration. Linux: dịch vụ docker chưa chạy.
- Xử lý: WSL2: mở Docker Desktop → *Settings → Resources → WSL Integration* → bật cho Ubuntu → *Apply & Restart*. Linux: `sudo systemctl start docker`.
- Kiểm tra: `docker info --format '{{.ServerVersion}}'` in được phiên bản.

### `permission denied while trying to connect to the Docker daemon socket` <a href="#permission-denied-while-trying-to-connect-to-the-docker-daemon-socket" id="permission-denied-while-trying-to-connect-to-the-docker-daemon-socket"></a>
- Xử lý: `sudo usermod -aG docker "$USER" && newgrp docker` (hoặc đăng xuất/đăng nhập lại).

### `port is already allocated` / không tạo được cluster <a href="#port-is-already-allocated-or-the-cluster-cannot-be-created" id="port-is-already-allocated-or-the-cluster-cannot-be-created"></a>
- Nguyên nhân: 7777/9600/9643 đã bị giữ (cụm cũ, cụm giả, ứng dụng khác).
- Xử lý:

```bash
# which container holds them? (no output: none)
for p in 7777/udp 9600 9643; do docker ps --filter "publish=$p" --format "$p is held by {{.Names}}"; done
# which process holds them?
ss -ltnup | grep -E ':(7777|9600|9643)\b'
k3d cluster delete fomoxa                         # if it is an old cluster
```

### Trên Windows cổng đang bị dùng nhưng không thấy chương trình nào giữ <a href="#on-windows-a-port-is-in-use-but-no-program-holds-it" id="on-windows-a-port-is-in-use-but-no-program-holds-it"></a>
- Nguyên nhân: với `networkingMode=mirrored` trong `.wslconfig`, WSL2 dùng chung cổng với Windows. Cổng mà một chương trình trong WSL2 từng dùng có thể vẫn bị giữ ở phía Windows sau khi chương trình đó dừng, và `netstat -ano` không ghi chủ sở hữu.
- Xử lý: chạy `wsl --shutdown` trong PowerShell rồi mở lại WSL2. Lệnh này dừng mọi thứ đang chạy trong WSL2.

### Trên Windows `kubectl` hoặc `helm` không nối được `host.docker.internal` <a href="#on-windows-kubectl-or-helm-cannot-reach-hostdockerinternal" id="on-windows-kubectl-or-helm-cannot-reach-hostdockerinternal"></a>
- Nguyên nhân: k3d trên Windows ghi `host.docker.internal` vào kubeconfig, và tên này có thể trỏ tới một địa chỉ LAN không nhận kết nối.
- Xử lý: tạo cluster với địa chỉ cố định: thêm `--api-port "127.0.0.1:6550"` vào `k3d cluster create`. `scripts\k8s-up.ps1` đã làm sẵn.

### `kubectl` báo sai/không thấy tài nguyên <a href="#kubectl-shows-the-wrong-thing-or-finds-no-resources" id="kubectl-shows-the-wrong-thing-or-finds-no-resources"></a>
- Nguyên nhân: `kubectl` đang trỏ cluster khác (rất hay gặp khi có nhiều cluster).
- Xử lý: `kubectl config get-contexts` rồi `kubectl config use-context k3d-fomoxa`. Mọi lệnh nên kèm `-n fomoxa` (hoặc đặt mặc định: `kubectl config set-context --current --namespace=fomoxa`).

### `k3d image import` chạy rất lâu <a href="#k3d-image-import-takes-very-long" id="k3d-image-import-takes-very-long"></a>
- Bình thường với image vài trăm MB; đợi. Kiểm tra: `docker exec k3d-fomoxa-server-0 crictl images | grep fomoxa`.

### Cluster đã tạo mà thiếu cổng (client không nối được 9600/7777) <a href="#the-cluster-is-missing-ports-the-client-cannot-reach-9600-or-7777" id="the-cluster-is-missing-ports-the-client-cannot-reach-9600-or-7777"></a>
- Nguyên nhân: k3d chỉ nhận `--port` lúc tạo cluster.
- Xử lý: xoá và tạo lại: `k3d cluster delete fomoxa` rồi lặp [03, Bước 5-9](deploy/03-cluster-and-agones.md#step-5-create-the-k3d-cluster).

## 2. Pod và image <a href="#2-pods-and-images" id="2-pods-and-images"></a>

| Trạng thái pod | Nguyên nhân thường gặp | Xử lý |
|---|---|---|
| `ImagePullBackOff` / `ErrImagePull` | image `fomoxa-*:latest` chưa có trong k3d (chúng không có trên Docker Hub) | `k3d image import fomoxa-<tên>:latest -c fomoxa`, rồi `kubectl rollout restart deployment/<tên> -n fomoxa` |
| `CreateContainerConfigError` | thiếu secret hoặc thiếu khoá trong secret | `kubectl describe pod <pod> -n fomoxa` (dòng `Error:` ghi rõ secret/khoá thiếu); làm lại [03, Bước 8](deploy/04-secrets.md#step-8-namespace-and-secrets) |
| `CrashLoopBackOff` | ứng dụng thoát ngay | `kubectl logs <pod> -n fomoxa --previous` đọc lý do |
| `Pending` rất lâu | thiếu CPU/RAM trong node | `kubectl describe pod <pod> -n fomoxa` (mục *Events*: `Insufficient memory`); giảm số pod (`kubectl scale fleet ... --replicas=2`) hoặc tăng RAM Docker/WSL2 |
| `Evicted` / `OOMKilled` | hết bộ nhớ, bị giới hạn `limits` | `kubectl describe pod ...` mục *Last State*; tăng RAM máy hoặc nới `limits` trong manifest |

Sau mỗi lần build lại image: nhớ import + restart. Với Fleet phải xoá và apply lại ([05](operations/01-status-and-updates.md#updating-after-rebuilding-an-image)). Dấu hiệu quên: sửa mã xong mà hành vi không đổi.

## 3. Agones và game server <a href="#3-agones-and-game-servers" id="3-agones-and-game-servers"></a>

### `helm repo add` báo 404 <a href="#helm-repo-add-returns-404" id="helm-repo-add-returns-404"></a>
- Dùng nhầm URL cũ. Đúng: `helm repo add agones https://agones.dev/chart/stable --force-update`.

### `helm install` hết giờ (`timed out waiting for the condition`) <a href="#helm-install-times-out-timed-out-waiting-for-the-condition" id="helm-install-times-out-timed-out-waiting-for-the-condition"></a>
- Nguyên nhân: pod Agones chưa lên (kéo image chậm), hoặc allocator tranh cổng 443 với Traefik (đã tắt bằng `agones.allocator.install=false`).
- Xử lý:

```bash
kubectl get pods -n agones-system
kubectl describe pod <pod> -n agones-system | tail -20
helm uninstall agones -n agones-system && helm install agones agones/agones --namespace agones-system \
    --set "agones.allocator.install=false" --set "agones.ping.install=false" --wait --timeout 10m
```

### Fleet ghi `CURRENT 4` nhưng không có pod game server <a href="#the-fleet-shows-current-4-but-no-game-server-pod-appears" id="the-fleet-shows-current-4-but-no-game-server-pod-appears"></a>
- Triệu chứng: `kubectl get events -n fomoxa` ghi `serviceaccount "agones-sdk" not found`.
- Nguyên nhân: Agones chỉ tạo ServiceAccount `agones-sdk` trong các namespace ghi ở thiết lập `gameservers.namespaces` (mặc định là `default`). Cụm này dùng `fomoxa`.
- Xử lý: `kubectl apply -f deploy/k8s/fleet.yaml`. File này tạo tài khoản đó và RoleBinding của nó. Dùng namespace khác thì sửa `namespace:` ở cả ba đối tượng.

### GameServer mãi ở `Starting`, không lên `Ready` <a href="#a-gameserver-stays-in-starting-and-never-reaches-ready" id="a-gameserver-stays-in-starting-and-never-reaches-ready"></a>
- Nguyên nhân: container game không gọi được sidecar Agones hoặc không nối được directory.
- Xử lý:

```bash
GS=$(kubectl get gs -n fomoxa -o name | head -1 | cut -d/ -f2)
kubectl logs "$GS" -n fomoxa -c fomoxa-server --tail=30
kubectl logs "$GS" -n fomoxa -c agones-gameserver-sidecar --tail=30
```

  Tìm: `Connection refused` tới `directory...:9500` (directory chưa lên / khoá `pod` lệch giữa `fomoxa-pod-key` và `fomoxa-directory-keys`); `ReadyAsync attempt ...` (sidecar chưa sẵn sàng, đợi 30 giây).

### Game server `Ready` nhưng không bao giờ `Allocated` <a href="#a-game-server-is-ready-but-never-allocated" id="a-game-server-is-ready-but-never-allocated"></a>
- Nguyên nhân: chưa có người chơi nào thật sự nối UDP vào pod. `Allocated` chỉ xảy ra khi người chơi đầu tiên kết nối (không phải khi có người xin phòng).
- Xử lý: xem [client không nối được](#6-client-connection). Log pod phải có `[Pod] peer N is '<tên>'` rồi `[Agones] first player joined -> Allocate`.

### Pod `Shutdown` sau ~30 giây khi mọi người rời <a href="#a-pod-goes-to-shutdown-about-30-seconds-after-everyone-leaves" id="a-pod-goes-to-shutdown-about-30-seconds-after-everyone-leaves"></a>
- Không phải lỗi. Phòng trống 30 giây thì pod tự tắt (`[Agones] room empty, shutting down`) và Fleet tạo pod mới `Ready`. Người quay lại trong 30 giây thì việc tắt bị huỷ.

### Nhiều pod nhưng chỉ có vài phòng <a href="#many-pods-but-few-rooms" id="many-pods-but-few-rooms"></a>
- Mỗi pod giữ một phòng trong `arena:1..16`. Quá 16 pod thì pod thừa không có phòng (không dùng được). Đừng đặt `maxReplicas` > 16 nếu không mở rộng `FOMOXA_ROOM` trong `fleet.yaml`.

## 4. Cơ sở dữ liệu và ghép trận <a href="#4-database-and-matchmaking" id="4-database-and-matchmaking"></a>

### Cơ sở dữ liệu không trả lời <a href="#the-database-is-not-responding" id="the-database-is-not-responding"></a>

Triệu chứng: đăng nhập báo "the database is not responding, try again" (`UNAVAILABLE`), và `fomoxa_database_up` bằng 0.

```bash
kubectl get pods -n fomoxa | grep -E 'postgres|yugabyte'
kubectl logs deploy/backend -n fomoxa | grep -E 'Database|Store' | tail
```

Nguyên nhân: Postgres chưa lên, hoặc backend chưa tạo xong bảng. Dòng `[Database] ready` trong log nghĩa là đã xong.

Xử lý: chờ pod `Ready`. Backend tự thử lại, không cần restart.

### Ghép trận: một người không tìm được ai <a href="#matchmaking-a-player-finds-nobody" id="matchmaking-a-player-finds-nobody"></a>

Nguyên nhân: hai người xin hai phòng khác nhau. `auto` chỉ ghép với `auto`, còn phòng trống chỉ ghép với người xin cùng phòng. Mỗi lượt tìm kết thúc sau 15 giây với "no match found".

Xử lý: dùng "Auto matchmaking" ở cả hai client, hoặc bấm cùng phòng trong vòng 15 giây. Kiểm tra các GameServer đã `Ready`, vì `auto` cần một phòng còn hai ghế trống.

### Backend không đăng nhập được vào cơ sở dữ liệu <a href="#the-backend-cannot-log-in-to-the-database" id="the-backend-cannot-log-in-to-the-database"></a>

Triệu chứng: log backend lặp lại `[Database] ... is not ready`, kèm `password authentication failed for user "postgres"`.

Nguyên nhân: Postgres lưu mật khẩu vào volume dữ liệu ở lần khởi động đầu tiên. Đổi secret `fomoxa-database` sau đó không đổi mật khẩu bên trong cơ sở dữ liệu.

Xử lý, nếu chấp nhận mất dữ liệu:

```bash
kubectl delete deployment postgres -n fomoxa
kubectl delete pvc backend-database -n fomoxa
kubectl apply -f deploy/k8s/postgres.yaml
```

Muốn giữ dữ liệu thì đổi cả mật khẩu trong Postgres ([05, mật khẩu cơ sở dữ liệu](operations/03-tls-and-keys.md#the-database-password)).

## 5. Backend và tài khoản <a href="#5-backend-and-accounts" id="5-backend-and-accounts"></a>

### "this name is already taken" / "wrong name or password" / "too many wrong tries" <a href="#this-name-is-already-taken-wrong-name-or-password-or-too-many-wrong-tries" id="this-name-is-already-taken-wrong-name-or-password-or-too-many-wrong-tries"></a>
- Tên đã đăng ký (không phân biệt hoa thường) / sai mật khẩu / 5 lần sai liên tiếp → khoá tên đó 60 giây (đợi một phút).

### Quên mật khẩu và mất mã khôi phục <a href="#forgot-the-password-and-lost-the-recovery-code" id="forgot-the-password-and-lost-the-recovery-code"></a>
- Không có công cụ đặt lại thủ công. Cách tạm: xoá tài khoản đó bằng SQL để đăng ký lại tên ([05, mục 7](operations/02-drain-and-accounts.md#7-accounts-and-player-data)).

### Mã khôi phục không hiện sau khi đăng ký <a href="#the-recovery-code-does-not-show-after-registering" id="the-recovery-code-does-not-show-after-registering"></a>
- Backend gửi mã đúng một lần, trong câu trả lời cho việc đăng ký, và chỉ lưu bản băm của nó. Nếu kết nối đứt trước khi câu trả lời tới nơi thì tài khoản đã có mà mã thì mất. Bạn vẫn đăng nhập được bằng mật khẩu, nhưng nếu quên luôn mật khẩu thì không ai khôi phục được. Nếu điều đó quan trọng, hãy đăng ký tài khoản khác.

### Bảng điểm trống / kỷ lục không lưu <a href="#the-scoreboard-is-empty-or-records-are-not-saved" id="the-scoreboard-is-empty-or-records-are-not-saved"></a>
- Pod phải nối được backend ở cổng 9602 (log pod phải có `[Backend] connected`). Không có → kiểm secret `fomoxa-backend-pod-key` và Service `backend-pods`: `kubectl get svc backend-pods -n fomoxa`.
- Người chơi khách (không tài khoản) vẫn lên bảng điểm nhưng kỷ lục không được lưu.

## 6. Kết nối của client <a href="#6-client-connection" id="6-client-connection"></a>

### Đăng nhập được nhưng vào phòng thì treo ở "Đang kết nối game server" <a href="#login-works-but-joining-a-room-hangs-at-connecting-to-the-game-server" id="login-works-but-joining-a-room-hangs-at-connecting-to-the-game-server"></a>
- Nguyên nhân thường gặp nhất: `public_address` sai. Directory trả về địa chỉ này cho client; chạy local phải là `127.0.0.1:7777`.
- Xử lý:

```bash
kubectl get configmap directory-config -n fomoxa -o jsonpath='{.data.directory\.toml}' | grep public_address
docker port k3d-fomoxa-serverlb | grep 7777
```

  Phải có `public_address = "127.0.0.1:7777"` và `7777/udp -> 0.0.0.0:7777`. Client ở máy khác: xem [05, mục 14](operations/05-scaling-security-backup.md#14-changing-the-public-address-publicaddress).

### Client Windows không nối được cụm trong WSL2 <a href="#a-windows-client-cannot-reach-a-cluster-in-wsl2" id="a-windows-client-cannot-reach-a-cluster-in-wsl2"></a>
- Triệu chứng: TCP 9600 đăng nhập được nhưng UDP 7777 không tới.
- Nguyên nhân: chuyển tiếp `localhost` của WSL2 không đáng tin với UDP. Docker Desktop (WSL Integration) publish cổng container ra thẳng `localhost` của Windows, kể cả UDP.
- Xử lý: dùng Docker Desktop thay vì Docker Engine tự cài trong WSL2 ([01, Bước 3A](getting-started/prepare-environment.md#3a-wsl2-ubuntu-on-windows-docker-desktop)); kiểm tra từ PowerShell Windows `Test-NetConnection 127.0.0.1 -Port 9600`. Cách khác: chạy client trong WSL2/Linux hoặc dùng cụm giả ([02](getting-started/quickstart-mock-cluster.md)).

### "No game server runs version X" <a href="#no-game-server-runs-version-x" id="no-game-server-runs-version-x"></a>
- Phiên bản client (`Player Settings → Version`, mặc định `1.0`) khác `FOMOXA_VERSION` của pod (`fleet.yaml`, mặc định `1.0`). Directory chỉ ghép pod cùng phiên bản (`filter = "pod.version == client.version"`). Cụm giả mặc định bỏ qua kiểm tra này.

### Lỗi bắt tay giao thức ("handshake failed" / "schema"), bản `MyGame.exe` cũ không vào được <a href="#handshake-or-schema-errors-an-old-mygameexe-cannot-get-in" id="handshake-or-schema-errors-an-old-mygameexe-cannot-get-in"></a>
- Bản build client cũ lệch "vân tay giao thức" với backend/pod mới. Build lại cả ba cùng lúc ([04, Sinh lại mã](unity-client.md#regenerating-code-after-changing-a-model-or-rpc)).

### Vào được phòng nhưng không thấy người khác / không có nhân vật <a href="#you-enter-a-room-but-see-nobody-or-have-no-character" id="you-enter-a-room-but-see-nobody-or-have-no-character"></a>
- Prefab chưa đăng ký với `NetworkManager`: chạy lại Tools → Demo → Rebuild Scene; Console không được có `[Demo] prefab:` lỗi ([04](unity-client.md#step-2-build-the-two-scenes-rebuild-scene)).

### Space làm thoát phòng <a href="#space-leaves-the-room" id="space-leaves-the-room"></a>
- HUD đang hiện và nút giữ focus. Bản hiện tại ẩn HUD khi đang chơi và các nút không nhận focus bàn phím; nếu vẫn gặp, build lại client từ mã mới nhất.

### Camera không đi theo nhân vật <a href="#the-camera-does-not-follow-the-character" id="the-camera-does-not-follow-the-character"></a>
- Console: có `[Player] spawn on client ... mine=True` không? Nếu không thì nhân vật của bạn chưa spawn (kết nối chưa vào pod). Dòng `[Camera] have not seen my character after 8 seconds` xác nhận điều đó.

## 7. TLS <a href="#7-tls" id="7-tls"></a>

| Triệu chứng | Nguyên nhân | Xử lý |
|---|---|---|
| "cannot connect to the backend: TlsRejected (...)" | pin trong client khác chứng chỉ server đang trình | lấy pin đúng: `openssl s_client -connect 127.0.0.1:9643 </dev/null 2>/dev/null \| openssl x509 -noout -fingerprint -sha256`, bỏ dấu `:`; hoặc `./scripts/gen-tls-cert.sh` in pin của file hiện có. Chứng chỉ đã tạo lại thì phải cập nhật pin ở mọi client |
| "cannot connect to the backend: Failed" khi dùng `-backend:...:9643` | proxy TLS không chạy hoặc cổng 9643 chưa được map | `kubectl get pods -n fomoxa \| grep tls-proxy`; `docker port k3d-fomoxa-serverlb \| grep 9643` (cluster tạo trước khi có cổng 9643 thì phải tạo lại) |
| `tls-proxy` `CrashLoopBackOff` | thiếu/sai secret `fomoxa-tls` | `kubectl get secret fomoxa-tls -n fomoxa`; tạo lại ([03, Bước 8](deploy/04-secrets.md#step-8-namespace-and-secrets)) |
| Muốn dùng chứng chỉ CA thật nhưng client vẫn đòi pin | để trống pin, truyền `-tls` | [05, mục 8.4](operations/03-tls-and-keys.md#84-production-with-a-domain-name) |

## 8. Giám sát và NetworkPolicy <a href="#8-monitoring-and-networkpolicy" id="8-monitoring-and-networkpolicy"></a>

### Prometheus target `DOWN` hoặc không có target <a href="#a-prometheus-target-is-down-or-there-are-no-targets" id="a-prometheus-target-is-down-or-there-are-no-targets"></a>
- Nguyên nhân: pod thiếu annotation `prometheus.io/scrape: "true"`; hoặc NetworkPolicy chặn namespace `monitoring`; hoặc pod chưa mở cổng metrics.
- Xử lý: `kubectl get pod <pod> -n fomoxa -o jsonpath='{.metadata.annotations}'`; trong pod: `kubectl exec -n fomoxa deploy/backend -- ...` (backend: cổng 9610), game server (cổng 9611). Nếu đã bật NetworkPolicy, policy `metrics-from-monitoring` phải có (xem `deploy/k8s/networkpolicy.yaml`).

### Sau khi bật NetworkPolicy có thứ không nối được <a href="#something-stopped-connecting-after-turning-on-networkpolicy" id="something-stopped-connecting-after-turning-on-networkpolicy"></a>
- Gỡ ngay để xác nhận nguyên nhân: `kubectl delete -f deploy/k8s/networkpolicy.yaml`. Nếu hết lỗi thì policy thiếu một luồng; xem bảng luồng ở đầu file đó.

### Grafana không có dữ liệu <a href="#grafana-shows-no-data" id="grafana-shows-no-data"></a>
- *Connections → Data sources → Prometheus → Save & test*; kiểm tra Prometheus `Status → Targets` trước.

## 9. Cụm giả và kiểm thử <a href="#9-mock-cluster-and-tests" id="9-mock-cluster-and-tests"></a>

| Triệu chứng | Xử lý |
|---|---|
| `Address already in use` khi chạy cụm giả | `ss -ltnp \| grep -E '9600\|9500\|9643\|9602'`; tắt cụm giả/ cụm k3d đang chạy; hoặc đổi cổng bằng `--players=`, `--directory=`... |
| `--selftest` thất bại ở "Dang ky trung ten" khi chạy vào backend thật | tài khoản được lưu lâu dài; selftest đã dùng tên ngẫu nhiên, nếu vẫn gặp thì chạy lại |
| `test-p5`: "Before joining there are already N Allocated pods" | còn người chơi cũ; đợi pod trống 30 giây tự tắt, hoặc `kubectl delete gs --all -n fomoxa` |
| `test-p5`: "Expected 2 Allocated pods but found 0" | client không vào được pod: xem [mục 6](#6-client-connection); đọc `logs/p5-k8s-*.log` |
| `test-real-backend.sh`: `Connection refused` ngay đầu selftest | backend chưa kịp lên (tăng `sleep 6` trong script) hoặc cổng 9600/9500 đang bị chiếm |
| `dotnet publish` lỗi NuGet | máy không ra được `api.nuget.org`; kiểm tra mạng/proxy |
| Build image .NET báo `NU1301` | container build không ra được Internet (proxy). Cấu hình proxy cho Docker daemon |

## Khi vẫn chưa tìm ra <a href="#if-you-still-cannot-find-it" id="if-you-still-cannot-find-it"></a>

Thu thập và gửi kèm khi báo lỗi:

```bash
kubectl get pods,svc,fleet,gs -n fomoxa -o wide
kubectl describe pod <failing-pod> -n fomoxa | tail -40
kubectl logs <failing-pod> -n fomoxa --tail=100
git rev-parse --short HEAD
```

Với client: file log của Unity (`%USERPROFILE%\AppData\LocalLow\<Company>\MyGame\Player.log` trên Windows) hoặc `-logFile` bạn đã truyền.
