# Joints

A joint ties two bodies of a network object together, or one body to the world. The Rapier backend reads Unity's joint components when it builds the bodies of a network object, a console server declares the joints of each prefab, and game code can create joints itself through the worlds. Joints are part of the Rapier world, so a snapshot saves them and a replay restores them with the bodies.

## Joint components

`RapierPhysics` reads the joint components of every body of a network object after it has built all of the object's [bodies](bodies.md#several-bodies):

| Component | Becomes |
|---|---|
| `FixedJoint`, `FixedJoint2D` | A fixed joint. A `FixedJoint2D` with a frequency above 0 is soft |
| `HingeJoint`, `HingeJoint2D` | A revolute joint with the component's limits and motor. The spring of a `HingeJoint` becomes a position motor |
| `SliderJoint2D` | A prismatic joint along the component's angle, with its limits and motor |
| `CharacterJoint` | A spherical joint with the twist and both swing limits |
| `ConfigurableJoint` | A joint with each axis locked, limited or free as the component sets it, and its drives as motors; see [ConfigurableJoint](#configurablejoint) |
| `SpringJoint` | A spring with a rest length of Max Distance plus Tolerance, Spring and Damper |
| `SpringJoint2D` | A spring with the component's distance, frequency and damping ratio. A frequency of 0 holds the distance fixed |
| `DistanceJoint2D` | A rope of the component's distance; with Max Distance Only off, the distance is held fixed |

The anchor, the connected anchor (or Auto Configure Connected Anchor) and Enable Collision apply as in Unity. Connected Body must be empty, which joins the body to the world, or a `Rigidbody` of the same network object. A joint to another network object logs `the connected body is not a body of the same NetworkObject` and is not built. Break Force and Break Torque make the joint [break](#breaking-joints).

These cases are reported in the Console, once per component each time the object is built:

| Case | Result |
|---|---|
| `WheelJoint2D`, `RelativeJoint2D`, `TargetJoint2D`, `FrictionJoint2D` and other joint types | An error, `is not supported under Rapier`; no joint |
| A parameter the backend ignores, from the table below | One warning that names the parameters |

| Component | Ignored when it differs from Unity's default |
|---|---|
| Every 3D joint | Mass Scale, Connected Mass Scale, Enable Preprocessing |
| `HingeJoint` | The bounciness of the limits, Free Spin of the motor, and Use Spring together with Use Motor (the motor wins) |
| `SpringJoint` | Min Distance |
| `CharacterJoint` | The bounciness and springs of the limits, Enable Projection |
| `ConfigurableJoint` | Rotation Drive Mode Slerp (the angular drives are left out), Configured In World Space, Swap Bodies, Projection Mode, the springs and bounciness of the limits, and the linear drives when two or three linear axes are limited. Two limited linear axes also give a warning, because Rapier limits a sphere where Unity limits a cylinder |

Joints are read once, when the object is built. Changing a joint component afterwards has no effect; change the joint through the world instead.

## ConfigurableJoint

The frame of a `ConfigurableJoint` comes from Axis and Secondary Axis, as in Unity, and each Motion setting becomes the motion of the matching axis of the Rapier joint:

| Setting | Rapier joint |
|---|---|
| X, Y or Z Motion `Locked` or `Free` | The linear axis is locked or free |
| One of X, Y and Z Motion `Limited` | That axis moves between −Linear Limit and +Linear Limit |
| Two or three of them `Limited` | The anchor stays within Linear Limit of the connected anchor, in any direction |
| Angular X Motion `Limited` | Between the smaller and the larger of Low and High Angular X Limit |
| Angular Y or Z Motion `Limited` | Between −limit and +limit of Angular Y Limit or Angular Z Limit |
| X, Y or Z Drive with Position Spring or Position Damper above 0 | A motor on that axis towards Target Position and Target Velocity |
| Angular X Drive, Angular YZ Drive with Position Spring or Position Damper above 0 | A motor on each angular axis towards the Euler angles of Target Rotation and Target Angular Velocity |

A motor takes the drive's Position Spring as stiffness, Position Damper as damping and Maximum Force as its force limit. Tests run the same `ConfigurableJoint` under PhysX and under Rapier and compare where the limits stop the body and where the drives take it, for every axis.

## Breaking joints

A joint component with a finite Break Force or Break Torque breaks when the force or torque that holds it is above the threshold, as in Unity. Rapier measures the force that the joint's locks, limits and motors applied during the step, and the torque about the anchor. Tests hang the same welded bars under PhysX, Box2D and Rapier, with thresholds a little below and a little above the load, and the same bars break under each engine.

| Component | When the joint breaks |
|---|---|
| A 3D joint | The GameObject receives `OnJointBreak(float breakForce)`, then the component is destroyed |
| A 2D joint with Break Action `Destroy` | The GameObject receives `OnJointBreak2D(Joint2D joint)`, then the component is destroyed |
| A 2D joint with Break Action `Disable` | `OnJointBreak2D`, then the component is disabled |
| A 2D joint with Break Action `CallbackOnly` | `OnJointBreak2D` after every step in which the load is above a threshold; the joint holds |
| A 2D joint with Break Action `Ignore` | Nothing; the thresholds are not used |

The joint stops holding in the step where it breaks, on the server and on every client that simulates the object. The messages go to the component once: when a replay breaks the joint again, the component is already gone or disabled.

## Joints from code

`RapierWorld.CreateJoint(BodyHandle a, BodyHandle b, in JointDesc desc)` and `RapierWorld2D.CreateJoint` with a `JointDesc2D` create a joint and return its `JointHandle`. A `b` of `default(BodyHandle)` joins `a` to the world. `SetJoint(handle, desc)` replaces the description of a joint and keeps its two bodies, `RemoveJoint(handle)` removes it, and removing a body removes its joints.

A `JointDesc` places the joint in each body's local space: an anchor point and a frame. The frame has six axes, `JointAxis.LinearX`, `LinearY`, `LinearZ`, `AngularX`, `AngularY` and `AngularZ`, and each axis is `Locked`, `Limited` or `Free` (`JointMotion`) and can have a motor. A `JointDesc2D` has three axes, `JointAxis2D.LinearX`, `LinearY` and `Angular`. Angles are in radians and lengths in meters.

| Member | Description |
|---|---|
| `NetworkJoints.Create(Vector3 anchorA, Quaternion frameA, Vector3 anchorB, Quaternion frameB)` | A joint with every axis free |
| `NetworkJoints.Fixed`, `Revolute`, `Prismatic`, `Spherical`, with the same parameters | A fixed joint locks every axis, a revolute joint every axis but `AngularX`, a prismatic joint every axis but `LinearX`, and a spherical joint the three linear axes |
| `NetworkJoints.Rope(anchorA, anchorB, maxLength)` | A rope that keeps the distance at most `maxLength` |
| `NetworkJoints.Spring(anchorA, anchorB, restLength, stiffness, damping)` | A spring towards `restLength` |
| `WithAxis(JointAxis axis, JointMotion motion)` | Locks or frees an axis |
| `WithLimit(JointAxis axis, float min, float max)` | Makes the axis `Limited` to a range |
| `WithMotor(JointAxis axis, JointMotorDesc motor)` | A motor on the axis |
| `WithCoupledLinearAxes(bool)` | Treats the linear axes as one distance between the anchors, with the limit and motor of `LinearX`. A rope and a spring are made this way |
| `WithSoftness(JointSoftness)` | A soft constraint with a frequency and a damping ratio |
| `WithContacts(bool)` | Whether the two bodies still collide |
| `WithBreak(float force, float torque)`, `WithBreakReport(float force, float torque)` | Break thresholds, described [below](#joints-that-break) |

`MotionOf(axis)`, `LimitOf(axis)` and `MotorOf(axis)` read an axis back. `NetworkJoints.Create2D`, `Fixed2D`, `Revolute2D`, `Prismatic2D`, `Rope2D` and `Spring2D` build a `JointDesc2D` from `Vector2` anchors and angles in radians; there is no spherical joint in 2D. A 2D revolute joint locks both linear axes and a 2D prismatic joint locks `LinearY` and `Angular`.

`JointMotorDesc.Velocity(targetVelocity, damping, maxForce)` drives towards a speed and `JointMotorDesc.Position(targetPosition, stiffness, damping, maxForce)` towards a position. The motor force is `stiffness · (targetPosition − x) + damping · (targetVelocity − v)`, capped at `maxForce`. The type is named `JointMotorDesc` so that it does not clash with `UnityEngine.JointMotor` in files that use both namespaces.

`NetworkJoints` in `Fomoxa.Unity.Rapier` builds a description from Unity's `Vector3`, `Quaternion` and `Vector2`. A console server has no Unity, so it uses the `JointDesc` constructor and `JointDesc.Fixed`, `Revolute`, `Prismatic`, `Spherical`, `Rope` and `Spring` with `System.Numerics` types.

A door that swings on a hinge between 0 and 100 degrees and closes itself:

```csharp
using Fomoxa.Networking.Rapier;
using Fomoxa.Unity;
using Fomoxa.Unity.Rapier;
using UnityEngine;

NetworkBody door = networkObject.Body;
Quaternion upright = Quaternion.AngleAxis(90f, Vector3.forward);
JointDesc hinge = NetworkJoints.Revolute(new Vector3(-0.5f, 0f, 0f), upright, hingePoint, upright)
    .WithLimit(JointAxis.AngularX, 0f, 100f * Mathf.Deg2Rad)
    .WithMotor(JointAxis.AngularX, JointMotorDesc.Position(0f, 40f, 4f, 200f));
JointHandle joint = rapier.Scenes.CreateJoint(networkObject, door, default, hinge);
```

`rapier` is the `RapierPhysics` component of the `NetworkManager`. The second body is the world, so `hingePoint` is the hinge in world coordinates. Both frames turn the X axis of the joint onto the vertical axis, which makes the door swing around it. `RapierScenes.CreateJoint(INetworkEntity owner, NetworkBody a, NetworkBody b, in JointDesc desc)` and the `NetworkBody2D` overload with a `JointDesc2D` check that `a` is a body of `owner` and attach the joint to it, so the joint goes away with the object. Change or remove it later through `rapier.Scenes.WorldOf(scene)`, where `scene` is the `NetworkScene` of the object's scene, as described in [reading the worlds](bodies.md#reading-the-worlds). A console server makes the same call on `RapierScenes` with its `NetworkObject` and the object's `PhysicsBody` values.

When the object [moves to another instance](../objects/scenes.md#move-an-object-to-another-instance), `RapierPhysics` builds its bodies and its joint components again in the worlds of the new instance. A joint created with `CreateJoint` is removed with the old bodies, so create it again in `OnSceneChangedServer` or `OnSceneChangedClient`.

### Joints that break

`WithBreak(force, torque)` makes a joint break when the force that holds it is above `force` newtons, or the torque about its anchor is above `torque` newton meters. Pass `float.PositiveInfinity` to leave one of them out. A broken joint stays in the world and no longer holds; `IsBroken(handle)` on the world tells whether it has broken, and `RemoveJoint` removes it. `SetJoint` keeps a broken joint broken.

`WithBreakReport(force, torque)` measures the same way but never breaks the joint: it is reported after every step in which the load is above a threshold. `BreakForce` and `BreakTorque` read the thresholds back, and are `float.PositiveInfinity` when none is set; `BreakReportsOnly` tells the two kinds apart.

`CollectBrokenJoints(List<JointHandle> into)` on a world adds the joints that broke, or were over a reporting threshold, in its last step. `RapierScenes.JointBroken`, an `Action<INetworkEntity, JointHandle>`, runs for each of them after every step of a world of the scenes, with the object that owns the joint, or `null` for a joint created on the world directly. The event also runs during a replay, so a joint that breaks again in a replay is reported again. A rope that snaps under a load of 500 newtons, on the server:

```csharp
using Fomoxa.Networking;
using Fomoxa.Networking.Rapier;
using Fomoxa.Unity;
using Fomoxa.Unity.Rapier;
using UnityEngine;

JointDesc rope = NetworkJoints.Rope(Vector3.zero, ceilingPoint, 3f).WithBreak(500f, float.PositiveInfinity);
rapier.Scenes.CreateJoint(networkObject, networkObject.Body, default, rope);
rapier.Scenes.JointBroken += (INetworkEntity owner, JointHandle joint) => Debug.Log($"a rope of {owner} snapped");
```

A joint built from a component with a break threshold is reported through this event too, after the component has received `OnJointBreak` or `OnJointBreak2D`.

## Joints of prefabs on a console server

A console server has no joint components, so it declares the joints of a prefab with `RapierScenes.SetPrefabJoints(uint prefabId, IReadOnlyList<PrefabJoint> joints)`, or the overload with `PrefabJoint2D` for 2D bodies. Every object spawned from the prefab then gets these joints, owned by the object, after its bodies have been attached: when it spawns, and again after it moves to another instance. An empty list removes the joints of the prefab. Scene objects do not get prefab joints.

`new PrefabJoint(int body, int connectedBody, in JointDesc desc)` names the bodies by their index in `PhysicsBodies` (or `PhysicsBodies2D`) of the object: the root body first if it has one, then the [child bodies](../console-server/physics.md#several-bodies) in order. `connectedBody` is another index, or `PrefabJoint.World` to join the body to the world. An index that the object does not have throws an `ArgumentException` at spawn. `WithAutoConfigure(true)` works like Auto Configure Connected Anchor: the connected side of the joint is taken from the anchor and frame of `body` where the bodies are at spawn, and `AnchorB` and `FrameB` of the description are ignored.

A lamp hanging from the root body of its prefab by a chain link, both bodies in 3D:

```csharp
using System.Numerics;
using Fomoxa.Networking.Rapier;

scenes.SetPrefabJoints(LampPrefabId, new[]
{
    new PrefabJoint(1, 0, JointDesc.Spherical(new Vector3(0f, 0.25f, 0f), Quaternion.Identity, Vector3.Zero, Quaternion.Identity)).WithAutoConfigure(true),
});
```

`scenes` is the `RapierScenes` of the server and `LampPrefabId` the prefab id of the lamp. Call `SetPrefabJoints` before the first spawn of the prefab.

The joints have to match the joint components of the prefab in Unity, or the server and a predicting client simulate different objects. `JointDescriptions.Compare(GameObject prefab, IReadOnlyList<PrefabJoint> joints)` in `Fomoxa.Unity.Rapier`, and the overload with `PrefabJoint2D`, describe the joint components of the prefab as `RapierPhysics` does and return one line per difference, in the form that [`BodyDescriptions.Compare`](../console-server/physics.md#bodies-of-prefabs) uses. Call it from an Editor test with the same list the server passes.

## Joints in a replay

A snapshot holds every joint with its description, its solver state and whether it has broken. When a client loads an earlier tick:

- a joint that exists in the snapshot and still exists now takes the description, state and broken flag of the snapshot, so a `SetJoint` made after that tick is undone and a joint that broke after that tick holds again until the replay breaks it;
- a joint created after that tick is kept with its current description, and starts again unbroken and without the solver state of earlier steps;
- a joint removed after that tick stays removed.

Create and change joints in prediction callbacks and tick events in the same order on every peer, as described in [determinism](determinism.md).
