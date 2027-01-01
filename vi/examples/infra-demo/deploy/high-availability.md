# 03.11 Tính sẵn sàng cao: ba backend và ba node cơ sở dữ liệu

Lên mục lục: [03-TRIEN-KHAI-K8S](README.md) · Trước: [traffic-and-tls.md](traffic-and-tls.md)

Cách dựng thường có mỗi thứ một bản, dễ theo dõi và vừa một chiếc laptop. Trang này dựng cụm có ba backend và ba node cơ sở dữ liệu, rồi cho thấy người chơi nhận ra điều gì khi một phần của nó dừng.

## Khởi động <a href="#start-it" id="start-it"></a>

Bạn cần khoảng 8 GB bộ nhớ cho Docker. Nếu đang có cụm chạy thì xoá nó trước, vì số máy được cố định lúc k3d tạo cụm.

```bash
./scripts/k8s-down.sh
HA=1 ./scripts/k8s-up.sh            # Windows: scripts\k8s-up.ps1 -HA
```

Thêm `--build` nếu bạn chưa build các image. Khi không phải build, trên máy dùng để kiểm các trang này, cụm lên trong khoảng 4 phút.

| | Thường | `HA=1` |
|---|---|---|
| Máy k3d (container đóng vai node của Kubernetes) | 1 | 3 |
| Backend | 1 | 3, trên các máy khác nhau |
| Cơ sở dữ liệu | Postgres | [YugabyteDB](https://www.yugabyte.com/), 3 node, mỗi hàng có 3 bản |
| Directory | 1 | 1, được dời sang máy khác khi máy của nó mất |
| Gateway | 1 | 1 |
| Game server | 4 | 4 |

**Kiểm tra:** ba pod `backend` và ba pod `yugabyte` ở trạng thái `Running`, còn `yugabyte-database` là `Completed`:

```bash
kubectl get pods -n fomoxa -o wide
./scripts/test-pairs.sh
```

Các manifest nằm trong `deploy/k8s-ha/`. Chúng dùng lại `deploy/k8s/backend.yaml`, nên sửa ở đó thì có tác dụng cho cả hai cách dựng. Để xem kết quả mà không áp dụng:

```bash
kubectl kustomize --load-restrictor LoadRestrictionsNone deploy/k8s-ha
```

## Người chơi nhận ra điều gì <a href="#what-players-notice" id="what-players-notice"></a>

| Cái gì dừng | Sảnh | Trận đang chơi |
|---|---|---|
| Một backend | nối lại tới backend khác bằng [vé đăng nhập](../architecture/backend.md#login-tickets), không cần mật khẩu | chạy tiếp |
| Một node cơ sở dữ liệu | lời gọi có thể mất vài giây trong lúc node khác nhận việc. Dữ liệu backend đã xác nhận vẫn còn | chạy tiếp |
| Directory | vào phòng phải chờ tới khi directory quay lại | chạy tiếp |
| Một game server | | trận trên đó mất |
| Gateway | | lưu lượng game dừng tới khi gateway quay lại |
| Cả một máy | tất cả các điều trên, với những gì chạy trên máy đó | xem bên dưới |

Ba máy trên cùng một máy tính chịu được việc mất một trong ba, nhưng không chịu được việc mất cả máy tính. Muốn vậy cần ba máy thật.

## Thử <a href="#try-it" id="try-it"></a>

### Dừng một backend <a href="#stop-a-backend" id="stop-a-backend"></a>

Đăng nhập bằng một client, rồi thay lần lượt các backend:

```bash
kubectl rollout restart deployment/backend -n fomoxa
```

Sảnh báo đang nối lại rồi tự quay lại. Trận đang chơi không dừng.

### Dừng một node cơ sở dữ liệu <a href="#stop-a-database-node" id="stop-a-database-node"></a>

```bash
kubectl delete pod yugabyte-1 -n fomoxa --grace-period=0 --force
./scripts/test-pairs.sh
```

Ghép trận vẫn chạy. `fomoxa_database_retries_total` trong [metrics của backend](../operations/04-monitoring.md#103-fomoxas-metrics) đếm số việc phải chạy lại.

### Dừng cả một máy <a href="#stop-a-whole-machine" id="stop-a-whole-machine"></a>

Tìm máy đang chạy directory rồi dừng nó. Đừng dừng `k3d-fomoxa-server-0`: chỉ máy này chạy phần điều khiển, và không có nó thì Kubernetes không dời được gì.

```bash
kubectl get pods -n fomoxa -o wide
docker kill k3d-fomoxa-agent-0          # the machine with the directory, if it is not server-0
kubectl get pods -n fomoxa -o wide -w
```

Trong lần thử của chúng tôi, máy đó chứa directory, một backend và một node cơ sở dữ liệu, và có hai client đang chơi:

| Thời gian sau khi dừng | Chuyện xảy ra |
|---|---|
| ngay lập tức | cả hai client mất kết nối sảnh và nối lại bằng vé đăng nhập |
| khoảng 20 giây | một client mất trận, client kia chơi tiếp |
| 54 giây | directory chạy trên máy khác |
| 10 giây sau đó | directory lại phát phòng, và các cặp mới có trận trong 1 giây |

Client mất trận không nằm trên máy bị dừng. k3d rải lưu lượng UDP đi vào qua mọi máy, và gói tin của client này đi qua đúng máy đã dừng. Trên cụm thật, chuyện này có xảy ra không tuỳ vào load balancer phía trước.

Tới khi Kubernetes đánh dấu máy đã mất, ở đây là khoảng 45 giây, một kết nối mới vẫn có thể bị đưa tới backend trên máy đó và hết giờ. Client tự thử lại.

Bật lại máy bằng `docker start k3d-fomoxa-agent-0`. Node cơ sở dữ liệu của nó tự đuổi kịp.

## Directory <a href="#the-directory" id="the-directory"></a>

Directory giữ danh sách phòng trong bộ nhớ, và chỉ có một bản. Sau khi khởi động lại, nó không biết phòng nào cho tới khi các game server đăng ký lại, mất một hai giây. Trong khoảng đó, một phòng đang có người có thể bị giao cho game server khác.

`settle_seconds = 10` trong `directory.yaml` ngăn việc đó. Trong 10 giây sau khi khởi động, directory không phát phòng mới. Nó trả `UNAVAILABLE`, và backend hỏi lại trong tối đa 14 giây, nên người chơi chỉ phải chờ lâu hơn một chút. Phòng nào mà game server đã đăng ký lại thì được trả lời ngay.

Manifest cũng bảo Kubernetes dời directory 5 giây sau khi nhận ra máy đã mất. Mặc định là 5 phút.

## Cơ sở dữ liệu <a href="#the-database" id="the-database"></a>

Mỗi pod `yugabyte-N` là một node, có volume riêng. Mỗi hàng có ba bản, và một lượt ghi được xác nhận khi hai bản đã có nó, nên một node vắng mặt cũng không sao.

Backend ghi cả ba node trong chuỗi kết nối và chuyển sang node khác khi một node không trả lời. Một job, `yugabyte-database`, đặt mật khẩu lấy từ secret `fomoxa-database` và tạo cơ sở dữ liệu `fomoxa`.

Để sao lưu:

```bash
mkdir -p backups
PASSWORD=$(kubectl get secret fomoxa-database -n fomoxa -o jsonpath='{.data.password}' | base64 -d)
kubectl exec -n fomoxa yugabyte-0 -c tserver -- env PGPASSWORD="$PASSWORD" \
    postgres/bin/ysql_dump -h 127.0.0.1 -p 5433 -U yugabyte fomoxa > "backups/fomoxa-$(date +%Y%m%d-%H%M).sql"
```

Hai cách dựng không dùng chung dữ liệu. Chuyển từ Postgres sang ba node thì bắt đầu với danh sách tài khoản rỗng.

## Thử không cần Kubernetes <a href="#test-it-without-kubernetes" id="test-it-without-kubernetes"></a>

`./scripts/test-ha.sh` và `./scripts/test-directory-restart.sh` làm hỏng cùng các phần đó trên một máy rồi tự kiểm kết quả ([06, mục 8](../testing.md#8-failures)). Trong một lượt chạy `test-ha.sh`, 40 người chơi tìm trận 231 lần trong khi một backend rồi một node cơ sở dữ liệu bị giết. Lượt tìm nào cũng có trận, chờ lâu nhất 8,3 giây, và 115 trong 116 trận đủ cả hai người. Không ai phải gõ lại mật khẩu, và đủ cả 275 tài khoản đã xác nhận.

## Lỗi thường gặp <a href="#common-errors" id="common-errors"></a>

| Triệu chứng | Cách xử lý |
|---|---|
| Pod `yugabyte` đứng ở `Init:0/1` | nó chờ hai node kia trước lần khởi động đầu. Xem vì sao chúng chưa lên: `kubectl describe pod yugabyte-0 -n fomoxa` |
| Pod `yugabyte` ở `Pending` hoặc `OOMKilled` | thiếu bộ nhớ. Cho Docker 8 GB trở lên |
| `yugabyte-database` không hoàn tất | `kubectl logs job/yugabyte-database -n fomoxa`. Nó chờ tới khi các node nhận kết nối |
| Cụm chỉ có một máy | cụm được tạo khi chưa có `HA=1`. Chạy `./scripts/k8s-down.sh` rồi dựng lại |
