# Project

Server console là một project console .NET thông thường. Nó import một file props của package, file này dựng bản console của API server, và nó biên dịch các class dùng chung cùng code sinh ra của project Unity từ chính các file của chúng. Trang này dựng một project như vậy.

## Bố cục thư mục <a href="#folder-layout" id="folder-layout"></a>

Project cần ba thư mục trên đĩa: package `com.fomoxa.networking`, project Unity và project console. Các ví dụ trên trang này đặt chúng cạnh nhau:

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

Unity bỏ qua thư mục có tên kết thúc bằng `~`, nên `Server~` bên trong project Unity không bị import và các thư mục `bin`, `obj` của nó không làm phiền Editor. Hãy checkout bản clone của package ở tag của phiên bản mà project Unity dùng, và chuyển sang tag mới khi bạn cập nhật package trong Unity.

## File project <a href="#the-project-file" id="the-project-file"></a>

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

| Phần | Lý do |
|---|---|
| `EnableDefaultCompileItems` là false | Project tự liệt kê mã nguồn của nó, nên không nhặt nhầm script của project Unity |
| `Core` | Thư mục của package. Điều kiện cho phép truyền thư mục khác bằng `-p:Core=<folder>`. Khai báo nó trước `Import`, vì `Import` dùng nó |
| `Fomoxa.Networking.Console.props` | Thêm mọi thứ package cung cấp, liệt kê bên dưới |
| `Player.cs` | Các class dùng chung. Liệt kê từng file, hoặc một thư mục chỉ chứa file dùng chung. Bỏ ra mọi file dùng Unity, như `Player.Unity.cs`. [Class dữ liệu](../messaging/models.md#data-classes) hoặc enum nằm ngoài Models Folder cũng cần được liệt kê file ở đây |
| Models và Generated | Model của bạn, model sinh từ behaviour trong `RpcModels/`, `StateModels/` và `MessageModels/`, model sinh từ class dữ liệu trong `DataModels/`, codec và adapter được sinh, các hằng `FomoxaPrefabs`, `FomoxaScenes` và `FomoxaStamp.cs`. `UnityCodecs/` chứa codec của kiểu Unity và không biên dịch được khi không có Unity |
| `*.fomoxascene` | Các scene file, chép vào thư mục `Scenes` cạnh file thực thi, nơi `ServerRunner` đọc chúng |

File props thêm:

- một project reference tới `Standalone~/Fomoxa.Networking.Console.csproj`, project biên dịch Core và bản console của API server thành assembly tên `Fomoxa.Networking`. Kết quả build của nó nằm trong `Build~` bên trong thư mục package;
- source generator của package dưới dạng analyzer, để `[ServerRpc]`, `[NetworkState]`, `[NetworkInput]` và các attribute khác sinh ra cùng code như trong Unity;
- tham chiếu tới `Fomoxa.Attributes`, `Fomoxa.Net` và `Fomoxa.Net.WebSockets` trong `Runtime/Plugins`, và package NuGet `BouncyCastle.Cryptography` 2.6.2, đúng phiên bản của DLL BouncyCastle mà package đi kèm cho Unity;
- `LangVersion` 9.0 và tắt `Nullable`, trừ khi project của bạn tự đặt;
- assembly Rapier và thư viện native của nó khi bạn đặt `FomoxaRapier`, như mô tả trong [physics](physics.md#adding-rapier-to-the-project).

## Phiên bản .NET SDK <a href="#the-net-sdk-version" id="the-net-sdk-version"></a>

Lưu nội dung này thành `Server~/global.json`:

```json
{
  "sdk": {
    "version": "10.0.100",
    "rollForward": "latestMajor"
  }
}
```

`dotnet` lấy phiên bản SDK từ `global.json` trong thư mục hiện tại, hoặc trong thư mục cha gần nhất có file này. Unity 7 ghi một `global.json` ở gốc project Unity để ghim phiên bản SDK của Editor, và ghi lại mỗi khi mở project. Trên máy không có SDK đó, lệnh `dotnet` chạy trong project dừng với `A compatible .NET SDK was not found`.

Khi có file riêng, project console build được với mọi SDK từ 10.0.100 trở lên. File này chỉ có tác dụng với lệnh chạy trong `Server~`, nên hãy chuyển vào thư mục đó trước khi build, cả trên Unity 6.

## Code sinh ra <a href="#generated-code" id="generated-code"></a>

Project console biên dịch code mà Unity Editor đã sinh, nên hãy build nó sau khi Editor đã chạy. File sinh ra `FomoxaUnityRegistration.cs` không biên dịch ra gì khi ở ngoài Unity, nên `Main` tự gọi `FomoxaAdapters.RegisterAll`, như trang [viết server](runtime.md#the-program) cho thấy.

`FomoxaStamp.cs` ghi phiên bản package, fingerprint của định dạng scene file và fingerprint của schema mà các scene file được xuất cùng. Source generator kiểm nó khi project build:

| Lỗi | Nguyên nhân | Cách sửa |
|---|---|---|
| `FOMOXA034` | Project biên dịch code sinh ra nhưng không có `FomoxaStamp.cs` | Mở project Unity để Editor xuất scene file và ghi `FomoxaStamp.cs`, hoặc chạy **Tools > Fomoxa > Generate** |
| `FOMOXA035` | Scene file được xuất với phiên bản package hoặc schema khác với bản đang build | Như trên: để Editor xuất lại scene file |
| `FOMOXA036` | Một class `[NetworkData]` đã đổi sau lần sinh code cuối, hoặc một `#if` cho nó các member khác trong bản build này | Để Editor sinh lại, và đừng đặt `#if` quanh các member được gửi |

Model dùng kiểu Unity như `UnityEngine.Vector3`, cùng codec của chúng trong `UnityCodecs/`, không biên dịch được khi không có Unity. Model sinh ra mà tham số RPC, tham số message hay trường state có kiểu Unity cũng vậy. Thay vào đó, hãy cho trường và tham số của class dùng chung các kiểu thường: số, `bool`, `string`, enum, cùng class dữ liệu và model của bạn. Với class dữ liệu có kiểu Unity, hãy bỏ file của nó, `DataModels/<Tên>.cs` và `<Tên>NetCodec.cs` ra khỏi project console.

## Code game dùng chung với Unity <a href="#game-code-shared-with-unity" id="game-code-shared-with-unity"></a>

Code dùng chung chính là các class server dùng chung, tức các class `NetworkBehaviour`; trang [viết server](runtime.md#shared-classes) giải thích chúng. Code khác mà cả game Unity lẫn server console cùng chạy, như luật di chuyển hay bộ sinh level, có thể nằm trong một assembly của project Unity có assembly definition đặt `noEngineReferences`. Khi đó project console biên dịch cả thư mục đó:

```xml
<Compile Include="$(Game)/Assets/Scripts/Simulation/**/*.cs" />
```

Code như vậy không được dùng `UnityEngine` và phải viết bằng C# 9.

## Build và chạy <a href="#building-and-running" id="building-and-running"></a>

```
cd Server~
dotnet run -c Release
```

Server in `server listening on port 7777` khi bắt đầu nhận kết nối. Nếu package ở chỗ khác, hãy truyền thư mục của nó: `dotnet run -c Release -p:Core=/path/to/com.fomoxa.networking`. Tham số đặt sau `--` được chuyển cho server: `-port <number>` đặt cổng và `-logFile <path>` ghi log vào file, như mô tả trong [chương trình](runtime.md#the-program).

Mỗi khi model, prefab hay scene thay đổi trong Unity, hãy để Editor sinh code và xuất scene file, rồi build lại project console. Server và client có model khác nhau, ngoài trường hợp chỉ thêm trường ở cuối, sẽ hỏng handshake với `SchemaConflict`.

## Phát hành <a href="#publishing" id="publishing"></a>

Bản console của API server trim được và biên dịch được bằng Native AOT, cho ra một file thực thi chạy được trên máy không có .NET runtime. Trong `Server~`, chạy:

```
dotnet publish -c Release -p:PublishAot=true -o bin/publish
```

Native AOT cần bộ công cụ C của nền tảng, ví dụ `clang` và `zlib1g-dev` trên Debian hoặc Ubuntu. Một image container có thể làm việc này trong một build stage. Lưu nội dung sau thành `MyGame/Server~/Dockerfile`:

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

Bên cạnh nó, `MyGame/Server~/Dockerfile.dockerignore` giới hạn build context vào đúng các thư mục bản build cần:

```text
*
!com.fomoxa.networking
!MyGame/Assets
!MyGame/Server~
com.fomoxa.networking/Build~
MyGame/Server~/bin
MyGame/Server~/obj
```

Build image từ thư mục chứa cả `com.fomoxa.networking` lẫn `MyGame`:

```
docker build -f MyGame/Server~/Dockerfile -t mygame-server .
docker run --rm -p 7777:7777/udp mygame-server
```

`docker stop` gửi `SIGTERM`, và `ServerRunner` dừng êm khi nhận nó.

Trang [viết server](runtime.md) viết `Player.cs` và `Program.cs`.
