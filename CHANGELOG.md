# Changelog / 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 风格记录重要变更。

## [v1.1.0] - 2026-12-18

### 整理与升级 / Repository Upgrade & Standardization
- 将原压缩包 `程序/demo_teleoperation.7z` 完整解压为可直接在线浏览的目录结构 `程序/demo_teleoperation/`（含 ESP32-S3 固件、PyBullet 仿真脚本、ROS URDF 与 STL 网格）并移除冗余 `.7z` 归档。
- 移除 `AS5600read.ino` 中硬编码的热点名称与密码并屏蔽串口密码明文输出，修正 I2C 频率注释。
- 新增 `程序/demo_teleoperation/requirements.txt`、中英文双语文档（`README.md` / `README_EN.md`，含 ESP32-S3 + TCA9548A + 4 路 AS5600 → 100Hz UDP → PyBullet URDF 完整架构与实操指南）、`CONTRIBUTING.md`、`CHANGELOG.md`、`.gitignore`、`.gitattributes` 与 `.github/ISSUE_TEMPLATE/`。

## [v1.0.0] - 2025-12 / 2026-01

### 首次开源发布 / Initial Open-Source Release
- 完成 **具身学习操控器 (Embodied Learning Operator, ELO)** 初始版本开源归档与基础文档发布。
