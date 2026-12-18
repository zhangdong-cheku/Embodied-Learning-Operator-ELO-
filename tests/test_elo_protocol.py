import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "程序" / "demo_teleoperation"))
from calibration_and_recorder import DemonstrationRecorder, JointCalibration
from elo_protocol import JointAngleFilter, decode_udp_angles, encode_udp_angles


def test_udp_frame_roundtrip():
    angles = [12.3, -45.6, 90.0, 0.5]
    pkt = encode_udp_angles(angles, device_id=1)
    assert pkt[:4] == bytes([0xAA, 0x55, 0x03, 0x01])
    dev_id, out = decode_udp_angles(pkt)
    assert dev_id == 1
    assert out == angles


def test_negative_and_boundary_encoding():
    pkt = encode_udp_angles([-180.0, 180.0], device_id=2)
    dev_id, out = decode_udp_angles(pkt)
    assert dev_id == 2
    assert math.isclose(out[0], -180.0) and math.isclose(out[1], 180.0)


def test_ema_deadband_filter():
    flt = JointAngleFilter(alpha=0.5, deadband_deg=0.5)
    assert flt.update([10.0, 20.0]) == [10.0, 20.0]
    assert flt.update([10.2, 19.8]) == [10.0, 20.0]
    assert flt.update([14.0, 20.0]) == [12.0, 20.0]


def test_joint_calibration_4_to_5_dof_and_lerobot_export(tmp_path):
    cal = JointCalibration(zero_offsets_deg=[10.0, -5.0, 0.0, 2.0], signs=[-1.0, 1.0, 1.0, -1.0], keyboard_j5_default_deg=15.0)
    cal_file = cal.save(tmp_path / "leader_cal.json")
    loaded = JointCalibration.load(cal_file)
    mapped = loaded.apply([20.0, 15.0, 30.0, 12.0])
    assert mapped == [-10.0, 20.0, 30.0, -10.0, 15.0]
    assert loaded.apply([20.0, 15.0, 30.0, 12.0], j5_override_deg=-25.0)[4] == -25.0

    rec = DemonstrationRecorder(fps=50)
    rec.record_step(0.0, mapped, mapped)
    rec.record_step(0.02, mapped, mapped)
    bundle = rec.export_lerobot_bundle(tmp_path / "lerobot_ds")
    assert (bundle / "meta" / "info.json").exists()
    assert (bundle / "data" / "chunk-000" / "episode_000000.jsonl").exists()
    assert not (REPO_ROOT / "程序" / "demo_teleoperation" / "simulate" / "assembled_arm" / "export.log").exists()
