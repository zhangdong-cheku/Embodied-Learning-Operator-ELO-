# Embodied Learning Operator (ELO) — Complete End-to-End Turnkey Project Solution

[中文全套方案](./FULL_SOLUTION_ZH.md) | [English System Spec](./SYSTEM_SPEC_EN.md) | [Design Optimization Guide](./DESIGN_OPTIMIZATION.md) | [Machine-Readable BOM.csv](../bom/BOM.csv)

---

## Phase 1: BOM Sourcing & Budget

- **Estimated Hardware Budget**: 约 ¥100 ~ ¥130（极低成本主手遥操作套件）
- **Machine-Readable BOM**: [`../bom/BOM.csv`](../bom/BOM.csv)

| Category | Component | Specification | Qty | Ref Unit Price (CNY) | Notes |
|---|---|---|---:|---:|---|
| 主控 | ESP32-S3 开发板 | 支持 2.4GHz Wi-Fi | 1 | ¥28 | SDA=18, SCL=17 |
| 扩展板 | TCA9548A I2C 多路复用器 | 8 通道 I2C 0x70 | 1 | ¥8 | 隔离 4 路同地址 AS5600 |
| 传感 | AS5600 磁编码器模块 | 含 6x2.5mm 径向磁铁 | 4 | ¥6.0 | 12-bit 绝对角度 |
| 结构 | 主手 3D 打印结构 + 磁铁帽 | PLA+ 约 0.3 kg | 1套 | ¥25 | 含 cad_parametric/ |
| 线材 | SH1.0 / 杜邦双绞线 + 尼龙阻尼垫片 | M3 紧固件套装 | 1套 | ¥15 | 关节装配与连线 |

---

## Phase 2: 3D Printing, Fabrication & Parametric Tuning

1. Fabricate baseline mechanical parts from the repository's `.SLDPRT` / `.STEP` / `.STL` / `.3MF` files.
2. Open [`../cad_parametric/as5600_magnet_holder_and_base.scad`](../cad_parametric/as5600_magnet_holder_and_base.scad) in **[AISCAD](https://github.com/zhangdong-cheku/AISCAD)** or OpenSCAD to customize clearances/dimensions for your printer and export `.STL`.
3. **Recommended Print Profile**: `PLA+ | 0.4 mm 喷嘴 | 层高 0.16 mm | 磁铁套建议 100% 填充（提高同心刚度）`

---

## Phase 3: Mechanical Assembly & Lubrication

1. Press-fit brass heat-set inserts vertically at `240–260 °C` and allow full cooling before assembly.
2. Center every servo to `90°` under power **before** fastening horns; lubricate all cycloidal/gear meshes with NLGI #0 grease prior to closing housings.
3. Hand-verify full smooth range of motion with zero binding before energizing motors.

---

## Phase 4: Electrical Wiring & Staged Power-Up

- **Electrical Architecture**: ESP32-S3 (`SDA=GPIO18`, `SCL=GPIO17`, `400 kHz`) → TCA9548A (`0x70`, CH `0–3`) → 4× `AS5600`; USB-C `5V` (< `1.5W`); Wi-Fi sleep disabled (`WIFI_PS_NONE`) for low-jitter `100 Hz` UDP.
- **Safe Bring-Up Sequence**:
  1. Continuity-check main power rails for shorts with power off.
  2. Power MCU over USB alone; flash firmware and verify sensor/serial telemetry.
  3. Enable a current-limited DC bench supply on the actuator bus and test each axis at low speed.

---

## Phase 5: Firmware Flashing, SDK & Automated Tests

1. Flash firmware per the main [README_EN.md](../README_EN.md), substituting your local Wi-Fi SSID/password or joint IDs.
2. Run offline automated verification tests:
   ```bash
   python -m pytest -v tests/test_elo_protocol.py
   ```
3. Reference SDK module: [`../程序/demo_teleoperation/elo_protocol.py`](../程序/demo_teleoperation/elo_protocol.py)

---

## Phase 6: Commissioning & Acceptance Checklist

- [ ] ESP32-S3 串口 `115200 bps` 持续以约 `100 Hz` 打印 `joint1..4` 平稳角度，手转 90° 读数误差 < `2°`。
- [ ] 运行 `python simulate/feedback_live_test1.py` 打开 PyBullet 窗口，掰动主手实时低延迟同步驱动 URDF 机械臂。
- [ ] 运行 `pytest tests/test_elo_protocol.py` 全部通过（3/3）。
