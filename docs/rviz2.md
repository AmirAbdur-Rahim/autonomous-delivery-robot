# RViz2 validation

**30 December 2026 · ROS 2 Humble · SLAM Toolbox · synthetic room**

The test checks the path from laser scans and known poses to an occupancy grid and an RViz2 display. The input is a 4 × 3 m room with two obstacles. It uses the scanner offset in the team’s original robot model.

## Occupancy grid and laser returns

![RViz2 showing an occupancy grid with orange synthetic scan returns on the visible walls and two obstacles](images/testing/scan-view.png)

The orange points are the latest scan. The black cells mark occupied space in the accumulated map. White cells are free. The grey-green regions behind the two obstacles show where the scanner had limited visibility. The rectangular grid also contains unknown cells outside the rotated room.

| Measurement | Recorded result |
| --- | ---: |
| Scan rays per revolution | 720 |
| Scripted pose steps | 11 |
| Grid width × height | 89 × 70 cells |
| Grid resolution | 0.05 m per cell |
| Free / occupied / unknown cells | 3,925 / 303 / 2,002 |
| Wall segments meeting the test criterion | 4 of 4 |

The [machine-readable summary](images/testing/map.json) contains the exact grid counts for this run. Each wall passed if its central 0.50 m segment had at least three occupied cell centres within 0.10 m of the expected wall. This is a geometry check. It cannot establish localization accuracy, trajectory drift or physical delivery performance.

### Why the room angle matters

The axis-aligned run returned an 80 × 60 grid with occupied cells near two of the four wall centres. The other two wall checks failed. Rotating the room 10° moved the wall centres away from the outermost grid cells. At the same resolution and tolerance, the rotated case passed all four checks, even with the stricter three-cell requirement. Grid boundary handling is one possible explanation. The comparison alone does not isolate the cause.

## Robot model

![RViz2 showing the four wheels and off-centre laser scanner with the base footprint as the fixed frame](images/testing/model-view.png)

The test resolved all six child frames at zero joint angles. The scanner centre was 0.170 m above the floor, including the 0.045 m base offset. The capture uses the 2025 model. The [public URDF](../ros2/gadr_description/urdf/rover.urdf) uses the same link positions and sizes, with the wheel cylinders rotated by exactly π/2 instead of the rounded 1.57 radians. It contains no simulated motor physics.

## Reproduction

The [test instructions](../tests/rviz/README.md) describe the geometry, commands and acceptance criteria. The [workflow](../.github/workflows/checks.yml) launches RViz2 on a virtual X display using software OpenGL. Timings can affect which scans SLAM Toolbox accepts, so the cell counts may vary between runs.

The renderer logged a shader sampler conflict when loading the occupancy grid. The capture shows the grid and scan overlay with an OK global status. The separate occupancy checks read the grid from ROS directly, independently of the renderer.

[Lab tests](testing.md) · [Project overview](../README.md)
