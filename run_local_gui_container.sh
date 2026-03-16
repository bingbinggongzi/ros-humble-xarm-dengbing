#!/usr/bin/env bash

set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
image="${AVATAR_IMAGE:-avatarrobotics/ros-humble-xarm:20250602}"
display_value="${DISPLAY:-:0}"
xauthority_path="${XAUTHORITY:-}"

if [[ -z "${xauthority_path}" ]]; then
  echo "XAUTHORITY is not set. Start this from your desktop session." >&2
  exit 1
fi

if [[ ! -r "${xauthority_path}" ]]; then
  echo "XAUTHORITY is not readable: ${xauthority_path}" >&2
  exit 1
fi

if [[ ! -d /tmp/.X11-unix ]]; then
  echo "/tmp/.X11-unix is missing. X11 forwarding is not available on this host." >&2
  exit 1
fi

docker_cmd=(docker)
if ! docker info >/dev/null 2>&1; then
  docker_cmd=(sudo docker)
fi

tty_flags=()
if [[ -t 0 && -t 1 ]]; then
  tty_flags=(-it)
fi

container_cmd=("$@")
if [[ $# -eq 0 ]]; then
  container_cmd=(bash)
fi

exec "${docker_cmd[@]}" run --rm "${tty_flags[@]}" \
  --platform linux/amd64 \
  -e DISPLAY="${display_value}" \
  -e XAUTHORITY=/tmp/.host-xauth \
  -e QT_X11_NO_MITSHM=1 \
  -e ROS_LOCALHOST_ONLY=1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v "${xauthority_path}:/tmp/.host-xauth:ro" \
  -v "${repo_root}/avatar_challenge:/home/dev/dev_ws/src/avatar_challenge:rw" \
  -w /home/dev/dev_ws \
  "${image}" \
  "${container_cmd[@]}"
