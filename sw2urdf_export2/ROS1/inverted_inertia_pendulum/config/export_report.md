# SW2URDF Export Report

Status: PASS
Generated: 2026-12-10 01:15:07 +08:00
Plugin version: 1.6
Commit version: a0af2c5a1ea9
Commit hash: a0af2c5a1ea9
Build version: 1.6.0.0
Build time UTC: 2026-09-11T09:18:55Z
Dirty state: false
Robot name: inverted_inertia_pendulum
ROS package: inverted_inertia_pendulum
Selected targets: ROS 1
Unselected target directories: retained and not validated by this export
Export meshes: true
Mesh format: STL
Export parameters: export_meshes=true, mesh_format=STL, inertial_validation_rows=63, mesh_manifest_rows=3, requested_collision_strategies=VisualMesh=3, effective_collision_strategies=VisualMesh=3, collision_urdf_refs=mesh=3, stl_reduction_ratios=0=3, stl_quality_settings=coarse=3
Elapsed: 00:04

## Health Summary

| Check | Status | Detail |
| --- | --- | --- |
| Overall | PASS | failures=0, warnings=0 |
| ROS 1 URDF | PASS | links=3, joints=2, mesh_refs=6, missing_mesh_refs=0, duplicate_links=0, duplicate_joints=0 |
| ROS package completeness | PASS | critical_missing=0, optional_missing=0 |
| ROS package parity | SKIP | critical_mismatches=0, optional_mismatches=0 |
| Inertial validation | PASS | rows=63, failures=0, warnings=0 |
| Mesh manifest paths | PASS | rows=3, missing_visual=0, missing_collision=0 |
| Collision strategy | PASS | fallbacks=0, requested=VisualMesh=3, effective=VisualMesh=3, urdf_refs=mesh=3 |
| STL reduction | PASS | stats_rows=3, high_estimate_errors=0, reduction_warnings=0, ratios=0=3 |

## Export Parameters

| Parameter | Value |
| --- | --- |
| output_root | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ |
| robot_name | inverted_inertia_pendulum |
| ros1_package_name | inverted_inertia_pendulum |
| ros2_package_name | inverted_inertia_pendulum |
| ros1_package_directory | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\ |
| ros2_package_directory | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS2\inverted_inertia_pendulum\ |
| ros1_urdf | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\urdf\inverted_inertia_pendulum.urdf |
| ros2_urdf | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS2\inverted_inertia_pendulum\urdf\inverted_inertia_pendulum.urdf |
| export_meshes | true |
| mesh_format | STL |
| inertial_validation_rows | 63 |
| mesh_manifest_rows | 3 |
| requested_collision_strategies | VisualMesh=3 |
| effective_collision_strategies | VisualMesh=3 |
| collision_urdf_refs | mesh=3 |
| stl_reduction_ratios | 0=3 |
| stl_quality_settings | coarse=3 |

## ROS 1 URDF

- File: C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\urdf\inverted_inertia_pendulum.urdf
- Exists: true
- XML parse: OK
- Root is robot: true
- Robot name: inverted_inertia_pendulum
- Links: 3
- Joints: 2
- Duplicate link names: none
- Duplicate joint names: none
- Mesh references: 6
- Missing mesh references: 0

## Package Files

| Item | Status | Required | Path |
| --- | --- | --- | --- |
| ROS 1 package directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\ |
| ROS 1 CMakeLists.txt | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\CMakeLists.txt |
| ROS 1 package.xml | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\package.xml |
| ROS 1 URDF | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\urdf\inverted_inertia_pendulum.urdf |
| ROS 1 config directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\config\ |
| ROS 1 launch directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\launch\ |
| ROS 1 display.launch | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\launch\display.launch |
| ROS 1 gazebo.launch | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\launch\gazebo.launch |
| ROS 1 meshes directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\meshes\ |
| ROS 1 visual meshes directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\meshes\visual |
| ROS 1 visual mesh files | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\meshes\visual |
| ROS 1 collision meshes directory | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\meshes\collision |
| ROS 1 collision mesh files | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\meshes\collision |
| ROS 1 inertial validation CSV | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\config\inertial_validation.csv |
| ROS 1 mesh manifest CSV | OK | yes | C:\Users\strinkin\Arduino-FOC-reaction-wheel-inverted-pendulum\sw2urdf_export2\ROS1\inverted_inertia_pendulum\config\mesh_manifest.csv |

## ROS Package Parity

- Parity rows: 0
- Parity mismatches: 0

| Category | Relative path | ROS 1 | ROS 2 | Required |
| --- | --- | --- | --- | --- |

## Inertial Validation

- Inertial validation rows: 63
- Failed rows: 0
- Warning rows: 0
- Physical inertia failures: 0
- Magnitude warnings: 0
- Inertia display warnings: 0
- Display blocked by invalid physics: 0
- Display failed after valid physics: 0
- Failed links: none
- Warning links: none
- Magnitude warning links: none
- Display failure links: none
- CSV: config/inertial_validation.csv

### Inertial Link Summary

| Link | Coordinate system | Status | Rows | Numeric | Physical failures | Magnitude warnings | Display warnings | Max abs error | Max relative error | Failed quantities | Warning quantities |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base_link | base_link_coord | PASS | 21 | 10 | 0 | 0 | 0 | 2.36152785694499E-18 | 0% | none | none |
| link1 | Coordinate System1 | PASS | 21 | 10 | 0 | 0 | 0 | 5.83436294068762E-18 | 0% | none | none |
| link2 | Coord2 | PASS | 21 | 10 | 0 | 0 | 0 | 1.0842021724855E-19 | 3.07% | none | none |

## Mesh Manifest

- Mesh manifest rows: 3
- Visual meshes present: 3/3
- Collision meshes present: 3/3
- Visual mesh bytes: 2887402
- Collision mesh bytes: 2887402
- Visual STL triangles: 57743
- Collision STL triangles: 57743
- Original visual STL triangles: 57743
- Original visual STL bytes: 2887402
- Target ratios describe triangles to remove; actual results are measured from exported STL files.
- Average collision mesh byte reduction vs visual: 0%
- Average collision mesh triangle reduction vs visual: 0%
- Requested STL reduction ratios: 0=3
- STL quality settings: coarse=3
- Average actual STL reduction: 0%
- Requested collision strategies: VisualMesh=3
- Effective collision strategies: VisualMesh=3
- Collision URDF refs: mesh=3
- Collision strategy fallbacks: 0
- CSV: config/mesh_manifest.csv

## STL Reduction Details

| Link | Quality | Target removal ratio | Original bytes | Original triangles | Target triangles | Final bytes | Final triangles | Actual reduction | Result | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base_link | coarse | 0 | 1669934 | 33397 | 33397 | 1669934 | 33397 | 0% | unchanged |  |
| link1 | coarse | 0 | 1157684 | 23152 | 23152 | 1157684 | 23152 | 0% | unchanged |  |
| link2 | coarse | 0 | 59784 | 1194 | 1194 | 59784 | 1194 | 0% | unchanged |  |

## Collision Strategies

| Link | Requested | Effective | Geometry | URDF collision ref | Notes | Collision artifact exists | Collision artifact bytes | Collision artifact triangles | Byte reduction vs visual | Triangle reduction vs visual | Collision artifact URI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base_link | VisualMesh | VisualMesh | visual_mesh_copy | package://inverted_inertia_pendulum/meshes/collision/base_link.STL | ok | true | 1669934 | 33397 | 0% | 0% | package://inverted_inertia_pendulum/meshes/collision/base_link.STL |
| link1 | VisualMesh | VisualMesh | visual_mesh_copy | package://inverted_inertia_pendulum/meshes/collision/link1.STL | ok | true | 1157684 | 23152 | 0% | 0% | package://inverted_inertia_pendulum/meshes/collision/link1.STL |
| link2 | VisualMesh | VisualMesh | visual_mesh_copy | package://inverted_inertia_pendulum/meshes/collision/link2.STL | ok | true | 59784 | 1194 | 0% | 0% | package://inverted_inertia_pendulum/meshes/collision/link2.STL |

## Findings

- None

