# Documentation TODO

This file collects the questions that the documentation could not settle from the package's code. It is not listed in `SUMMARY.md`.

## Unclear API

None open.

## Missing implementation

### Lockstep, match replay, deterministic RNG, state hashing
Current state: Not present in the code.
Documentation impact: Listed as not included; no pages.

### Samples
Current state: The package has one sample, `Samples~/Quickstart`, which is the finished tutorial; `Tools/quickstart-sample.py --check` keeps it equal to `docs-project` and to the tutorial's code.
Documentation impact: The tutorial and installation pages describe the sample. The other guides carry their own code instead of pointing at samples. The Red Runner example points at a separate game repository instead.

### Red Runner checks without WSL
Current state: The port's automated checks (`Tools/PortChecks`) run through `Tools/unity-windows.sh`, which drives a Windows Editor from WSL.
Documentation impact: The example describes what each check verifies and gives manual tests instead of the commands.

## Conflicting information

### Requested structure and Unity packages
Source: The documentation task asks for a `docs/` folder.
Existing docs: A `docs/` folder inside a Unity package is imported by Unity and needs `.meta` files; installs from Git would warn about every file.
Resolution: The documentation is kept in its own repository, outside the package, so Unity never imports it.

### Terms in the documentation task
Source: The task names `PhysicsWorld`, `PhysicsWorld3D` and `PhysicsWorld2D`.
Existing docs: The code names them `IPhysicsWorld` and `IPhysicsWorld2D`, both extending `IPhysicsSimulation`.
Resolution: The documentation uses the names in the code.
