# 03.5 Apply manifest theo thứ tự

Lên đầu tài liệu: [03-TRIEN-KHAI-K8S](README.md) · Trước: [04-secrets.md](04-secrets.md) · Tiếp: [06-kiem-tra-cum.md](06-verify-cluster.md)

## Bước 9. Apply manifest theo thứ tự <a href="#step-9-apply-the-manifests-in-order" id="step-9-apply-the-manifests-in-order"></a>

Mục tiêu: tạo các dịch vụ, mỗi dịch vụ đợi sẵn sàng rồi mới sang dịch vụ tiếp theo (vì có phụ thuộc: Nakama cần Postgres; backend cần directory và Nakama; game server cần directory và backend).

`kubectl apply -f <file>` đọc YAML mô tả "trạng thái mong muốn" và cập nhật cluster cho khớp; chạy lại nhiều lần an toàn.

### 9.1. Postgres (cơ sở dữ liệu của Nakama) <a href="#91-postgres-nakamas-database" id="91-postgres-nakamas-database"></a>

```bash
kubectl apply -f deploy/k8s/postgres.yaml
kubectl rollout status deployment/postgres -n fomoxa --timeout=120s
kubectl wait --for=condition=Ready pod -l app=postgres -n fomoxa --timeout=120s
```

Ý nghĩa: tạo PersistentVolumeClaim (ổ đĩa 1 GiB), Deployment và Service `postgres:5432`. `rollout status` đợi bản triển khai xong; `kubectl wait --for=condition=Ready` đợi pod báo sẵn sàng (readiness probe `pg_isready`).

Kết quả mong đợi:

```
persistentvolumeclaim/postgres-data created
deployment.apps/postgres created
service/postgres created
deployment "postgres" successfully rolled out
pod/postgres-6d8f9c7b5-x2k4m condition met
```

### 9.2. Nakama (ghép trận + kho tài khoản) <a href="#92-nakama-matchmaking-and-the-account-store" id="92-nakama-matchmaking-and-the-account-store"></a>

```bash
kubectl apply -f deploy/k8s/nakama.yaml
kubectl rollout status deployment/nakama -n fomoxa --timeout=180s
kubectl wait --for=condition=Ready pod -l app=nakama -n fomoxa --timeout=180s
```

Ý nghĩa: `nakama.yaml` gồm ConfigMap `nakama-modules` (chứa `main.lua`, logic ghép trận và kho key-value), Deployment và hai Service: `nakama` (API 7350, kiểu `LoadBalancer`) và `nakama-console` (7351, chỉ trong cluster).
Pod chạy một *initContainer* `migrate` (tạo bảng trong Postgres) trước rồi mới tới container chính. Khoá lấy từ secret `fomoxa-nakama`.

Kiểm tra: `kubectl logs deploy/nakama -n fomoxa | grep -i "fomoxa match"` → dòng `fomoxa match module loaded (auto pool supported)` (module Lua đã nạp).

### 9.3. Directory <a href="#93-directory" id="93-directory"></a>

```bash
kubectl apply -f deploy/k8s/directory.yaml
kubectl rollout status deployment/directory -n fomoxa --timeout=120s
```

Ý nghĩa: ConfigMap `directory-config` chứa `directory.toml`, trong đó có `public_address = "127.0.0.1:7777"`, địa chỉ gateway mà *client* thấy (xem [08, mục cấu hình](../reference.md#2-directory-and-gateway-settings)).
Service `directory` mở 9500 (pod/backend/gateway nối vào) và 9501 (admin).

### 9.4. Gateway <a href="#94-gateway" id="94-gateway"></a>

```bash
kubectl apply -f deploy/k8s/gateway.yaml
kubectl rollout status deployment/gateway -n fomoxa --timeout=120s
```

Ý nghĩa: gateway nghe UDP 7777 (Service `LoadBalancer`), hỏi directory pod nào giữ phòng nào rồi chuyển tiếp gói tin. Nó chỉ mount khoá `gateway` (không thấy khoá `root`/`admin`).

### 9.5. Backend <a href="#95-backend" id="95-backend"></a>

```bash
kubectl apply -f deploy/k8s/backend.yaml
kubectl rollout status deployment/backend -n fomoxa --timeout=120s
```

Ý nghĩa: backend nghe TCP 9600 (người chơi) và 9601 (WebSocket) qua Service `LoadBalancer`; cổng 9602 (pod báo cáo) chỉ qua Service `backend-pods` (ClusterIP) nên không lộ ra ngoài. Nó nối Nakama (khoá từ secret) và directory.
Probe sức khoẻ chạy công cụ `fomoxa-rpc-health` trong container.

### 9.6. Proxy TLS (cổng 9643) <a href="#96-tls-proxy-port-9643" id="96-tls-proxy-port-9643"></a>

```bash
kubectl apply -f deploy/k8s/tls-proxy.yaml
kubectl rollout status deployment/tls-proxy -n fomoxa --timeout=120s
```

Ý nghĩa: nginx giải mã TLS ở cổng 9643 (chứng chỉ từ secret `fomoxa-tls`) rồi chuyển byte thô tới `backend:9600`. Đây là lớp bảo vệ mật khẩu đăng nhập khi đi qua mạng.

### 9.7. Fleet game server (Agones) <a href="#97-the-game-server-fleet-agones" id="97-the-game-server-fleet-agones"></a>

```bash
kubectl apply -f deploy/k8s/fleet.yaml
kubectl wait --for=jsonpath='{.status.readyReplicas}'=4 fleet/fomoxa-server -n fomoxa --timeout=300s
```

Ý nghĩa: `Fleet` là "bể" game server; `replicas: 4` → Agones tạo 4 `GameServer`, mỗi cái là một pod có 2 container (`fomoxa-server` và sidecar của Agones). Mỗi pod đăng ký với directory, giữ một phòng trong `arena:1..16`.
Lệnh chờ theo dõi `.status.readyReplicas` của Fleet vì Agones không dùng `conditions`.

File này còn tạo ServiceAccount `agones-sdk` và một RoleBinding trong namespace `fomoxa`. Agones chỉ tạo tài khoản đó trong các namespace ghi ở thiết lập `gameservers.namespaces` (mặc định là `default`), và thiếu nó thì không pod game server nào chạy được.

Kết quả mong đợi:

```
serviceaccount/agones-sdk created
rolebinding.rbac.authorization.k8s.io/agones-sdk-access created
fleet.agones.dev/fomoxa-server created
fleet.agones.dev/fomoxa-server condition met
```

Hoặc chạy gọn cho cả Bước 8-9: `./scripts/k8s-up.sh` (sau khi cluster, Agones và image đã sẵn sàng nó apply đúng thứ tự trên, `rollout status` từng deployment rồi đợi game server sẵn sàng).

Lỗi thường gặp (chung Bước 9):

| Triệu chứng | Cách xử lý |
|---|---|
| Pod `ImagePullBackOff` / `ErrImagePull` | image chưa import vào k3d (Bước 7). `kubectl describe pod <tên> -n fomoxa` |
| Pod `CreateContainerConfigError` | thiếu secret (Bước 8): `kubectl describe pod ...` ghi rõ tên secret thiếu |
| Pod `CrashLoopBackOff` | `kubectl logs <pod> -n fomoxa --previous` xem lỗi (thường là khoá sai/thiếu, hoặc dịch vụ phụ thuộc chưa lên) |
| Nakama `Init:Error` | initContainer `migrate` không nối được Postgres: `kubectl logs deploy/nakama -n fomoxa -c migrate`; thường do mật khẩu DB lệch với dữ liệu cũ trong volume ([07](../troubleshooting.md#changing-the-db-password-stops-nakama-from-starting)) |
| Fleet có `CURRENT 4` nhưng không có pod, event ghi `serviceaccount "agones-sdk" not found` | namespace thiếu ServiceAccount: `kubectl apply -f deploy/k8s/fleet.yaml` sẽ tạo |
| GameServer mãi `Starting` | `kubectl logs <gs-pod> -n fomoxa -c fomoxa-server`; thường pod không nối được directory (9500) |

