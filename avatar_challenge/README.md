# avatar_challenge

## Overview

`avatar_challenge` is the challenge-specific ROS 2 package that:

- loads shape definitions from YAML
- expands them into sampled 2D points
- maps those points onto a 3D plane using the configured start pose
- requests Cartesian trajectories from MoveIt
- sends the resulting joint trajectories to the fake xArm controller
- publishes RViz overlays for the desired and executed paths

## Logic Flow

```text
start.launch.py
    |
    |-- launch robot description
    |-- launch MoveIt / move_group
    |-- launch fake ros2_control hardware
    |-- launch RViz
    |-- launch shape_tracer

shape_tracer
    |
    |-- read and validate the YAML file
    |-- expand each shape into sampled 2D path points
    |     |-- vertices -> straight polyline points
    |     |-- arc -> sampled circular points
    |     |-- bspline -> sampled spline points
    |
    |-- transform 2D points into 3D poses using start_pose
    |-- publish desired path markers to RViz
    |
    |-- wait for controller_manager, MoveIt services, and joint states
    |-- ensure the required controllers are loaded, configured, and active
    |
    |-- for each shape:
    |     |-- move to the first point
    |     |-- request one continuous Cartesian trajectory for the rest of the shape
    |     |-- send that joint trajectory to xarm7_traj_controller
    |     |-- publish executed path markers
    |
    |-- exit successfully
```

## YAML Model

Each shape must define:

- `name`
- `start_pose.position`
- `start_pose.rpy`
- either `vertices` or `segments`

Supported geometry:

- `vertices`
  - explicit polyline
  - first vertex must be `[0.0, 0.0]`
- `segments`
  - `type: line`
    - requires `end`
  - `type: arc`
    - requires `end`, `center`, and optional `clockwise`
    - the current point is the start of the arc
  - `type: bspline`
    - requires `control_points`
    - optional `degree` and `samples`
    - the current point is implicitly the first point of the spline

Units:

- lengths are in meters
- angles are in radians

## Motion Behavior

The current smoothing/blending approach is execution-level, not geometric corner rounding.

That means:

- the tracer moves to the first point of a shape
- then sends the rest of the shape as one continuous Cartesian trajectory
- this reduces stop-and-go behavior between segments
- it does not insert fillets or otherwise round sharp polyline corners

## RViz Markers

The package publishes `visualization_msgs/MarkerArray` on `/visualization_marker_array`.

Markers:

- cyan line: desired path
- orange points: desired vertices or sampled curve points
- green line: executed path
- green points: executed samples

## Expected Warnings

The following warnings are expected in the fake setup and do not block the demo:

- missing octomap sensor plugin warnings
- `/recognize_objects` action server not available
- non-real-time kernel warnings from `controller_manager`
