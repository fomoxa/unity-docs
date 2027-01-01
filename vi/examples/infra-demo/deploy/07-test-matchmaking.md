# 03.7 Kiểm tra ghép trận

Lên đầu tài liệu: [03-TRIEN-KHAI-K8S](README.md) · Trước: [06-kiem-tra-cum.md](06-verify-cluster.md) · Tiếp: [08-test-client-va-don-dep.md](08-test-client-and-cleanup.md)

## Bước 12. Kiểm tra ghép trận <a href="#step-12-test-the-matchmaking" id="step-12-test-the-matchmaking"></a>

Mục tiêu: cho thấy backend ghép người chơi, cho mỗi cặp một phòng riêng, và không cho phòng khi chỉ có một người. Bước này không cần Unity, nhưng cần .NET 10 SDK ([01, Bước 7](../getting-started/prepare-environment.md#step-7-install-the-net-10-sdk)).

```bash
./scripts/test-pairs.sh
```

Script mở kết nối fRPC thật tới `127.0.0.1:9600`, như client vẫn làm. Bốn khách đăng nhập và xin `auto` cùng một lúc. Sau đó khách thứ năm xin một phòng không có ai và chờ 15 giây mà không được gì. Với cụm ở máy khác, hãy đưa địa chỉ của nó: `./scripts/test-pairs.sh 203.0.113.42:9600`.

Kết quả mong đợi:

```
[lobby] OK   4 players searching at once are all matched 
[lobby] OK   Every match has two players and a room of its own (2 rooms)
[lobby] wait for a match: median 0.54 s, 95% 0.57 s, longest 0.57 s
[lobby] OK   A player alone gets no room 
[lobby] ALL PASSED
```

Xem backend đã làm gì:

```bash
kubectl logs deploy/backend -n fomoxa --tail=20 | grep -E "Match|Lobby"
```

```
[Match] p4f2c6b1 + p4f2c6b0 -> arena:1
[Lobby] p4f2c6b0 asked for auto -> arena:1 at 127.0.0.1:7777
```

Các tên là ngẫu nhiên. Mỗi dòng `[Match]` là một giao dịch đưa hai người vào một phòng, và mỗi dòng `[Lobby]` là câu trả lời mà một người nhận. `127.0.0.1:7777` là gateway, lấy từ `public_address`.

[Cách ghép cặp](../architecture/database-and-matchmaking.md#matchmaking) giải thích từng bước và chỉ cách xem các bảng.

Để kiểm cả game server và gateway, hãy cho hai bot vào:

```bash
./scripts/test-bots.sh
```

Chúng được ghép với nhau, chơi 25 giây qua UDP mã hóa đi qua gateway, rồi kiểm tra cơ sở dữ liệu có kỷ lục của chúng. Dòng cuối của mỗi bot là `[bot] ALL PASSED`.

Lỗi thường gặp:

| Triệu chứng | Cách xử lý |
|---|---|
| `the database is not responding` | Postgres chưa lên, hoặc backend không đăng nhập được vào nó: `kubectl logs deploy/backend -n fomoxa \| grep Database` |
| `no match found for auto within 15 seconds` | chưa pod nào báo phòng trống. Kiểm tra các GameServer đã `Ready` và log của chúng có `[Backend] connected` |
| Kết nối bị từ chối | không có gì chuyển tiếp cổng 9600. Xem lại [Bước 11](06-verify-cluster.md#step-11-check-from-the-clients-side) |
