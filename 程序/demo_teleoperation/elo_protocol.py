"""ELO Wi-Fi UDP binary protocol (0xAA 0x55 0x03 0x01) & EMA angle filter."""

from __future__ import annotations

import struct
from typing import List, Sequence, Tuple

UDP_HEADER = bytes([0xAA, 0x55, 0x03, 0x01])
DEFAULT_UDP_PORT = 40001


def encode_udp_angles(angles_deg: Sequence[float], device_id: int = 1) -> bytes:
    """Encode joint angles (deg, 0.1 deg resolution) matching WiFi_Handler.cpp."""
    if not angles_deg or len(angles_deg) > 16:
        raise ValueError("angles_deg must have 1..16 elements")
    buf = bytearray(UDP_HEADER)
    buf.append(len(angles_deg))
    buf.append(device_id & 0xFF)
    for deg in angles_deg:
        raw = max(-32768, min(32767, int(round(deg * 10.0))))
        buf.extend(struct.pack(">h", raw))
    return bytes(buf)


def decode_udp_angles(packet: bytes) -> Tuple[int, List[float]]:
    """Decode UDP frame received by feedback_live_test1.py."""
    if len(packet) < 6 or packet[:4] != UDP_HEADER:
        raise ValueError("Invalid ELO UDP header")
    count = packet[4]
    dev_id = packet[5]
    if len(packet) != 6 + count * 2:
        raise ValueError(f"Expected {6 + count * 2} bytes, got {len(packet)}")
    angles: List[float] = []
    for i in range(count):
        raw = struct.unpack_from(">h", packet, 6 + i * 2)[0]
        angles.append(raw / 10.0)
    return dev_id, angles


class JointAngleFilter:
    """Exponential moving average + deadband filter to suppress AS5600 jitter."""

    def __init__(self, alpha: float = 0.35, deadband_deg: float = 0.4) -> None:
        if not (0.0 < alpha <= 1.0):
            raise ValueError("alpha must be in (0, 1]")
        self.alpha = alpha
        self.deadband_deg = deadband_deg
        self._state: List[float] | None = None

    def update(self, raw_deg: Sequence[float]) -> List[float]:
        if self._state is None:
            self._state = [float(x) for x in raw_deg]
            return list(self._state)
        out: List[float] = []
        for prev, curr in zip(self._state, raw_deg):
            if abs(curr - prev) < self.deadband_deg:
                nxt = prev
            else:
                nxt = self.alpha * float(curr) + (1.0 - self.alpha) * prev
            out.append(round(nxt, 3))
        self._state = out
        return list(out)
