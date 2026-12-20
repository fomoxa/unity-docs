# NetworkAnimator

`NetworkAnimator` replicates an `Animator` from the server to every observer, or from the owner's client through the server when Owner Authority is on. It sends the parameters, the triggers, the speed and the weights of the layers, and when an observer first sees the object, also the state each layer is in.

## When to use it

Use it when the server drives the animation, for example for characters that the server moves. If each client can derive the animation from data it already has, such as the velocity of an interpolated transform, setting the parameters locally is cheaper because it costs no bandwidth. When server rules depend on the state an animation is in or on a moment within it, add an [animation timeline](animation-timeline.md), which runs the same on a Unity server and on a console server.

## Basic usage

1. Add `NetworkAnimator` to the GameObject that has the `Animator`. The component requires an `Animator` and adds one if it is missing.
2. On the server, set parameters on the `Animator` as usual.
3. Fire triggers through `NetworkAnimator.SetTrigger`, not `Animator.SetTrigger`:

```csharp
GetComponent<NetworkAnimator>().SetTrigger("Jump");
```

## How it works

`NetworkAnimator` is a `NetworkBehaviour` whose state model, `AnimatorState`, goes through the [state](state.md) mechanism. After every tick the server reads the `Animator`:

| Data | Read with |
|---|---|
| Float parameters | `GetFloat`, rounded to a multiple of Float Step |
| Int and bool parameters | `GetInteger`, `GetBool` |
| Triggers | A counter per trigger, increased by `NetworkAnimator.SetTrigger` |
| Speed | `Animator.speed` |
| Layer weights | `GetLayerWeight` for every layer after the first |
| Layer states | `GetCurrentAnimatorStateInfo(layer).fullPathHash`; on a layer with states in the [animation timeline](animation-timeline.md), the hash of the timeline state and a start counter |

If anything changed, the server sends the new state. Rounding the floats keeps tiny changes from producing a message every tick.

## Client behavior

On every update the client sets the parameters, the speed and the layer weights, and fires each trigger as many times as its counter advanced. When the object first appears on the client, the client also plays each layer's current state, so that a late observer does not start from the entry state. Layer states are applied only at that moment; afterwards the client's own `Animator` moves between states driven by the replicated parameters. A layer with states in the [animation timeline](animation-timeline.md#what-clients-see) is the exception: the client plays every state the server starts on it.

## Letting the owner decide

When the owner's client drives the animation, for example a character with [Owner Authority on its `NetworkTransform`](transform.md#letting-the-owner-decide), turn on Owner Authority on the `NetworkAnimator` too. The owner's client then reads its own `Animator` after every tick, the same way the server does, and sends the changes to the server. The server applies the parameters, the speed, the layer weights and the triggers to its own `Animator` and forwards the state to every other observer. It stops reading its `Animator` while the owner decides.

Owner Authority is only the starting value. The server reads it when the object spawns, and only the server can change `OwnerAuthority` later; setting it on a client after spawn throws `InvalidOperationException`. When it is turned off or the owner changes, the server tells the previous owner, sends it the last state the others received, and reads its own `Animator` again from the next tick. An object without an owner, or owned by a host's own client, stays with the server.

On the owner's client, set parameters on the `Animator` and fire triggers with `NetworkAnimator.SetTrigger` as the server would. On the server, `SetTrigger` throws `InvalidOperationException` while the owner decides, because the server's counters would be overwritten.

The server can refuse a state. Set `OwnerStateFilter` on the server; it receives the last state the server accepted and the incoming one as `AnimatorState` models, and returns `false` to drop the incoming state. A state whose controller layout differs from the server's `Animator` is always dropped, and the server logs an error once per instance:

```csharp
using Fomoxa.Unity;
using UnityEngine;

public sealed class AnimatorSpeedLimit : NetworkBehaviour
{
    public override void OnStartServer()
    {
        GetComponent<NetworkAnimator>().OwnerStateFilter = (accepted, incoming) => incoming.Speed <= 2f;
    }
}
```

A dropped state is not applied or forwarded, and the owner is not told.

## Matching controllers

The server and the client must use the same Animator Controller layout, meaning the same parameters in the same order with the same types, and the same number of layers. The component computes a layout hash and sends it with the state, and when the hashes differ, the client does not apply the state and logs this once:

`Fomoxa: <name> received Animator state with layout 0x..., but its Animator has layout 0x...; the Animator controllers differ between server and client, so the state is not applied`

## Configuration

| Field | Default | Meaning |
|---|---|---|
| Animator | the component on the same GameObject | The `Animator` to replicate |
| Float Step | 0.01 | Floats are rounded to multiples of this; 0 sends them unrounded |
| Owner Authority | off | Let the owner's client decide the animation, starting at spawn |

`OwnerAuthority` and `OwnerStateFilter` can be set on the server from code.

## Limitations

Unless Owner Authority is on, animation flows from the server to clients only. Triggers must go through `NetworkAnimator.SetTrigger`, which throws `ArgumentException` for a name that is not a trigger parameter of the controller, because a direct call to `Animator.SetTrigger` on the server is not replicated. Outside the layers of an animation timeline, layer states are applied when the object appears, not continuously. On a host the server's `Animator` is the one shown, and nothing is applied a second time.

`NetworkAnimator` relies on [state](state.md), and the [components reference](../reference/components.md#networkanimator) lists its members.
