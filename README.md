# Robotics Software Engineer Code Challenge

We have created a Docker container with a basic ROS2 package for you to develop your code in. These are instructions on how to install and run it on Ubuntu or MacOS. Windows hosts are not supported, although these instructions may work (another option to run on Windows is to install Ubuntu in a VM).

## Setup

### Ubuntu

1. Install Docker: https://docs.docker.com/engine/install/ubuntu/#install-using-the-repository
1. The following instructions assume you can run Docker as non-root user: https://docs.docker.com/engine/install/linux-postinstall/#manage-docker-as-a-non-root-user
1. Check that Docker works: `docker run hello-world`
1. Install the Remmina Remote Desktop Protocol (RDP) client: `sudo apt-get install remmina` or `sudo snap install remmina`
1. Pull Avatar docker image: `docker pull avatarrobotics/ros-humble-xarm:20250602`

### MacOS

1. Install Docker: https://docs.docker.com/desktop/setup/install/mac-install/
1. Check that Docker works: `docker run hello-world`
1. Install the Windows App (used as the Remote Desktop Protocol (RDP) client): https://apps.apple.com/us/app/windows-app/id1295203466
1. Pull Avatar docker image: `docker pull avatarrobotics/ros-humble-xarm:20250602`

## Starting the Container (both Ubuntu and MacOS)

1. In a terminal, start the docker container: `docker run --name xarm-container --platform linux/amd64 -p 5566:3389 avatarrobotics/ros-humble-xarm:20250602`. You should see a message that the container is running.
1. Open the RDP client (either Remmina or Windows App) and connect to `localhost:5566`
1. Log in with username `dev` and the password that was provided to you.
1. You should see a full desktop.

If you stop the container and need to restart it, you can run `docker start xarm-container && docker attach xarm-container`. Alternately, if you stop the container and want to start fresh (**THIS WILL REMOVE ALL FILES YOU CREATED INSIDE THE CONTAINER**), run `docker container prune`.

## Developing

The Docker container has ROS2 Humble installed, along with the XArm code (https://github.com/xArm-Developer/xarm_ros2/tree/humble). We will be using the XArm7.

The ROS package you will be developing in is in `/home/dev/dev_ws/src/avatar_challenge`. The `/home/dev/.bashrc` already sources `/home/dev/dev_ws/install/setup.bash`, so you can run `ros2` commands right away when you open a terminal. Test the setup by running `ros2 launch avatar_challenge start.launch.py` from a terminal inside the container. You should see RViz start with the MoveIt interface and be able to command the arm.

If you want to run the same image against the local desktop instead of the XRDP desktop, use `./run_local_gui_container.sh` from this repository on Ubuntu. It mounts the local `avatar_challenge` package into the container and forwards the host X11 display so RViz can open on the local machine. For example:

`./run_local_gui_container.sh bash -lc 'source /home/dev/dev_ws/install/setup.bash && ros2 launch avatar_challenge start.launch.py'`

### Quick Demo Command

From the repository root, use this command to build the package and launch the full demo in one step:

```bash
./run_local_gui_container.sh bash -lc 'source /home/dev/xarm_ws/install/setup.bash && colcon build --packages-select avatar_challenge && source /home/dev/dev_ws/install/setup.bash && ros2 launch avatar_challenge start.launch.py'
```

This is the easiest way to run the current demo because it:

1. enters the official Avatar Docker image
2. builds the latest local `avatar_challenge` changes
3. launches RViz on the host desktop
4. runs the demo shapes from `avatar_challenge/config/example_shapes.yaml`

You should see:

- RViz open with the planner configuration
- the robot trace the square, triangle, arc, and B-spline demos
- the path markers rendered in RViz

This is the preferred local development workflow on Ubuntu:

1. Keep using the official `avatarrobotics/ros-humble-xarm:20250602` image for ROS, MoveIt, and xArm dependencies.
1. Edit the local `avatar_challenge` package in this repository.
1. Run the package through `./run_local_gui_container.sh` so the container uses the local source tree while RViz renders on the host desktop.

This means the development environment stays aligned with the Avatar Docker image even though the GUI is displayed locally.

If you later want a true host-native ROS setup with no container at all, that is a separate task. It would require installing ROS 2 Humble on the host, installing or building the xArm/MoveIt dependencies locally, building `avatar_challenge` in a host workspace, and then verifying that `ros2 launch avatar_challenge start.launch.py` works directly from the host shell.

## Shape Input

The tracer reads a YAML file and executes the listed shapes once, in order. The default file is `avatar_challenge/config/example_shapes.yaml`, and you can override it with the `shapes_file` launch argument:

`ros2 launch avatar_challenge start.launch.py shapes_file:=/path/to/shapes.yaml`

Input units are:

- Length: meters
- Angle: radians

Vertices are interpreted as an explicit polyline. The tracer draws segments exactly as listed. If you want a shape to close, repeat the first vertex at the end of the list.

For shapes that need curved geometry, you can use a `segments` list instead of `vertices`. Supported segment types are:

- `line`: straight segment to `end`
- `arc`: circular arc from the current point to `end`, defined by `center` and `clockwise`
- `bspline`: uniform clamped B-spline from the current point through `control_points`, with configurable `degree` and `samples`

Each shape must define either `vertices` or `segments`, but not both.

Example schema:

```yaml
units:
  length: meters
  angle: radians

shapes:
  - name: square_xy
    start_pose:
      position: {x: 0.22, y: -0.18, z: 0.20}
      rpy: {roll: 3.141592653589793, pitch: 0.0, yaw: 0.0}
    vertices:
      - [0.0, 0.0]
      - [0.0, 0.14]
      - [0.14, 0.14]
      - [0.14, 0.0]
      - [0.0, 0.0]

  - name: tilted_triangle
    start_pose:
      position: {x: 0.40, y: -0.01, z: 0.24}
      rpy: {roll: 3.141592653589793, pitch: 0.35, yaw: 0.45}
    vertices:
      - [0.0, 0.0]
      - [0.08, 0.0]
      - [0.04, 0.08]
      - [0.0, 0.0]

  - name: arc_demo
    start_pose:
      position: {x: 0.20, y: 0.24, z: 0.22}
      rpy: {roll: 3.141592653589793, pitch: 0.0, yaw: 0.0}
    segments:
      - type: line
        end: [0.06, 0.0]
      - type: arc
        end: [0.12, 0.06]
        center: [0.06, 0.06]
        clockwise: false
      - type: line
        end: [0.12, 0.12]

  - name: bspline_demo
    start_pose:
      position: {x: 0.40, y: 0.20, z: 0.22}
      rpy: {roll: 3.141592653589793, pitch: 0.0, yaw: 0.0}
    segments:
      - type: bspline
        control_points:
          - [0.03, 0.08]
          - [0.08, -0.02]
          - [0.12, 0.10]
          - [0.18, 0.02]
        degree: 3
        samples: 36
```

## Execution Approach

The implementation converts each 2D shape into a sequence of 3D poses on the target plane, requests Cartesian trajectories from MoveIt, and sends the resulting joint trajectories directly to the fake xArm controller.

Execution flow:

1. Move to the first point of the shape.
2. Build one continuous Cartesian trajectory for the rest of the shape.
3. Use that same blended execution path for straight polylines, circular arcs, and B-spline samples.
4. Keep the shape orientation fixed while translating the local 2D geometry onto the target 3D plane defined by the start pose.

The default demo includes:

- a larger square polyline
- a tilted triangle
- a circular arc example
- a B-spline example

For package-specific implementation details, see `avatar_challenge/README.md`.

## RViz Visualization

The launch uses the `planner.rviz` configuration so the tracer's `visualization_msgs/MarkerArray` messages on `/visualization_marker_array` are visible by default.

The overlay shows:

- a cyan line for the desired path
- orange points for the desired vertices or sampled curve points
- a green line for the executed path
- green points for the executed samples

## Expected Warnings

The following warnings are expected in the fake setup and do not block the demo:

- missing octomap sensor plugin warnings
- `/recognize_objects` action server not available
- non-real-time kernel warnings from `controller_manager`

Add your code to the `avatar_challenge` package, and add any launch configurations into `avatar_challenge/launch/start.launch.py`, which is the launchfile we'll use to test the code. Feel free to change or replace `xarm_moveit_launch` if your code requires it. You may want to develop your code outside of the Docker container to prevent accidentally losing it if the container is cleaned up.

## Submitting

Create a public GitHub (or similar) git repository with your modified `avatar_challenge` code and a `README.md` describing how to build and run the code, as well as any additional information specified in the challenge. Optionally include a Dockerfile to build an updated image, otherwise we will run the code from the `avatarrobotics/ros-humble-xarm:20250602` container. You do not need to include automated tests.
