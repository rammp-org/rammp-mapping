# rammp-mapping

Mapping for RAMMP: images that build a 3D map of what the chair has seen, run by
[sheppy](https://github.com/rammp-org/sheppy) from
[rammp-deployments](https://github.com/rammp-org/rammp-deployments).

| Image                                    | What it does                                                                                                                               | Fragment                        |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------- |
| `ghcr.io/rammp-org/rammp-mapping/nvblox` | [nvblox](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_nvblox) (Isaac ROS 3.2) on the scene camera: a TSDF map, its mesh and an ESDF slice | `rammp-alternative.nvblox.yaml` |

## nvblox

nvblox integrates the scene camera's depth, with its pose from TF, into a TSDF on the GPU. It publishes:

- `/nvblox_node/mesh` (`nvblox_msgs/msg/Mesh`): the surface, as the blocks that changed since the last
  message. [rammp-UI-bridge](https://github.com/rammp-org/rammp-UI-bridge)'s `map_stream_node` keeps the
  whole map and sends it to the UI, which draws it around the chair.
- `/nvblox_node/static_esdf_pointcloud` and `/nvblox_node/static_map_slice`: a 2D distance field, for
  planners.

The image adds three things to Isaac ROS's packages:

- **`color_relay`**. RAMMP's cameras publish colour as `bgr8`, and nvblox reads only `rgb8`. Without the
  relay, the mesh has no colour. It republishes `/scene_camera/color/image_raw` as
  `/scene_camera/color/image_rgb`, and passes any other encoding through unchanged.
- **`config/nvblox.yaml`**, RAMMP's settings over nvblox's `nvblox_base.yaml`:
  - 5 cm voxels;
  - no lidar;
  - **TSDF decay off**. nvblox's default (5 Hz) forgets everything out of view within about 15 s, so the
    map only ever showed what the camera saw at that moment. With decay off, the map keeps what the chair
    has seen, and a moved object is corrected when the camera looks at it again. This is to be tuned on
    more bags.
- **`run_nvblox`**, the entrypoint. It starts the relay and `nvblox_node`, hands both of them the
  command's remaps and sheppy's params file, and stops both on `SIGTERM`.

Measured on the Orin, with the 5 Dec kitchen bag at 5 cm and decay off:

| Process       | CPU                 | Memory     |
| ------------- | ------------------- | ---------- |
| `nvblox_node` | about 30% of a core | 0.6–0.8 GB |
| `color_relay` | 20–25% of a core    |            |

The UI's GPU load didn't change measurably next to it. nvblox runs at 2 cm on the Orin too, once decay is
off.

### Running it

```bash
make nvblox      # or: docker build -f nvblox/Dockerfile -t ghcr.io/rammp-org/rammp-mapping/nvblox:dev .
docker run --rm --runtime nvidia --network host --ipc host -v /opt/nvidia/vpi3:/opt/nvidia/vpi3:ro \
  ghcr.io/rammp-org/rammp-mapping/nvblox:dev --ros-args \
  -r /camera_0/depth/image:=/scene_camera/depth/image_rect_raw \
  -r /camera_0/depth/camera_info:=/scene_camera/depth/camera_info \
  -r /camera_0/color/image:=/scene_camera/color/image_rgb \
  -r /camera_0/color/camera_info:=/scene_camera/color/camera_info
```

- **VPI** is a JetPack library that `nvblox_node` links to, so the host's `/opt/nvidia/vpi3` is mounted
  in. The image doesn't carry it.
- **The scene camera** must publish depth registered to colour.
- **TF** must give the camera's pose in `global_frame` (`odom`).

The alternative's `params:` (in `rammp-alternative.nvblox.yaml`) list what a deployment usually changes.
Any other `nvblox_node` parameter can be added there.

**The mesh message must match.** `map_stream_node` reads `nvblox_msgs/msg/Mesh` from its raw bytes, so
the image pins nvblox to 3.2.5. That is the release rammp-UI-bridge builds `nvblox_msgs` from. Move both
together.

## Development

```bash
make test        # unit tests (no ROS needed)
make check       # validate the fragments
```

Branches, pre-commit and the PR flow are in [CONTRIBUTING.md](CONTRIBUTING.md).
