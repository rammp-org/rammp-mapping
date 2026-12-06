#!/usr/bin/env bash
# The image's entrypoint: starts color_relay and nvblox_node, and stops both when either stops or on SIGTERM.
#
# Its arguments go to both nodes: the alternative's command (the topic remaps for nvblox's camera_0) and the
# `--ros-args --params-file` sheppy appends. A parameter one node does not declare is ignored by it, so the
# one params file serves both. nvblox_node reads nvblox_examples_bringup's nvblox_base.yaml, then RAMMP's
# config/nvblox.yaml, then those arguments: the alternative's params: win.
# No `set -u`: ROS's setup scripts read unset variables.
set -o pipefail
# shellcheck disable=SC1091
source /opt/ros/humble/setup.bash
# shellcheck disable=SC1091
source /module_ws/install/setup.bash

BASE=/opt/ros/humble/share/nvblox_examples_bringup/config/nvblox/nvblox_base.yaml
OURS=/module_ws/install/rammp_nvblox/share/rammp_nvblox/config/nvblox.yaml

/module_ws/install/rammp_nvblox/lib/rammp_nvblox/color_relay "$@" &
RELAY=$!
/opt/ros/humble/lib/nvblox_ros/nvblox_node --ros-args --params-file "$BASE" --params-file "$OURS" "$@" &
NODE=$!

# SIGTERM, not SIGINT: background jobs start with SIGINT ignored, so a relay still starting up (before rclpy
# installs its handlers) would never see an INT, and the wait below would hang. Both nodes shut down cleanly
# on TERM once ROS is up, and die of it before.
stop() {
  kill -TERM "$RELAY" "$NODE" 2>/dev/null
  wait "$RELAY" "$NODE"
}
trap 'stop; exit 0' TERM INT
# Either one ending (a crash, say) takes the container down, so sheppy sees it and can restart it.
wait -n "$RELAY" "$NODE"
CODE=$?
stop
exit "$CODE"
