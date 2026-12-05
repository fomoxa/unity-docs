# Server, client và message

Trang này mô tả ai nói chuyện với ai, một message là gì, và message được xếp hàng, đóng gói và giữ cho kết nối sống như thế nào.

## Server và peer <a href="#server-and-peers" id="server-and-peers"></a>

Một game có một server và số client bất kỳ. Server nắm game state và quyết định chuyện gì xảy ra. Client gửi yêu cầu và input, rồi hiển thị những gì server gửi về. Host là một server và một client chạy chung một tiến trình.

Server cấp cho mỗi client đang kết nối một peer id, kiểu `ulong` và không bao giờ bằng 0, vì peer id 0 nghĩa là "không có peer". Một object có owner 0 vì thế thuộc về server. Một client chỉ có một phía từ xa là server, nên các event mang peer id đều báo 0 trên client.

## Message là model <a href="#messages-are-models" id="messages-are-models"></a>

Mọi thứ package gửi đi đều là model: một class C# đánh dấu bằng `[Network]` và `[Codec]`, có codec do `fomoxac` sinh ra. Điều này đúng với message của chính package, như message spawn, despawn, state và transform, và với tham số RPC, state và input của bạn.

Mỗi cặp model và codec có một message id, và `NetSchema` sinh ra liệt kê mọi message id cùng một fingerprint của layout. Trong lúc handshake, Fomoxa.Net so schema của client với schema của server, từng message một. Một model được phép có thêm field ở cuối ở một bên; mọi khác biệt khác làm Fomoxa.Net từ chối kết nối với `HandshakeFailure.SchemaConflict`. [Model và codec](../messaging/models.md) hướng dẫn cách khai báo chúng.

## Ba loại message <a href="#three-kinds-of-message" id="three-kinds-of-message"></a>

| Loại | Gửi tới | Ví dụ | Hướng dẫn |
|---|---|---|---|
| System message | Package ở phía bên kia | Spawn, despawn, đổi owner, ping đồng hồ, xác nhận | Không dùng trực tiếp |
| Object message | Một `NetworkBehaviour` của một `NetworkObject` | RPC, state, cập nhật transform, input | [RPC](../messaging/rpc.md), [State](../synchronization/state.md) |
| Plain message | Handler đăng ký cho message id của nó | Message của game gửi bằng `ClientManager.Send` | [Raw message](../messaging/messages.md) |

Một object message mang một header 5 byte phía trước model: object id 4 byte và behaviour index 1 byte của component đích. Các object message cùng message id có thể đi chung với header ngắn hơn, xem [hàng đợi gửi và bundle](#send-queue-and-bundles).

## Channel <a href="#channels" id="channels"></a>

Mỗi message id có một channel.

- `Unreliable`, giá trị mặc định, cho phép message bị mất hoặc tới sai thứ tự so với các message khác.
- `ReliableOrdered` giao message đúng một lần, theo đúng thứ tự gửi so với mọi message tin cậy khác của cùng kết nối. Mỗi message tin cậy mang một số thứ tự 2 byte, bên nhận xác nhận nó, và bên gửi gửi lại cho tới khi nhận được xác nhận.

Một model khai báo channel bằng `[NetworkChannel]`, như mô tả trong [channel và độ tin cậy](../messaging/channels.md).

## Hàng đợi gửi và bundle <a href="#send-queue-and-bundles" id="send-queue-and-bundles"></a>

Một lệnh gửi không ghi ra mạng ngay. Nó thêm message vào hàng đợi gửi của kết nối và trả về một `SendResult`. `NetworkManager` flush các hàng đợi sau đó: mỗi tick một lần ở timing mode Tick, hoặc một lần ở cuối mỗi frame ở timing mode Variable.

<figure><img src="../.gitbook/assets/diagrams/send-queue.svg" alt="Các lệnh như SendServerRpc, thay đổi state, cập nhật transform và Send đi vào hàng đợi gửi của một kết nối. Hàng đợi có giới hạn: Message Capacity 1024 message, Byte Capacity 1 MiB và Reliable Window 1024 message chưa được xác nhận. Mỗi tick, hàng đợi được flush thành các bundle, mỗi bundle là một frame của transport, tối đa bằng frame budget: 1200 byte với UDP, frame lớn nhất của Fomoxa với TCP và WebSocket."><figcaption><p>Message chờ trong hàng đợi của từng kết nối và rời đi theo bundle.</p></figcaption></figure>

Một lần flush đóng các message đang chờ thành bundle. Mỗi bundle là một frame của transport và chứa nhiều message nhất có thể trong frame budget của transport: 1200 byte với UDP, và frame lớn nhất của Fomoxa với TCP và WebSocket. Nhờ vậy nhiều message nhỏ đi chung trong một datagram, còn message reliable lớn hơn budget được chia qua nhiều bundle (xem [kích thước message](../messaging/channels.md#message-size)).

Khi một lần flush có từ hai object message trở lên cùng message id cho một kết nối, nó gửi chúng thành một message `ObjectFrame`. Mỗi message thành một mục với header ngắn. Object id được ghi bằng một byte, là hiệu với id của mục trước, khi hiệu đó từ 1 tới 255, còn behaviour index chỉ được ghi khi khác 0. Nhờ vậy gọi một RPC trên nhiều object trong một tick chỉ thêm vài byte cho mỗi object ngoài tham số. Message phải chia qua nhiều bundle được gửi riêng. Message trên channel reliable được gom trong cả lần flush. Message trên channel unreliable chỉ được gom khi chúng nằm liền nhau trong hàng đợi. Các message reliable nằm liền nhau theo thứ tự của lần flush, như một RPC gửi tới nhiều object liên tiếp, đi thành một `ReliableObjectFrame`, mang cả dãy dưới một số thứ tự và được xác nhận, gửi lại như một message; message unreliable xen giữa không cắt dãy. Các mục reliable khác trong một `ObjectFrame` giữ số thứ tự riêng, được xác nhận và gửi lại riêng. Frame lớn hơn frame budget được chia thành nhiều frame.

Hàng đợi của mỗi kết nối có giới hạn, bạn đặt trên `NetworkManager`:

| Field | Mặc định | Ý nghĩa |
|---|---|---|
| Message Capacity | 1024 | Số message chờ trong một hàng đợi |
| Byte Capacity | 1 MiB | Số byte chờ trong một hàng đợi |
| Reliable Window | 1024 | Số message tin cậy đã gửi mà chưa được xác nhận |

Một lệnh gửi vượt một trong hai giới hạn đầu sẽ không được xếp hàng, và trả về `SendResult.Full` hoặc `SendResult.BytesFull`. Các object message của chính package, như spawn, được miễn hai giới hạn đó. Message tin cậy vượt quá window sẽ chờ trong hàng đợi cho tới khi có xác nhận.

## Kết nối <a href="#connections" id="connections"></a>

Một kết nối đi qua bốn trạng thái, do `ConnectionState` báo:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Stopped
    Stopped --> Starting: StartConnection, hoặc một client kết nối tới
    Starting --> Authenticating: handshake thành công
    Starting --> Stopped: thất bại
    Authenticating --> Started: server chấp nhận
    Authenticating --> Stopped: bị từ chối, hết hạn hoặc thất bại
    Started --> Stopped: dừng, rời đi hoặc hết thời gian chờ
```

`Starting` bao gồm kết nối transport và handshake của Fomoxa. Ở `Authenticating`, [authenticator](../connections/authentication.md) của server quyết định có cho client vào hay không, và chỉ message của authenticator đi được; không có authenticator thì server cho client vào ngay. `Started` nghĩa là message đi được. Bản thân server có một trạng thái riêng, `ServerState`, đi từ `Stopped` qua `Starting`, `Started` và `Stopping` rồi về `Stopped`.

### Kết nối im lặng <a href="#silent-connections" id="silent-connections"></a>

Fomoxa.Net theo dõi sự im lặng trên mọi kết nối. Khi không có gì tới trong **Heartbeat Interval Seconds**, nó gửi một probe. Khi probe không được trả lời trong **Heartbeat Timeout Seconds**, kết nối dừng với `StopReason.Timeout`.

<figure><img src="../.gitbook/assets/diagrams/heartbeat.svg" alt="Một trục thời gian từ 0 tới 22 giây. Message cuối tới ở giây 0, probe được gửi ở giây 5, và kết nối dừng với Timeout ở giây 20. Đoạn đầu là Heartbeat Interval Seconds = 5 và đoạn sau là Heartbeat Timeout Seconds = 15."><figcaption><p>Với giá trị mặc định, một peer biến mất sẽ bị gỡ khoảng 20 giây sau message cuối của nó.</p></figcaption></figure>

Vì vậy một client biến mất mà không đóng kết nối, như một tiến trình bị crash, sẽ bị gỡ khoảng 20 giây sau message cuối. Một client dừng bình thường sẽ gửi message rời đi trước, và server gỡ nó ngay.

## Trang liên quan <a href="#related-pages" id="related-pages"></a>

[Package được xây dựng thế nào](architecture.md) cho thấy các tầng mà message đi qua, [tick và thời gian](tick.md) giải thích khi nào message được nhận và gửi, [vòng đời](lifecycle.md) đưa ra thứ tự các event kết nối, và [lỗi và lý do dừng](../reference/errors.md) liệt kê mọi cách một kết nối có thể dừng.
