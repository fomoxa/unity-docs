# Dòng thời gian của animation

Server thường gắn luật chơi với một animation: nhát kiếm trúng ở một thời điểm nhất định của cú vung, hay nhân vật chưa làm được gì khác cho tới khi đòn đánh kết thúc. Trên server Unity, Mecanim có thể điều khiển các luật này qua animation event, nhưng [console server](../console-server/overview.md) không chạy Animator. Một dòng thời gian animation, khai báo trong code dùng chung, mô tả những state mà các luật đó dựa vào. Server chạy nó ở mỗi tick, trên server Unity cũng như trên console, và Mecanim chỉ hiển thị kết quả.

## Khi nào dùng <a href="#when-to-use-it" id="when-to-use-it"></a>

Dùng dòng thời gian khi logic của server phụ thuộc vào state object đang ở, hoặc vào một thời điểm bên trong state đó. Animation chỉ để nhìn, như tiếng bước chân hay cái chớp mắt, có thể để lại cho Mecanim và animation event của nó trong file Unity. Object không có dòng thời gian vẫn hoạt động như mô tả trong [NetworkAnimator](animator.md).

## Khai báo dòng thời gian <a href="#declare-the-timeline" id="declare-the-timeline"></a>

Dòng thời gian là một `AnimatorTimeline` trong `Fomoxa.Networking`. Mỗi state có đường dẫn đầy đủ của nó trong Animator Controller, độ dài tính bằng giây ở tốc độ 1, và cờ cho biết nó có lặp hay không. Event có tên và một thời điểm chuẩn hoá từ 0 tới 1:

```csharp
using Fomoxa.Networking;

public sealed class Knight : NetworkBehaviour
{
    public static readonly AnimatorTimeline Moves = CreateMoves();

    private NetworkAnimator animator;

    public override void OnStartServer() => UseMoves();

    public override void OnStartClient() => UseMoves();

    public void Slash() => animator.Play("Base Layer.Slash");

    protected override void OnAnimatorEvent(string name, int layer)
    {
        if (name == "Hit")
        {
            Log.Info("the slash hits");
        }
    }

    private void UseMoves()
    {
        animator = GetBehaviour<NetworkAnimator>();
        animator.Timeline = Moves;
    }

    private static AnimatorTimeline CreateMoves()
    {
        var timeline = new AnimatorTimeline();
        timeline.AddState("Base Layer.Idle", 1f, loop: true);
        timeline.AddState("Base Layer.Slash", 0.6f, loop: false, fade: 0.1f);
        timeline.AddEvent("Base Layer.Slash", 0.45f, "Hit");
        timeline.AddState("Upper Body.Wave", 1.2f, loop: true, layer: 1);
        return timeline;
    }
}
```

`AddState(path, length, loop, layer = 0, fade = 0)` nhận:

- `path`: tên layer, rồi tới các sub-state machine nếu có, rồi tên state, ngăn cách bằng dấu chấm, như `"Base Layer.Combat.Slash"`.
- `length`: độ dài clip chia cho tốc độ của state.
- `layer`: chỉ số của layer Animator chứa state. Mỗi layer có state trong dòng thời gian phát một state tại một thời điểm.
- `fade`: số giây Mecanim dùng để chuyển dần sang state. Chỉ Unity dùng giá trị này, để hiển thị; bản thân dòng thời gian bắt đầu state ngay lập tức.

`AddEvent(path, normalizedTime, name)` thêm một event vào một state đã khai báo. Các event cùng thời điểm chạy theo thứ tự được thêm.

Cả hai method ném `ArgumentException` khi đường dẫn hoặc tên rỗng, độ dài không lớn hơn 0, layer hoặc fade âm, thời điểm event nằm ngoài khoảng 0 tới 1, event thuộc một state chưa khai báo, hoặc một đường dẫn bị khai báo hai lần. Trong một dòng thời gian, mỗi đường dẫn có một hash FNV-1a 32 bit được gửi trên wire. Hai đường dẫn trùng hash, hoặc một đường dẫn có hash bằng 0, cũng gây ra exception; khi đó hãy đổi tên state.

## Phát state <a href="#play-states" id="play-states"></a>

Đặt `NetworkAnimator.Timeline` trong cả `OnStartServer` lẫn `OnStartClient`. Một dòng thời gian static có thể dùng cho mọi instance. Client cũng cần nó để đổi hash nhận được thành state, và thứ tự khởi động các behaviour của object không quan trọng. Đặt lại cùng một dòng thời gian thì không có tác dụng gì. Đặt một dòng thời gian khác trong lúc một state đang phát sẽ ném `InvalidOperationException`. Đặt khi `OwnerAuthority` đang bật, hoặc đặt một dòng thời gian có state ở layer mà Animator không có, cũng vậy; trên console server, số layer lấy từ `AnimatorLayout`.

Trên server, `Play(path)` bắt đầu một state trên layer của nó từ thời điểm 0. Phát state đang chạy sẽ khởi động lại nó. `Play` ném `InvalidOperationException` khi gọi trên client, khi gọi trên server trước lúc object spawn, và khi chưa có dòng thời gian; nó ném `ArgumentException` với đường dẫn mà dòng thời gian không có.

| Member | Giá trị trả về trên server |
|---|---|
| `GetCurrentState(int layer = 0)` | Đường dẫn của state layer đang phát, hoặc `null` trước lần `Play` đầu tiên |
| `GetNormalizedTime(int layer = 0)` | State đã chạy được bao xa, từ 0 tới 1. State lặp luôn nhỏ hơn 1 |
| `IsFinished(int layer = 0)` | `true` khi một state không lặp đã chạy tới cuối |

Client không chạy dòng thời gian, nên trên client các member này trả `null`, 0 và `false`.

## Event <a href="#events" id="events"></a>

Khi dòng thời gian đi qua một event, server gọi `OnAnimatorEvent(name, layer)` trên mọi behaviour của object, theo thứ tự của các behaviour. Event chỉ chạy trên server. Trên host, event chạy một lần, ở phía server. Client và các lần chạy lại của prediction không gọi chúng.

## Thời gian tiến như thế nào <a href="#how-time-advances" id="how-time-advances"></a>

Server cho mọi dòng thời gian tiến một lần mỗi tick, sau contact event và trước `TimeManager.OnTick`, nên event của một tick thấy được physics của tick đó. Luật giống nhau trên cả hai loại server:

- Thời gian của state tăng thêm độ dài tick nhân với `NetworkAnimator.Speed`. Tốc độ bằng 0 hoặc âm giữ nguyên thời gian.
- Tick đầu tiên sau `Play` chạy các event ở thời điểm 0 và mọi event tới thời điểm mới. Các tick sau chạy những event nằm sau thời điểm trước, tới và tính cả thời điểm mới. Vì vậy `Play` gọi trong `OnApplyInput` đi bước đầu tiên ngay trong tick đó; `Play` gọi từ `OnTick` đi bước đầu tiên ở tick kế tiếp.
- State lặp bắt đầu lại khi chạy tới cuối. Event ở thời điểm 1 chạy cùng thời điểm 0, và nếu một tick bao trùm nhiều vòng lặp thì event chạy một lần cho mỗi vòng.
- State không lặp dừng ở thời điểm 1, chạy các event ở 1 một lần, và vẫn là state đang phát cho tới lần `Play` kế tiếp. Dòng thời gian không bao giờ tự chuyển sang state khác.
- Khi một object pooled quay về pool, mọi layer trở về trạng thái không có state.

## Client thấy gì <a href="#what-clients-see" id="what-clients-see"></a>

Trên server Unity, `Play` còn gọi `Animator.CrossFadeInFixedTime` với fade của state, hoặc `Animator.Play` khi fade bằng 0. Trên một layer có state của dòng thời gian, server gửi hash của state dòng thời gian trong `LayerStates` thay cho state của Mecanim, kèm một bộ đếm trong `LayerStarts` tăng thêm một sau mỗi lần `Play`. Client gọi cùng lệnh Animator đó khi một trong hai giá trị thay đổi, nên việc khởi động lại cùng một state cũng hiện ra. Client bắt đầu quan sát muộn sẽ phát state hiện tại từ đầu, vì thời điểm bên trong state không được gửi. Nếu một bản cập nhật mang hash mà dòng thời gian của client không có state tương ứng, tức là dòng thời gian ở server và client khác nhau, client không áp state đó và log lỗi một lần cho mỗi object. Server Unity chụp message spawn trước khi `OnStartServer` đặt dòng thời gian, nên message đó mang state của Mecanim, và client bỏ qua nó mà không báo lỗi.

Trên những layer này, Animator Controller không nên tự rời một state của dòng thời gian. Transition có điều kiện hoặc có exit time sẽ hiển thị một state khác trong khi server vẫn chạy state của dòng thời gian; các layer không có state của dòng thời gian vẫn dùng transition và parameter như trước.

## Owner Authority <a href="#owner-authority" id="owner-authority"></a>

Dòng thời gian luôn do server chạy, nên không đi cùng `OwnerAuthority`. Bật `OwnerAuthority` khi animator đã có dòng thời gian sẽ ném `InvalidOperationException`.

## So dòng thời gian với controller <a href="#check-the-timeline-against-the-controller" id="check-the-timeline-against-the-controller"></a>

Độ dài và event trong code có thể lệch dần khỏi clip. `AnimatorDescriptions.Compare(controller, timeline)` trong `Fomoxa.Unity.Editor` so hai bên trong một EditMode test, từ một assembly tham chiếu `Fomoxa.Unity.Editor`:

```csharp
var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Animations/Knight.controller");
IReadOnlyList<string> differences = AnimatorDescriptions.Compare(controller, Knight.Moves);
Assert.That(differences, Is.Empty, string.Join("\n", differences));
```

Với mỗi state của dòng thời gian, `Compare` kiểm tra controller có state đó ở cùng đường dẫn trên cùng layer. Khi motion của state là một `AnimationClip` và tốc độ của state không lấy từ parameter, nó kiểm tra thêm:

- độ dài, so với độ dài clip chia cho giá trị tuyệt đối của tốc độ state,
- cờ lặp, so với thiết lập Loop Time của clip,
- từng event, so với clip event có cùng tên function, ở thời điểm của clip event chia cho độ dài clip.

Hai giá trị được coi là khớp khi lệch nhau không quá 0.001. Clip event mà dòng thời gian không liệt kê thì không được báo, vì chúng có thể chỉ phục vụ hiển thị. State có motion là blend tree chỉ được kiểm tra là có tồn tại. Mỗi dòng của kết quả nêu một chỗ khác nhau dưới dạng `<path>: controller <value>, description <value>`, ví dụ `Base Layer.Slash.Event(Hit): controller 0.5, description 0.45`. State bị thiếu có dạng `controller none, description state`.

## Giới hạn <a href="#limitations" id="limitations"></a>

- Server không gửi thời điểm bên trong state, nên observer vào muộn bắt đầu state từ đầu.
- Owner thấy đòn đánh của chính mình sau khoảng một round trip, vì client không predict dòng thời gian.
- Console server không có root motion. [Chuyển mã server Unity](../console-server/converting.md#root-motion) chỉ cách đưa chuyển động vào code dùng chung.

`NetworkAnimator` được mô tả trong [NetworkAnimator](animator.md), và [tham chiếu component](../reference/components.md#networkanimator) liệt kê các member của nó.
