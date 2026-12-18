import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "程序" / "demo_teleoperation"))
from elo_protocol import JointAngleFilter, decode_udp_angles, encode_udp_angles


def test_udp_frame_roundtrip():
    pkt = encode_udp_angles([12.3, -45.6, 0.0, 89.9], device_id=2)
    dev_id, angles = decode_udp_angles(pkt)
    assert dev_id == 2
    assert angles == [12.3, -45.6, 0.0, 89.9]


def test_invalid_header_raises():
    with pytest.raises(ValueError):
        decode_udp_angles(b"\x00\x00\x00\x00\x01\x01\x00\x00")


def test_angle_filter_deadband_and_smoothing():
    flt = JointAngleFilter(alpha=0.5, deadband_deg=0.5)
    assert flt.update([10.0, 20.0]) == [10.0, 20.0]
    assert flt.update([10.2, 20.1]) == [10.0, 20.0]
    assert flt.update([20.0, 20.0]) == [15.0, 20.0]
