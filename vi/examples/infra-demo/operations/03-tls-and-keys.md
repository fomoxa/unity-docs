# 05.3 TLS và các khoá

Lên đầu tài liệu: [05-VAN-HANH](README.md) · Trước: [02-drain-va-tai-khoan.md](02-drain-and-accounts.md) · Tiếp: [04-giam-sat.md](04-monitoring.md)

## TLS giữa client và backend <a href="#tls-between-client-and-backend" id="tls-between-client-and-backend"></a>

fRPC của backend không tự mã hoá, mà mật khẩu đăng nhập đi qua đường này, nên môi trường thật phải đi qua proxy TLS (`tls-proxy`, nginx, cổng 9643). Đường UDP game đã được mã hoá bằng ticket của Fomoxa, không cần thêm.

Xem toàn bộ đường đi và cấu hình nginx ở [Đường đi của lưu lượng và nơi cấu hình TLS](../deploy/traffic-and-tls.md).

### 8.1. Kiểm tra chứng chỉ proxy đang trình ra <a href="#81-see-which-certificate-the-proxy-presents" id="81-see-which-certificate-the-proxy-presents"></a>

```bash
# The fingerprint of the certificate the server PRESENTS (compare with the client's pin)
openssl s_client -connect 127.0.0.1:9643 -servername fomoxa.local </dev/null 2>/dev/null \
    | openssl x509 -noout -fingerprint -sha256 -subject
```

Kết quả mong đợi (chạy với đầu cuối TLS của cụm giả):

```
sha256 Fingerprint=C5:B5:02:A6:03:68:15:A3:9E:6E:60:AC:21:39:86:51:BF:FB:9A:D4:FF:19:BD:D5:C6:39:7D:9F:F7:4C:51:67
subject=CN = fomoxa-mock
```

Bỏ dấu `:` là ra chính xác chuỗi `-tlspin:` của client (`C5B502A6...5167`).

### 8.2. Đổi chứng chỉ (tạo mới, nạp vào cluster, restart proxy) <a href="#82-replace-the-certificate" id="82-replace-the-certificate"></a>

```bash
./scripts/gen-tls-cert.sh -f                     # recreate tls.crt and tls.key, print the NEW pin
kubectl create secret tls fomoxa-tls -n fomoxa \
    --cert=deploy/secrets/tls/tls.crt --key=deploy/secrets/tls/tls.key \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/tls-proxy -n fomoxa
```

Sau đó cập nhật pin trong mọi client (`-tlspin:` hoặc ô *Tls Pin Sha256* của `RoomJoiner`), nếu không client sẽ từ chối với "vân tay chứng chỉ không khớp".

### 8.3. Chỉ cho phép đường mã hoá <a href="#83-allow-only-the-encrypted-path" id="83-allow-only-the-encrypted-path"></a>

```bash
kubectl patch svc backend -n fomoxa -p '{"spec":{"type":"ClusterIP"}}'     # close 9600 to the outside
# (or on first run: TLS_ONLY=1 ./scripts/k8s-up.sh)
```

Sau đó client bắt buộc dùng `-backend:127.0.0.1:9643 -tlspin:...`. Nhớ rằng cụm tạo bằng k3d vẫn map cổng 9600 vào máy (Service không còn LoadBalancer nên không có gì sau cổng đó).
Hoàn tác: `kubectl apply -f deploy/k8s/backend.yaml`.

### 8.4. Môi trường thật (có tên miền) <a href="#84-production-with-a-domain-name" id="84-production-with-a-domain-name"></a>

Dùng chứng chỉ do CA công cộng cấp (ví dụ cert-manager + Let's Encrypt) cho secret `fomoxa-tls`; khi đó không cần pin (client dùng bộ gốc Mozilla có sẵn: chỉ truyền `-tls`).
Đặt tên miền trỏ vào IP của Service `tls-proxy`. Chứng chỉ phải có đúng tên miền trong SAN.

## Khoá ký vé <a href="#the-ticket-key" id="the-ticket-key"></a>

Backend ký [vé đăng nhập](../architecture/backend.md#login-tickets) của người chơi bằng `deploy/secrets/ticket`. Mọi backend cần cùng một khoá. Ai có khoá này thì đăng nhập được thành bất kỳ người chơi nào, nên hãy thay khi nghi nó đã lộ.

Cách nhanh sẽ đẩy mọi người ra: ghi khoá mới vào `deploy/secrets/ticket`, chạy `./scripts/gen-k8s-secrets.sh` rồi restart backend.

Muốn người chơi không phải đăng nhập lại thì restart backend ba lần:

```bash
# 1) accept the new key, but keep signing with the old one
openssl rand -hex 32 | tr -d '\n' > deploy/secrets/ticket.next
kubectl create secret generic fomoxa-backend-keys -n fomoxa \
    --from-file=backend=deploy/secrets/directory/backend \
    --from-file=backend-pod=deploy/secrets/backend-pod \
    --from-file=ticket=deploy/secrets/ticket \
    --from-file=ticket-accepted=deploy/secrets/ticket.next \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl set env deployment/backend -n fomoxa Fomoxa__Tickets__AcceptedKey__File=/secrets/backend/ticket-accepted
kubectl rollout restart deployment/backend -n fomoxa
```

2. Đổi chỗ hai file, để khoá mới ký còn khoá cũ vẫn được nhận. Tạo lại secret và restart.
3. Sau 12 giờ, là thời hạn của vé, bỏ khoá thứ hai: chạy `./scripts/gen-k8s-secrets.sh`, rồi `kubectl set env deployment/backend -n fomoxa Fomoxa__Tickets__AcceptedKey__File-`.

## Mật khẩu cơ sở dữ liệu <a href="#the-database-password" id="the-database-password"></a>

Postgres chỉ đọc mật khẩu từ secret `fomoxa-database` một lần, lúc volume còn rỗng. Chỉ đổi secret thì backend không vào được nữa. Hãy đổi trong Postgres trước:

```bash
NEW=$(openssl rand -hex 16)
kubectl exec -n fomoxa deploy/postgres -- psql -U postgres -c "alter user postgres password '$NEW'"
printf %s "$NEW" > deploy/secrets/database/password
kubectl create secret generic fomoxa-database -n fomoxa \
    --from-file=password=deploy/secrets/database/password \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/backend -n fomoxa
```

`deploy/compose.yaml`, chỉ dùng khi phát triển ở máy, có mật khẩu cố định `localdb` và chỉ nghe ở `127.0.0.1`.
