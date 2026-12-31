# Models and codecs

A model is a C# class that describes data on the network, that is, its fields and their wire types. The bundled `fomoxac` compiler generates a codec for each model, and the package wraps each codec in an adapter, which is what the rest of the API works with.

The package generates the models that carry the RPCs, state and input of your behaviours and the messages of a `NetworkMessageBehaviour` or a `NetworkAuthenticator`, so you do not write those. For structured data that a parameter, a state field or a [collection](../synchronization/collections.md) holds, you write a class marked `[NetworkData]`, and the package works out the wire types from the C# types. You write an [explicit model](#explicit-models), with a wire type on every field, for raw messages sent [through the managers](messages.md#sending-through-the-managers), for the RPCs and state of a [console server](../console-server/runtime.md) that a Unity behaviour does not declare, and for classes that `[NetworkData]` does not cover.

## Basic usage

Mark the class `[NetworkData]`. It and the enums it uses can be in any script folder under `Assets`:

```csharp
using System.Collections.Generic;
using Fomoxa.Networking;
using UnityEngine;

namespace MyGame.Network
{
    public enum Weapon : byte
    {
        Bow = 0,
        Sword = 1,
    }

    [NetworkData]
    public class Shot
    {
        public Weapon Weapon;
        public Vector3 Direction;
        public List<ushort> Targets = new List<ushort>();
    }
}
```

After compilation the package writes a model of the class into the Generated Folder, `fomoxac` generates its codec `ShotNetCodec`, and the package's source generator adds the adapter `ShotNetAdapter`, which copies between your class and the model. The class can then be the type of an RPC parameter, a state field or a collection element, which travel with its `net` codec:

```csharp
[ServerRpc]
private void Fire(Shot shot)
{
}
```

Where the API asks for an `IMessageCodec<Shot>`, as for [raw messages sent through the managers](messages.md#sending-through-the-managers), pass the adapter, `ShotNetAdapter.Instance`.

## Data classes

### Which fields travel

Every `public` field, and every `public` property written as `{ get; set; }`, travels in the order in which the class declares them. Constants, `static` and `readonly` members, properties with a private or missing setter, and members that are not `public` stay local. To keep a `public` field local, mark it `[NetworkIgnore]`. The receiver does not write such a field.

| C# type | Sent as |
|---|---|
| `bool`, `sbyte`, `byte`, `short`, `ushort`, `int`, `uint`, `long`, `ulong`, `float`, `double`, `string` | The matching primitive |
| `ReadOnlyMemory<byte>` | `bytes` |
| `Vector3` and the other Unity types in the [table below](#wire-types) | The package's [Unity types](../advanced/custom-codecs.md#unity-types) |
| An [`enum`](#enums) | Its underlying integer type, so `enum Weapon : byte` takes one byte. An enum without a type is an `int` |
| Another `[NetworkData]` class, or a `[Network]` model | That model |
| `List<T>` of a primitive, an enum or a model | An array |

To give a field another wire type, mark it `[NetworkType("...")]`, for example with the name of a type whose [codec you wrote by hand](../advanced/custom-codecs.md).

### What a data class cannot be

A data class must be a `public class` outside any other type, with a `public` constructor that takes no parameters. It can be `partial` and implement interfaces. It cannot be generic, `abstract`, a `struct` or a `record`, and it cannot have a base class. Write an [explicit model](#explicit-models) in those cases. Two network classes cannot share a name, even in different namespaces, because the message id comes from the name alone.

`List<T>` of a Unity type or of another list cannot travel. Put the value in a small data class and send a list of that class. A class cannot contain itself either, but it can contain a list of itself.

The package stops with an error in the Console that names the class and the field when it finds one of these.

The assembly that holds the Generated Folder must reference the assemblies of your data classes and of the enums in them. When the reference is missing, the error names both assemblies.

Do not put `#if` around a member that travels. A build in which the class and its generated model differ stops with the compile error `FOMOXA036`.

### Renaming

You can rename and move data classes, their fields and their enums freely. The generated files do not name them, so the project keeps compiling, and the package updates the model afterwards. Renaming a class or a field does change the schema, as described in [schema and compatibility](#schema-and-compatibility). Renaming an enum or its members does not, because only the number travels.

The model of each data class is a file in the `DataModels` subfolder of the Generated Folder, in the namespace `FomoxaDataModels`. Commit it with the other generated files, and do not edit it.

### Received objects

Every RPC call, message and state update that arrives gives you a new object of your class, with new lists and nested objects in it, so you can keep it. Its `[NetworkIgnore]` fields have the values that the class itself gives them.

## Enums

An enum can be an RPC or message parameter, a [state](../synchronization/state.md) or [input](../prediction/input.md) field, an element, key or value of a [collection](../synchronization/collections.md), and a field of a data class. It needs no attribute. It travels as its underlying integer type, with the same bytes as a field of that type.

The receiver does not check the number. A value without a name arrives unchanged, for example when a newer server sends a member that an older client does not know, so give a `switch` a default branch. A modified client can send any number, so check the value on the server before you use it.

Add new members at the end, or write their numbers, because the package does not notice when the numbers of existing members change.

Changing the underlying type, for example from `byte` to `int`, changes the wire type. For a parameter or a field the Console reports the model as `BREAKING:`, and builds from before and after the change fail the handshake. For an element of a collection the Console reports nothing, and the client stops with `ObjectMismatch` (`InvalidSpawn`) when an object with that collection spawns.

## Explicit models

An explicit model states the codecs of the class and the wire type of every field. It goes in the Models Folder set in the `FomoxaSettings` asset, the only folder where `fomoxac` looks for it:

```csharp
using Fomoxa;

namespace MyGame.Network.Models
{
    [Network]
    [Codec("net")]
    public class Shot
    {
        [Network("u32")]
        [Codec("net")]
        public uint Weapon { get; set; }

        [Network("Vector3")]
        [Codec("net")]
        public UnityEngine.Vector3 Direction { get; set; }

        [Network("Array<u16>")]
        [Codec("net")]
        public System.Collections.Generic.List<ushort> Targets { get; set; } = new System.Collections.Generic.List<ushort>();
    }
}
```

Use one when a class needs several codecs, its own channel or a form that a data class cannot have. A class cannot carry both `[Network]` and `[NetworkData]`.

To turn an explicit model with only a `net` codec into a data class, replace `[Network]` and `[Codec]` on the class with `[NetworkData]`, delete the attributes of its fields, and mark every `public` field that had none with `[NetworkIgnore]`. While the class, field names and types stay the same, builds from before and after the change still connect to each other. You can also change a field from a number to an enum with that number as its underlying type.

## Attributes

| Attribute | On | Meaning |
|---|---|---|
| `[Network]` | Class | The class is a model |
| `[Codec("name")]` | Class | The model has a codec with this name. A class can name several codecs. |
| `[Network("type")]` | Property or field | The member is a field with this wire type |
| `[Codec("name")]` | Property or field | The member belongs to this codec. `[Codec("net", "compact")]` names several at once. |
| `[NetworkChannel("codec", Channel.ReliableOrdered)]` | Class | The channel of one codec of the model; see [channels](channels.md) |

`[Network]` and `[Codec]` come from `Fomoxa.Attributes.dll`, in the namespace `Fomoxa`, while `[NetworkChannel]` and `Channel` are in the namespace `Fomoxa.Networking`.

A codec carries a property only when the property has both `[Network("type")]` and a `[Codec("name")]` with that codec's name. The codec ignores every other property, so a model can hold local data next to its network fields.

## Wire types

| Wire type | C# type |
|---|---|
| `bool` | `bool` |
| `i8`, `u8` | `sbyte`, `byte` |
| `i16`, `u16` | `short`, `ushort` |
| `i32`, `u32` | `int`, `uint` |
| `i64`, `u64` | `long`, `ulong` |
| `f32`, `f64` | `float`, `double` |
| `string` | `string` |
| `bytes` | `ReadOnlyMemory<byte>` |
| `Array<T>` | `List<T>` of the element's C# type |
| Another model's name | That model's class |
| `Vector2`, `Vector3`, `Vector4`, `Vector2Int`, `Vector3Int`, `Quaternion`, `Color`, `Color32`, `Rect` | The `UnityEngine` type of the same name |

The package writes codecs for the Unity types into the `UnityCodecs` subfolder of the Generated Folder, and only for the types your models actually use. An array of a Unity type, such as `Array<Vector3>`, does not compile, and the package warns about it; send the elements as separate fields or wrap each one in a model instead. To add types of your own, see [custom codecs](../advanced/custom-codecs.md).

## Generated names

For a model `Shot` with a codec `net`:

| Generated | Name | Contents |
|---|---|---|
| Codec | `ShotNetCodec` | Static `MessageId`, `Encode` and `Decode`, written by `fomoxac` |
| Adapter | `ShotNetAdapter` | `IMessageCodec<Shot>` with a static `Instance`. For a data class it comes from the source generator, so there is no file for it |

The codec name is converted to PascalCase, so a codec named `wide` gives `ShotWideAdapter` and one named `wide_one` gives `ShotWideOneAdapter`. All generated types share one namespace, named after the last folder of the Generated Folder path, so `Assets/Network/Generated` gives `Generated`.

The adapters implement `IMessageCodec<T>`, which has three members:

| Member | Meaning |
|---|---|
| `MessageId` | The message id of this model and codec |
| `Encode(T value)` | Encodes a value. The returned memory is reused by the next call on the same adapter, so copy it if you keep it. |
| `Decode(ReadOnlyMemory<byte> payload, ref T value)` | Decodes into an existing instance and leaves the properties this codec does not carry unchanged; throws `MessageDecodeException` on invalid data |

## Several codecs per model

<figure><img src="../.gitbook/assets/diagrams/model-codecs.svg" alt="A class Status with the codecs net and compact. Health, a u32, belongs to both codecs, and Title, a string, only to net. fomoxac writes StatusNetCodec with Health and Title and message id A, and StatusCompactCodec with Health and message id B. The package wraps each one in an adapter, StatusNetAdapter and StatusCompactAdapter, both IMessageCodec of Status."><figcaption><p>The Status example below: one class, two codecs, two message ids.</p></figcaption></figure>

A model can declare more than one codec, each with its own selection of fields:

```csharp
[Network]
[Codec("net")]
[Codec("compact")]
public class Status
{
    [Network("u32")]
    [Codec("net")]
    [Codec("compact")]
    public uint Health { get; set; }

    [Network("string")]
    [Codec("net")]
    public string Title { get; set; }
}
```

Each codec gets its own message id and its own adapter, here `StatusNetAdapter` and `StatusCompactAdapter`. An RPC parameter or a state field of type `Status` uses the `net` codec, so a model used that way needs one.

## Schema and compatibility

Every generation also writes `NetSchema.cs`, the list of all message ids and their layouts. During the handshake the client and the server compare their schemas message by message. The same rules hold for data classes and explicit models. Two versions of a model work together when the fields of one are the first fields of the other, so adding properties at the end of a model, or removing the last ones, keeps older builds connected. Inserting, reordering, retyping or renaming a property makes the handshake fail with `HandshakeFailure.SchemaConflict`, so after such a change, rebuild both the server and the clients. When the package generates the code, the Console shows a verdict for every changed model, starting with `COMPATIBLE:` or `BREAKING:`.

## Limitations

Apart from the package's own models and the models it generates for RPCs, state and input, only data classes and the explicit models in the Models Folder get codecs. The package looks for data classes in the runtime scripts of `Assets`, not in Editor scripts, test assemblies or packages. The `fomoxac` binary is bundled for Windows x64, Linux x64 and macOS Editors.

Models carry [RPCs](rpc.md), [state](../synchronization/state.md), [input](../prediction/input.md) and [raw messages](messages.md). The [messaging API](../reference/messaging.md) lists the codec types, and [editor integration](../advanced/editor-integration.md) describes the generation step.
