# syntax=docker/dockerfile:1
# nvblox (Isaac ROS 3.2) for RAMMP: a TSDF map of what the scene camera sees, its mesh (/nvblox_node/mesh,
# which rammp-UI-bridge's map_stream_node sends to the UI), and a 2D ESDF slice. Needs the GPU (runtime nvidia).
# Build from the repo root:
#   docker build -f nvblox/Dockerfile -t ghcr.io/rammp-org/rammp-mapping/nvblox:dev .

# rammp-cuda: ROS Humble, Cyclone DDS and CUDA 12.6 for JetPack 6, the same base as rammp-perception's images.
FROM ghcr.io/rammp-org/rammp-cuda:2.4.0-jp6

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# nvblox from Isaac ROS's apt repository, pinned to the release map_stream_node's nvblox_msgs is built from
# (rammp-UI-bridge builds nvblox_msgs from isaac_ros_nvblox v3.2-9; the message must match). nvblox_node also
# needs NVTX, which rammp-cuda leaves out, and VPI, which comes from the host (see the alternative's volumes).
ARG NVBLOX_VERSION=3.2.5-0jammy
ARG BRINGUP_VERSION=3.2.13-0jammy
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl gnupg ca-certificates \
 && curl -fsSL https://isaac.download.nvidia.com/isaac-ros/repos.key | gpg --dearmor -o /usr/share/keyrings/isaac-ros.gpg \
 && echo "deb [signed-by=/usr/share/keyrings/isaac-ros.gpg] https://isaac.download.nvidia.com/isaac-ros/release-3 jammy release-3.0" \
      > /etc/apt/sources.list.d/isaac-ros.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
      "ros-humble-nvblox-ros=${NVBLOX_VERSION}" \
      "ros-humble-nvblox-msgs=${NVBLOX_VERSION}" \
      "ros-humble-nvblox-examples-bringup=${BRINGUP_VERSION}" \
      cuda-nvtx-12-6 \
 && rm -rf /var/lib/apt/lists/*

# VPI is a JetPack library, not in the image: the alternative mounts the host's /opt/nvidia/vpi3.
# (rammp-cuda sets no LD_LIBRARY_PATH of its own.)
ENV LD_LIBRARY_PATH=/opt/nvidia/vpi3/lib/aarch64-linux-gnu:/usr/local/cuda/lib64

COPY nvblox/rammp_nvblox /module_ws/src/rammp_nvblox
WORKDIR /module_ws
RUN . /opt/ros/humble/setup.sh \
 && . /ros2_ws/install/setup.sh \
 && colcon build --event-handlers console_direct- \
 && rm -rf build log

# Build-time checks: nvblox is installed, the relay loads and passes its tests. (nvblox_node itself needs the
# GPU and VPI to start, which a build has neither of.)
RUN . /module_ws/install/setup.sh \
 && test -x /opt/ros/humble/lib/nvblox_ros/nvblox_node \
 && test -f /opt/ros/humble/share/nvblox_examples_bringup/config/nvblox/nvblox_base.yaml \
 && python3 -c "import rammp_nvblox.color_relay, nvblox_msgs.msg; print('nvblox ok')" \
 && python3 -m pip install --no-cache-dir pytest==8.3.3 \
 && python3 -m pytest -q /module_ws/src/rammp_nvblox/test

COPY --chmod=0755 nvblox/run_nvblox.sh /usr/local/bin/run_nvblox
ENTRYPOINT ["/usr/local/bin/run_nvblox"]
