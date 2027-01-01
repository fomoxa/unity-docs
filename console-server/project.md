# The project

A console server is an ordinary .NET console project. It imports a props file from the package, which builds the console implementation of the server API, and it compiles the shared classes and the generated code of the Unity project from their files. This page sets one up.

## Folder layout

The project needs three folders on disk: the `com.fomoxa.networking` package, the Unity project, and the console project. The examples on this page keep them side by side:

```text
com.fomoxa.networking/        clone of https://github.com/fomoxa/com.fomoxa.networking
MyGame/                       the Unity project
    Assets/Network/Player.cs          shared with the console project
    Assets/Network/Player.Unity.cs    Unity only
    Assets/Network/Models/
    Assets/Network/Generated/
    Server~/                  the console project
        MyGame.Server.csproj
        Program.cs
        global.json
```

A folder whose name ends in `~` is ignored by Unity, so `Server~` inside the Unity project does not get imported and its `bin` and `obj` folders do not disturb the Editor. Check out the package clone at the tag of the version that the Unity project uses, and move it to the next tag when you update the package in Unity.

## The project file

```xml
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>
    <Game>$(MSBuildProjectDirectory)/..</Game>
    <Core Condition="'$(Core)' == ''">$(Game)/../com.fomoxa.networking</Core>
  </PropertyGroup>

  <Import Project="$(Core)/Standalone~/Fomoxa.Networking.Console.props" />

  <ItemGroup>
    <Compile Include="$(Game)/Assets/Network/Player.cs" />
    <Compile Include="$(Game)/Assets/Network/Models/**/*.cs" />
    <Compile Include="$(Game)/Assets/Network/Generated/**/*.cs" Exclude="$(Game)/Assets/Network/Generated/UnityCodecs/**" />
    <Compile Include="*.cs" />
  </ItemGroup>

  <ItemGroup>
    <None Include="$(Game)/Assets/Network/Generated/*.fomoxascene" Link="Scenes/%(Filename)%(Extension)" CopyToOutputDirectory="PreserveNewest" />
  </ItemGroup>

</Project>
```

| Part | Why |
|---|---|
| `EnableDefaultCompileItems` false | The project lists its sources itself, so it does not pick up the Unity project's scripts |
| `Core` | The folder of the package. The condition lets you pass another one with `-p:Core=<folder>`. Define it before the `Import`, which uses it |
| `Fomoxa.Networking.Console.props` | Adds everything the package provides, listed below |
| `Player.cs` | The shared classes. List each file, or a folder that holds only shared files. Leave out every file that uses Unity, such as `Player.Unity.cs`. A [data class](../messaging/models.md#data-classes) or an enum outside the Models Folder needs its file listed here too |
| Models and Generated | Your models, the models generated from your behaviours in `RpcModels/`, `StateModels/` and `MessageModels/` and from your data classes in `DataModels/`, the generated codecs and adapters, the `FomoxaPrefabs` and `FomoxaScenes` constants and `FomoxaStamp.cs`. `UnityCodecs/` holds the codecs of Unity types and does not compile without Unity |
| `*.fomoxascene` | The scene files, copied to a `Scenes` folder next to the executable, where `ServerRunner` reads them |

The props file adds:

- a project reference to `Standalone~/Fomoxa.Networking.Console.csproj`, which compiles Core and the console implementation of the server API into an assembly named `Fomoxa.Networking`. Its build output goes to `Build~` inside the package folder;
- the source generator of the package as an analyzer, so `[ServerRpc]`, `[NetworkState]`, `[NetworkInput]` and the other attributes generate the same code as in Unity;
- references to `Fomoxa.Attributes`, `Fomoxa.Net` and `Fomoxa.Net.WebSockets` in `Runtime/Plugins`, and the NuGet package `BouncyCastle.Cryptography` 2.6.2, the version of the BouncyCastle DLL that the package ships for Unity;
- `LangVersion` 9.0 and `Nullable` disabled, unless your project sets them;
- the Rapier assembly and its native library when you set `FomoxaRapier`, as described in [physics](physics.md#adding-rapier-to-the-project).

## The .NET SDK version

Save this as `Server~/global.json`:

```json
{
  "sdk": {
    "version": "10.0.100",
    "rollForward": "latestMajor"
  }
}
```

`dotnet` reads the SDK version from the `global.json` in the current folder or in the nearest parent folder that has one. Unity 7 writes a `global.json` to the root of the Unity project that pins the SDK version of the Editor, and writes it again when it opens the project. On a machine without that SDK, a `dotnet` command that runs in the project stops with `A compatible .NET SDK was not found`.

With its own file, the console project builds with any SDK from 10.0.100 on. The file only applies to commands that run in `Server~`, so change to that folder before you build, on Unity 6 too.

## Generated code

The console project compiles the code that the Unity Editor generated, so build it after the Editor has run. The generated `FomoxaUnityRegistration.cs` compiles to nothing outside Unity, so `Main` calls `FomoxaAdapters.RegisterAll` itself, as [writing the server](runtime.md#the-program) shows.

`FomoxaStamp.cs` records the package version and the fingerprints of the scene file format and of the schema that the scene files were exported with. The source generator checks it when the project builds:

| Error | Cause | Fix |
|---|---|---|
| `FOMOXA034` | The project compiles generated code but no `FomoxaStamp.cs` | Open the Unity project so that the Editor exports the scene files and writes `FomoxaStamp.cs`, or run **Tools > Fomoxa > Generate** |
| `FOMOXA035` | The scene files were exported with another package version or another schema than this build has | The same: let the Editor export the scene files again |
| `FOMOXA036` | A `[NetworkData]` class changed after the last generation, or a `#if` gives it other members in this build | Let the Editor generate again, and keep `#if` away from the members that travel |

Models that use Unity types such as `UnityEngine.Vector3`, and their codecs in `UnityCodecs/`, cannot compile without Unity. The same holds for a generated model whose RPC parameter, message parameter or state field has a Unity type. Give the fields and parameters of shared classes plain types instead: numbers, `bool`, `string`, enums, and your own data classes and models. For a data class with a Unity type, exclude its file, `DataModels/<Name>.cs` and `<Name>NetCodec.cs` from the console project.

## Game code shared with Unity

The shared classes of the server, the `NetworkBehaviour` classes, are the main shared code; [writing the server](runtime.md#shared-classes) explains them. Other code that both the Unity game and the console server run, such as movement rules or a level generator, can live in an assembly of the Unity project whose assembly definition sets `noEngineReferences`. The console project then compiles that folder too:

```xml
<Compile Include="$(Game)/Assets/Scripts/Simulation/**/*.cs" />
```

Such code must not use `UnityEngine` and must be written in C# 9.

## Building and running

```
cd Server~
dotnet run -c Release
```

The server writes `server listening on port 7777` when it accepts connections. With the package elsewhere, pass its folder: `dotnet run -c Release -p:Core=/path/to/com.fomoxa.networking`. Arguments after `--` go to the server: `-port <number>` sets the port and `-logFile <path>` writes the log to a file, as described in [the program](runtime.md#the-program).

Each time the models, prefabs or scenes change in Unity, let the Editor generate the code and export the scene files, then build the console project again. A server and a client whose models differ other than by fields added at the end fail the handshake with `SchemaConflict`.

## Publishing

The console implementation of the server API can be trimmed and compiled with Native AOT, which gives an executable that runs on a machine without the .NET runtime. In `Server~`, run:

```
dotnet publish -c Release -p:PublishAot=true -o bin/publish
```

Native AOT needs the platform's C toolchain, for example `clang` and `zlib1g-dev` on Debian or Ubuntu. A container image can do this in a build stage. Save this as `MyGame/Server~/Dockerfile`:

```dockerfile
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
RUN apt-get update \
    && apt-get install -y --no-install-recommends clang zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY com.fomoxa.networking com.fomoxa.networking
COPY MyGame/Assets MyGame/Assets
COPY MyGame/Server~ MyGame/Server~
RUN dotnet publish MyGame/Server~/MyGame.Server.csproj -c Release -p:PublishAot=true -o /app

FROM mcr.microsoft.com/dotnet/runtime-deps:10.0
WORKDIR /app
COPY --from=build /app .
EXPOSE 7777/udp
ENTRYPOINT ["./MyGame.Server"]
```

Next to it, `MyGame/Server~/Dockerfile.dockerignore` keeps the build context to the folders the build needs:

```text
*
!com.fomoxa.networking
!MyGame/Assets
!MyGame/Server~
com.fomoxa.networking/Build~
MyGame/Server~/bin
MyGame/Server~/obj
```

Build the image from the folder that contains both `com.fomoxa.networking` and `MyGame`:

```
docker build -f MyGame/Server~/Dockerfile -t mygame-server .
docker run --rm -p 7777:7777/udp mygame-server
```

`docker stop` sends `SIGTERM`, which stops `ServerRunner` cleanly.

[Writing the server](runtime.md) writes `Player.cs` and `Program.cs`.
