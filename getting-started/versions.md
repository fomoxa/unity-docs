# Versions and compatibility

This page explains what a version number of `com.fomoxa.networking` tells you, which builds can play together, and what will stay the same in 1.x.

## Before 1.0

| Update | Example | What to expect |
|---|---|---|
| Patch | 0.15.0 to 0.15.1 | Your code compiles without changes. Builds of the two versions connect and play together. |
| Minor | 0.15 to 0.16 | The public API can change. The [release notes](../release-notes.md) have a section "Upgrading from" that lists what to do, and say whether builds of the two versions connect. |

The rule for patches holds from 0.14.0 on. Some earlier patches did change the public API.

Two checks run on every change. One compares the public API with the last release and fails if a patch removes or changes something. The other plays the last release against the new code over UDP in both directions, with spawning, state, RPCs and input. It runs in .NET, so it does not cover the Unity components.

## Companion packages

`com.fomoxa.rpc`, `com.fomoxa.networking.steam` and `com.fomoxa.networking.rapier` have their own version numbers. Each one is built for a minor version of `com.fomoxa.networking` and accepts that version and its later patches. With any other version it reports an error that names both versions. The release notes list the versions that belong together.

## Builds that do not match

A server and a client compare their messages when they connect. If a message that both of them have differs, the connection stops with `HandshakeFailed`, instead of the two builds reading each other's data wrongly. See [errors](../reference/errors.md).

A field added at the end of a model, or a message that only one side has, does not stop the connection. This lets you update a server before every player has the new client, as long as your own code handles the missing data.

## What 1.x will keep

These rules start with 1.0 and apply to `com.fomoxa.networking`. The companion packages make no such promise yet.

- Public types and their members are not removed or changed. Something that has to go is marked `[Obsolete]` in a minor version and removed in 2.0.
- Builds of the same minor version play together.
- Every release has a section "Upgrading from".
- A patch does not raise the minimum Unity version. A Unity LTS version is supported for as long as Unity supports it publicly. Dropping one is announced first and happens in a minor version.
- The console server moves to a new long-term version of .NET in a minor version, at the latest six months before support for the old one ends. This is announced in the release notes.
- Every 1.x release is under the Apache License 2.0, without a fee per player.
- Fixes go into the newest 1.x version. After 2.0, the last 1.x version gets security fixes and fixes for serious bugs for 12 more months.

The promise does not cover:

- the Editor assemblies `Fomoxa.Unity.Editor` and `Fomoxa.Rpc.Editor`. They can change in a minor version.
- types that are public only because generated code uses them, such as the package's [system models](../reference/messaging.md#system-models).

## What is not promised

- A release date for a feature, or a time limit for fixing a bug.
- A number of players per server. Published measurements say how they were made.
- Platforms that the release notes do not list as tested.
- Fixes for versions older than the newest 1.x.
- That the server API of a console server behaves like the Unity API of the same name in every case.

## When 1.0 comes

| Condition | State |
|---|---|
| The public API is compared with the last release on every change | Done in 0.15.0 |
| The last release plays against the new code on every change | Done in 0.15.0 |
| The companion packages accept every patch of a minor version | Done in 0.15.0 |
| The console server runs on a supported version of .NET | Done in 0.15.0 |
| Three months without a release that breaks the public API | Counted from 0.15.0 |
| A released game by someone outside the project runs well on the package | Open |
