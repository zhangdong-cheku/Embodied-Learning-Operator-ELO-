# Embodied Learning Operator (ELO) — System Technical Specification (English)

[中文系统说明](./SYSTEM_SPEC_ZH.md) | [Complete Turnkey Solution](./FULL_SOLUTION_EN.md) | [Design Optimization Guide](./DESIGN_OPTIMIZATION.md) | [Back to README](../README_EN.md)

---

## 1. System Scope & Architecture

**Embodied Learning Operator (ELO) (`Embodied_Learning_Operator`)** is an open-source robotics module in the **MOOC2.AI · ZhangGong Garage** ecosystem (License: `MIT`).

```mermaid
flowchart TB
    MECH["Mechanical Layer<br/>SolidWorks / STEP / STL / Parametric .scad"] --> ACT["Actuation & Sensing Layer<br/>Motors / Servos / Encoders / Cameras"]
    ACT --> MCU["Embedded Firmware Layer<br/>ESP32 / ESP32-S3 / Mega2560 + Failsafes"]
    MCU <-->|"Serial / BLE / Wi-Fi UDP"| SDK["Host SDK & Testing Layer<br/>程序/demo_teleoperation/elo_protocol.py + pytest Suite"]
    SDK --> ECO["MOOC2.AI Ecosystem<br/>AISCAD Simulation / Teleop / Full-Body Integration"]
```

## 2. Mechanical Subsystem Specification

- **Structure & Kinematics**: Lightweight 4-DOF scaled leader arm paired with full ROS URDF (`assembled_arm.urdf` + 6 STL meshes) and concentric 6×2.5 mm diametric magnets for AS5600 sensing.
- **Parametric CAD Add-on**: [`cad_parametric/as5600_magnet_holder_and_base.scad`](../cad_parametric/as5600_magnet_holder_and_base.scad) (Set of 4 concentric AS5600 diametric-magnet alignment caps holding 1.0 mm air gap)
- **Fabrication Profile**: `PLA+ | 0.4 mm 喷嘴 | 层高 0.16 mm | 磁铁套建议 100% 填充（提高同心刚度）`

## 3. Electrical & Power Subsystem

- **Electronics & Power Budget**: ESP32-S3 (`SDA=GPIO18`, `SCL=GPIO17`, `400 kHz`) → TCA9548A (`0x70`, CH `0–3`) → 4× `AS5600`; USB-C `5V` (< `1.5W`); Wi-Fi sleep disabled (`WIFI_PS_NONE`) for low-jitter `100 Hz` UDP.
- **Grounding & Protection**: Always power high-current actuators from a dedicated DC rail sharing a single-point common GND with the microcontroller. Use a current-limited bench PSU during initial bring-up.

## 4. Communication Protocol & Software Stack

- **Protocol Specification**: Wi-Fi UDP broadcast (port `40001`), big-endian `[0xAA, 0x55, 0x03, 0x01, count, dev_id, int16_be(deg*10)...]` at `100 Hz` (`10 ms` period).
- **Reference Python SDK**: [`程序/demo_teleoperation/elo_protocol.py`](../程序/demo_teleoperation/elo_protocol.py)
- **Automated Test Suite**: [`tests/test_elo_protocol.py`](../tests/test_elo_protocol.py) (`pytest` verified offline)

## 5. Safety Interlocks & Troubleshooting

| Symptom | Likely Cause | Corrective Action |
|---|---|---|
| MCU resets during motion | Power rail brownout or missing common GND | Use dedicated high-current PSU + bulk low-ESR capacitor on power bus |
| Mechanical binding or backlash | Printer tolerance shrinkage or missing grease | Tune clearance in `.scad` per [DESIGN_OPTIMIZATION.md](./DESIGN_OPTIMIZATION.md) and apply NLGI #0 grease |
| Serial / BLE / UDP timeout | Baud/subnet mismatch or missing 2.4GHz Wi-Fi | Verify `115200 bps` / 2.4GHz SSID; firmware & SDK include disconnect failsafes & soft limits |
