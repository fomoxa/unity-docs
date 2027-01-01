# Ghi chú phát hành

## 0.15.0 <a href="#0150" id="0150"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.15.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.15.0` |
| `com.fomoxa.rpc` | 0.1.25; cần `com.fomoxa.networking` 0.15.0 hoặc một bản vá 0.15 sau nó | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.25` |
| `com.fomoxa.networking.rapier` | 0.7.11; cần `com.fomoxa.networking` 0.15.0 hoặc một bản vá 0.15 sau nó | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.11` |
| `com.fomoxa.networking.steam` | 0.1.19; cần `com.fomoxa.networking` 0.15.0 hoặc một bản vá 0.15 sau nó, và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.19` |
| `Fomoxa.Backend.Templates` | 0.1.4 | `dotnet new install Fomoxa.Backend.Templates::0.1.4` |

Directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.14.0 <a href="#upgrading-from-0140" id="upgrading-from-0140"></a>

1. Cập nhật `com.fomoxa.rpc` lên 0.1.25, `com.fomoxa.networking.rapier` lên 0.7.11 và `com.fomoxa.networking.steam` lên 0.1.19 cùng lúc với package. Chúng nhận mọi bản vá 0.15 về sau, nên một bản vá của package không còn cần phiên bản mới của chúng.
2. Để Editor sinh code, rồi commit kết quả. Chỉ `FomoxaStamp.cs` đổi.
3. Nếu bạn có server console, hãy cài .NET 10 SDK, đổi `TargetFramework` trong `.csproj` của server thành `net10.0`, đổi phiên bản trong `Server~/global.json` thành `10.0.100`, và dùng image Docker `10.0`. .NET 8 hết được hỗ trợ từ ngày 10/11/2026. Xem [project](console-server/project.md).

Build 0.14.0 và 0.15.0 kết nối và chơi được với nhau. Việc này đã được kiểm theo cả hai chiều trong .NET, với spawn, state, RPC và input.

Thay đổi sau có thể ảnh hưởng tới code của bạn:

- 55 type của tầng 1 nay là `internal`. Chúng public chỉ để test, và API index đánh dấu phần lớn là "building block": hàng đợi, kênh tin cậy, các session, bảng object, đồng hồ và các class giao thức như `SessionProtocol`. Code game dùng manager và component nên không bị ảnh hưởng. Transport và physics backend tự viết vẫn giữ nguyên API của chúng.

### Thêm mới <a href="#added" id="added"></a>

- Trang [phiên bản và tương thích](getting-started/versions.md) nói số phiên bản có nghĩa gì, build nào chơi được với nhau, và 1.x sẽ giữ điều gì.
- `NetworkRuntime.IsCompatible` cho biết một package dựng cho một phiên bản của `com.fomoxa.networking` có chạy với phiên bản khác không.

### Thay đổi <a href="#changed" id="changed"></a>

- Server console và template backend chạy trên .NET 10.
- CI so public API với bản phát hành gần nhất, và cho bản phát hành gần nhất chơi với code mới.

Bản này đã được kiểm trong Editor trên Windows với Unity 6000.3.31f1 và 6000.5.7f1, và trong server console .NET 10 trên Linux, có trimming và có Native AOT. Bản build WebGL đã vào chơi với một server Windows dựng bằng IL2CPP, managed stripping mức High, trên cả hai phiên bản Unity. Editor macOS và Linux chưa được kiểm.

## Các phần ra sau 0.14.0 <a href="#companion-releases-after-0140" id="companion-releases-after-0140"></a>

`com.fomoxa.networking` giữ nguyên 0.14.0. Các phần sau có phiên bản mới:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.rpc` | 0.1.24; cần `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.24` |
| `Fomoxa.Backend.Templates` | 0.1.3 | `dotnet new install Fomoxa.Backend.Templates::0.1.3` |
| Directory và gateway | tag `0.2.2`, chỉ có mã nguồn | `https://github.com/fomoxa/gateway` |

### Nâng cấp <a href="#upgrading" id="upgrading"></a>

Code của bạn không phải đổi gì, và bản cũ với bản mới nói chuyện được với nhau.

Backend bạn đã tạo từ template vẫn giữ bản fRPC của nó. Muốn cập nhật, hãy chép `fomoxa-rpc/Fomoxa.Rpc/Context.cs` và `fomoxa-rpc/Fomoxa.Rpc/RpcCore.cs` từ một backend tạo bằng 0.1.3.

### Thêm mới <a href="#added" id="added"></a>

- Directory có cấu hình `settle_seconds`. Trong khoảng đó sau khi khởi động, nó không phát phòng mới, để các pod kịp đăng ký lại và báo phòng đang giữ. Thiếu nó, một directory vừa khởi động lại có thể gửi người chơi sang pod khác trong khi phòng của họ đang có người. Mặc định là 0, giữ đúng hành vi cũ. Xem [chạy các phần](deploy/cluster.md#running-the-parts).

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Kết nối có handler đang chờ một `Task` thức dậy 5.000 lần mỗi giây để xem nó xong chưa. Với lời gọi ngắn thì không sao, nhưng lời gọi chờ ghép trận có thể mất nhiều giây. Trong phép thử 300 người tìm trận cùng lúc trên ba backend, giờ một nửa chờ dưới 0,4 giây, trước là 3,7 giây, và một backend tốn khoảng một phần bảy thời gian CPU. Việc này liên quan tới server tạo bằng `RpcServer`. Client và pod Unity chạy fRPC từ vòng lặp của chính chúng nên không gặp vấn đề này.

## 0.14.0 <a href="#0140" id="0140"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.14.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.14.0` |
| `com.fomoxa.rpc` | 0.1.23; cần `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.23` |
| `com.fomoxa.networking.rapier` | 0.7.10; cần `com.fomoxa.networking` 0.14.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.10` |
| `com.fomoxa.networking.steam` | 0.1.18; cần `com.fomoxa.networking` 0.14.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.18` |

`Fomoxa.Backend.Templates`, directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.13.0 <a href="#upgrading-from-0130" id="upgrading-from-0130"></a>

1. Cập nhật `com.fomoxa.rpc` lên 0.1.23, `com.fomoxa.networking.rapier` lên 0.7.10 và `com.fomoxa.networking.steam` lên 0.1.18 cùng lúc với package. Các phiên bản cũ báo lỗi khi đi với package 0.14.0.
2. Để Editor sinh code, rồi commit kết quả. Nó ghi lại `FomoxaStamp.cs`. Trong project có class `[NetworkData]`, nó còn thêm `DataModels/` vào Generated Folder và xoá `FomoxaDataModels/`, `EnumCodecs/` cùng các file adapter của những class đó. Project không có class dữ liệu thì các file sinh ra khác không đổi.
3. Sau đó mới đổi số thành enum ở những chỗ bạn muốn. Làm cả hai cùng lúc sẽ để lại lỗi biên dịch mà Editor tự xoá được, nhưng Unity ở batch mode thì dừng ở đó.

Nếu bạn có class `[NetworkData]` chứa field enum, hãy build lại server và client cùng lúc. Các byte giống bản 0.13.0, nhưng fingerprint của class đó khác, nên build của hai phiên bản không qua được handshake của nhau. Không có class như vậy thì chúng qua được, vì message của package không đổi. Trường hợp dùng lẫn phiên bản chưa được kiểm.

Các thay đổi sau có thể ảnh hưởng tới code của bạn:

- `<Class>NetCodec` sinh cho class dữ liệu nay nhận model sinh ra thay vì class của bạn. Hãy dùng adapter `<Class>NetAdapter.Instance`, nó vẫn nhận class của bạn.
- Field `[NetworkState]` chứa class dữ liệu nhận một object mới ở mỗi bản cập nhật. Trước đây bản cập nhật sửa thẳng object đang nằm trong field, nên tham chiếu bạn giữ tới nó cũng đổi theo, và các field `[NetworkIgnore]` của nó giữ nguyên giá trị. Hãy để dữ liệu cục bộ ngoài class như vậy.
- List của list trong class dữ liệu nay là một lỗi trong Console. Nó chưa từng chạy được, vì `fomoxac` từ chối nó với một thông báo khó hiểu hơn.
- Các member của hai class Editor công khai `FomoxaDataScanner` và `DataDeclaration` đã đổi. Chỉ code gọi bộ sinh từ script Editor bị ảnh hưởng.
- Project server console liệt kê từng file cần có file của mọi class dữ liệu và enum mà nó dùng, như trước. Nếu bạn từng loại thư mục `FomoxaDataModels/` ra khỏi project đó thì bỏ dòng ấy đi.

### Thêm mới <a href="#added" id="added"></a>

- Enum dùng được làm tham số RPC và message, trong message xác thực, trong field `[NetworkState]`, `[NetworkInput]` và `[NetworkReconcile]`, trong `NetworkList` và `NetworkSet`, và làm key cùng value của `NetworkDictionary`. Enum không cần attribute, không cần `public`, và được gửi dưới dạng type số nguyên của nó. Xem [enum](messaging/models.md#enums).
- `List<T>` của enum dùng được trong class dữ liệu.
- `NetworkState.UseEnum` đăng ký một enum cho collection, trong code tự gọi API đăng ký.

### Thay đổi <a href="#changed" id="changed"></a>

- Class `[NetworkData]` và enum của chúng đặt được trong script runtime bất kỳ của `Assets`, không chỉ trong Models Folder. Chúng được là `partial`, hiện thực interface và dùng type alias.
- Đổi tên, di chuyển hoặc xoá class dữ liệu, field hay enum không còn gây một lần biên dịch hỏng, vì các file sinh ra không nhắc tên type của bạn. Source generator của package viết phần chép giữa class của bạn và model sinh ra.
- Bản build có class dữ liệu không khớp model sinh ra của nó dừng với lỗi biên dịch `FOMOXA036`.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Đổi một model tường minh `[Network]` thành class `[NetworkData]` và đổi type các field trong cùng một lần sửa để lại lỗi biên dịch mà lần sinh code sau không xoá được. Nay Editor tự xoá chúng.

Bản này đã được kiểm trong Editor trên Windows với Unity 6000.3.31f1 và 6000.5.7f1, trong một player Windows dùng IL2CPP với managed stripping mức cao, và trong server console .NET trên Linux, cả dạng trim và Native AOT. Class dữ liệu và enum chưa được kiểm trong bản build WebGL, Editor macOS và Linux chưa được kiểm.

## 0.13.0 <a href="#0130" id="0130"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.13.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.13.0` |
| `com.fomoxa.rpc` | 0.1.22; cần `com.fomoxa.networking` 0.13.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.22` |
| `com.fomoxa.networking.rapier` | 0.7.9; cần `com.fomoxa.networking` 0.13.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.9` |
| `com.fomoxa.networking.steam` | 0.1.17; cần `com.fomoxa.networking` 0.13.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.17` |

`Fomoxa.Backend.Templates`, directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.12.4 <a href="#upgrading-from-0124" id="upgrading-from-0124"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.22, `com.fomoxa.networking.rapier` lên 0.7.9 và `com.fomoxa.networking.steam` lên 0.1.17 cùng lúc với package. Các phiên bản cũ báo lỗi khi đi với package 0.13.0.

Editor ghi lại `FomoxaStamp.cs` với phiên bản package mới. Hãy commit tệp này. Code của bạn và các tệp được sinh khác không đổi.

Message của package giống bản 0.12.4, nên build của hai phiên bản qua được bước handshake của nhau. Trường hợp dùng lẫn phiên bản chưa được kiểm.

Bạn có thể đổi các model `[Network]` sang class dữ liệu mới, từng file một. Mục [model tường minh](messaging/models.md#explicit-models) mô tả các bước và điều gì giữ cho build cũ vẫn kết nối được.

### Thêm mới <a href="#added" id="added"></a>

- `[NetworkData]` trên một class trong Models Folder thay cho wire type ở từng field. Package suy type từ type C# và gửi mọi field `public` cùng property `{ get; set; }`, còn `[NetworkIgnore]` giữ một field ở lại máy. Codec, message id và fingerprint sinh ra giống hệt model tường minh có cùng tên và type. Xem [class dữ liệu](messaging/models.md#data-classes).
- Class dữ liệu chứa được enum, gửi dưới dạng type số nguyên của enum. Điều này theo bản 1.2.0 của đặc tả Fomoxa.
- `[NetworkType("...")]` đặt được cả trên field hoặc property của class dữ liệu.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Đổi tên một class model đang dùng trong RPC, field state hoặc message để lại lỗi biên dịch mà lần sinh code sau không xoá được, vì model sinh ra vẫn giữ tên cũ. Editor nay bỏ khai báo đó ra cho tới khi project biên dịch được trở lại.
- Tài liệu lấy `"f16"` làm ví dụ cho wire type, nhưng `fomoxac` không có type này. Các ví dụ nay dùng `"Array<u32>"`.

Class dữ liệu đã được kiểm trong Editor trên Windows, và trong server console .NET trên Linux, cả dạng trim và Native AOT. Editor macOS và Linux chưa được kiểm.

## 0.12.4 <a href="#0124" id="0124"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.12.4 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.4` |
| `com.fomoxa.rpc` | 0.1.21; cần `com.fomoxa.networking` 0.12.4 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.21` |
| `com.fomoxa.networking.rapier` | 0.7.8; cần `com.fomoxa.networking` 0.12.4 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.8` |
| `com.fomoxa.networking.steam` | 0.1.16; cần `com.fomoxa.networking` 0.12.4 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.16` |

`Fomoxa.Backend.Templates`, directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.12.3 <a href="#upgrading-from-0123" id="upgrading-from-0123"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.21, `com.fomoxa.networking.rapier` lên 0.7.8 và `com.fomoxa.networking.steam` lên 0.1.16 cùng lúc với package. Các phiên bản cũ báo lỗi khi đi với package 0.12.4.

Editor ghi lại `FomoxaStamp.cs` với phiên bản package mới. Hãy commit tệp này. API và các tệp được sinh khác không đổi.

Message của package giống bản 0.12.3, nên build của hai phiên bản qua được bước handshake của nhau. Trường hợp dùng lẫn phiên bản chưa được kiểm.

Sample Quickstart đã import vẫn giữ prefab cũ. Để có bản sửa, hãy xóa thư mục của sample trong `Assets/Samples` rồi import lại.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Viên nhộng của sample Quickstart có màu hồng tím trong project dùng URP, vì prefab dùng material mặc định của Built-in Render Pipeline. Prefab nay có material unlit riêng, và viên nhộng có màu cam ở cả hai pipeline. HDRP chưa được kiểm.

## 0.12.3 <a href="#0123" id="0123"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.12.3 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.3` |
| `com.fomoxa.rpc` | 0.1.20; cần `com.fomoxa.networking` 0.12.3 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.20` |
| `com.fomoxa.networking.rapier` | 0.7.7; cần `com.fomoxa.networking` 0.12.3 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.7` |
| `com.fomoxa.networking.steam` | 0.1.15; cần `com.fomoxa.networking` 0.12.3 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.15` |

`Fomoxa.Backend.Templates`, directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.12.2 <a href="#upgrading-from-0122" id="upgrading-from-0122"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.20, `com.fomoxa.networking.rapier` lên 0.7.7 và `com.fomoxa.networking.steam` lên 0.1.15 cùng lúc với package. Các phiên bản cũ báo lỗi khi đi với package 0.12.3.

Editor ghi lại `FomoxaStamp.cs` với phiên bản mới của package. Hãy commit tệp này. API và các tệp sinh ra khác không đổi.

Message của package giống 0.12.2, nên bản build của hai phiên bản qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau.

### Thay đổi <a href="#changed" id="changed"></a>

- Bốn package Unity nay cài được trên Unity 6000.3 (Unity 6.3 LTS) trở lên. Trước đây chúng cần 6000.5. Chúng đã được kiểm trên Windows với Unity 6000.3.31f1. Build cho Android, iOS và macOS chưa được kiểm với 6000.3.

## 0.12.2 <a href="#0122" id="0122"></a>

Bản phát hành này gồm các phần sau, đi cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.12.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.2` |
| `com.fomoxa.rpc` | 0.1.19; cần `com.fomoxa.networking` 0.12.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.19` |
| `com.fomoxa.networking.rapier` | 0.7.6; cần `com.fomoxa.networking` 0.12.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.6` |
| `com.fomoxa.networking.steam` | 0.1.14; cần `com.fomoxa.networking` 0.12.2 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.14` |

`Fomoxa.Backend.Templates`, directory và gateway không có phiên bản mới.

### Nâng cấp từ 0.12.1 <a href="#upgrading-from-0121" id="upgrading-from-0121"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.19, `com.fomoxa.networking.rapier` lên 0.7.6 và `com.fomoxa.networking.steam` lên 0.1.14 cùng lúc với package. Các phiên bản cũ báo lỗi khi đi với package 0.12.2.

Editor ghi lại `FomoxaStamp.cs` với phiên bản mới của package. Hãy commit tệp này. API và các tệp sinh ra khác không đổi.

Message của package giống 0.12.1, nên bản build của hai phiên bản qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau. Phần sửa nằm ở client, nên người chơi cần bản build mới mới có nó.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Khi client gọi `StopConnection`, server có lúc báo `TransportError` thay cho `PeerClosed`. Lỗi xảy ra trên WebSocket và TCP, chủ yếu khi có proxy ở giữa. Trên một mạng thử giao gói theo cụm, lỗi xảy ra ở 69 trên 960 lần rời. Với bản này, không lần nào trong 2.880 lần bị lỗi. Người chơi thoát hẳn game khi có proxy ở giữa vẫn có thể hiện là `TransportError`. Xem [Peer](connections/server.md#peers).

### Thay đổi <a href="#changed" id="changed"></a>

- Sau `StopConnection` trên TCP hoặc WebSocket, client giữ socket cũ tới khi server đóng phía của nó, tối đa hai giây. Client vẫn ở `Stopped` ngay khi lời gọi trả về và có thể kết nối lại ngay. Transport do bạn tự viết cũng được giữ như vậy, nên `Receive` của nó phải trả `Closed` khi phía bên kia đã đóng.

## 0.12.1 <a href="#0121" id="0121"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.12.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.1` |
| `com.fomoxa.rpc` | 0.1.18; cần `com.fomoxa.networking` 0.12.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.18` |
| `com.fomoxa.networking.rapier` | 0.7.5; cần `com.fomoxa.networking` 0.12.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.5` |
| `com.fomoxa.networking.steam` | 0.1.13; cần `com.fomoxa.networking` 0.12.1 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.13` |
| `Fomoxa.Backend.Templates` | 0.1.2 | `dotnet new install Fomoxa.Backend.Templates::0.1.2` |
| Directory và gateway | tag `0.2.1`, chỉ có mã nguồn | `https://github.com/fomoxa/gateway` |

Bản này sửa cách code sinh ra đọc mảng từ mạng. Hãy cập nhật các server công khai.

### Nâng cấp từ 0.12.0 <a href="#upgrading-from-0120" id="upgrading-from-0120"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.18, `com.fomoxa.networking.rapier` lên 0.7.5 và `com.fomoxa.networking.steam` lên 0.1.13 cùng lúc với package. Các phiên bản cũ báo lỗi với package 0.12.1.

Phần sửa nằm trong code sinh ra, nên chỉ cập nhật package là chưa đủ. Lần sinh code kế tiếp ghi lại mọi file sinh ra, và Editor ghi lại `FomoxaStamp.cs` với phiên bản package mới. Hãy commit cả hai, rồi build lại server và client.

Byte trên dây và fingerprint không đổi, nên build 0.12.0 và build 0.12.1 qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau.

Nếu bạn tự viết codec, `reader.ReadArrayCount()` giờ nhận số byte nhỏ nhất mà một phần tử có thể dùng. Truyền 1 khi không biết số đó. Model và component không phải đổi.

Backend tạo từ template cũ vẫn giữ `fomoxac` cũ. Chép `tools/fomoxac/` từ một backend tạo bằng 0.1.2, đặt `fomoxac = "0.2.4"` trong cả hai file `fomoxa.toml`, rồi build lại.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Một message ngắn có thể khai một mảng hàng triệu phần tử, và code sinh ra tạo đủ số phần tử đó. Trong một phép thử, message 4 byte làm bộ giải mã cấp phát hơn 1 GB. Giờ số phần tử được so với số byte còn lại của message trước khi cấp phát.
- Một message có model lồng rất sâu có thể làm tràn stack và dừng tiến trình. Giờ model chỉ được lồng tối đa 64 tầng. Mã hoá model sâu hơn ném `InvalidOperationException`.
- Khi model lồng trong một field hoặc một mảng bị kết thúc sớm, các field thiếu của nó được đọc thành 0, hoặc đọc nhầm byte của phần tử kế tiếp. Giờ chỉ chính message được kết thúc trước các field cuối, mọi trường hợp khác là lỗi.

### Thay đổi <a href="#changed" id="changed"></a>

- Bước sinh code dừng với lỗi khi gặp hai kiểu model không thể dùng được: mảng của một model không có byte nào trên dây, và model chứa chính nó mà không qua một mảng.

### fomoxac 0.2.4 <a href="#fomoxac-024" id="fomoxac-024"></a>

Package đi kèm `fomoxac` 0.2.4 cho Windows x64, Linux x64 và macOS.

### Fomoxa.Backend.Templates 0.1.2 <a href="#fomoxabackendtemplates-012" id="fomoxabackendtemplates-012"></a>

Template mang cùng bản `fomoxac` đó và mã fRPC mà `com.fomoxa.rpc` đã có từ 0.1.6, mô tả ở mục [com.fomoxa.rpc 0.1.6](#comfomoxarpc-016).

## 0.12.0 <a href="#0120" id="0120"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.12.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.12.0` |
| `com.fomoxa.rpc` | 0.1.17; cần `com.fomoxa.networking` 0.12.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.17` |
| `com.fomoxa.networking.rapier` | 0.7.4; cần `com.fomoxa.networking` 0.12.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.4` |
| `com.fomoxa.networking.steam` | 0.1.12; cần `com.fomoxa.networking` 0.12.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.12` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.11.2 <a href="#upgrading-from-0112" id="upgrading-from-0112"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.17, `com.fomoxa.networking.rapier` lên 0.7.4 và `com.fomoxa.networking.steam` lên 0.1.12 cùng lúc với package. Ba gói này chỉ đổi phiên bản package mà chúng nhận, và các phiên bản cũ báo lỗi với package 0.12.0.

Package có ba message riêng mới: `ObjectIdGrant`, `OwnershipRequest` và `OwnershipAnswer`. Lần sinh code đầu sau khi cập nhật ghi code của chúng. Sau lần biên dịch kế tiếp, Editor ghi lại `FomoxaStamp.cs` với phiên bản và schema mới; hãy commit cả hai, nếu không bản build console báo `FOMOXA035`. Ở batch mode, chạy bước sinh hai lần, vì lần đầu ghi code còn lần thứ hai ghi `FomoxaStamp.cs`:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

Các message đã có ở 0.11.2 không đổi, nên một build 0.11.2 với một build 0.12.0 qua được handshake của nhau. Server chỉ gửi `ObjectIdGrant` khi Predicted Spawn Ids lớn hơn 0, còn client chỉ gửi hai message kia khi gọi `TakeOwnership`. Trước khi dùng một trong hai tính năng này, hãy build lại server và client cùng lúc. Chưa thử nối hai phiên bản khác nhau.

Code dùng các component của package không phải đổi. Hợp đồng backend có hai member mới cho object do client spawn: `IServerEntityBackend.CreatePredicted` và `IClientEntityBackend.PreparePredicted`. Chỉ backend khác backend Unity và backend console của package bị ảnh hưởng.

### Bổ sung <a href="#added" id="added"></a>

- Một `NetworkObject` có thể có danh sách Observer Rules riêng. Khi danh sách khác rỗng, nó thay Observer Rule của `NetworkManager` cho object đó, và peer chỉ observe object khi mọi rule trong danh sách đồng ý. Lần tính lại theo chu kỳ chỉ xét object có rule tính lại theo chu kỳ. Xem [rule của từng object](objects/observers.md#rules-of-one-object).
- Tuỳ chọn RPC: `ExcludeOwner` bỏ owner khỏi một observers RPC, `RunLocally` chạy cả method ở phía gửi, còn `BufferLast` giữ lời gọi observers cuối cùng cho client bắt đầu observe object sau đó. Xem [tuỳ chọn](messaging/rpc.md#options).
- `[NetworkStateModel(Readers = StateReaders.Owner)]` chỉ gửi state và các collection của một behaviour cho owner của object, còn `SendInterval` gửi chúng mỗi vài tick. Xem [chỉ gửi state cho owner](synchronization/state.md#sending-state-to-the-owner-only) và [gửi state thưa hơn](synchronization/state.md#sending-state-less-often).
- Client có thể spawn object bằng `ClientManager.Spawn` và dự đoán nó ngay. Server giữ sẵn một số object id cho mỗi client (Predicted Spawn Ids trên `NetworkManager`), prefab phải bật Allow Predicted Spawn, và `ServerManager.PredictedSpawnFilter` có thể từ chối một lần spawn. Xem [spawn từ client](objects/spawning.md#spawning-from-a-client).
- Client có thể nhận owner của một object bằng `ClientManager.TakeOwnership` hoặc `NetworkObject.TakeOwnership()` và dự đoán nó trước khi server trả lời. Prefab phải bật Allow Take Ownership, và `ServerManager.OwnershipRequestFilter` có thể từ chối yêu cầu. Xem [nhận owner từ client](objects/ownership.md#taking-ownership-from-a-client).

## 0.11.2 <a href="#0112" id="0112"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.11.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.2` |
| `com.fomoxa.rpc` | 0.1.16; cần `com.fomoxa.networking` 0.11.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.16` |
| `com.fomoxa.networking.rapier` | 0.7.3; cần `com.fomoxa.networking` 0.11.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.3` |
| `com.fomoxa.networking.steam` | 0.1.11; cần `com.fomoxa.networking` 0.11.2 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.11` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.11.1 <a href="#upgrading-from-0111" id="upgrading-from-0111"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.16, `com.fomoxa.networking.rapier` lên 0.7.3 và `com.fomoxa.networking.steam` lên 0.1.11 cùng lúc với package. Ba gói này chỉ đổi phiên bản package mà chúng nhận, và các phiên bản cũ báo lỗi với package 0.11.2.

Code của bạn không phải đổi. Editor ghi lại `FomoxaStamp.cs` với phiên bản package mới; hãy commit file này, nếu không bản build console báo `FOMOXA035`. Các message của package giống 0.11.1, nên build của hai phiên bản qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau.

### Server giờ lắng nghe cả trên IPv6 <a href="#servers-now-listen-on-ipv6" id="servers-now-listen-on-ipv6"></a>

Sau khi cập nhật, server dùng UDP, UDP mã hóa, TCP hay WebSocket cũng nhận client qua IPv6, trên cùng số port như trước. Firewall chỉ có luật IPv4 không lọc lưu lượng đó. Trước khi cập nhật một server công khai, hãy xem lại luật firewall của nó cho IPv6, rồi mở hoặc chặn port ở đó. Package không có tùy chọn tắt IPv6; để server chỉ nhận IPv4, hãy chặn port đó cho IPv6 hoặc tắt IPv6 trên máy.

Server UDP mã hóa giờ không khởi động được khi một chương trình khác đã dùng port của nó trên IPv6. Các transport còn lại chỉ nhận IPv4 trong trường hợp đó và ghi log.

IPv6 đã được kiểm trên Windows và Linux. macOS, Android, iOS, các mạng chuyển IPv6 sang IPv4 (NAT64), và IPv6 qua `fomoxa-gateway` và backend chưa được kiểm.

### Bổ sung <a href="#added" id="added"></a>

- Server nhận client IPv4 và IPv6 trên một port. Xem [IPv4 và IPv6](connections/transports/README.md#ipv4-and-ipv6).

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Client UDP hay UDP mã hóa luôn dùng địa chỉ đầu tiên của host name, nên không kết nối được từ mạng chỉ có IPv6 khi tên đó còn có địa chỉ IPv4. Giờ nó dùng địa chỉ đầu tiên mà hệ điều hành có đường đi tới. Nếu không địa chỉ nào có đường đi, client dừng ngay với `TransportError`.
- Server dùng `MultiNetworkTransport` giữ lại vài byte cho mỗi kết nối nó đã nhận, tới khi server dừng.

## 0.11.1 <a href="#0111" id="0111"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.11.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.1` |
| `com.fomoxa.rpc` | 0.1.15; cần `com.fomoxa.networking` 0.11.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.15` |
| `com.fomoxa.networking.rapier` | 0.7.2; cần `com.fomoxa.networking` 0.11.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.2` |
| `com.fomoxa.networking.steam` | 0.1.10; cần `com.fomoxa.networking` 0.11.1 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.10` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.11.0 <a href="#upgrading-from-0110" id="upgrading-from-0110"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.15, `com.fomoxa.networking.rapier` lên 0.7.2 và `com.fomoxa.networking.steam` lên 0.1.10 cùng lúc với package. Ba gói này chỉ đổi phiên bản package mà chúng nhận, và các phiên bản cũ báo lỗi với package 0.11.1.

Code của bạn không phải đổi. Editor ghi lại `FomoxaStamp.cs` với phiên bản package mới; hãy commit file này, nếu không bản build console báo `FOMOXA035`. Các message của package giống 0.11.0, nên build của hai phiên bản qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau.

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Build WebGL trên Unity 7 dừng ở `il2cpp.exe` với lỗi về `ECDsa::ExportParameters`. Khi build trên Unity 7, package giờ giữ lại một hàm của lớp `ECDsa` trong .NET, nhờ đó tránh được lỗi. Nếu bạn thêm `Assets/link.xml` chỉ vì lỗi này thì không cần nó nữa. [Xử lý sự cố](getting-started/troubleshooting.md#webgl-build-fails-on-unity-7) có nguyên văn thông báo và cách sửa cho 0.11.0.

### Unity 7 <a href="#unity-7" id="unity-7"></a>

Package đã được kiểm với bản beta 7000.0.0b2 của Unity 7 trên Windows: các test EditMode, và một bản build WebGL kết nối từ trình duyệt, có và không có mã hóa. Android, iOS, macOS và Linux chưa được kiểm trên Unity 7.

Unity 7 ghi một `global.json` ở gốc project, và file này có thể chặn các lệnh `dotnet` của server console nằm trong project. Hãy đặt cho project console [một `global.json` riêng](console-server/project.md#the-net-sdk-version).

## 0.11.0 <a href="#0110" id="0110"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.11.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.11.0` |
| `com.fomoxa.rpc` | 0.1.14; cần `com.fomoxa.networking` 0.11.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.14` |
| `com.fomoxa.networking.rapier` | 0.7.1; cần `com.fomoxa.networking` 0.11.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.1` |
| `com.fomoxa.networking.steam` | 0.1.9; cần `com.fomoxa.networking` 0.11.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.9` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.10.0 <a href="#upgrading-from-0100" id="upgrading-from-0100"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.14, `com.fomoxa.networking.rapier` lên 0.7.1 và `com.fomoxa.networking.steam` lên 0.1.9 cùng lúc với package. Ba gói này chỉ đổi phiên bản package mà chúng nhận. Với package 0.11.0, `com.fomoxa.rpc` 0.1.13 báo lỗi khi sinh code, Rapier 0.7.0 ném lỗi phiên bản khi tạo world, còn Steam 0.1.8 ném lỗi đó khi `NetworkManager` tạo transport.

Message riêng của package `AnimatorState` có field cuối mới là `LayerStarts`. Lần sinh code đầu sau khi cập nhật ghi lại code sinh của `AnimatorState` và báo `COMPATIBLE: append-only field`. Sau lần biên dịch kế tiếp, Editor ghi lại `FomoxaStamp.cs` với phiên bản và schema mới; hãy commit cả hai, nếu không bản build console báo `FOMOXA035`. Ở batch mode, chạy bước sinh hai lần, vì lần đầu ghi code còn lần thứ hai ghi `FomoxaStamp.cs`:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

Vì field mới nằm cuối, một build 0.10.0 với một build 0.11.0 qua được handshake của nhau. Client 0.10.0 bỏ qua `LayerStarts` và chỉ áp state của layer khi object xuất hiện, nên nó không hiện các state mà [dòng thời gian của animation](synchronization/animation-timeline.md) bắt đầu bằng `Play`. Khi đã dùng dòng thời gian, hãy build lại server và client cùng lúc. Chưa thử nối hai phiên bản khác nhau.

Khi một object không có dòng thời gian xuất hiện trên client, `NetworkAnimator` của nó giờ phát state hiện tại của từng layer sau khi `OnStartClient` đã chạy trên mọi behaviour của object. Code đọc state của `Animator` trong `OnStartClient` của một behaviour khác sẽ thấy entry state; hãy đọc muộn hơn, ví dụ trong `Update`.

### Bổ sung <a href="#added" id="added"></a>

- Một `AnimatorTimeline`, khai trong code dùng chung, liệt kê các state của một Animator Controller cùng độ dài và event của chúng. Server chạy nó mỗi tick, trên server Unity cũng như server console: `NetworkAnimator.Play` bắt đầu một state, `GetCurrentState`, `GetNormalizedTime` và `IsFinished` đọc nó, còn `OnAnimatorEvent` trên mọi behaviour của object nhận event. Client phát mọi state mà server bắt đầu, kể cả khi state đó bắt đầu lại. Xem [dòng thời gian của animation](synchronization/animation-timeline.md).
- `AnimatorDescriptions.Compare(controller, timeline)` trong `Fomoxa.Unity.Editor` so state, độ dài, cờ loop và event của một dòng thời gian với controller trong một test EditMode. Xem [so dòng thời gian với controller](synchronization/animation-timeline.md#check-the-timeline-against-the-controller).
- [Chuyển mã server Unity](console-server/converting.md#root-motion) chỉ cách thay root motion bằng chuyển động trong code dùng chung đọc dòng thời gian.

## 0.10.0 <a href="#0100" id="0100"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.10.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.10.0` |
| `com.fomoxa.rpc` | 0.1.13; cần `com.fomoxa.networking` 0.10.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.13` |
| `com.fomoxa.networking.rapier` | 0.7.0; cần `com.fomoxa.networking` 0.10.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.7.0` |
| `com.fomoxa.networking.steam` | 0.1.8; cần `com.fomoxa.networking` 0.10.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.8` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.9.0 <a href="#upgrading-from-090" id="upgrading-from-090"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.13, `com.fomoxa.networking.rapier` lên 0.7.0 và `com.fomoxa.networking.steam` lên 0.1.8 cùng lúc với package. Với package 0.10.0, `com.fomoxa.rpc` 0.1.12 báo lỗi khi sinh code, Steam 0.1.7 ném lỗi phiên bản khi `NetworkManager` tạo transport, còn Rapier 0.6.0 không biên dịch vì `RapierScenes` của nó thiếu thành viên mới `BodiesAttached` của `IPhysicsScenes`.

Editor sinh cùng model và codec như 0.9.0. Sau lần biên dịch đầu với 0.10.0, Editor ghi lại `FomoxaStamp.cs` với phiên bản mới; hãy commit tệp này, nếu không bản build console báo `FOMOXA035`. Message hệ thống không đổi, nên fingerprint schema của project giữ nguyên và một build 0.9.0 với một build 0.10.0 qua được handshake của nhau. Chưa thử nối hai phiên bản khác nhau.

`NetworkManager` có field mới Run In Background, mặc định bật. Khi server hoặc client của manager khởi động, nó đặt `Application.runInBackground` thành `true`, nên một game có player setting tắt giờ vẫn chạy khi cửa sổ ở nền. Tắt field để player setting quyết định như trước. Xem [khắc phục sự cố](getting-started/troubleshooting.md#the-game-stops-while-its-window-is-in-the-background).

Các thay đổi khác có thể cần sửa code:

- Server console: `PrefabOptions.Body2D` và `PrefabOptions.Body` được thay bằng `PrefabOptions.Bodies`, kiểu `PrefabBodies`. Viết `Bodies = new PrefabBodies(body2D: ...)` hoặc `new PrefabBodies(body: ...)`. Xem [body của prefab](console-server/physics.md#bodies-of-prefabs).
- Test Editor: `BodyDescriptions.Compare(prefab, body2D, body)` giờ là `BodyDescriptions.Compare(prefab, bodies)`, với cùng `PrefabBodies` mà code console đăng ký.
- Physics backend tự viết: constructor của `RayHit` và `RayHit2D` nhận chỉ số collider bị trúng sau body, và `IPhysicsScenes` có `BodiesAttached`, chạy sau khi body gốc và mọi body con của một object đã được thêm. Constructor của `NetworkRayHit` và `NetworkRayHit2D` cũng nhận chỉ số collider. Xem [API physics](reference/physics.md#interfaces).
- Joint Rapier trong code: `JointKind` bị bỏ, và một `JointDesc` hay `JointDesc2D` mô tả từng trục. Thay `NetworkJoints.Create(JointKind.Revolute, ...)` bằng `NetworkJoints.Revolute(...)`, tương tự với các loại khác. `WithLimit(limit)`, `WithSwingLimits(y, z)` và `WithMotor(motor)` thành `WithLimit(axis, min, max)` và `WithMotor(axis, motor)`; `WithLength` bị bỏ, nên tạo dây bằng `Rope(anchorA, anchorB, maxLength)`. Các property `Kind`, `Limit`, `SwingLimitY`, `SwingLimitZ`, `Motor`, `Length`, `Stiffness` và `Damping` được thay bằng `MotionOf`, `LimitOf` và `MotorOf`: chiều dài của dây là giới hạn trên của `JointAxis.LinearX`, còn độ cứng và độ tắt dần của lò xo nằm trong motor của trục đó. Xem [joint từ code](rapier/joints.md#joints-from-code).

### Bổ sung <a href="#added" id="added"></a>

- **Tools > Fomoxa > Setup** mở một cửa sổ tạo asset settings cùng hai thư mục rồi chạy sinh code, thêm một `NetworkManager` có transport UDP vào scene đang mở, và gán danh sách prefab và scene sinh ra cho các manager của scene đang mở. Xem [cài đặt](getting-started/installation.md#create-the-settings-asset).
- Sample Quickstart, là game mà tutorial dựng, có thêm một `NetworkStatsDisplay`. Import nó từ Package Manager. Xem [sample Quickstart](getting-started/installation.md#the-quickstart-sample).
- Tutorial di chuyển player bằng phím mũi tên qua các field input, và server áp input đó.
- Prefab trên server console có thể có body con: `PrefabBodies` khai body gốc và các body con, `BehaviourPlacement.OnBody` đặt một behaviour lên một body con. `BodyDescriptions.Compare` so các body con với prefab. Xem [nhiều body](console-server/physics.md#several-bodies).
- `ColliderIndex` trên kết quả của raycast và shape cast cho biết collider nào của body bị trúng, trong Unity và trên server console. Xem [truy vấn physics](physics/queries.md#raycast-and-shapecast).
- Rapier hỗ trợ joint của prefab trên server console, khai bằng `SetPrefabJoints`, `PrefabJoint` và `PrefabJoint2D`, và được so với prefab bằng `JointDescriptions.Compare`. Xem [joint của prefab](rapier/joints.md#joints-of-prefabs-on-a-console-server).
- Joint Rapier gãy được. Một joint component có Break Force hoặc Break Torque hữu hạn gãy khi lực hoặc mô-men giữ nó vượt ngưỡng. Trong code, `WithBreak` và `WithBreakReport` đặt ngưỡng, còn `IsBroken`, `CollectBrokenJoints` và event `RapierScenes.JointBroken` báo các joint đã gãy. Xem [joint gãy](rapier/joints.md#breaking-joints).
- Rapier chuyển `ConfigurableJoint`, cùng thiết lập Motion, giới hạn và drive của từng trục. Xem [ConfigurableJoint](rapier/joints.md#configurablejoint).

## 0.9.0 <a href="#090" id="090"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.9.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.9.0` |
| `com.fomoxa.rpc` | 0.1.12; cần `com.fomoxa.networking` 0.9.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.12` |
| `com.fomoxa.networking.rapier` | 0.6.0; cần `com.fomoxa.networking` 0.9.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.6.0` |
| `com.fomoxa.networking.steam` | 0.1.7; cần `com.fomoxa.networking` 0.9.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.7` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.8.0 <a href="#upgrading-from-080" id="upgrading-from-080"></a>

Cập nhật `com.fomoxa.rpc` lên 0.1.12, `com.fomoxa.networking.rapier` lên 0.6.0 và `com.fomoxa.networking.steam` lên 0.1.7 cùng lúc với package. Với package 0.9.0, `com.fomoxa.rpc` 0.1.11 báo lỗi khi sinh code, Steam 0.1.6 ném lỗi phiên bản khi `NetworkManager` tạo transport, còn Rapier 0.5.0 không biên dịch được vì `RapierPhysics` của nó thiếu các member abstract mới của `NetworkPhysics`.

`NetworkManager`, `NetworkObject`, `NetworkBehaviour`, `NetworkMessageBehaviour`, `NetworkAuthenticator`, `NetworkTransform`, `NetworkAnimator`, `NetworkCollision`, `NetworkTrigger`, `NetworkCollision2D`, `NetworkTrigger2D`, `ObserverRange` và `PrefabRegistry` chuyển từ namespace `Fomoxa.Unity` sang `Fomoxa.Networking`, để class dùng chúng biên dịch được cả trong Unity lẫn ở console server. Chúng vẫn thuộc assembly `Fomoxa.Unity`, và các type khác của `Fomoxa.Unity`, như các transport, `NetworkBody` và `RigidbodyPhysics`, giữ namespace cũ. Các attribute message `[ServerMessage]`, `[ClientMessage]`, `[ServerAuthenticationMessage]` và `[ClientAuthenticationMessage]` cũng chuyển từ `Fomoxa.Unity` sang `Fomoxa.Networking`, vào assembly `Fomoxa.Networking`. File nào chỉ dùng các type này qua `using Fomoxa.Unity;` sẽ hết biên dịch được với lỗi CS0246; hãy thêm `using Fomoxa.Networking;`. [Danh mục API](reference/api.md) liệt kê mọi type cùng namespace và assembly của nó.

`Fomoxa.Networking` có các type mới: `FomoxaMath`, `BoundingBox`, `BoundingBox2D`, `TickTimer`, `SeededRandom` và `NetworkContact`. Nếu một file cũng import một type cùng tên từ namespace khác, trình biên dịch báo CS0104; hãy viết tên đầy đủ của type bạn muốn dùng.

Editor sinh cùng các model và codec như 0.8.0. Sau lần biên dịch đầu với 0.9.0, nó còn ghi `FomoxaStamp.cs` vào thư mục sinh; hãy commit file này cùng phần code sinh còn lại. Chỉ build ngoài Unity mới kiểm file này.

System message không đổi, nên schema fingerprint của project giữ nguyên và build 0.8.0 với build 0.9.0 qua được handshake của nhau. Bản phát hành chưa được kiểm với các phiên bản trộn lẫn.

`EntityBehaviour`, `StandaloneEntity`, `StandalonePrefabs`, `StandaloneBehaviours` và `StandaloneRuntime` giờ là internal, nên console server viết trên chúng không còn biên dịch được. Hãy viết lại nó trên API server, với các class behaviour mà project Unity đã có, như mô tả ở [viết server](console-server/runtime.md). Build console lỗi `FOMOXA034` khi code sinh không có `FomoxaStamp.cs`, và lỗi `FOMOXA035` khi file đó đến từ phiên bản package hay schema khác; hãy mở project Unity một lần hoặc chạy **Tools > Fomoxa > Generate**. Xem [code sinh ra](console-server/project.md#generated-code).

Các thay đổi khác có thể cần sửa code:

- Physics backend tự viết phải cài các member mới. `IPhysicsWorld` và `IPhysicsWorld2D` có `SetEnabled`, `IsEnabled`, `SetCollisionIgnored` và `GetBounds`; `IPhysicsScenes` có `WorldOf`, `WorldOf2D`, `EntityOf`, `SetContactTracker` và `CollectTouching`; `NetworkPhysics` có các member abstract `WorldOf`, `WorldOf2D`, `ObjectOf` và `ForgetBodies`. Xem [physics API](reference/physics.md#interfaces).
- `INetworkEntity.EntityBehaviours` đã bị bỏ. Các manager lấy behaviour của object qua một interface internal, nên chỉ backend Unity và backend console của package spawn được object.

### Bổ sung <a href="#added" id="added"></a>

- API server: một class `NetworkBehaviour` biên dịch được trong Unity và ở console server chạy không cần Unity. Ở console, `ServerRunner` và `ServerRunnerOptions` khởi động server, `Listen` và `StopOnSignal` cho chương trình tự bắt đầu lắng nghe và tự xử lý tín hiệu dừng, còn `Prefabs.Register` và `Prefabs.RegisterSceneBehaviour` đưa prefab và scene object cho server. Xem [console server](console-server/overview.md) và [viết server](console-server/runtime.md).
- Các member mà code dùng chung cần, có cả trong Unity: pose, cha và các hàm tìm behaviour của `NetworkObject`, `NetworkBehaviour.Log`, `NetworkManager.FindBehaviours` và `TryGetObject`, `Prefabs.Take` theo prefab id, `TimeManager.TickTime`, `NetworkLog.Info`, và `OnContactEnter`, `OnContactExit` với `NetworkContact` trên các component contact. Xem [type dùng chung](console-server/reference.md#shared-types).
- `FomoxaMath`, `BoundingBox`, `BoundingBox2D`, `TickTimer` và `SeededRandom`, cho code chạy ở cả hai phía. Xem [hàm hỗ trợ](console-server/reference.md#helpers).
- Console server có thể trim và biên dịch bằng Native AOT. Xem [phát hành](console-server/project.md#publishing).
- Trang [chuyển code server Unity](console-server/converting.md) sang class dùng chung, có ví dụ và các bảng ghi thứ thay cho từng API Unity.
- Lỗi của console về prefab hay scene behaviour chưa có factory nêu `Prefabs.Register` và `Prefabs.RegisterSceneBehaviour`.

## 0.8.0 <a href="#080" id="080"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.8.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.8.0` |
| `com.fomoxa.rpc` | 0.1.11; cần `com.fomoxa.networking` 0.8.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.11` |
| `com.fomoxa.networking.rapier` | 0.5.0; cần `com.fomoxa.networking` 0.8.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.5.0` |
| `com.fomoxa.networking.steam` | 0.1.6; cần `com.fomoxa.networking` 0.8.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.6` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.7.0 <a href="#upgrading-from-070" id="upgrading-from-070"></a>

Nâng `com.fomoxa.rpc` lên 0.1.11, `com.fomoxa.networking.rapier` lên 0.5.0 và `com.fomoxa.networking.steam` lên 0.1.6 cùng lúc với package. Với package 0.8.0, `com.fomoxa.rpc` 0.1.10 báo lỗi khi sinh code, Steam 0.1.5 ném lỗi phiên bản khi `NetworkManager` tạo transport, còn Rapier 0.4.1 không biên dịch được, vì world của nó thiếu query pose mà lag compensation cần.

Các message mới mang việc đổi cha, object lồng, animation của owner và các dãy object message reliable, và trường của `ObjectFrame` chứa các mục giờ tên là `Items` thay cho `Data`. Bản build 0.7.0 và bản build 0.8.0 từ chối nhau với `HandshakeFailure.SchemaConflict`, nên hãy nâng server và mọi bản build client cùng lúc.

Lần sinh code đầu tiên sau khi cập nhật ghi lại code sinh của `ObjectFrame` và thêm code của các message mới; hãy commit nó và build console server từ đó. Code mà 0.7.0 đã sinh vẫn biên dịch với 0.8.0, với cảnh báo CS0618 vì nó dùng `ObjectFrame.Data`. `ObjectFrame.Data` còn lại như một tên lỗi thời của `Items` và không được gửi đi; bản số giữa sau sẽ bỏ nó. Ở batch mode, chạy lần sinh một lần:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

`TransformFrame.Data`, tên lỗi thời mà 0.7.0 giữ lại, đã bị bỏ. Project có code sinh vẫn từ 0.6.0 không biên dịch được với 0.8.0: hãy sinh một lần với 0.7.0 trước, hoặc đổi `Data` thành `Items` trong `TransformFrameNetCodec.cs` của nó.

Các thay đổi khác có thể cần sửa code:

- `NetworkTransform` hiển thị object ở xa chậm đúng Interpolation Ticks so với `TimeManager.ViewTick` khi đồng hồ của client đã đồng bộ. Trước đây độ trễ dao động từ 0 tới Interpolation Ticks, nên object ở xa giờ có thể hiện muộn hơn một chút. Xem [hành vi trên client](synchronization/transform.md#client-behavior).
- Client bỏ một reconcile state tới sau khi một state mới hơn của cùng behaviour đã được xử lý. Xem [reconciliation](prediction/reconciliation.md).
- `IPhysicsWorld` và `IPhysicsWorld2D` có hai member mới, `SetQueryPose` và `ClearQueryPose`, nên physics backend do bạn tự viết phải cài chúng. Xem [physics API](reference/physics.md#interfaces).
- Hợp đồng backend có member mới cho object cha và object lồng: `IClientEntityBackend.PlaceNested` và `SetParent`, một tham số cha trên `PlaceSceneObject`, và `HasDynamicBody`, `SetParent`, `NestedParentOf`, `CollectNestedToSpawn`, `EndNested` trên `IServerEntityBackend`. Chỉ backend khác backend Unity và backend console của package bị ảnh hưởng.

### Bổ sung <a href="#added" id="added"></a>

- [Object lồng](objects/parenting.md#nested-objects): một prefab hay một scene có thể có component `NetworkObject` dưới gốc, mỗi cái có object id, owner và behaviour riêng.
- `ServerManager.SetParent` đổi cha của một object đã spawn sang một object khác, và client làm theo. Xem [đổi cha lúc chạy](objects/parenting.md#re-parent-at-run-time).
- [Pool có sẵn](objects/spawning.md#built-in-pool): Pooled và Warmup Count trên `NetworkObject`, `Prefabs.Take` và `Return` trên server.
- [Lag compensation](physics/lag-compensation.md): Lag Compensated trên `NetworkObject`, `NetworkHitboxes`, `TimeManager.ViewTick` và `ServerManager.Rewind`. Backend Rapier cho world của nó query pose để dùng cho việc này.
- Owner Authority trên `NetworkAnimator`, kèm `OwnerStateFilter`. Xem [cho owner quyết định](synchronization/animator.md#letting-the-owner-decide).
- `ClientManager.LocalPeerId` và `OnLocalPeerAssigned` cho client biết peer id của chính nó. Xem [client](connections/client.md#objects-and-timing).
- Component của các package hiển thị logo Fomoxa làm icon trong Inspector.

### Băng thông <a href="#bandwidth" id="bandwidth"></a>

- Các object message reliable cùng message id nằm liền nhau trong một lần flush, như một RPC gửi tới nhiều object liên tiếp, đi trong một `ReliableObjectFrame` với một số thứ tự và một lần xác nhận. Một RPC reliable có 4 byte tham số tốn 6 byte cho mỗi object thay vì 8 khi id của các object gần nhau. Xem [hàng đợi gửi và bundle](concepts/networking-model.md#send-queue-and-bundles).

## 0.7.0 <a href="#070" id="070"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.7.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.7.0` |
| `com.fomoxa.rpc` | 0.1.10; cần `com.fomoxa.networking` 0.7.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.10` |
| `com.fomoxa.networking.rapier` | 0.4.1; cần `com.fomoxa.networking` 0.7.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.4.1` |
| `com.fomoxa.networking.steam` | 0.1.5; cần `com.fomoxa.networking` 0.7.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.5` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.6.0 <a href="#upgrading-from-060" id="upgrading-from-060"></a>

Nâng `com.fomoxa.rpc` lên 0.1.10, `com.fomoxa.networking.rapier` lên 0.4.1 và `com.fomoxa.networking.steam` lên 0.1.5 cùng lúc với package. Chỉ phiên bản package mà chúng nhận là đổi. Với package 0.7.0, `com.fomoxa.rpc` 0.1.9 báo lỗi khi sinh code, Rapier 0.4.0 ném lỗi phiên bản khi tạo world, còn Steam 0.1.4 ném lỗi phiên bản khi `NetworkManager` tạo transport.

Bản cập nhật transform dùng bố cục byte mới, và message mới `ObjectFrame` mang các object message cùng message id. Trường của `TransformFrame` chứa các bản cập nhật giờ tên là `Items` thay cho `Data`, nên bản build 0.6.0 và bản build 0.7.0 từ chối nhau với `HandshakeFailure.SchemaConflict`. Hãy nâng server và mọi bản build client cùng lúc.

Lần sinh code đầu tiên sau khi cập nhật ghi lại code sinh của `TransformFrame` và thêm code của `ObjectFrame`; hãy commit nó và build console server từ đó. Code mà 0.6.0 đã sinh vẫn biên dịch với 0.7.0, với cảnh báo CS0618 vì nó dùng `TransformFrame.Data`, nên bạn không cần sửa nó. Editor sinh code sau khi biên dịch project. Ở batch mode, chạy lần sinh một lần:

```
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

`TransformFrame.Data` còn lại như một tên lỗi thời của `Items` và không được gửi đi. Bản số giữa sau sẽ bỏ nó, nên code của bạn đang đọc nó nên chuyển sang `Items`.

### Băng thông <a href="#bandwidth" id="bandwidth"></a>

- Bản cập nhật transform bỏ các trục vị trí không đổi. Một trục đã thôi đổi vẫn có mặt trong các bản cập nhật vị trí của 2 tick kế tiếp, phòng khi mất một bản. Khi id của các object gần nhau, bản cập nhật của một object di chuyển theo một trục tốn 5 byte thay cho 13. Xem [cách hoạt động](synchronization/transform.md#how-it-works).
- Mục của `TransformFrame` và của `ObjectFrame` gọi tên object bằng một byte khi id của nó lớn hơn id của mục trước từ 1 tới 255, và bỏ behaviour index bằng 0. Mục transform còn bỏ generation bằng 0.
- Các object message cùng message id trong một lần flush đi chung trong một `ObjectFrame`, xem [hàng đợi gửi và bundle](concepts/networking-model.md#send-queue-and-bundles). Một RPC reliable có 4 byte tham số, gọi trên nhiều object có id gần nhau, tốn 8 byte mỗi object thay cho 19. [Bộ đếm lưu lượng](advanced/debugging.md#traffic-counters) vẫn đếm từng message ở dòng của id của chính nó.

## 0.6.0 <a href="#060" id="060"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.6.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.6.0` |
| `com.fomoxa.rpc` | 0.1.9; cần `com.fomoxa.networking` 0.6.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.9` |
| `com.fomoxa.networking.rapier` | 0.4.0; cần `com.fomoxa.networking` 0.6.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.4.0` |
| `com.fomoxa.networking.steam` | 0.1.4; cần `com.fomoxa.networking` 0.6.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.4` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.5.0 <a href="#upgrading-from-050" id="upgrading-from-050"></a>

Nâng `com.fomoxa.rpc` lên 0.1.9, `com.fomoxa.networking.rapier` lên 0.4.0 và `com.fomoxa.networking.steam` lên 0.1.4 cùng lúc với package. Với package 0.6.0, `com.fomoxa.rpc` 0.1.8 báo lỗi khi sinh code, Rapier 0.3.0 không biên dịch, còn Steam 0.1.3 ném lỗi phiên bản khi `NetworkManager` tạo transport.

Ba message của chính package đã đổi: `SceneLoad` gọi tên các bản của scene, còn `ObjectSpawn` và `ObjectSceneSpawn` mang bản mà object nằm trong. Message mới `ObjectSceneMove` chuyển object giữa các bản, còn transform của object đang di chuyển giờ đi trong message mới `TransformFrame`, thay cho `TransformUpdate`. Các trường của `SceneLoad` không còn khớp với 0.5.0, nên bản build 0.5.0 và bản build 0.6.0 từ chối nhau với `HandshakeFailure.SchemaConflict`. Hãy nâng server và mọi bản build client cùng lúc. Lần sinh code đầu tiên sau khi cập nhật ghi lại code sinh của các message này và xóa các tệp của `TransformUpdate`; hãy commit nó và build console server từ đó.

Unity ở batch mode dừng trước lần sinh đó, vì code sinh của 0.5.0 không còn biên dịch được và batch mode thoát khi có lỗi biên dịch. Nếu project của bạn chỉ được build bằng batch mode, hãy mở nó trong Editor một lần, hoặc chạy lệnh sinh hai lần:

```
Unity -batchmode -nographics -ignorecompilererrors -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
Unity -batchmode -nographics -quit -projectPath <project> -executeMethod Fomoxa.Unity.Editor.FomoxaHook.GenerateFromMenu
```

Lần chạy đầu thoát với mã 0 dù biên dịch hỏng. Script của bạn chưa biên dịch nên nó không thấy các behaviour: nó báo các model sinh từ script của bạn là `BREAKING: message removed` và xóa code sinh của chúng. Lần chạy thứ hai biên dịch sạch, ghi lại các model đó và báo chúng là `COMPATIBLE: new message`. Hãy commit kết quả của lần chạy thứ hai. Lần chạy thứ hai tạo lại các tệp sinh của những model đó, nên tệp `.meta` của chúng có GUID mới. Code sinh không chứa component nào, nên không scene hay prefab nào tham chiếu tới các GUID đó.

Server giờ giữ được nhiều bản của một scene asset, và mọi lời gọi scene trừ lời gọi load đều gọi tên một bản, tức một `NetworkScene`, xem [bản](objects/scenes.md#instances). Scene id vẫn gọi tên asset, và các lời gọi load vẫn nhận nó. Thay các lời gọi scene như sau:

| 0.5.0 | 0.6.0 |
|---|---|
| `ServerManager.Scenes.LoadGlobal(sceneIds)`, không trả gì | Cùng lời gọi đó, giờ trả `NetworkScene` của từng bản |
| `UnloadGlobal(sceneIds)` | `UnloadGlobal(scenes)`, với các bản mà `LoadGlobal` đã trả |
| `LoadForPeers(sceneId, peerIds)`, thêm peer vào scene đã load | `Load(sceneId, peerIds)`, lần nào cũng tạo một bản mới và trả về nó. `AddPeers(scene, peerIds)` cho thêm peer vào một bản đã có |
| `UnloadForPeers(sceneId, peerIds)` | `RemovePeers(scene, peerIds)` |
| `Unload(sceneId)` | `Unload(scene)` |
| `Global`, `Contains`, `IsGlobal`, `HasLoaded`, `PeersOf`, `OnLoaded` và `OnLoadFailed` theo scene id | Cùng các member đó theo `NetworkScene`. `SceneIdOf(scene)` trả scene id của một bản, còn `InstancesOf(sceneId)` trả các bản của một asset |
| `ServerManager.Scenes.TryGetScene(sceneId, out Scene scene)` | `TryGetScene(networkScene, out Scene scene)`, trên `ServerManager.Scenes` và trên `ClientManager.Scenes` mới |
| `ISceneLoader.Load(loaded, failed)` | `Load(SceneLoadRequest request, Action<float> progress, Action<Scene> loaded, Action<Exception> failed)`. Load với `request.Physics` và truyền cho `loaded` đúng `Scene` của lần load này, xem [loader tùy chỉnh](objects/scenes.md#custom-loaders) |
| `ObjectMismatchArgs.SceneId` | `ObjectMismatchArgs.Scene` |
| Console server: `StandaloneEntity.SceneId` | `StandaloneEntity.Scene` |

Mọi bản đều load với `ScenePhysics.Shared` trừ khi bạn truyền `ScenePhysics.Own`, và một scene asset chỉ có được một bản `Shared` tại một thời điểm, nên bản `Shared` thứ hai của cùng asset ném `ArgumentException`. Hãy load các phòng của một map với `Own`, xem [physics của một bản](objects/scenes.md#physics-of-an-instance).

Code tự hiện thực các hợp đồng của package cũng đổi. Một scene host nhận `NetworkScene`, `ScenePhysics` của nó và một callback tiến độ trong `TryLoad`, và nhận `NetworkScene` trong `Unload`. `IServerEntityBackend.SceneIdOf` thành `SceneOf`, trả `NetworkScene`, còn `IServerEntityBackend` và `IClientEntityBackend` có thêm `MoveToScene`. Một backend physics hiện thực `IPhysicsScenes` với tham số `NetworkScene` (`LoadScene(scene, file)`, `UnloadScene(scene)`, `AddStatic`, `AddBody`) và member trừu tượng mới `NetworkPhysics.MoveBodies`. Với Rapier, `RapierScenes.WorldOf` và `WorldOf2D` nhận `NetworkScene`; `TryGetNetworkScene(gameObject.scene, out NetworkScene scene)` trên `ServerManager.Scenes` hoặc `ClientManager.Scenes` tìm nó từ một Unity scene.

### Bổ sung <a href="#added" id="added"></a>

- Nhiều bản của một scene asset cùng lúc, ví dụ mỗi trận một bản, mỗi bản chỉ tới các peer đã load nó. Xem [network scene](objects/scenes.md#instances).
- `ScenePhysics.Own` cho một bản physics world 3D và 2D riêng, nên các phòng của một map không va chạm nhau. Backend Rapier cho mỗi bản world Rapier riêng. Xem [physics của một bản](objects/scenes.md#physics-of-an-instance).
- `ServerManager.MoveToScene` chuyển một object đã spawn sang bản khác, và các behaviour của nó nhận `OnSceneChangedServer`, `OnSceneChangedClient`. Xem [chuyển object sang bản khác](objects/scenes.md#move-an-object-to-another-instance).
- `ClientManager.Scenes` với event load và `OnLoadProgress`, `TryGetNetworkScene` ở cả hai phía, và các event server `OnUnloaded`, `OnPeerLoaded`. Xem [event và truy vấn trên server](objects/scenes.md#server-events-and-queries).
- [Nhiều phòng trên một server](deploy/multiple-rooms.md) dựng một sảnh và các phòng trên một server headless, và chỉ cách đo một phòng tốn bao nhiêu.

### Băng thông <a href="#bandwidth" id="bandwidth"></a>

- `NetworkTransform` gửi các bản cập nhật của một tick tới một client trong một message và làm tròn chúng: vị trí và tỉ lệ tới 0,01 đơn vị, góc xoay trong khoảng 0,2 độ. Trục vượt ±327,67 được gửi bằng `float` chính xác, và message settle vẫn mang giá trị chính xác. Một bản cập nhật có vị trí và góc xoay tốn 17 byte thay cho 51 khi vị trí nằm trong tầm đó. Xem [cách hoạt động](synchronization/transform.md#how-it-works).

### Sửa lỗi <a href="#fixed" id="fixed"></a>

- Package khai báo `com.unity.modules.imgui` trong danh sách phụ thuộc. `NetworkStatsDisplay` dùng IMGUI, và project không có module đó thì không biên dịch được package.

## 0.5.0 <a href="#050" id="050"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.5.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.5.0` |
| `com.fomoxa.rpc` | 0.1.8; cần `com.fomoxa.networking` 0.5.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.8` |
| `com.fomoxa.networking.rapier` | 0.3.0; cần `com.fomoxa.networking` 0.5.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.3.0` |
| `com.fomoxa.networking.steam` | 0.1.3; cần `com.fomoxa.networking` 0.5.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.3` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.4.0 <a href="#upgrading-from-040" id="upgrading-from-040"></a>

Nâng `com.fomoxa.rpc` lên 0.1.8, `com.fomoxa.networking.rapier` lên 0.3.0 và `com.fomoxa.networking.steam` lên 0.1.3 cùng lúc với package. Với package 0.5.0, `com.fomoxa.rpc` 0.1.7 báo lỗi khi sinh code, Rapier 0.2.6 không biên dịch, còn Steam 0.1.2 ném lỗi phiên bản khi `NetworkManager` tạo transport.

Package có thêm một message của chính nó, `TransformAuthority`. Handshake chấp nhận message mà chỉ một phía biết, nên bản build 0.4.0 và 0.5.0 của một game không đổi model của chính nó vẫn kết nối được với nhau. Owner Authority cần 0.5.0 ở cả hai phía. Lần sinh code đầu tiên sau khi cập nhật thêm message mới vào `FomoxaAdapters.cs`, thêm `MessageModels` vào danh sách `src` của `fomoxa.toml` và tạo thư mục `MessageModels` trong Generated Folder, kèm một file `.gitkeep`. Hãy commit các file này và build console server từ chúng. Console server build với code sinh cũ dừng ngay khi khởi động, với `no TransformAuthority codec is registered`.

Code game trong Unity giờ làm việc với physics bằng kiểu UnityEngine. `NetworkObject.Body` và các thuộc tính liên quan trả kiểu mới, nên code dùng chúng với vector `System.Numerics` không còn biên dịch. Thay nó như sau:

| 0.4.0 | 0.5.0 |
|---|---|
| `NetworkObject.Body` và `Body2D`, kiểu `PhysicsBody` và `PhysicsBody2D` | [`NetworkBody` và `NetworkBody2D`](physics/physics-body.md), với `Vector3`, `Quaternion` và `Vector2` |
| `NetworkObject.Bodies` và `Bodies2D`, danh sách `PhysicsBody` và `PhysicsBody2D` | Danh sách `NetworkBody` và `NetworkBody2D` |
| `BodyState` và `BodyState2D` từ `body.State` | `NetworkBodyState` và `NetworkBodyState2D` |
| `Raycast`, `ShapeCast` và `Overlap` với giá trị `System.Numerics`, trả `RayHit` và `RayHit2D` | Cùng các lời gọi đó với giá trị Unity, trả `NetworkRayHit` và `NetworkRayHit2D`, xem [truy vấn physics](physics/queries.md) |
| `BodyShape.Box` và `BodyShape2D.Box` với vector `System.Numerics` | `NetworkShapes.Box` và `NetworkShapes.Box2D` |
| Rapier: `MoveCharacter`, `CreateJoint` và `AddEffector` với `PhysicsBody` hoặc `PhysicsBody2D` | Cùng các lời gọi đó với `NetworkBody` hoặc `NetworkBody2D` và vector Unity, xem [character controller](rapier/character-controller.md) và [effector](rapier/effectors.md) |
| Rapier: constructor của `JointDesc`, `JointDesc.Rope` và `JointDesc.Spring` với giá trị `System.Numerics` | `NetworkJoints.Create`, `Rope` và `Spring`, cùng `Create2D`, `Rope2D` và `Spring2D`, xem [joint](rapier/joints.md) |

`body.Core` trả `PhysicsBody` bên trong một `NetworkBody` cho code bạn dùng chung với console server, còn `new NetworkBody(physicsBody)` đi theo chiều ngược lại. Các method của `IPhysicsWorld` và `IPhysicsWorld2D` giữ kiểu `System.Numerics`, console server cũng vậy.

Backend physics viết ngoài package có thêm member phải cài: `SetKind` trên `IPhysicsWorld` và `IPhysicsWorld2D`, `BodyOf(Transform)` và `Body2DOf(Transform)` trên `NetworkPhysics`. Code tự dựng `TransformProtocol` truyền codec của `TransformAuthority` vào đối số mới `authorityCodec`; `TransformProtocol.From(registry)` không đổi.

Authenticator đăng ký model viết tay, như `JoinRequest` của trang authentication trước đây, vẫn chạy, vì `server.On` và `context.Send` không đổi. Khai message của chúng bằng method, như phần dưới, là tuỳ chọn.

### Bổ sung <a href="#added" id="added"></a>

- `NetworkTransform` bật Owner Authority lấy pose từ client owner. Server nội suy các mẫu của owner, ghi chúng vào object và chuyển tiếp cho các client khác, còn `OwnerSampleFilter` cho server bỏ một mẫu, ví dụ mẫu đi quá xa. Xem [cho owner quyết định](synchronization/transform.md#letting-the-owner-decide). Object có behaviour dự đoán không dùng được chế độ này.
- [Raw message](messaging/messages.md) khai được bằng method `[ServerMessage]` và `[ClientMessage]` của một `NetworkMessageBehaviour`, và generator viết method gửi cho chúng. Không dùng component đó thì `ClientManager.Send<T>`, `ServerManager.Send<T>` và `ServerManager.Broadcast<T>` gửi một model bằng codec của nó, `MessageDispatcher.Register<T>` đưa cho handler một model đã giải mã, và `MessageDispatcher.Unregister` gỡ một handler.
- Authenticator khai message theo cùng cách, bằng method [`[ServerAuthenticationMessage]` và `[ClientAuthenticationMessage]`](connections/authentication.md#declare-messages).
- `NetworkObject.NetworkManager` và `NetworkBehaviour.NetworkManager` trả manager đã spawn object, còn `ServerManager.StartedPeers` liệt kê các peer đã start.
- `ServerManager.OnInputRejected` và `OnServerRpcRejected` báo input và server RPC mà server bỏ vì người gửi không sở hữu object, xem [event message](reference/callbacks.md#message-events). Cảnh báo server ghi cho chúng ở 0.4.0 giờ chỉ xuất hiện khi không có gì đăng ký.
- `PrefabRegistry.SetFactory` gán factory cho một prefab đã có trong danh sách, dù nó chạy trước hay sau `NetworkManager.Awake`. Xem [factory và pooling](objects/spawning.md#factories-and-pooling).

## 0.4.0 <a href="#040" id="040"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.4.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.4.0` |
| `com.fomoxa.rpc` | 0.1.7; cần `com.fomoxa.networking` 0.4.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.7` |
| `com.fomoxa.networking.rapier` | 0.2.6; cần `com.fomoxa.networking` 0.4.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.6` |
| `com.fomoxa.networking.steam` | 0.1.2; cần `com.fomoxa.networking` 0.4.0 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.2` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.5 <a href="#upgrading-from-035" id="upgrading-from-035"></a>

Nâng `com.fomoxa.rpc` lên 0.1.7, `com.fomoxa.networking.rapier` lên 0.2.6 và `com.fomoxa.networking.steam` lên 0.1.2 cùng lúc với package. Với package 0.4.0, `com.fomoxa.rpc` 0.1.6 báo lỗi khi sinh code, Rapier 0.2.5 ném lỗi phiên bản khi tạo world, còn Steam 0.1.1 ném lỗi phiên bản khi `NetworkManager` tạo transport.

Một `NetworkBehaviour` giờ khai state và input bằng trường, khai đối số của RPC bằng tham số, và package sinh model. Code đăng ký model trên `NetworkBehaviour` không còn biên dịch. Thay nó như sau:

| 0.3.5 | 0.4.0 |
|---|---|
| `OnRegisterState` với `state.Use(adapter, instance, onChanged)` | [Trường `[NetworkState]`](synchronization/state.md), `OnChanged` đặt tên callback |
| `state.Use(..., onlyWhenDirty: true)` | `[NetworkStateModel(OnlyWhenDirty = true)]` trên class |
| `state.Use(index, collection, ...)` | Một [trường tập hợp](synchronization/collections.md) với `[NetworkState(Index = n)]` |
| `OnRegisterInput` với `input.Use(adapter, gather, apply)` | [Trường `[NetworkInput]`](prediction/input.md), `OnGatherInput` và `OnApplyInput` |
| `input.Reconcile(adapter, capture, restore, matches)` | [Trường `[NetworkReconcile]`](prediction/reconciliation.md), `OnCaptureState` và `OnRestoreState`; `Tolerance` trên attribute thay cho `matches` |
| `OnRegisterRpcs` và method `[NetworkRpc]` | Method `[ServerRpc]` và `[ClientRpc]` |
| `SendServerRpc(adapter, model)`, `SendObserversRpc(adapter, model)`, `SendTargetRpc(peerId, adapter, model)` | [Method gửi](messaging/rpc.md#sending) được sinh, ví dụ `SendFireServerRpc(direction, weapon)` |

Một RPC có tham số duy nhất là model giờ gửi một model sinh chứa model đó, trên `ReliableOrdered` trừ khi attribute chỉ kênh khác. Ở 0.3.5, nó gửi chính model đó, trên `[NetworkChannel]` của model.

Editor ghi model sinh vào thư mục con `StateModels` và `RpcModels` của Generated Folder, và chặn Play mode và việc build player khi một model còn thiếu hoặc đã cũ.

Giao thức và message của chính package không đổi, nhưng message của game đổi theo model sinh. Hãy cập nhật server và client của game cùng lúc, vì bản build làm với 0.3.5 có thể không kết nối được với bản làm với 0.4.0. [Server console](console-server/runtime.md) vẫn đăng ký model trên `EntityBehaviour` như ở 0.3.5; nếu nó dùng chung một behaviour với client Unity, nó dùng model mà Editor sinh.

### Khai bằng trường <a href="#declaring-with-fields" id="declaring-with-fields"></a>

- Trường state có thể mang mọi kiểu có kiểu dây, kể cả model. Tập hợp cũng là trường, nên một behaviour có thể giữ trường state và tập hợp cạnh nhau.
- Một RPC nhận bao nhiêu tham số cũng được. Generator viết một method gửi có kiểu cho mỗi RPC, và đường gửi theo tên nhận các giá trị dưới dạng một đối số hoặc một tuple: `SendServerRpc(nameof(Fire), (direction, weapon))`.
- Khi package sinh một model có trường đã đổi, Console hiện cảnh báo `[Fomoxa]` kèm một kết luận. `COMPATIBLE` nghĩa là bản build cũ của game vẫn kết nối được, `BREAKING` nghĩa là không. [Đổi trường](synchronization/state.md#changing-the-fields) liệt kê thay đổi nào giữ cho bản build cũ kết nối được.

## 0.3.5 <a href="#035" id="035"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.5 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.5` |
| `com.fomoxa.rpc` | 0.1.6; cần `com.fomoxa.networking` 0.3.5 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.6` |
| `com.fomoxa.networking.rapier` | 0.2.5; cần `com.fomoxa.networking` 0.3.5 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.5` |
| `com.fomoxa.networking.steam` | 0.1.1; cần `com.fomoxa.networking` 0.3.5 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.1` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.4 <a href="#upgrading-from-034" id="upgrading-from-034"></a>

Nâng `com.fomoxa.rpc` lên 0.1.6, `com.fomoxa.networking.rapier` lên 0.2.5 và `com.fomoxa.networking.steam` lên 0.1.1 cùng lúc với package. Với package 0.3.5, `com.fomoxa.rpc` 0.1.5 báo lỗi khi sinh code, Rapier 0.2.4 ném lỗi phiên bản khi tạo world, còn Steam 0.1.0 ném lỗi phiên bản khi `NetworkManager` tạo transport.

Giao thức trên dây, fingerprint, định dạng scene file và code sinh ra không đổi, nên peer 0.3.4 và 0.3.5 kết nối được với nhau và bạn không cần sinh lại code.

`HandlerExceptionArgs` giờ là class thay vì struct, với cùng constructor và property. Mã nguồn của bạn biên dịch được mà không cần sửa, nhưng assembly đã biên dịch với 0.3.4 phải biên dịch lại.

Trong Editor và bản build Development, server giờ log một cảnh báo khi một state đăng ký với `onlyWhenDirty: true` thay đổi mà không có lệnh gọi `SetStateDirty()`. Đặt State Mark Warning Seconds trên `NetworkManager` bằng 0 để tắt phép kiểm.

### Lỗi <a href="#errors" id="errors"></a>

- Subscriber của `ServerManager.OnHandlerException` có thể đặt `HandlerExceptionArgs.Disconnect` thành `false` để giữ kết nối với client sau khi một message handler trên server ném exception. Server sau đó giao phần còn lại của bundle và các message tiếp theo.
- Trong Editor và bản build Development, server cảnh báo một lần cho mỗi object khi một state đăng ký với `onlyWhenDirty: true` đã khác với lần gửi cuối trong State Mark Warning Seconds (mặc định 2) mà không có lệnh gọi `SetStateDirty()`. Server console bật phép kiểm bằng `NetworkSettings.StateMarkWarning`.
- Trang mới [Lỗi](concepts/error-handling.md) liệt kê lỗi nào kết thúc kết nối, lỗi nào chỉ bỏ một message, và vì sao.

### com.fomoxa.rpc 0.1.6 <a href="#comfomoxarpc-016" id="comfomoxarpc-016"></a>

- Khi server từ chối credential trong `ConnectOptions.Credential`, `ConnectException.Status` giờ mang chi tiết đã decode nếu method xác thực khai kiểu của nó.
- Một transport có thể cài `IPeerAddress` để báo cho `RpcServer` địa chỉ của peer mà nó đã nhận, ví dụ khi nó đọc địa chỉ của client từ một proxy. `TcpTransport` vẫn báo địa chỉ của socket.

## com.fomoxa.networking.steam 0.1.0 <a href="#comfomoxanetworkingsteam-010" id="comfomoxanetworkingsteam-010"></a>

Một package mới thêm transport Steam. Các phần khác không có phiên bản mới.

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking.steam` | 0.1.0; cần `com.fomoxa.networking` 0.3.4 và Steamworks.NET 2025.165.0 trở lên | `https://github.com/fomoxa/com.fomoxa.networking.steam.git#0.1.0` |

`SteamNetworkTransport` nối người chơi theo SteamID qua Steam. Khi hai máy không nối thẳng được với nhau, Steam đưa dữ liệu qua mạng relay của Valve, nên người chơi host được sau NAT mà không cần mở cổng. Nó chạy trong bản build standalone Windows, Linux và macOS cùng Steam client, và không có server dedicated hay server console. Transport không khởi động Steam: game của bạn khởi động nó và gọi callback của Steam mỗi frame. Trang [Steam](connections/transports/steam.md) hướng dẫn cách thiết lập.

## 0.3.4 <a href="#034" id="034"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.4 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.4` |
| `com.fomoxa.rpc` | 0.1.5; cần `com.fomoxa.networking` 0.3.4 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.5` |
| `com.fomoxa.networking.rapier` | 0.2.4; cần `com.fomoxa.networking` 0.3.4 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.4` |

`Fomoxa.Backend.Templates` 0.1.1, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.3 <a href="#upgrading-from-033" id="upgrading-from-033"></a>

Nâng `com.fomoxa.rpc` lên 0.1.5 và `com.fomoxa.networking.rapier` lên 0.2.4 cùng lúc với package. Với package 0.3.4, `com.fomoxa.rpc` 0.1.4 báo lỗi khi sinh code, còn Rapier 0.2.3 ném lỗi phiên bản khi tạo world.

Giao thức trên dây, fingerprint và định dạng scene file không đổi, nên peer 0.3.3 và 0.3.4 kết nối được với nhau.

`IClientPredictionBackend.EndCorrection` giờ nhận tick của state bị sửa: `EndCorrection(INetworkEntity entity, uint tick)`. Chỉ backend cho engine khác mới hiện thực interface này, và backend Unity cùng backend console trong package đã làm theo.

Lần sinh code kế tiếp ghi lại `FomoxaAdapters.cs`, file này giờ ghi tên của mọi message. Hãy commit file vừa sinh lại. Code sinh bằng 0.3.3 vẫn biên dịch, và `FomoxaRegistry.NameOf` trả null cho tới khi bạn sinh lại.

### Công cụ debug <a href="#debug-tools" id="debug-tools"></a>

- Collect Statistics trên `NetworkManager` bật bộ đếm lưu lượng cho bundle và cho từng message, trong `ClientManager.Statistics` và `ServerManager.Statistics`, với tên message lấy từ `FomoxaRegistry.NameOf`.
- `NetworkStatsDisplay` hiện số liệu kết nối, lưu lượng, tick và prediction ở một góc của Game view.
- `SimulatedNetworkTransport` thêm độ trễ, jitter, mất gói, lặp gói và sai thứ tự vào một transport khác trong Editor và bản build Development, và `SimulatedTransportFactory` làm việc đó trên server console.
- `NetworkTransform.OnCorrected` và `LastCorrection` báo mỗi lần sửa của prediction dời object bao xa, và Draw Corrections hiện các cú nhảy trong Scene view.
- `ServerManager.DroppedInputs` đếm số input bị bỏ của mọi client.

[Debug](advanced/debugging.md) và [giả lập mạng](connections/transports/simulated.md) giải thích chúng.

## 0.3.3 <a href="#033" id="033"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.3 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.3` |
| `com.fomoxa.rpc` | 0.1.4; cần `com.fomoxa.networking` 0.3.3 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.4` |
| `com.fomoxa.networking.rapier` | 0.2.3; cần `com.fomoxa.networking` 0.3.3 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.3` |
| `Fomoxa.Backend.Templates` | 0.1.1 | `dotnet new install Fomoxa.Backend.Templates::0.1.1` |

Directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.2 <a href="#upgrading-from-032" id="upgrading-from-032"></a>

Nâng `com.fomoxa.rpc` lên 0.1.4 và `com.fomoxa.networking.rapier` lên 0.2.3 cùng lúc với package. Với package 0.3.3, `com.fomoxa.rpc` 0.1.3 báo lỗi khi sinh code, còn Rapier 0.2.2 ném lỗi phiên bản khi tạo world.

Lần sinh code kế tiếp ghi lại mọi file sinh ra, vì mỗi file ghi phiên bản `fomoxac` và giờ có thêm dòng `// <auto-generated/>`. Hãy commit thư mục vừa sinh lại. Giao thức trên dây, fingerprint, API và định dạng scene file không đổi, nên peer 0.3.2 và 0.3.3 kết nối được với nhau.

### fomoxac 0.2.3 <a href="#fomoxac-023" id="fomoxac-023"></a>

Package đi kèm `fomoxac` 0.2.3 cho Windows x64, Linux x64 và macOS, cùng phiên bản với backend template, gateway và directory. File C# sinh ra được đánh dấu là mã sinh, nên project bật nullable reference types và coi cảnh báo là lỗi vẫn biên dịch chúng không có cảnh báo nào.

### Backend template 0.1.1 <a href="#backend-template-011" id="backend-template-011"></a>

Template giờ có cả `fomoxac` cho macOS, nên backend build trên macOS cũng sinh được codec. Backend tạo từ 0.1.0 có thể chép `tools/fomoxac/osx/` từ gói mới và thêm dòng `OSX` vào `.csproj` của nó.

## 0.3.2 <a href="#032" id="032"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.2 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.2` |
| `com.fomoxa.rpc` | 0.1.3; cần `com.fomoxa.networking` 0.3.2 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.3` |
| `com.fomoxa.networking.rapier` | 0.2.2; cần `com.fomoxa.networking` 0.3.2 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.2` |

`Fomoxa.Backend.Templates` 0.1.0, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.1 <a href="#upgrading-from-031" id="upgrading-from-031"></a>

Nâng `com.fomoxa.rpc` lên 0.1.3 và `com.fomoxa.networking.rapier` lên 0.2.2 cùng lúc với package. Với package 0.3.2, `com.fomoxa.rpc` 0.1.2 báo lỗi khi sinh code, còn Rapier 0.2.1 ném lỗi phiên bản khi tạo world.

API, giao thức trên dây, schema của handshake và định dạng scene file không đổi, nên peer 0.3.1 và 0.3.2 kết nối được với nhau, còn code đã sinh và scene file đã xuất không cần sửa.

### Sinh code trên macOS <a href="#code-generation-on-macos" id="code-generation-on-macos"></a>

Package giờ có `fomoxac` cho Editor trên macOS, cạnh bản Windows x64 và Linux x64. Đó là một binary cho cả Apple silicon và Intel, cần macOS 11 trở lên. Cả ba đều là `fomoxac` v0.2.2, nên sinh ra cùng một code.

## 0.3.1 <a href="#031" id="031"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.1 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.1` |
| `com.fomoxa.rpc` | 0.1.2; cần `com.fomoxa.networking` 0.3.1 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.2` |
| `com.fomoxa.networking.rapier` | 0.2.1; cần `com.fomoxa.networking` 0.3.1 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.1` |

`Fomoxa.Backend.Templates` 0.1.0, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.3.0 <a href="#upgrading-from-030" id="upgrading-from-030"></a>

Hãy cập nhật server trước client, hoặc cùng lúc. Qua UDP, UDP mã hóa và WebSocket, client 0.3.1 gửi handshake của schema có từ 63 message trở lên thành nhiều gói. Server 0.3.0 bỏ các gói đó, và client dừng với `HandshakeFailed` và `Timeout`. Số message này tính cả message của package. Client 0.3.0 vẫn vào được server 0.3.1, còn kết nối TCP và TLS không đổi.

- Cập nhật `com.fomoxa.rpc` lên 0.1.2 và `com.fomoxa.networking.rapier` lên 0.2.1 cùng với package. Với package 0.3.1, `com.fomoxa.rpc` 0.1.1 báo lỗi khi sinh code, còn Rapier 0.2.0 ném lỗi phiên bản khi tạo world.
- Console server biên dịch `Standalone~` và tham chiếu `Runtime/Plugins/Fomoxa.Net.dll` của package, nên hãy build lại nó từ package 0.3.1.

API, schema của handshake và định dạng scene file giống 0.3.0, nên code đã sinh và scene file đã xuất không phải đổi.

### Handshake lớn <a href="#large-handshakes" id="large-handshakes"></a>

Ở 0.3.0, handshake đi trong một gói, và gói đó dài thêm 14 byte cho mỗi message của schema. Qua UDP thường nó vượt 1200 byte từ 84 message, sớm hơn khi có mã hóa, và mạng bỏ mảnh IP thì bỏ luôn gói đó, nên client không kết nối được qua mạng ấy. Package giờ mang Fomoxa.Net 0.1.4: handshake dài hơn 900 byte được chia thành nhiều phần, mỗi phần một gói. Khi có mã hóa, mỗi datagram không quá 1200 byte với vé dài tới 249 byte. Như ở 0.2.0, bản build Fomoxa.Net của package giữ bản sửa cho lệnh gửi trong Mono của Unity (xem [Fomoxa.Net](#fomoxanet) của 0.2.0).

## 0.3.0 <a href="#030" id="030"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.3.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.3.0` |
| `com.fomoxa.rpc` | 0.1.1; cần `com.fomoxa.networking` 0.3.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.1` |
| `com.fomoxa.networking.rapier` | 0.2.0; cần `com.fomoxa.networking` 0.3.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.2.0` |

`Fomoxa.Backend.Templates` 0.1.0, directory và gateway ở tag `0.2.0` không có phiên bản mới.

### Nâng cấp từ 0.2.0 <a href="#upgrading-from-020" id="upgrading-from-020"></a>

Server 0.3.0 không nhận client 0.2.0, và client 0.2.0 không vào được server 0.3.0. Các model scene file của package có thêm trường nên handshake thấy schema khác. Hãy cập nhật server và mọi bản build của client cùng lúc.

- Cập nhật `com.fomoxa.rpc` lên 0.1.1 và `com.fomoxa.networking.rapier` lên 0.2.0 cùng với package. Với package 0.3.0, `com.fomoxa.rpc` 0.1.0 báo lỗi khi sinh code, còn Rapier 0.1.1 ném lỗi phiên bản khi tạo world.
- Package từ chối scene file do 0.2.0 ghi. Hãy xuất lại bằng Tools > Fomoxa > Export Network Scene Files rồi chép file mới sang console server. Trước khi build player, package tự ghi lại những file nó không đọc được.
- Dữ liệu game tự mã hoá bằng model scene file của package có thể giải mã lỗi với `MessageDecodeException`, ví dụ một catalogue màn chơi chứa mảng giá trị `SceneFileCollider2D`. Hãy mã hoá lại dữ liệu đó.
- Console server biên dịch `Standalone~` của package, nên hãy build lại nó từ package 0.3.0.
- Với `RigidbodyPhysics`, `Raycast` không có bộ lọc và `Overlap` theo bán kính giờ dùng `QueryFilter.All`. Chúng xét mọi layer, kể cả Ignore Raycast, trúng cả trigger, và truy vấn bắt đầu bên trong một collider trúng collider đó ở khoảng cách 0. Truyền một [`QueryFilter`](physics/queries.md#filters) để bỏ bớt layer hoặc trigger.
- Ở 0.2.0, client từ xa chỉ đặt body trên GameObject của network object làm proxy. Body trên GameObject con giờ theo quy tắc của [nhiều body](physics/overview.md#several-bodies): body con mà GameObject của nó có `NetworkTransform` cũng là proxy, còn body con không có thì client tự mô phỏng. `Rigidbody2D` tắt Simulated không phải là body.

### Physics <a href="#physics" id="physics"></a>

- [Truy vấn physics](physics/queries.md): mọi truy vấn nhận một `QueryFilter` gồm layer mask, một body cần bỏ qua và việc có tính trigger hay không. World có thêm `ShapeCast` và `Overlap` theo hình, còn `NetworkPhysics.WorldsOf` trả các world của một scene.
- [PhysicsBody](physics/physics-body.md) có thêm `AddTorque`, `AddTorqueImpulse`, `AddForceAtPoint` và `AddImpulseAtPoint`. [Va chạm liên tục](physics/physics-body.md#continuous-collision) bật qua `BodyMotion.ContinuousCollision`, được `BodyDescriptions` lấy từ trường Collision Detection.
- `PhysicsBody.GetContactPoints` liệt kê chỗ hai body chạm nhau sau bước gần nhất, còn [`NetworkCollision.GetContactPoints`](physics/contacts.md#contact-points) liệt kê các điểm của một sự kiện va chạm. Qua `PhysicsBody`, `RigidbodyPhysics` không trả điểm nào cho body 3D.
- `NetworkObject.Bodies` và `Bodies2D` liệt kê các [body](physics/overview.md#several-bodies) của một ragdoll hay một chiếc xe, và `NetworkTransform` trên GameObject con có body đồng bộ body đó.

### Console server và scene file <a href="#console-servers-and-scene-files" id="console-servers-and-scene-files"></a>

- Entity khai báo body con bằng `GetChildBodies` và `GetChildBodies2D`, và gửi pose của chúng bằng `SyncTransform(sync, ChildBody.Of(index), receiver)`. Xem [nhiều body](console-server/physics.md#several-bodies).
- Scene file mang body con của scene object, body mà mỗi behaviour nằm trên, và effector 2D của collider tĩnh. Overload `BehaviourSite` của `StandaloneBehaviours.Register` cho behaviour biết GameObject của nó mang body nào. Xem [scene file](advanced/editor-integration.md#scene-files).

### Backend Rapier 0.2.0 <a href="#rapier-backend-020" id="rapier-backend-020"></a>

- Ngoài Windows x64 và Linux x64, giờ có thư viện native cho Windows arm64, Linux arm64, macOS, Android `arm64-v8a` và `armeabi-v7a`, iOS và Web. Một workflow build so hash của chúng với danh sách tham chiếu, và player Windows dưới Mono và IL2CPP, player Web và player Android cho cùng hash. Xem [nền tảng](rapier/setup.md#platforms) và [nền tảng đã kiểm](rapier/determinism.md#checked-platforms).
- Truy vấn, lực, mô-men, va chạm liên tục, điểm tiếp xúc và nhiều body ở trên chạy cùng API như với `RigidbodyPhysics`, và Rapier trả cả điểm tiếp xúc của body 3D.
- [Joint](rapier/joints.md) từ component joint của Unity và từ code.
- `MoveCharacter`, một [character controller](rapier/character-controller.md) cho body kinematic.
- Năm [effector](rapier/effectors.md) 2D của Unity.

## 0.2.0 <a href="#020" id="020"></a>

Bản phát hành này gồm các phần sau, phát hành cùng nhau:

| Phần | Phiên bản | Cài đặt |
|---|---|---|
| `com.fomoxa.networking` | 0.2.0 | `https://github.com/fomoxa/com.fomoxa.networking.git#0.2.0` |
| `com.fomoxa.rpc` | 0.1.0, bản phát hành đầu; cần `com.fomoxa.networking` 0.2.0 | `https://github.com/fomoxa/com.fomoxa.rpc.git#0.1.0` |
| `com.fomoxa.networking.rapier` | 0.1.1; cần `com.fomoxa.networking` 0.2.0 | `https://github.com/fomoxa/networking-rapier.git?path=com.fomoxa.networking.rapier#0.1.1` |
| `Fomoxa.Backend.Templates` | 0.1.0, bản phát hành đầu | `dotnet new install Fomoxa.Backend.Templates::0.1.0` |
| `fomoxa-directory`, `fomoxa-gateway` | 0.2.0, bản phát hành đầu, dạng mã nguồn | [fomoxa/gateway](https://github.com/fomoxa/gateway) ở tag `0.2.0`; build bằng Cargo |

### Nâng cấp từ 0.1.0 <a href="#upgrading-from-010" id="upgrading-from-010"></a>

Server 0.2.0 không nhận client 0.1.0, và client 0.2.0 không vào được server 0.1.0. Package có thêm model hệ thống nên handshake thấy schema khác, và mỗi datagram UDP giờ mang mã phiên. Hãy cập nhật server và mọi bản build của client cùng lúc.

- Cập nhật `com.fomoxa.networking.rapier` lên 0.1.1 cùng với package. Backend Rapier 0.1.0 báo lỗi phiên bản khi chạy với package 0.2.0.
- Package giờ mang `BouncyCastle.Cryptography.dll` và `Fomoxa.Net.WebSockets.dll` trong `Runtime/Plugins`. Nếu project của bạn có bản riêng của một trong hai assembly này, hãy xoá bản đó.
- Console server biên dịch `Standalone~` của package, nên hãy build lại nó từ package 0.2.0.
- Client bị server đóng kèm thông báo sẽ không kết nối lại nữa. Server gửi thông báo khi gọi `Kick`, khi [chuyển server](connections/transfer.md), và khi một handler phía server ném exception; ở 0.1.0, exception trong handler làm rớt kết nối và client kết nối lại. Client dừng với `StopReason.ServerClosed`, hoặc `Transferred` sau khi chuyển server. [Tham chiếu ClientManager](reference/client-manager.md) liệt kê mọi lý do mà sau đó client không thử lại.
- Object không có peer nào quan sát không gửi cập nhật state và transform nữa. Peer bắt đầu quan sát một object như vậy vẫn nhận state hiện tại của nó.

### Kết nối <a href="#connections" id="connections"></a>

- [Xác thực](connections/authentication.md): peer đi qua trạng thái mới `Authenticating` trước `Started`. `IServerAuthenticator` và `IClientAuthenticator`, hoặc component `NetworkAuthenticator`, trao đổi message với client, nhận hoặc từ chối nó kèm lý do, và có thể kiểm bất đồng bộ với cancellation token.
- `ServerManager.Kick(peerId)` báo cho client lý do nó bị đóng, sau khi gửi hết phần đang xếp hàng trong thời hạn Close Timeout Seconds. Xem [server](connections/server.md#peers).
- [Chuyển server](connections/transfer.md): `ServerManager.Transfer` gửi client sang server khác kèm một vé. Client tự kết nối tới đó và phát `OnTransferring`. `TransferTickets` cấp và kiểm vé HMAC-SHA256 có hạn dùng và nonce dùng một lần.
- [UDP mã hóa](connections/transports/encrypted-udp.md), mặc định tắt: `EncryptedUdpNetworkTransport` mã hoá mọi datagram bằng khoá riêng của mỗi kết nối. Dịch vụ đăng nhập của bạn cấp vé kết nối bằng `ConnectTokens`, và client truyền vé cho `StartConnection(address, port, connection)`.
- [TLS phía client](connections/transports/tls.md), mặc định tắt: client native kết nối qua TLS trên TCP và bằng `wss://` trên WebSocket. Package kiểm chứng chỉ với bộ gốc của Mozilla mang theo trong package. Chứng chỉ bị từ chối làm client dừng với `StopReason.TlsRejected`.
- [WebSocket mã hóa](connections/transports/encrypted-websocket.md): datagram UDP mã hoá chở trên WebSocket, để client WebGL tới được cùng các pod qua gateway.
- Listener UDP mã hoá chạy được [sau gateway](connections/transports/encrypted-udp.md#behind-a-gateway). `ServerManager.ArrivedOverWebSocket(peerId)` cho biết peer vào bằng đường nào.

### Message và đồng bộ <a href="#messages-and-synchronization" id="messages-and-synchronization"></a>

- Message reliable lớn hơn một bundle được chia nhỏ rồi ghép lại, tối đa 1 MiB. Gửi message lớn hơn trả `SendResult.TooLargeForReassembly`. Xem [channel](messaging/channels.md#message-size).
- [Tập hợp](synchronization/collections.md): `NetworkList<T>`, `NetworkDictionary<TKey, TValue>` và `NetworkSet<T>` gửi các thao tác làm trên chúng. Client lỡ thao tác thì xin lại toàn bộ tập hợp.
- [State](synchronization/state.md#marking-changes) có thể chỉ gửi khi bạn đánh dấu thay đổi, bằng `state.Use(..., onlyWhenDirty: true)` và `SetStateDirty()`.
- [Observer](objects/observers.md): `ServerManager.Groups` giữ các nhóm peer cho observer rule, và rule nào chỉ đổi kết quả khi game đổi gì đó thì tắt được việc tính lại theo chu kỳ bằng `RebuildsPeriodically`.
- Transform chỉ được đọc khi nguồn báo có thay đổi: `IPhysicsMotion` cho backend physics, và `SyncTransform(sync, receiver)` cho entity của console server.

### Hiệu năng <a href="#performance" id="performance"></a>

Server làm ít việc hơn mỗi tick. Nó tra observer bằng hash set, chỉ duyệt object có input, và bỏ qua object không ai quan sát. Runtime Fomoxa.Net tra peer theo id bằng bảng băm.

### Fomoxa.Net <a href="#fomoxanet" id="fomoxanet"></a>

Package mang một bản build tạm của Fomoxa.Net 0.1.3 với một bản sửa: lệnh gửi TCP hoặc WebSocket không còn chặn trong Mono của Unity trên Windows khi bộ đệm gửi của socket đầy. [Cài đặt](getting-started/installation.md) giải thích các phần dùng để lách giới hạn của Mono; một phiên bản sau cho Unity chạy trên CoreCLR sẽ bỏ chúng.

### fRPC: `com.fomoxa.rpc` 0.1.0 <a href="#frpc-comfomoxarpc-010" id="frpc-comfomoxarpc-010"></a>

Package mới thêm service fRPC vào project Unity. Bạn khai service bằng một interface C#, và client của nó gọi backend qua TCP, hoặc qua WebSocket trong WebGL. Package cũng chứa phía pod của directory, `DirectoryPod`: nó đăng ký server game với directory, nhận phòng, báo tải, và báo cho game khi pod bị rút để game chuyển phòng đi. Xem [README](https://github.com/fomoxa/com.fomoxa.rpc) của package.

### Cụm server <a href="#cluster" id="cluster"></a>

Trang [cụm server](deploy/cluster.md) cho thấy các phần mới ghép với nhau thế nào. Backend của game, tạo từ template `fomoxa-backend`, đăng nhập người chơi và hỏi directory xin phòng. Directory xếp phòng lên pod và cấp vé kết nối, gateway cho các pod một địa chỉ UDP công khai và một endpoint WebSocket, và pod bị rút chuyển người chơi của nó sang pod khác.

Directory và gateway chỉ phát hành dạng mã nguồn. Chưa có binary build sẵn hay container image.

### Backend Rapier 0.1.1 <a href="#rapier-backend-011" id="rapier-backend-011"></a>

- Báo các body đã di chuyển trong mỗi bước qua `IPhysicsMotion`, để `NetworkTransform` chỉ đọc các body đó.
- Trên Linux, thư viện native cần glibc 2.34 trở lên.
