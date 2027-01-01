# 05.2 Tắt game server an toàn (drain) và tài khoản người chơi

Lên đầu tài liệu: [05-VAN-HANH](README.md) · Trước: [01-trang-thai-va-cap-nhat.md](01-status-and-updates.md) · Tiếp: [03-tls-va-khoa.md](03-tls-and-keys.md)

## 6. Tắt game server an toàn (drain) <a href="#6-shutting-down-a-game-server-safely-drain" id="6-shutting-down-a-game-server-safely-drain"></a>

Mục tiêu: tắt hoặc thay một game server mà không cắt người đang chơi.

Cách hoạt động (đã cài trong `MyGame/Server~/Program.cs`): khi pod nhận `SIGTERM` (Kubernetes gửi khi xoá pod), game server gọi `RequestDrain` lên directory, directory ngừng gán người/phòng mới cho pod này -
rồi pod chờ hết người chơi mới thoát. Tối đa chờ `drain_seconds = 300` giây (directory ép dừng); Kubernetes cho pod `terminationGracePeriodSeconds: 360` giây trước khi `SIGKILL` (360 > 300 là ràng buộc bắt buộc).
Tín hiệu `SIGTERM` lần hai thì thoát ngay.

Thử:

```bash
# Find a GameServer that has players (STATE=Allocated)
kubectl get gs -n fomoxa
GS=<gameserver-name>

# Delete it and watch the log
kubectl delete gs "$GS" -n fomoxa --wait=false
kubectl logs -n fomoxa "$GS" -c fomoxa-server -f --tail=5
```

Kết quả mong đợi (khuôn dòng thật của chương trình):

```
[Pod] SIGTERM: requesting drain, waiting for players to leave (send the signal again to exit immediately)
...(players keep playing normally)...
[Pod] drain: no players left, exiting
[Pod] released arena:1
```

Với pod không có người (`Ready`), dòng cuối xuất hiện gần như ngay. Fleet tạo GameServer mới thay thế.

## 7. Tài khoản và dữ liệu người chơi <a href="#7-accounts-and-player-data" id="7-accounts-and-player-data"></a>

Tài khoản, mật khẩu (băm PBKDF2-SHA256, 120.000 vòng, salt riêng), mã khôi phục (chỉ lưu bản băm), kỷ lục và bạn bè là các hàng trong [cơ sở dữ liệu](../architecture/database-and-matchmaking.md#tables).

Người chơi tự lo tài khoản của mình trong game: đăng ký, đổi mật khẩu (thẻ Account), khôi phục mật khẩu đã quên (thẻ Forgot password với mã khôi phục), thêm bạn, và mời bạn vào phòng.

Người quản trị tra một tài khoản bằng SQL. Khoá `principal` là tên viết thường:

```bash
kubectl exec -it -n fomoxa deploy/postgres -- psql -U postgres -d fomoxa
```

```sql
select name, created_at, best_steps, matches from accounts where principal = 'ana';
select principal, other, state from friendships where principal = 'ana';
```

Chống dò mật khẩu: sai năm lần liên tiếp thì khoá tên đó 60 giây. Theo dõi metric `fomoxa_logins_total{result="fail"}` và cảnh báo `HighLoginFailures`.

Người chơi mất cả mật khẩu lẫn mã khôi phục thì không công cụ nào đặt lại được. Cách tạm là xoá tài khoản để họ đăng ký lại tên đó. Kỷ lục của họ sẽ mất:

```sql
delete from accounts where principal = 'ana';
delete from friendships where principal = 'ana' or other = 'ana';
```

Client đang đăng nhập vào tài khoản đã xoá vẫn giữ vé đăng nhập tối đa 12 giờ.

## Dưới nắp capô: đồng hồ của một lần drain <a href="#under-the-hood-the-clock-of-one-drain" id="under-the-hood-the-clock-of-one-drain"></a>

Các con số đều lấy từ `deploy/k8s/directory.yaml` và `fleet.yaml`:

```
t = 0      kubectl delete gs ... (or a rollout): Kubernetes sends SIGTERM
t = 0      the pod calls RequestDrain: the directory stops assigning new players and rooms to it
t = 0..300 the pod waits for current players to leave (drain_seconds = 300)
t = 300    the directory forces a stop if players remain
t = 360    Kubernetes sends SIGKILL (terminationGracePeriodSeconds = 360)
```

Vì sao 360 > 300: nếu hai số bằng nhau, Kubernetes có thể giết pod đúng lúc directory còn đang đóng phòng. Khoảng đệm 60 giây cho pod thời gian báo `Shutdown` với Agones và thoát gọn.

Theo dõi trạng thái trong lúc drain ở một cửa sổ khác:

```bash
kubectl get gs -n fomoxa -w
```

Bạn thấy GameServer cũ chuyển `Allocated` → `Shutdown`, và Fleet tạo cái mới `Starting` → `Ready`. Người chơi mới trong lúc đó được gán vào pod khác, nên số `Ready` tạm giảm một.

### Khi drain không kết thúc <a href="#when-a-drain-does-not-finish" id="when-a-drain-does-not-finish"></a>

| Dấu hiệu | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Pod `Terminating` đúng 6 phút rồi biến mất | người chơi không rời; hết hạn bị SIGKILL | bình thường; lần sau giảm `drain_seconds` hoặc báo người chơi |
| Log không có `requesting drain` | process không nhận SIGTERM (chạy qua shell bọc) | kiểm tra `ENTRYPOINT` của image gọi thẳng file chạy |
| Pod xoá ngay, người chơi bị rớt | dùng `--grace-period=0` hoặc `--force` | đừng dùng cờ đó với pod có người |
