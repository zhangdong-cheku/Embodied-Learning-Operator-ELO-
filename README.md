<div align="center">

# Embodied Learning Operator (ELO)

**开源具身学习操控器与机械臂遥操作仿真系统**  
ESP32-S3 + TCA9548A + 4 路 AS5600 磁编码器 · 100 Hz Wi-Fi UDP 低延迟广播 · PyBullet 实时 URDF 双向同步映射

[![License: MIT](https://img.shields.io/badge/License-MIT-f59f00.svg)](./LICENSE)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32--S3%20%2B%20TCA9548A%20%2B%204x%20AS5600-2563eb.svg)](#系统架构与通信协议)
[![Simulation](https://img.shields.io/badge/Simulation-PyBullet%20%7C%20ROS%20URDF-0f766e.svg)](#目录结构)
[![Ecosystem](https://img.shields.io/badge/MOOC2.AI-张工的车库-7c3aed.svg)](https://mooc2.ai)

**简体中文** | [English](./README_EN.md)

</div>

---

<p align="center">
  <img src="./pictures/操控机.jpg" alt="具身学习操控器 ELO 硬件实物" width="680"/>
</p>

## 项目简介

**Embodied_Learning_Operator（ELO，具身学习操控器）** 是由 **墨刻具身工场 · 张工的车库 · [MOOC2.AI](https://mooc2.ai)** 开源的低成本机械臂主从遥操作与具身智能数据采集系统（基于 **MIT 协议** 开源）。

系统以 **ESP32-S3 + TCA9548A I2C 多路复用器 + 4 路 AS5600 12 位磁编码器** 实时采集主手关节相对转角（100 Hz），通过低延迟 **Wi-Fi UDP 广播（端口 `40001`）** 将关节角实时映射至 **PyBullet 三维 URDF 机械臂仿真环境**（`assembled_arm.urdf`），并支持鼠标拖拽、键盘微调与从仿真空间向真实机械臂（如 [`6-DOF_Articulated_Robot_ArmV1`](https://github.com/zhangdong-cheku/6-DOF_Articulated_Robot_ArmV1)）的反向指令映射，适用于模仿学习（Imitation Learning）轨迹示范采集与低成本遥操作验证。

<p align="center">
  <img src="./pictures/操控机.gif" alt="具身学习操控器与 PyBullet 三维仿真同步演示" width="680"/>
</p>

---

<!-- AISCAD_SECTION_START -->
## ⚡ AISCAD 参数化 CAD (`.scadz`) 与物理运动仿真 (v1.3.0)

> **专用打开与物理仿真软件**：本仓库所有参数化 CAD 资产及整机多体运动机构均已提供原生 **`.scadz`** 工程包，需使用 **[AISCAD (v0.2.1+)](https://github.com/zhangdong-cheku/AISCAD)** 打开、调参拆解并运行刚体物理仿真（已通过 Manifold 几何编译与 `Rapier3D` `19` 刚体节点动态仿真测试）。

<p align="center">
  <img src="./aiscad/elo_teleop_twin_aiscad_sim.gif" alt="Embodied_Learning_Operator AISCAD 物理运动仿真动画" width="680"/>
</p>

| `.scadz` 资产路径 | 类型 | 打开与测试说明 |
|---|---|---|
| **[`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz)** | **⚡ 多部件物理运动仿真总装包** (`assembly` + `sim.rigid`) | 用 **[AISCAD](https://github.com/zhangdong-cheku/AISCAD)** 打开后点击右侧 **「▶ 启动物理仿真」** 即可复现上方 GIF 运动（详细说明见 [`aiscad/README.md`](./aiscad/README.md)） |
| [`aiscad/as5600_magnet_holder_and_base.scadz`](./aiscad/as5600_magnet_holder_and_base.scadz) | 参数化零件/套件 `.scadz`（内置 `preview.stl`） | AISCAD 打开调参并一键导出 STL 3D 打印 |
| [`aiscad/elo_leader_arm_4dof.scadz`](./aiscad/elo_leader_arm_4dof.scadz) | 参数化零件/套件 `.scadz`（内置 `preview.stl`） | AISCAD 打开调参并一键导出 STL 3D 打印 |
| [`cad_parametric/as5600_magnet_holder_and_base.scadz`](./cad_parametric/as5600_magnet_holder_and_base.scadz) | 参数化零件/套件 `.scadz`（内置 `preview.stl`） | AISCAD 打开调参并一键导出 STL 3D 打印 |
| [`cad_parametric/elo_leader_arm_4dof.scadz`](./cad_parametric/elo_leader_arm_4dof.scadz) | 参数化零件/套件 `.scadz`（内置 `preview.stl`） | AISCAD 打开调参并一键导出 STL 3D 打印 |

### v1.3.0 工程升级要点
- 发布可 3D 打印复刻的 4-DOF 桌面无源 AS5600 主手结构套件 [`cad_parametric/elo_leader_arm_4dof.scad`](./cad_parametric/elo_leader_arm_4dof.scad) 及 [`cad_parametric/stl/elo_leader_arm_4dof_kit.stl`](./cad_parametric/stl/elo_leader_arm_4dof_kit.stl)。
- 统一 4 路主手 → 5 轴从臂映射策略（支持键盘 `Q/E/R` 实时微调第 5 轴腕部俯仰或自动接入第 5 路编码器），清理遗留 `Current_Sense` 死路径与 334 KB `export.log`。
- 新增关节零偏/方向标定与 **LeRobot v2** 示范数据集导出工具 [`程序/demo_teleoperation/calibration_and_recorder.py`](./程序/demo_teleoperation/calibration_and_recorder.py) 及 `AS5600read.ino` 编译 CI。

---
<!-- AISCAD_SECTION_END -->

## 系统架构与通信协议

```mermaid
flowchart LR
    ENC["4 × AS5600 磁编码器<br/>TCA9548A (I2C 0x70)<br/>SDA=18 / SCL=17"] -->|100 Hz 采样| ESP["ESP32-S3<br/>AS5600read.ino"]
    ESP -->|"Wi-Fi UDP Broadcast :40001<br/>Frame: 0xAA 0x55 0x03 0x01"| SIM["PC 上位机<br/>feedback_live_test1.py<br/>PyBullet + assembled_arm.urdf"]
    SIM -->|双向角度指令 / 轨迹数据| ARM["真实机械臂<br/>6-DOF_Articulated_Robot_ArmV1"]
```

- **I2C 接线（ESP32-S3）**：`MY_SDA = GPIO 18`，`MY_SCL = GPIO 17`；TCA9548A 地址 `0x70`，通道 `0~3` 各接 1 片 AS5600 磁编码器；上电自动记录初始零位基准 `base_rad[0..3]`。
- **UDP 数据帧**：端口 `40001`，帧头 `0xAA 0x55 0x03 0x01`，以 10 ms 周期（100 Hz）发送 4 路关节相对角度，低延迟同步驱动 PyBullet 仿真机械臂。

---

## 目录结构

> *v1.1.0 更新*：原 `demo_teleoperation.7z` 压缩包已完整解压至仓库目录，便于直接在 GitHub 在线浏览源码、URDF 与 STL 网格，并清理了固件中硬编码的本地 Wi-Fi 密码。

```text
Embodied_Learning_Operator/
├── 程序/
│   └── demo_teleoperation/
│       ├── AS5600read/
│       │   ├── AS5600read.ino          # ESP32-S3 + TCA9548A + 4× AS5600 UDP 广播固件
│       │   ├── AS5600.h / .cpp         # AS5600 角度读取与累计驱动
│       │   ├── WiFi_Handler.h / .cpp   # Wi-Fi STA/AP 连接与 UDP 组包发送
│       │   ├── lowpass_filter.h / .cpp # 一阶低通滤波
│       │   ├── WIFI_trans.py           # PC 端 UDP 数据接收调试脚本
│       │   ├── save_as5600_data.py     # 关节轨迹录制保存为 CSV 工具
│       │   └── as5600_data.csv         # 实测采样示例数据
│       ├── simulate/
│       │   ├── feedback_live_test1.py  # PyBullet 实时 UDP 遥操作仿真主程序
│       │   └── assembled_arm/          # 完整 ROS URDF 描述包（urdf/ + 6 件 STL 网格 + launch/）
│       ├── 使用文档/
│       │   └── 使用说明.docx           # 图文版烧录与运行说明
│       └── requirements.txt            # Python 依赖（pybullet / numpy / pyserial）
├── pictures/                           # 实物照片与实时遥操作 GIF
├── QQ群/                               # 开源社区交流群二维码
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE                             # MIT 开源许可证
```

---

## 快速开始

### 1. 硬件准备与 ESP32-S3 固件烧录
1. 准备 **ESP32-S3 开发板 + TCA9548A I2C 扩展板 + 4 × AS5600 磁编码器**，按 `SDA = GPIO 18`、`SCL = GPIO 17` 接线。
2. 用 Arduino IDE 打开 [`程序/demo_teleoperation/AS5600read/AS5600read.ino`](./程序/demo_teleoperation/AS5600read/AS5600read.ino)。
3. 将代码中的 Wi-Fi 占位符替换为你的电脑热点或 2.4GHz 局域网 Wi-Fi：
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
4. 编译并上传至 ESP32-S3，在串口监视器（`115200 bps`）确认连接成功并持续打印 `joint1..4` 实时角度。

### 2. 启动 PyBullet 实时遥操作仿真
```bash
cd 程序/demo_teleoperation
pip install -r requirements.txt
cd simulate
python feedback_live_test1.py
```
确保 PC 与 ESP32-S3 处于同一局域网并放行 UDP `40001` 端口，掰动主手操控器即可在 PyBullet 窗口中看到机械臂低延迟同步运动。

---

## 完整项目全套方案与工程文档

本项目已配备 **代码优化、参数化设计优化（兼容 AISCAD）、中英文系统规格说明书、全套复刻方案与自动化单元测试**：

| 交付模块 | 路径 | 说明 |
|---|---|---|
| **中文系统技术说明** | [`docs/SYSTEM_SPEC_ZH.md`](./docs/SYSTEM_SPEC_ZH.md) | 总体架构、机械/电气供电规范、通信协议帧格式与故障排查 |
| **English System Spec** | [`docs/SYSTEM_SPEC_EN.md`](./docs/SYSTEM_SPEC_EN.md) | Full English architecture, power budget, protocol & safety spec |
| **完整项目全套方案** | [`docs/FULL_SOLUTION_ZH.md`](./docs/FULL_SOLUTION_ZH.md) / [English](./docs/FULL_SOLUTION_EN.md) | 采购预算、打印工艺、分步装配、分级上电与整机验收清单 |
| **设计与代码优化报告** | [`docs/DESIGN_OPTIMIZATION.md`](./docs/DESIGN_OPTIMIZATION.md) | 公差补偿、DFM、散热配电与固件/软件优化详解 |
| **参数化 CAD 模型** | [`cad_parametric/as5600_magnet_holder_and_base.scad`](./cad_parametric/as5600_magnet_holder_and_base.scad) | 可在 [AISCAD](https://github.com/zhangdong-cheku/AISCAD) 中直接调参仿真与导出 STL |
| **机读物料清单** | [`bom/BOM.csv`](./bom/BOM.csv) | UTF-8 BOM 格式，Excel 直接打开无乱码 |
| **Python SDK 与单测** | [`程序/demo_teleoperation/elo_protocol.py`](./程序/demo_teleoperation/elo_protocol.py) · [`tests/test_elo_protocol.py`](./tests/test_elo_protocol.py) | 运行 `pytest -v tests/test_elo_protocol.py` 一键验收 |

---

## MOOC2.AI · 墨刻具身工场开源生态

| 类别 | 开源仓库 | 简介 |
|---|---|---|
| 参数化 CAD & 仿真 | [AISCAD](https://github.com/zhangdong-cheku/AISCAD) | 开源参数化 3D CAD、`.scadz` 多零件拆装、MuJoCo/Rapier 物理仿真、FEM 与离线 AI 建模工作台 |
| 感知与遥操作 | **[Embodied_Learning_Operator](https://github.com/zhangdong-cheku/Embodied_Learning_Operator)** | **本项目**：4 路 AS5600 具身学习操控器（ESP32-S3 UDP + PyBullet URDF 遥操作） |
| 感知与遥操作 | [Robotic-Arm-Teleoperation-System](https://github.com/zhangdong-cheku/Robotic-Arm-Teleoperation-System) | 机械臂远程遥操作系统架构与接口规划 |
| 感知与遥操作 | [Embodied_Perception_Head](https://github.com/zhangdong-cheku/Embodied_Perception_Head) | 仿生多舵机具身感知头 |
| 感知与遥操作 | [Hand-Vision-Perception-System](https://github.com/zhangdong-cheku/Hand-Vision-Perception-System) | 手部视觉姿态感知系统 |
| 机械臂与关节 | [6-DOF_Articulated_Robot_ArmV1](https://github.com/zhangdong-cheku/6-DOF_Articulated_Robot_ArmV1) | 六自由度关节式机械臂（推荐配套受控机械臂） |
| 机械臂与关节 | [3D-Printed-Cycloidal-Drive-V1](https://github.com/zhangdong-cheku/3D-Printed-Cycloidal-Drive-V1) | 70.115:1 行星摆线复合减速机 |
| 机械臂与关节 | [3D-Printed-Cycloidal-Drive-V2](https://github.com/zhangdong-cheku/3D-Printed-Cycloidal-Drive-V2) | 225:1 双摆线关节执行器 |
| 机械臂与关节 | [MOOC2_ROBOT](https://github.com/zhangdong-cheku/MOOC2_ROBOT) | 木克兔桌面具身机械臂 |
| 末端执行器 | [Multi-Finger-Dexterous-Manipulator](https://github.com/zhangdong-cheku/Multi-Finger-Dexterous-Manipulator) | 10 舵机五指灵巧操作手 |
| 末端执行器 | [Rotary_Gripper_EE](https://github.com/zhangdong-cheku/Rotary_Gripper_EE) | 旋转手腕开合夹爪末端执行器 |
| 移动与整机平台 | [VLS-AGV](https://github.com/zhangdong-cheku/VLS-AGV) | 垂直滑台自主机器人小车 |
| 移动与整机平台 | [Dual-Arm_Wheeled_Robot](https://github.com/zhangdong-cheku/Dual-Arm_Wheeled_Robot) | 双臂轮式具身机器人整机路线图 |

---

## 致谢与社区

感谢项目组成员 **岳国文** 在硬件搭建、ESP32 遥操作通信与 PyBullet 仿真集成中的贡献，感谢 **张冬老师** 在项目方案上的精准指导，也感谢项目组其他成员的通力协作。

<p align="center">
  <img src="./QQ群/QQ群.png" alt="开源社区交流 QQ 群二维码" width="320"/>
</p>

## 开源协议

本项目基于 **[MIT License](./LICENSE)** 开源。详情请参阅 [CONTRIBUTING.md](./CONTRIBUTING.md) 与 [CHANGELOG.md](./CHANGELOG.md)。
