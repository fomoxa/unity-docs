# Animation timeline

A server often ties game rules to an animation: a sword hits at a given moment of the swing, or a character cannot act again until its attack has finished. On a Unity server, Mecanim could drive these rules through animation events, but a [console server](../console-server/overview.md) runs no Animator. An animation timeline, declared in shared code, describes the states those rules depend on. The server runs it every tick, on a Unity server and on the console alike, and Mecanim only shows the result.

## When to use it

Use a timeline when server logic depends on the state an object is in or on a moment within it. Animation that only looks good, such as footstep sounds or blinking, can stay with Mecanim and its animation events in the Unity file. An object without a timeline keeps working as described in [NetworkAnimator](animator.md).

## Declare the timeline

A timeline is an `AnimatorTimeline` in `Fomoxa.Networking`. Each state has the full path it has in the Animator Controller, its length in seconds at speed 1, and whether it loops. Events have a name and a normalized time between 0 and 1:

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

`AddState(path, length, loop, layer = 0, fade = 0)` takes:

- `path`, the layer name, then any sub-state machines, then the state name, separated by dots, as in `"Base Layer.Combat.Slash"`.
- `length`, the clip length divided by the state's speed.
- `layer`, the index of the Animator layer the state belongs to. Each layer that has states in the timeline plays one of them at a time.
- `fade`, the seconds Mecanim takes to blend into the state. Only Unity uses it, for display; the timeline itself starts the state at once.

`AddEvent(path, normalizedTime, name)` adds an event to a state that is already declared. Events at the same time fire in the order they were added.

Both methods throw `ArgumentException` for an empty path or name, a length that is not above 0, a negative layer or fade, an event time outside 0 to 1, an event for an undeclared state, or a path declared twice. Inside one timeline, each path has a 32-bit FNV-1a hash that goes on the wire, and two paths with the same hash, or a path whose hash is 0, also throw; rename the state in that case.

## Play states

Set `NetworkAnimator.Timeline` in both `OnStartServer` and `OnStartClient`. One static timeline can serve every instance. Clients need it too, to turn the hash they receive back into a state, and the order in which the behaviours of the object start does not matter. Setting the same timeline again does nothing. Setting another one while a state is playing throws `InvalidOperationException`. So does setting one while `OwnerAuthority` is on, or one with states on a layer the Animator does not have; on a console server the layer count comes from the `AnimatorLayout`.

On the server, `Play(path)` starts a state on its layer from time 0. Playing the state that is already running restarts it. `Play` throws `InvalidOperationException` on a client, before the object spawns on a server and when there is no timeline, and `ArgumentException` for a path the timeline does not have.

| Member | Returns on the server |
|---|---|
| `GetCurrentState(int layer = 0)` | The path of the state the layer plays, or `null` before its first `Play` |
| `GetNormalizedTime(int layer = 0)` | How far the state is, from 0 to 1. A looping state stays below 1 |
| `IsFinished(int layer = 0)` | `true` once a state that does not loop has reached its end |

A client does not run the timeline, so on a client these return `null`, 0 and `false`.

## Events

When the timeline passes an event, the server calls `OnAnimatorEvent(name, layer)` on every behaviour of the object, in the order of the behaviours. Events run only on the server. On a host they run once, on the server side. Clients and prediction replays do not call them.

## How time advances

The server advances every timeline once per tick, after contact events and before `TimeManager.OnTick`, so the events of a tick see the physics of that tick. The rules are the same on both servers:

- A state's time grows by the tick length multiplied by `NetworkAnimator.Speed`. A speed of 0 or less holds the time.
- The first tick after `Play` fires the events at time 0 and every event up to the new time. Later ticks fire the events after the previous time, up to and including the new one. A `Play` inside `OnApplyInput` therefore takes its first step in the same tick; a `Play` from `OnTick` takes it in the next tick.
- A looping state starts over when it reaches its end. An event at time 1 fires together with time 0, and if a tick covers several loops, the events fire once per loop.
- A state that does not loop stops at time 1, fires its events at 1 once, and keeps playing until the next `Play`. The timeline never moves to another state by itself.
- When a pooled object returns to its pool, every layer goes back to having no state.

## What clients see

On a Unity server, `Play` also calls `Animator.CrossFadeInFixedTime` with the state's fade, or `Animator.Play` when the fade is 0. On a layer that has timeline states, the server sends the hash of the timeline state in `LayerStates`, in place of the Mecanim state, together with a counter in `LayerStarts` that grows by one with every `Play`. A client makes the same Animator call when either value changes, so a restart of the same state shows up as well. A client that starts observing later plays the current state from its beginning, because the time within the state is not sent. If a client receives an update with a hash that its timeline has no state for, the server and the client use different timelines; the client does not apply the state and logs an error once per object. A Unity server captures the spawn message before `OnStartServer` sets the timeline, so that message carries the Mecanim state, and the client ignores it without an error.

On these layers, the Animator Controller should not leave a timeline state on its own. A transition with a condition or an exit time would show another state while the server still runs the timeline state; layers without timeline states can keep using transitions and parameters as before.

## Owner Authority

A timeline is always run by the server, so it does not combine with `OwnerAuthority`. Turning on `OwnerAuthority` while the animator has a timeline throws `InvalidOperationException`.

## Check the timeline against the controller

The lengths and events in code can drift from the clips. `AnimatorDescriptions.Compare(controller, timeline)` in `Fomoxa.Unity.Editor` compares them in an EditMode test, from an assembly that references `Fomoxa.Unity.Editor`:

```csharp
var controller = AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Animations/Knight.controller");
IReadOnlyList<string> differences = AnimatorDescriptions.Compare(controller, Knight.Moves);
Assert.That(differences, Is.Empty, string.Join("\n", differences));
```

For every state of the timeline, `Compare` checks that the controller has it at the same path on the same layer. When the state's motion is an `AnimationClip` and its speed is not taken from a parameter, it also checks:

- the length against the clip length divided by the absolute state speed,
- the loop flag against the clip's Loop Time setting,
- every event against the clip event with the same function name, at the clip event's time divided by the clip length.

Values match when they differ by at most 0.001. Clip events that the timeline does not list are not reported, because they may only serve the display. A state whose motion is a blend tree is only checked for its existence. Each line of the result names one difference as `<path>: controller <value>, description <value>`, for example `Base Layer.Slash.Event(Hit): controller 0.5, description 0.45`. A missing state reads `controller none, description state`.

## Limitations

- The server does not send the time within a state, so a late observer starts the state from its beginning.
- The owner sees its own attack after about one round trip, because clients do not predict the timeline.
- A console server has no root motion. [Converting Unity server code](../console-server/converting.md#root-motion) shows how to move the movement into shared code.

`NetworkAnimator` is described in [NetworkAnimator](animator.md), and the [components reference](../reference/components.md#networkanimator) lists its members.
