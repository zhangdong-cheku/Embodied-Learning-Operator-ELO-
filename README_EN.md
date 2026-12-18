<div align="center">

# Embodied Learning Operator (ELO)

**Open-Source Leader-Arm Teleoperation & PyBullet URDF Simulation System**  
ESP32-S3 + TCA9548A + 4× AS5600 Magnetic Encoders · 100 Hz Low-Latency Wi-Fi UDP · Real-Time PyBullet URDF Mapping

[![License: MIT](https://img.shields.io/badge/License-MIT-f59f00.svg)](./LICENSE)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32--S3%20%2B%20TCA9548A%20%2B%204x%20AS5600-2563eb.svg)](#architecture--protocol)
[![Simulation](https://img.shields.io/badge/Simulation-PyBullet%20%7C%20ROS%20URDF-0f766e.svg)](#repository-structure)
[![Ecosystem](https://img.shields.io/badge/MOOC2.AI-ZhangGong%20Garage-7c3aed.svg)](https://mooc2.ai)

[简体中文](./README.md) | **English**

</div>

---

<p align="center">
  <img src="./pictures/操控机.jpg" alt="Embodied Learning Operator Hardware" width="680"/>
</p>

## Overview

**Embodied_Learning_Operator (ELO)** is a low-cost open-source robotic arm teleoperation and embodied-AI demonstration collector developed by **MOOC2.AI · ZhangGong Garage** under the **MIT License**.

Using an **ESP32-S3**, a **TCA9548A I2C multiplexer**, and **4× AS5600 12-bit magnetic encoders**, ELO samples joint angles at **100 Hz** and broadcasts low-latency **Wi-Fi UDP packets (port `40001`)** to a real-time **PyBullet 3D URDF simulation (`assembled_arm.urdf`)**. It supports physical-to-sim synchronization, mouse/keyboard control, and sim-to-real joint commands for physical arms such as [`6-DOF_Articulated_Robot_ArmV1`](https://github.com/zhangdong-cheku/6-DOF_Articulated_Robot_ArmV1).

<p align="center">
  <img src="./pictures/操控机.gif" alt="ELO Teleoperation with PyBullet Simulation" width="680"/>
</p>

---

<!-- AISCAD_SECTION_START -->
## ⚡ AISCAD High-Precision Parametric CAD (`.scadz`) & Multi-Body Simulation (v1.5.0 · AISCAD v0.3.0+)

> **Required CAD & Simulation Tool**: All parametric CAD assets and multi-body mechanism assemblies in this repository have been refactored to **v1.5.0 high-precision native `.scadz` packages** powered by **[AISCAD (v0.3.0+)](https://github.com/zhangdong-cheku/AISCAD)**. Quantitatively verified at **Modeling Fidelity `99.0%` & Simulation Maturity `93.7%` (Overall `96.3%` ≥ 90%)**.

<p align="center">
  <img src="./aiscad/elo_teleop_twin_aiscad_sim.gif" alt="Embodied_Learning_Operator AISCAD v0.3.0 High-Precision Physics Simulation GIF" width="700"/>
</p>

| Evaluation Metric | v1.5.0 (AISCAD v0.3.0) Verified Score | Architecture & Physics Details |
|---|---|---|
| **Modeling Fidelity** | **`99.0%`** (`27` parts / `28,206` triangles) | 27-part leader-follower teleop bench (left **4-DOF white AS5600 leader arm & stylus**, dual-antenna 100Hz Wi-Fi UDP gateway, right **5-DOF follower arm powered by native AISCAD v0.3.0 coaxial `CYC70`/`CYC52` cycloidal joint modules**) + 1:1 phase-locked LeRobot demonstration timeline |
| **Simulation Maturity** | **`93.7%`** (`Rapier3D`, `29/35` active nodes) | Overall Maturity **`96.3%`** (zero solver stall, 28-frame live-recorded HQ GIF `641.4 KB`) |

| `.scadz` Archive | Type | How to Open & Simulate |
|---|---|---|
| **[`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz)** | **⚡ v1.5.0 High-Fidelity Multi-Body Simulation Assembly** (`AISCAD v0.3.0+`) | Open in **[AISCAD v0.3.0+](https://github.com/zhangdong-cheku/AISCAD)** and click **"▶ Start Physics Simulation"** to reproduce the live dynamics above (see [`aiscad/README.md`](./aiscad/README.md)) |
| [`aiscad/as5600_magnet_holder_and_base.scadz`](./aiscad/as5600_magnet_holder_and_base.scadz) | Parametric Part/Kit `.scadz` (with `preview.stl`) | Open in AISCAD Customizer & export printable STL |
| [`aiscad/elo_leader_arm_4dof.scadz`](./aiscad/elo_leader_arm_4dof.scadz) | Parametric Part/Kit `.scadz` (with `preview.stl`) | Open in AISCAD Customizer & export printable STL |
| [`cad_parametric/as5600_magnet_holder_and_base.scadz`](./cad_parametric/as5600_magnet_holder_and_base.scadz) | Parametric Part/Kit `.scadz` (with `preview.stl`) | Open in AISCAD Customizer & export printable STL |
| [`cad_parametric/elo_leader_arm_4dof.scadz`](./cad_parametric/elo_leader_arm_4dof.scadz) | Parametric Part/Kit `.scadz` (with `preview.stl`) | Open in AISCAD Customizer & export printable STL |

---
<!-- AISCAD_SECTION_END -->

## Architecture & Protocol

```mermaid
flowchart LR
    ENC["4 × AS5600 Encoders<br/>TCA9548A (I2C 0x70)<br/>SDA=18 / SCL=17"] -->|100 Hz| ESP["ESP32-S3<br/>AS5600read.ino"]
    ESP -->|"Wi-Fi UDP :40001<br/>0xAA 0x55 0x03 0x01"| SIM["PC Host<br/>feedback_live_test1.py<br/>PyBullet + URDF"]
    SIM -->|Bidirectional Commands| ARM["Physical Arm<br/>6-DOF_Articulated_Robot_ArmV1"]
```

- **I2C Wiring (ESP32-S3)**: `MY_SDA = GPIO 18`, `MY_SCL = GPIO 17`; TCA9548A at `0x70` multiplexing 4 AS5600 encoders on channels `0–3`; zero-reference angles are captured automatically on startup.
- **UDP Protocol**: Broadcasts 4 relative joint angles at 100 Hz to UDP port `40001` with frame header `0xAA 0x55 0x03 0x01`.

---

## Repository Structure

> *v1.1.0 Upgrade*: Extracted `demo_teleoperation.7z` directly into browseable source/URDF directories and scrubbed hardcoded Wi-Fi credentials.

```text
Embodied_Learning_Operator/
├── 程序/
│   └── demo_teleoperation/
│       ├── AS5600read/
│       │   ├── AS5600read.ino          # ESP32-S3 + TCA9548A + 4× AS5600 UDP firmware
│       │   ├── AS5600.* / WiFi_Handler.* / lowpass_filter.*
│       │   ├── WIFI_trans.py           # UDP receiver test script
│       │   ├── save_as5600_data.py     # Joint trajectory CSV logger
│       │   └── as5600_data.csv         # Sample recorded joint data
│       ├── simulate/
│       │   ├── feedback_live_test1.py  # PyBullet real-time UDP teleoperation script
│       │   └── assembled_arm/          # ROS URDF package (assembled_arm.urdf + 6 STL meshes)
│       ├── 使用文档/使用说明.docx      # Original illustrated Chinese setup guide
│       └── requirements.txt            # pybullet, numpy, pyserial
├── pictures/                           # Hardware photo & animated GIF
├── QQ群/                               # Community QR code
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE                             # MIT License
```

---

## Quick Start

1. **Flash ESP32-S3**: Open [`程序/demo_teleoperation/AS5600read/AS5600read.ino`](./程序/demo_teleoperation/AS5600read/AS5600read.ino) in Arduino IDE, set `ssid` and `password` to your 2.4GHz Wi-Fi / PC hotspot, wire TCA9548A to `SDA=18 / SCL=17`, and upload.
2. **Run PyBullet Simulation**:
   ```bash
   cd 程序/demo_teleoperation
   pip install -r requirements.txt
   cd simulate
   python feedback_live_test1.py
   ```
   Ensure your PC and ESP32-S3 share the same subnet and UDP port `40001` is open through the local firewall.

---

## Complete Engineering Suite & Turnkey Solution

This repository ships with **optimized firmware/code, AISCAD-compatible parametric CAD, bilingual system specs, a turnkey reproduction guide, machine-readable BOM, and automated `pytest` tests**:

| Deliverable | Path | Highlights |
|---|---|---|
| **English System Spec** | [`docs/SYSTEM_SPEC_EN.md`](./docs/SYSTEM_SPEC_EN.md) | Architecture, mechanical/electrical budgets, protocol & troubleshooting |
| **中文系统技术说明** | [`docs/SYSTEM_SPEC_ZH.md`](./docs/SYSTEM_SPEC_ZH.md) | Full Chinese technical specification |
| **Turnkey Full Solution** | [`docs/FULL_SOLUTION_EN.md`](./docs/FULL_SOLUTION_EN.md) / [中文](./docs/FULL_SOLUTION_ZH.md) | Sourcing, slicing profile, assembly, staged power-up & acceptance checks |
| **Design & Code Optimization** | [`docs/DESIGN_OPTIMIZATION.md`](./docs/DESIGN_OPTIMIZATION.md) | Tolerances, DFM, power/EMI design & firmware/SDK upgrades |
| **Parametric CAD (`.scad`)** | [`cad_parametric/as5600_magnet_holder_and_base.scad`](./cad_parametric/as5600_magnet_holder_and_base.scad) | Opens directly in [AISCAD](https://github.com/zhangdong-cheku/AISCAD) for tuning & simulation |
| **Machine-Readable BOM** | [`bom/BOM.csv`](./bom/BOM.csv) | Clean UTF-8 CSV ready for spreadsheets & sourcing |
| **Python SDK & Unit Tests** | [`程序/demo_teleoperation/elo_protocol.py`](./程序/demo_teleoperation/elo_protocol.py) · [`tests/test_elo_protocol.py`](./tests/test_elo_protocol.py) | Run `pytest -v tests/test_elo_protocol.py` |

---

## MOOC2.AI Open-Source Robotics Ecosystem

| Category | Repository | Description |
|---|---|---|
| CAD & Simulation | [AISCAD](https://github.com/zhangdong-cheku/AISCAD) | Parametric 3D CAD, `.scadz` disassembly, MuJoCo/Rapier physics, voxel FEM & offline AI studio |
| Perception & Teleop | **[Embodied_Learning_Operator](https://github.com/zhangdong-cheku/Embodied_Learning_Operator)** | **This repo**: 4-channel AS5600 teleoperation leader arm (ESP32-S3 UDP + PyBullet URDF) |
| Perception & Teleop | [Robotic-Arm-Teleoperation-System](https://github.com/zhangdong-cheku/Robotic-Arm-Teleoperation-System) | Remote robotic arm teleoperation architecture |
| Perception & Teleop | [Embodied_Perception_Head](https://github.com/zhangdong-cheku/Embodied_Perception_Head) | Bionic animatronic head |
| Perception & Teleop | [Hand-Vision-Perception-System](https://github.com/zhangdong-cheku/Hand-Vision-Perception-System) | Visual hand pose perception system |
| Arms & Actuators | [6-DOF_Articulated_Robot_ArmV1](https://github.com/zhangdong-cheku/6-DOF_Articulated_Robot_ArmV1) | 6-DOF articulated robotic arm |
| Arms & Actuators | [3D-Printed-Cycloidal-Drive-V1](https://github.com/zhangdong-cheku/3D-Printed-Cycloidal-Drive-V1) | 70.115:1 planetary-cycloidal reducer |
| Arms & Actuators | [3D-Printed-Cycloidal-Drive-V2](https://github.com/zhangdong-cheku/3D-Printed-Cycloidal-Drive-V2) | 225:1 double-cycloidal actuator |
| Arms & Actuators | [MOOC2_ROBOT](https://github.com/zhangdong-cheku/MOOC2_ROBOT) | MOOC2-ROBOT desktop embodied robotic arm |
| End-Effectors | [Multi-Finger-Dexterous-Manipulator](https://github.com/zhangdong-cheku/Multi-Finger-Dexterous-Manipulator) | 10-servo 5-finger dexterous hand |
| End-Effectors | [Rotary_Gripper_EE](https://github.com/zhangdong-cheku/Rotary_Gripper_EE) | Rotary wrist gripper end-effector |
| Mobile Platforms | [VLS-AGV](https://github.com/zhangdong-cheku/VLS-AGV) | Vertical Linear Stage AGV |
| Mobile Platforms | [Dual-Arm_Wheeled_Robot](https://github.com/zhangdong-cheku/Dual-Arm_Wheeled_Robot) | Dual-arm wheeled humanoid robot roadmap |

---

## Acknowledgments & Community

Thanks to **Guowen Yue (岳国文)** for hardware integration, UDP telemetry, and PyBullet simulation, **Prof. Dong Zhang (张冬)** for technical guidance, and all team contributors.

<p align="center">
  <img src="./QQ群/QQ群.png" alt="Community QQ Group QR Code" width="320"/>
</p>

## License

Released under the **[MIT License](./LICENSE)**. See [CONTRIBUTING.md](./CONTRIBUTING.md) and [CHANGELOG.md](./CHANGELOG.md).
