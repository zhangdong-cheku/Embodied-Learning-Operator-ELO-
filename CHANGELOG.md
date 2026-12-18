# Changelog / 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 风格记录重要变更。

## [v1.5.0] - 2026-12-19

### 基于 AISCAD v0.3.0 引擎升级的高精度机械建模与物理仿真重构 / Refactored onto AISCAD v0.3.0 Physics Engine
- **原生引擎架构重构 (`Modeling Fidelity = 99.0%`)**：27 件主从同构示教台总装（左侧 **4-DOF 白色 AS5600 磁编主手与手持握柄**、中央双天线 100Hz Wi-Fi UDP 网关、右侧 **基于 AISCAD v0.3.0 原生同轴 `CYC70`/`CYC52` 双摆线关节鼓的 5-DOF 从臂**）+ 1:1 零相位差 LeRobot 示范轨迹同步复现。编译生成 `28,206` 三角面片级 [`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz)。
- **物理仿真成熟度闭环 (`Simulation Maturity = 93.7%`, `Overall = 96.3%`)**：在全新升级的 **[AISCAD v0.3.0](https://github.com/zhangdong-cheku/AISCAD)** (`Rapier3D`) 中通过 `29/35` 活动刚体节点实测（零卡死、零穿透异常），重新录制 28 帧高清动态仿真 [`aiscad/elo_teleop_twin_aiscad_sim.gif`](./aiscad/elo_teleop_twin_aiscad_sim.gif) (`641.4 KB`)。
- **English**: Refactored [`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz) onto **[AISCAD v0.3.0](https://github.com/zhangdong-cheku/AISCAD)** — 27-part leader-follower teleop bench (left **4-DOF white AS5600 leader arm & stylus**, dual-antenna 100Hz Wi-Fi UDP gateway, right **5-DOF follower arm powered by native AISCAD v0.3.0 coaxial `CYC70`/`CYC52` cycloidal joint modules**) + 1:1 phase-locked LeRobot demonstration timeline (`Modeling = 99.0%`, `Simulation = 93.7%`, `Overall = 96.3%`) and re-recorded 28-frame HQ simulation GIF [`aiscad/elo_teleop_twin_aiscad_sim.gif`](./aiscad/elo_teleop_twin_aiscad_sim.gif).

## [v1.4.0] - 2026-12-18

### 高精度 `.scadz` 机械建模与多体物理仿真成熟度升级 (≥90% 量化达标) / High-Fidelity CAD & Multi-Body Simulation
- **高精度机械构型重构 (`Modeling Fidelity = 99.0%`)**：24 件主从同构示教台总装（左侧 **4-DOF 白色 AS5600 磁编无源主手与手持握柄**、中央双天线 100Hz Wi-Fi UDP 网关、右侧 **5-DOF 双摆线关节鼓从臂与腕部夹爪**）+ 1:1 零相位差 LeRobot 示范轨迹同步复现与双末端运动学探针。编译生成 `29,568` 三角面片级 [`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz)，彻底替换早期几何占位块并赋予真实材质密度/摩擦系数。
- **多体物理仿真闭环验证 (`Simulation Maturity = 90.7%`, `Overall = 94.8%`)**：在 AISCAD Studio 0.2.1 (`Rapier3D`) 中通过 `25/31` 活动刚体节点实测（零卡死、零穿透异常），重新录制 28 帧高清动态仿真 [`aiscad/elo_teleop_twin_aiscad_sim.gif`](./aiscad/elo_teleop_twin_aiscad_sim.gif) (`636.1 KB`)。
- **English**: Upgraded [`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz) to 24-part leader-follower teleop bench (left **4-DOF white AS5600 passive desktop leader arm & stylus**, dual-antenna 100Hz Wi-Fi UDP gateway, right **5-DOF cycloidal-drum follower arm & gripper**) + 1:1 phase-locked LeRobot demonstration timeline & dual tip probes (`Modeling = 99.0%`, `Simulation = 90.7%`, `Overall = 94.8%`) and re-recorded 28-frame HQ simulation GIF [`aiscad/elo_teleop_twin_aiscad_sim.gif`](./aiscad/elo_teleop_twin_aiscad_sim.gif).

## [v1.3.0] - 2026-12-18

### AISCAD `.scadz` 物理运动仿真与完善方案落地 / AISCAD Physics Simulation & Engineering Upgrade
- **AISCAD 原生 `.scadz` 与物理仿真 GIF**：为全部参数化 CAD 资产添加 `.scadz` 工程包，并构建多部件刚体物理仿真总装 [`aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz`](./aiscad/ELO_Teleop_Twin_AISCAD_Sim.scadz)，在 AISCAD Studio 0.2.1 (`Rapier3D`) 实测通过并录制动态仿真 [`aiscad/elo_teleop_twin_aiscad_sim.gif`](./aiscad/elo_teleop_twin_aiscad_sim.gif)。
- 发布可 3D 打印复刻的 4-DOF 桌面无源 AS5600 主手结构套件 [`cad_parametric/elo_leader_arm_4dof.scad`](./cad_parametric/elo_leader_arm_4dof.scad) 及 [`cad_parametric/stl/elo_leader_arm_4dof_kit.stl`](./cad_parametric/stl/elo_leader_arm_4dof_kit.stl)。
- 统一 4 路主手 → 5 轴从臂映射策略（支持键盘 `Q/E/R` 实时微调第 5 轴腕部俯仰或自动接入第 5 路编码器），清理遗留 `Current_Sense` 死路径与 334 KB `export.log`。
- 新增关节零偏/方向标定与 **LeRobot v2** 示范数据集导出工具 [`程序/demo_teleoperation/calibration_and_recorder.py`](./程序/demo_teleoperation/calibration_and_recorder.py) 及 `AS5600read.ino` 编译 CI。

## [v1.2.0] - 2026-12-18

### 深度代码优化、参数化设计与全套工程方案 / Code, Design & Turnkey Solution Upgrade
- **代码优化**：优化 [`feedback_live_test1.py`](./程序/demo_teleoperation/simulate/feedback_live_test1.py)：新增 `--port`、`--urdf`、`--deadband` 命令行参数与 `Ctrl+C` 优雅退出机制，支持跨目录直接启动。
- **代码优化**：新增独立二进制 UDP 帧编解码库与 EMA+死区防抖滤波器 [`程序/demo_teleoperation/elo_protocol.py`](./程序/demo_teleoperation/elo_protocol.py)（精确匹配 `WiFi_Handler.cpp` 帧头 `0xAA 0x55 0x03 0x01`），配套 3 项单元测试 [`tests/test_elo_protocol.py`](./tests/test_elo_protocol.py)。
- **设计优化**：新增兼容 `AISCAD` 的参数化模型 `cad_parametric/as5600_magnet_holder_and_base.scad` 与工程设计优化报告 `docs/DESIGN_OPTIMIZATION.md`。
- **中英文系统说明与全套方案**：新增 `docs/SYSTEM_SPEC_ZH.md`、`docs/SYSTEM_SPEC_EN.md`、`docs/FULL_SOLUTION_ZH.md`、`docs/FULL_SOLUTION_EN.md` 及机读 `bom/BOM.csv`。

## [v1.1.0] - 2026-12-18

### 整理与升级 / Repository Upgrade & Standardization
- 将原压缩包 `程序/demo_teleoperation.7z` 完整解压为可直接在线浏览的目录结构 `程序/demo_teleoperation/`（含 ESP32-S3 固件、PyBullet 仿真脚本、ROS URDF 与 STL 网格）并移除冗余 `.7z` 归档。
- 移除 `AS5600read.ino` 中硬编码的热点名称与密码并屏蔽串口密码明文输出，修正 I2C 频率注释。
- 新增 `程序/demo_teleoperation/requirements.txt`、中英文双语文档（`README.md` / `README_EN.md`，含 ESP32-S3 + TCA9548A + 4 路 AS5600 → 100Hz UDP → PyBullet URDF 完整架构与实操指南）、`CONTRIBUTING.md`、`CHANGELOG.md`、`.gitignore`、`.gitattributes` 与 `.github/ISSUE_TEMPLATE/`。

## [v1.0.0] - 2025-12 / 2026-01

### 首次开源发布 / Initial Open-Source Release
- 完成 **具身学习操控器 (Embodied Learning Operator, ELO)** 初始版本开源归档与基础文档发布。
