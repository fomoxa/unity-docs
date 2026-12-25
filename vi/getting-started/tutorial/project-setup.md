# 1. Chuẩn bị project

Trong phần này bạn chuẩn bị mọi thứ game cần trước khi chạy được: một `NetworkManager` trong scene, một script player chứa state và logic nhảy, và một player prefab. Hết trang này game vẫn chưa kết nối mạng; [phần 2](server.md) mới khởi động server.

Trước khi bắt đầu, hãy hoàn thành [cài đặt](../installation.md) và giữ nguyên hai thư mục mà cửa sổ setup đề xuất, `Assets/Network/Models` và `Assets/Network/Generated`.

## 1. Thêm NetworkManager vào scene <a href="#1-add-a-networkmanager-to-the-scene" id="1-add-a-networkmanager-to-the-scene"></a>

`NetworkManager` chạy networking cho scene. Nó cần một transport, tức component chuyên chở byte, và tutorial này dùng UDP.

1. Tạo một scene, `Assets/Scenes/Game.unity`, và mở nó.
2. Mở **File > Build Profiles** và thêm scene vào **Scene List**. Bản build player cần scene có trong danh sách này, và package cũng lấy danh sách scene của nó từ đây.
3. Chọn **Tools > Fomoxa > Setup**. Ở mục **Project**, cửa sổ hiện đường dẫn của asset `FomoxaSettings` bạn đã tạo lúc cài đặt. Nếu cửa sổ báo `The project has no FomoxaSettings asset.`, hãy bấm **Setup** trước.
4. Bấm **Add NetworkManager to the open scene**, rồi lưu scene.

<figure><img src="../../.gitbook/assets/screenshots/setup-window-add.png" alt="Cửa sổ Fomoxa Setup. Mục Project hiện FomoxaSettings: Assets/FomoxaSettings.asset; hai ô Models Folder, Generated Folder và nút Setup đang tắt. Ở mục Open scene: Game, nút Add NetworkManager to the open scene đang bật, còn nút Assign generated lists to the open scene đang tắt." width="460"><figcaption><p>Cửa sổ setup khi scene mới đang mở.</p></figcaption></figure>

Nút này thêm vào scene một GameObject tên `Network Manager`, có `UdpNetworkTransport` và một `NetworkManager` dùng transport đó.

Để các field của `NetworkManager` ở giá trị mặc định: **Tick Rate** 30 và **Timing Mode** Tick. [NetworkManager](../../connections/network-manager.md) mô tả từng field.

## 2. Viết script cho player <a href="#2-write-the-player-script" id="2-write-the-player-script"></a>

Tạo `Assets/Network/Player.cs`:

```csharp
using Fomoxa.Networking;
using Fomoxa.Unity;
using UnityEngine;

namespace MyGame.Network
{
    [NetworkStateModel("PlayerStats")]
    public sealed partial class Player : NetworkBehaviour
    {
        private const float Speed = 4f;

        [NetworkState(OnChanged = nameof(OnJumpsChanged))]
        private uint jumps;

        [NetworkInput]
        private float x;

        [NetworkInput]
        private float z;

        public override void OnStartClient()
        {
            Debug.Log($"player {NetworkObject.ObjectId} spawned, owner {NetworkObject.OwnerId}, mine: {NetworkObject.IsOwner}, jumps: {jumps}");
        }

        private void OnGUI()
        {
            if (NetworkObject == null || !NetworkObject.IsOwner)
            {
                return;
            }

            GUILayout.BeginArea(new Rect(10, 70, 160, 30));
            if (GUILayout.Button("Jump"))
            {
                SendJumpServerRpc();
            }

            GUILayout.EndArea();
        }

        protected override void OnGatherInput()
        {
            x = Input.GetAxisRaw("Horizontal");
            z = Input.GetAxisRaw("Vertical");
        }

        protected override void OnApplyInput(InputContext context)
        {
            Vector3 direction = Vector3.ClampMagnitude(new Vector3(x, 0f, z), 1f);
            transform.position += direction * (Speed * (float)NetworkManager.TimeManager.TickDelta);
        }

        [ServerRpc]
        private void Jump()
        {
            transform.position += Vector3.up;
            jumps++;
        }

        private void OnJumpsChanged(uint previous, uint current)
        {
            Debug.Log($"player {NetworkObject.ObjectId} jumps: {previous} -> {current}");
        }
    }
}
```

`[NetworkState]` đưa `jumps` vào state của player. Server gửi nó mỗi khi nó thay đổi, và mỗi client ghi giá trị mới vào đúng field đó rồi gọi `OnJumpsChanged` với giá trị trước và giá trị hiện tại. `OnStartClient` chạy trên client khi object xuất hiện ở đó, và lúc ấy `jumps` đã giữ giá trị của server. `[NetworkStateModel("PlayerStats")]` đặt tên cho model mang state; các trang [console server](../../console-server/runtime.md) dùng tên đó.

`[ServerRpc]` đánh dấu `Jump` là method server chạy khi một client gọi nó. Mặc định chỉ owner được gọi. `Jump` chạy trên server: nó dời transform, thứ mà `NetworkTransform` gửi xuống client, và thay đổi state, thứ mà package gửi đi ở cuối tick.

`[NetworkInput]` biến `x` và `z` thành field input. Trên client sở hữu player, package gọi `OnGatherInput` mỗi tick một lần. Hàm này đọc phím mũi tên hoặc WASD vào hai field, và package gửi chúng tới server kèm số tick. Trên server, package ghi chúng lại vào đúng hai field đó rồi gọi `OnApplyInput`, hàm này dời transform. Sau đó `NetworkTransform` gửi vị trí mới tới mọi client, kể cả owner. `Vector3.ClampMagnitude` giữ bước đi chéo dài bằng bước đi thẳng, và cũng không cho một client gửi giá trị lớn hơn 1 đi nhanh hơn. Capsule của owner di chuyển khi vị trí từ server tới, khoảng một vòng khứ hồi sau khi bấm phím. [Input](../../prediction/input.md) mô tả field input, còn [prediction](../../prediction/overview.md) cho thấy cách để owner di chuyển capsule của mình ngay lập tức.

`OnGUI` chỉ vẽ nút Jump trên client sở hữu player này. Bấm nút sẽ gọi `SendJumpServerRpc()`, tức là yêu cầu server chạy `Jump`. Bạn không viết `SendJumpServerRpc`: package sinh nó từ method `[ServerRpc]`.

Class phải là `partial` vì package thêm method đó cùng code đăng ký RPC và state vào class. Khi Unity biên dịch file này, package viết model của state vào `Assets/Network/Generated/StateModels/PlayerStats.cs`, model của các field input vào `Assets/Network/Generated/StateModels/PlayerInput.cs` và model của RPC vào `Assets/Network/Generated/RpcModels/PlayerJump.cs`, sinh codec cho chúng, rồi Unity biên dịch lần thứ hai với các file mới. Nếu Console hiện một cảnh báo `[Fomoxa]` có `+ new message`, đó là điều bình thường: package báo mọi thay đổi của schema.

## 3. Tạo player prefab <a href="#3-make-the-player-prefab" id="3-make-the-player-prefab"></a>

1. Trong scene, tạo một capsule bằng **GameObject > 3D Object > Capsule** và đặt tên `Player`.
2. Thêm ba component vào nó: **Network Object**, **Network Transform** và **Player**.
3. Kéo nó vào `Assets/Prefabs` để tạo prefab, rồi xóa nó khỏi scene.
4. Chọn **Tools > Fomoxa > Assign Prefab Ids**.

<figure><img src="../../.gitbook/assets/screenshots/player-prefab-inspector.png" alt="Inspector của prefab Player với ba component. Network Object có Prefab Id 172953456, Explicit Prefab Id tắt, Scene Object Id 0, Despawn With Owner bật, Visibility là Rule, danh sách Observer Rules rỗng, Pooled tắt, Warmup Count 0, và Lag Compensated, Allow Predicted Spawn, Allow Take Ownership tắt. Network Transform có Sync Position và Sync Rotation bật, Sync Scale tắt, các ngưỡng 0.01, 0.1 và 0.01, Interpolation Ticks 2, không có Visual, Smoothing Time 0.1, Draw Corrections tắt, Correction Seconds 2, Owner Authority tắt và Owner Interpolation Ticks 1. Player không có field nào." width="460"><figcaption><p>Prefab Player sau Assign Prefab Ids. Prefab Id của bạn sẽ là một số khác.</p></figcaption></figure>

Bước cuối gán cho prefab một prefab id, con số server và client dùng để thống nhất cần spawn gì, và viết `Assets/Network/Generated/FomoxaPrefabList.asset`. Chọn prefab và kiểm tra **Prefab Id** khác 0. Package cũng tự chạy bước này mỗi khi bạn lưu prefab trong Editor, và trước mỗi lần build player.

`NetworkObject` phải nằm ở root của prefab, và prefab không được chứa một `NetworkObject` thứ hai.

## 4. Đưa các danh sách sinh ra cho NetworkManager <a href="#4-give-the-networkmanager-the-generated-lists" id="4-give-the-networkmanager-the-generated-lists"></a>

1. Mở scene `Game` nếu nó chưa mở.
2. Trong **Tools > Fomoxa > Setup**, bấm **Assign generated lists to the open scene**.
3. Lưu scene.

<figure><img src="../../.gitbook/assets/screenshots/setup-window-assign.png" alt="Cửa sổ Fomoxa Setup sau khi bấm. Mục Open scene: Game báo scene đang mở đã có NetworkManager, và nút Add NetworkManager to the open scene đang tắt. Thông báo ở cuối cửa sổ là: Assigned Assets/Network/Generated/FomoxaPrefabList.asset and Assets/Network/Generated/FomoxaSceneList.asset to 1 NetworkManager(s)." width="460"><figcaption><p>Cửa sổ ghi tên hai danh sách vừa gán.</p></figcaption></figure>

Nếu thông báo có `no list (none generated yet)` ở chỗ của một đường dẫn, hãy tạo danh sách còn thiếu rồi bấm lại nút: **Tools > Fomoxa > Assign Prefab Ids** ghi danh sách prefab, **Tools > Fomoxa > Collect Network Scenes** ghi danh sách scene.

`NetworkManager` đăng ký mọi prefab trong danh sách khi khởi động. Bản build player tự gán cả hai danh sách trong lúc build, nhưng trong Editor việc đó sẽ diễn ra sau khi `NetworkManager` đã khởi động, nên scene phải có sẵn chúng. Thiếu chúng, việc spawn thất bại với `prefab id 0x... of Player(Clone) is not registered`.

## Kiểm tra lại <a href="#check-your-work" id="check-your-work"></a>

- Project biên dịch không lỗi.
- `Assets/Network/Generated` có `StateModels/PlayerStats.cs`, `StateModels/PlayerInput.cs`, `RpcModels/PlayerJump.cs`, `PlayerStatsNetAdapter.cs`, `PlayerInputNetAdapter.cs`, `PlayerJumpNetAdapter.cs`, `FomoxaPrefabList.asset` và `FomoxaPrefabs.cs`.
- `FomoxaPrefabs.cs` có các hằng số `PlayerId` và `PlayerFingerprint`.
- Vào Play Mode chưa thấy gì xảy ra, vì `NetworkManager` đứng yên cho tới khi code khởi động server hoặc client.

Tiếp tục với [phần 2: khởi động server](server.md).
