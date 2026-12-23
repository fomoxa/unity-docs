# Ownership

Mọi object đã spawn đều có một owner, là peer id của một client hoặc 0 khi server sở hữu object. Owner là client mà object thuộc về, thường là người chơi điều khiển nhân vật đó. Ownership không chuyển authority sang client đó, như [authority](../concepts/authority.md) giải thích.

## Owner được gì <a href="#what-the-owner-gets" id="what-the-owner-gets"></a>

Owner được gọi server RPC của object, còn client khác chỉ được gọi những RPC khai báo `RequireOwnership = false`. Nếu object có input model, owner dự đoán nó, và server chỉ chấp nhận input cho object từ owner.

Owner cũng luôn observe object, bất kể observer rule nói gì, miễn là nó đã load network scene chứa object. Với [`DistanceRule`](observers.md#distancerule), các object mà một peer sở hữu là những điểm từ đó nó observe mọi thứ khác.

## Đặt owner <a href="#setting-the-owner" id="setting-the-owner"></a>

Bạn truyền owner khi spawn:

```csharp
manager.ServerManager.Spawn(player, peerId);
```

Để đổi owner sau đó, gọi `ChangeOwner` trên server:

```csharp
bool changed = manager.ServerManager.ChangeOwner(car, driverPeerId);
```

`ChangeOwner` trả về false khi server này không spawn object đó hoặc khi owner mới không phải một peer đang kết nối ở trạng thái `Started`. Truyền 0 sẽ trao object cho server.

```mermaid
sequenceDiagram
    participant Code as Code của bạn
    participant Server
    participant Old as Owner cũ
    participant New as Owner mới
    participant Others as Các observer khác
    Code->>Server: ChangeOwner(car, driverPeerId)
    Server->>Others: đổi owner
    Server->>Old: đổi owner, hoặc despawn nếu rule không còn cho nó observe
    Server->>New: đổi owner, hoặc spawn nếu trước đó nó chưa observe object
    Note over Server: bỏ input đang đệm cho object<br/>OnOwnerChangedServer(previousOwnerId)
    Note over Old,Others: OnOwnerChangedClient(previousOwnerId)<br/>trên mỗi client nhận được message đổi owner
```

Sau khi đổi, server gọi `OnOwnerChangedServer(previousOwnerId)` và mọi client đang observe gọi `OnOwnerChangedClient(previousOwnerId)`. Owner mới bắt đầu observe object nếu trước đó chưa observe, và owner cũ không còn thỏa observer rule sẽ thôi observe.

Đổi owner cũng đặt lại prediction. Server bỏ input đã đệm cho object, owner cũ thôi dự đoán nó, và owner mới bắt đầu dự đoán khi server đã gửi cho nó state đầu tiên. Client tự [nhận owner](#taking-ownership-from-a-client) thì bắt đầu dự đoán ngay.

## Nhận owner từ client <a href="#taking-ownership-from-a-client" id="taking-ownership-from-a-client"></a>

Client có thể tự làm owner của một object mà không chờ server, ví dụ khi người chơi nhặt quả bóng. Bật Allow Take Ownership trên `NetworkObject` của prefab, rồi gọi `TakeOwnership` trên client:

```csharp
ball.TakeOwnership();
```

Client thành owner ngay: `IsOwner` chuyển thành true và `OnOwnerChangedClient` chạy. Nếu object có input model, client bắt đầu dự đoán nó ngay. Input tới server trước khi server nhận yêu cầu bị bỏ và phát `ServerManager.OnInputRejected`, và client coi state đầu tiên nhận từ server là một lần sửa.

Server kiểm Allow Take Ownership trên instance của chính nó, kiểm client có observe object không, rồi gọi `ServerManager.OwnershipRequestFilter`:

```csharp
manager.ServerManager.OwnershipRequestFilter = (peerId, networkObject) => !lockedObjects.Contains(networkObject);
```

Khi server nhận, nó đổi owner bằng `ChangeOwner`, và client khác thấy một lần đổi owner bình thường. Khi server từ chối, client trở về owner mà server biết, với thêm một `OnOwnerChangedClient`, rồi phát `ClientManager.OnOwnershipRejected`. Server ghi cảnh báo cho yêu cầu sai luật; hàm lọc trả false thì không ghi gì.

Trong lúc một yêu cầu chờ trả lời, client ghi lại các lần đổi owner từ server mà không hiện chúng. Khi trả lời cuối cùng tới, client hiện owner theo server và chỉ gọi `OnOwnerChangedClient` khi owner đó khác owner đang hiện. Trên host, `TakeOwnership` hỏi thẳng server.

## Đọc owner <a href="#reading-the-owner" id="reading-the-owner"></a>

| Member | Ở đâu | Ý nghĩa |
|---|---|---|
| `NetworkObject.OwnerId` | Server và client | Peer id của owner, 0 với server |
| `NetworkObject.IsOwner` | Client | True trên client của owner, kể cả client của host |
| `ClientManager.LocalPeerId` | Client | Peer id của chính client, để so với `OwnerId`; 0 trước khi server chấp nhận client |

## Khi owner ngắt kết nối <a href="#when-the-owner-disconnects" id="when-the-owner-disconnects"></a>

Mặc định server despawn mọi object thuộc về peer vừa ngắt kết nối. Để giữ object lại, hãy tắt Despawn With Owner trên `NetworkObject` hoặc đặt `DespawnWithOwner = false` từ code. Object khi đó chuyển sang do server sở hữu, và `OnOwnerChangedServer` chạy với owner cũ làm `previousOwnerId`.

```csharp
public override void OnOwnerChangedServer(ulong previousOwnerId)
{
    if (NetworkObject.OwnerId == 0)
    {
        Debug.Log($"{name} lost its owner {previousOwnerId} and stays in the world");
    }
}
```

Ownership là một thuộc tính của [NetworkObject](network-object.md), và các hướng dẫn [RPC](../messaging/rpc.md) và [input](../prediction/input.md) mô tả chi tiết hơn các phép kiểm tra ownership.
