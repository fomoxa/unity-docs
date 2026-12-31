# Attributes reference

## Model attributes

These attributes come from `Fomoxa.Attributes.dll`, in the namespace `Fomoxa`, and are explained in [models and codecs](../messaging/models.md).

| Attribute | Target | Arguments | Meaning |
|---|---|---|---|
| `[Network]` | Class | none | The class is a model |
| `[Codec("name", ...)]` | Class, repeatable | One or more codec names | The model has these codecs |
| `[Network("type")]` | Property or field | Wire type | The member is a field of this type |
| `[Codec("name", ...)]` | Property or field, repeatable | One or more codec names | The member belongs to these codecs |

`[Codec("net", "compact")]` is the same as `[Codec("net")] [Codec("compact")]`. A codec carries a member only when the member has both `[Network("type")]` and `[Codec]`.

## NetworkDataAttribute and NetworkIgnoreAttribute

`[NetworkData]`, in the namespace `Fomoxa.Networking`, goes on a class anywhere in the runtime scripts of `Assets`. Its `public` fields and `{ get; set; }` properties travel, with wire types that the package works out from their C# types. `[NetworkIgnore]` on a field or property of such a class keeps it local. [Data classes](../messaging/models.md#data-classes) lists the types and the rules.

## NetworkChannelAttribute

`[NetworkChannel(string codec, Channel channel)]`, in the namespace `Fomoxa.Networking`, goes on a class and can be repeated once per codec. [Channels](../messaging/channels.md) explains how it is used.

| Property | Type | Meaning |
|---|---|---|
| `Codec` | `string` | A codec the model declares |
| `Channel` | `Channel` | `Unreliable` or `ReliableOrdered` |

## ServerRpcAttribute

`[ServerRpc]` or `[ServerRpc("ModelName")]`, in the namespace `Fomoxa.Networking`, goes on a method. [RPCs](../messaging/rpc.md) explains how it is used.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Model` | `string` | `<Type><Method>` | Name of the generated model; set with the constructor |
| `Channel` | `Channel` | `ReliableOrdered` | Channel of the RPC |
| `RequireOwnership` | `bool` | `true` | Only the owner may call it |
| `RunLocally` | `bool` | `false` | The calling client also runs the method with its own peer id; see [options](../messaging/rpc.md#options) |
| `Codec` | `string` | the model's only codec | Does not apply on a `NetworkBehaviour`; setting it is the compile error `FOMOXA009` |

On a `NetworkBehaviour` the method is `void M(...)` with any parameters, and a first parameter of type `ulong` receives the caller's peer id.

## ClientRpcAttribute

`[ClientRpc]` or `[ClientRpc("ModelName")]`, in the namespace `Fomoxa.Networking`, goes on a method.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Model` | `string` | `<Type><Method>` | Name of the generated model |
| `Channel` | `Channel` | `ReliableOrdered` | Channel of the RPC |
| `ExcludeOwner` | `bool` | `false` | The observers RPC skips the owner |
| `RunLocally` | `bool` | `false` | The server also runs the method when it sends the observers RPC |
| `BufferLast` | `bool` | `false` | The server keeps the last observers call for clients that start observing later |
| `Codec` | `string` | the model's only codec | Does not apply on a `NetworkBehaviour`; setting it is the compile error `FOMOXA009` |

On a `NetworkBehaviour` the method is `void M(...)` with any parameters.

## ServerMessageAttribute and ClientMessageAttribute

`[ServerMessage]`, `[ServerMessage("ModelName")]`, `[ClientMessage]` and `[ClientMessage("ModelName")]`, in the namespace `Fomoxa.Networking`, go on a method of a `NetworkMessageBehaviour`. [Raw messages](../messaging/messages.md#declaring-messages) explains how they are used.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Model` | `string` | `<Type><Method>` | Name of the generated model; set with the constructor |
| `Channel` | `Channel` | `ReliableOrdered` | Channel of the message |

A `[ServerMessage]` method is `void M(...)`, and a first parameter of type `ulong` receives the sender's peer id. A `[ClientMessage]` method is `void M(...)`, and every parameter is sent.

## ServerAuthenticationMessageAttribute and ClientAuthenticationMessageAttribute

`[ServerAuthenticationMessage]`, `[ClientAuthenticationMessage]` and their forms with a model name, in the namespace `Fomoxa.Networking`, go on a method of a `NetworkAuthenticator`. [Authentication](../connections/authentication.md#declare-messages) explains how they are used. `Model` and `Channel` work as on `[ServerMessage]`.

A `[ServerAuthenticationMessage]` method is `void M(ServerAuthenticationContext context, ...)`, and a `[ClientAuthenticationMessage]` method is `void M(ClientAuthenticationContext context, ...)`. Every parameter after the context is sent.

## NetworkTypeAttribute

`[NetworkType("type")]`, in the namespace `Fomoxa.Networking`, goes on a parameter of an RPC on a `NetworkBehaviour`, of a message on a `NetworkMessageBehaviour`, of a message on a `NetworkAuthenticator`, or on a field or property of a `[NetworkData]` class. The string is the wire type, written like the argument of `[Network("type")]`, for example `"Array<u32>"`. A [wire type](../messaging/models.md#wire-types) that `fomoxac` does not have, such as `"half"`, needs a codec that you [write by hand](../advanced/custom-codecs.md).

## NetworkStateAttribute

`[NetworkState]` or `[NetworkState("type")]`, in the namespace `Fomoxa.Networking`, goes on an instance field of a `NetworkBehaviour`. [State](../synchronization/state.md) and [collections](../synchronization/collections.md) explain how it is used.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `WireType` | `string` | inferred from the field's type | Wire type of a state field; set with the constructor |
| `OnChanged` | `string` | none | Method called on clients after a change: `void M(T previous, T current)` for a state field, the collection's callback signature for a collection |
| `Index` | `byte` | none | Index of a collection field; required on a collection and not allowed otherwise |

## NetworkStateModelAttribute

`[NetworkStateModel]` or `[NetworkStateModel("ModelName")]`, in the namespace `Fomoxa.Networking`, goes on a `NetworkBehaviour` class and applies to that class only, not to derived classes.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Model` | `string` | `<Type>State` | Name of the generated state model; set with the constructor |
| `OnlyWhenDirty` | `bool` | `false` | The server compares the state only after `SetStateDirty()` |
| `Readers` | `StateReaders` | `Observers` | Who receives the state and the collections: every observer, or only the owner. See [sending state to the owner only](../synchronization/state.md#sending-state-to-the-owner-only) |
| `SendInterval` | `int` | `1` | The state and the collections are sent only every this many ticks; at least 1. See [sending state less often](../synchronization/state.md#sending-state-less-often) |

## NetworkInputAttribute and NetworkReconcileAttribute

`[NetworkInput]` or `[NetworkInput("type")]`, and `[NetworkReconcile]` or `[NetworkReconcile("type")]`, in the namespace `Fomoxa.Networking`, go on instance fields of a `NetworkBehaviour`. [Input](../prediction/input.md) and [reconciliation](../prediction/reconciliation.md) explain how they are used.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `WireType` | `string` | inferred from the field's type | Wire type of the field; set with the constructor |
| `Tolerance` | `float` | none | `[NetworkReconcile]` only: how far the predicted value may be from the server's, for `float`, `double`, `Vector2`, `Vector3`, `Vector4` (per component) and `Quaternion` (in degrees) |

## NetworkInputModelAttribute and NetworkReconcileModelAttribute

`[NetworkInputModel("ModelName")]` and `[NetworkReconcileModel("ModelName")]`, in the namespace `Fomoxa.Networking`, go on a `NetworkBehaviour` class and name its generated input model and reconcile model. Without them the names are `<Type>Input` and `<Type>Reconcile`.

## NetworkRpcAttribute

`[NetworkRpc]` or `[NetworkRpc("ModelName")]` is in the namespace `Fomoxa.Networking`, but a `NetworkBehaviour` cannot use it: there it is the compile error `FOMOXA022`. Use `[ServerRpc]` or `[ClientRpc]`.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Model` | `string` | `<Type><Method>` | Name of the model |
| `Channel` | `Channel` | `ReliableOrdered` | Channel of the RPC |

## MessageAdapterAttribute

`[MessageAdapter(string codec)]`, in the namespace `Fomoxa.Networking`, is written on every generated adapter class, and the RPC source generator uses it to find the adapter of a model and codec. Do not put it on your own classes.

## Rules

A method carries at most one of `[NetworkRpc]`, `[ServerRpc]` and `[ClientRpc]`, and at most one of `[ServerMessage]`, `[ClientMessage]`, `[ServerAuthenticationMessage]` and `[ClientAuthenticationMessage]`. A field carries at most one of `[NetworkState]`, `[NetworkInput]` and `[NetworkReconcile]`. A class with RPC methods or with such fields, its own or inherited, must be `partial`, as must every class containing it. A class with message methods must be `partial` in the same way. No two RPCs in the project can have the same model name, and no two state, input or reconcile models either. A message model name must differ from every other message, RPC and state model name.

[RPCs](../messaging/rpc.md#compile-errors), [raw messages](../messaging/messages.md#compile-errors), [authentication messages](../connections/authentication.md#declare-messages), [state](../synchronization/state.md#errors) and [collections](../synchronization/collections.md#errors) list the compile errors for broken rules.
