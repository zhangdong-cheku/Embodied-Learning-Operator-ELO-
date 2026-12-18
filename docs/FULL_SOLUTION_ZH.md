# 具身学习操控器（ELO） — 完整项目全套实施方案（从零复刻到联调验收）

[English Full Solution](./FULL_SOLUTION_EN.md) | [中文系统说明](./SYSTEM_SPEC_ZH.md) | [设计优化指南](./DESIGN_OPTIMIZATION.md) | [机读 BOM.csv](../bom/BOM.csv)

---

## 阶段一：物料采购与预算清单

- **整套预估预算**：约 ¥100 ~ ¥130（极低成本主手遥操作套件）
- **可导入采购软件的机读清单**：[`../bom/BOM.csv`](../bom/BOM.csv)

| 类别 | 器件名称 | 规格型号 | 数量 | 参考单价 | 备注 |
|---|---|---|---:|---:|---|
| 主控 | ESP32-S3 开发板 | 支持 2.4GHz Wi-Fi | 1 | ¥28 | SDA=18, SCL=17 |
| 扩展板 | TCA9548A I2C 多路复用器 | 8 通道 I2C 0x70 | 1 | ¥8 | 隔离 4 路同地址 AS5600 |
| 传感 | AS5600 磁编码器模块 | 含 6x2.5mm 径向磁铁 | 4 | ¥6.0 | 12-bit 绝对角度 |
| 结构 | 主手 3D 打印结构 + 磁铁帽 | PLA+ 约 0.3 kg | 1套 | ¥25 | 含 cad_parametric/ |
| 线材 | SH1.0 / 杜邦双绞线 + 尼龙阻尼垫片 | M3 紧固件套装 | 1套 | ¥15 | 关节装配与连线 |

---

## 阶段二：3D 打印、机加工与参数化定制

1. **原始 CAD 加工**：使用仓库现有 SolidWorks / `.STEP` / `.STL` / `.3MF` 文件切片或委托机加工。
2. **参数化增强件**：在 **[AISCAD](https://github.com/zhangdong-cheku/AISCAD)** 或 OpenSCAD 中打开 [`../cad_parametric/as5600_magnet_holder_and_base.scad`](../cad_parametric/as5600_magnet_holder_and_base.scad)，按实测打印机公差微调并导出 `.STL` 打印。
3. **推荐打印工艺**：`PLA+ | 0.4 mm 喷嘴 | 层高 0.16 mm | 磁铁套建议 100% 填充（提高同心刚度）`

---

## 阶段三：机械装配与润滑动调

1. 核对全部轴承、热熔铜螺母、销轴与紧固件数量，先用烙铁（`240°C~260°C`）垂直压入所有热熔螺母并冷却定型。
2. 涉及舵机类关节，**严禁在未上电归中前紧固摇臂**；涉及摆线/齿轮类关节，合盖前务必在齿面和滚子处均匀涂抹低黏度润滑脂（虎头 0#）。
3. 机械总装完成后先手动盘动各自由度，确认全程顺滑无干涉后再接入电机动力。

---

## 阶段四：电气接线与分级上电检查

- **电控方案**：ESP32-S3（`SDA=GPIO18`, `SCL=GPIO17`, I2C `400 kHz`）→ TCA9548A 多路复用器（`0x70`, CH `0~3`）→ 4× `AS5600`（`0x36`/`0x48`）；USB-C `5V` 供电（总功耗 < `1.5W`），Wi-Fi `WIFI_PS_NONE` 关闭休眠实现 `100 Hz` 低抖动广播。
- **分级上电准则**：
  1. 断电状态下使用万用表蜂鸣档确认主电源正负极无短路。
  2. 先仅给主控板 USB 供电，烧录固件并确认串口/传感器读数正常。
  3. 再接入经限流设置的动力电源，空载低速验证每个执行器旋转方向与软限位。

---

## 阶段五：固件烧录、Python SDK 部署与自动化测试

1. 按仓库主 [README.md](../README.md) 及子目录固件说明烧录对应下位机程序（所有 Wi-Fi 凭据与设备 ID 已脱敏为占位符，请按实际环境填写）。
2. 安装 Python 依赖并执行离线回归单元测试：
   ```bash
   python -m pytest -v tests/test_elo_protocol.py
   ```
3. 核心 SDK 入口：[`../程序/demo_teleoperation/elo_protocol.py`](../程序/demo_teleoperation/elo_protocol.py)

---

## 阶段六：整机联调验收清单（Acceptance Checklist）

- [ ] ESP32-S3 串口 `115200 bps` 持续以约 `100 Hz` 打印 `joint1..4` 平稳角度，手转 90° 读数误差 < `2°`。
- [ ] 运行 `python simulate/feedback_live_test1.py` 打开 PyBullet 窗口，掰动主手实时低延迟同步驱动 URDF 机械臂。
- [ ] 运行 `pytest tests/test_elo_protocol.py` 全部通过（3/3）。

---

## 阶段七：开源平台维护与同步发布

完成二次开发或硬件改版后，可参考工作区根目录的 `OPEN_SOURCE_PUBLISH_GUIDE.md` 或使用标准 Git 工作流同步至 GitHub / Gitee / GitCode（务必确保不提交 `~$*` 锁文件、`__pycache__` 及个人 Wi-Fi 密码）。
