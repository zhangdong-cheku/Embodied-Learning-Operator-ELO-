"""ELO Wi-Fi UDP -> PyBullet Real-Time URDF Teleoperation (v1.3.0).

Joint Mapping Policy:
  - Joints 1..4 are driven live at 100 Hz by the 4-channel AS5600 leader arm over Wi-Fi UDP.
  - Joint 5 (wrist pitch) is driven by a 5th UDP channel if present (`count >= 5`), OR interactively
    jogged from the keyboard (`Q` = -2.5 deg, `E` = +2.5 deg, `R` = reset 0 deg, `ESC` = quit),
    initialized via `--j5-deg`.
"""

import argparse
import os
import socket
import struct
import threading
import time

import numpy as np
import pybullet as p
import pybullet_data

try:
    import msvcrt
    HAS_MSVCRT = True
except ImportError:
    HAS_MSVCRT = False

HERE = os.path.dirname(os.path.abspath(__file__))
JOINT_ORDER_IDS = [1, 2, 3, 4, 5]
BLE_SIGN = np.array([1.0, 1.0, 1.0, 1.0, 1.0], dtype=float)
JOINT_SIGN = np.array([-1.0, 1.0, 1.0, -1.0, 1.0], dtype=float)

latest_degs = {}
has_hw_j5 = False
latest_lock = threading.Lock()
shutdown_evt = threading.Event()
UDP_PORT = 40001
udp_ready = threading.Event()


def udp_worker():
    global has_hw_j5
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except OSError:
        pass
    sock.setblocking(False)
    sock.bind(("0.0.0.0", UDP_PORT))
    udp_ready.set()
    try:
        while not shutdown_evt.is_set():
            try:
                data, _addr = sock.recvfrom(1024)
            except OSError:
                time.sleep(0.002)
                continue
            if not data or len(data) < 6:
                continue
            if data[0] != 0xAA or data[1] != 0x55 or data[2] != 0x03 or data[3] != 0x01:
                continue
            count = data[4]
            if len(data) != 6 + count * 2:
                continue
            angles = [struct.unpack(">h", data[6 + i * 2 : 8 + i * 2])[0] / 10.0 for i in range(count)]
            with latest_lock:
                if count >= 5:
                    has_hw_j5 = True
                for i, angle in enumerate(angles[:5]):
                    latest_degs[i + 1] = float(angle)
    finally:
        sock.close()


def main():
    global UDP_PORT
    parser = argparse.ArgumentParser(description="ELO Wi-Fi UDP -> PyBullet real-time URDF teleoperation")
    parser.add_argument("--port", type=int, default=UDP_PORT, help="UDP listen port (default: 40001)")
    parser.add_argument(
        "--urdf",
        default=os.path.join(HERE, "assembled_arm", "urdf", "assembled_arm.urdf"),
        help="Path to robot URDF",
    )
    parser.add_argument("--deadband", type=float, default=0.5, help="Angle update deadband in degrees")
    parser.add_argument("--j5-deg", type=float, default=0.0, help="Initial Joint 5 wrist angle when using 4-ch leader")
    args = parser.parse_args()

    UDP_PORT = args.port
    kb_j5_deg = float(args.j5_deg)

    t = threading.Thread(target=udp_worker, daemon=True)
    t.start()
    udp_ready.wait()

    p.connect(p.GUI)
    p.resetSimulation()
    p.setGravity(0, 0, 0)
    p.setRealTimeSimulation(0)
    p.configureDebugVisualizer(p.COV_ENABLE_SHADOWS, 0)
    p.configureDebugVisualizer(p.COV_ENABLE_GUI, 1)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    arm_id = p.loadURDF(
        args.urdf,
        baseOrientation=p.getQuaternionFromEuler([0.0, np.pi, 0.0]),
        useFixedBase=1,
        flags=p.URDF_USE_SELF_COLLISION | p.URDF_USE_SELF_COLLISION_EXCLUDE_PARENT,
    )
    arm_dof = 5
    prev_degs = None
    try:
        while True:
            if HAS_MSVCRT and msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch == b"\x1b":
                    break
                elif ch in (b"q", b"Q"):
                    kb_j5_deg = max(-110.0, kb_j5_deg - 2.5)
                elif ch in (b"e", b"E"):
                    kb_j5_deg = min(110.0, kb_j5_deg + 2.5)
                elif ch in (b"r", b"R"):
                    kb_j5_deg = 0.0
            with latest_lock:
                fb = [latest_degs.get(i, 0.0) for i in range(1, 5)]
                j5_val = latest_degs.get(5, kb_j5_deg) if has_hw_j5 else kb_j5_deg
                fb.append(j5_val)
            sim_degs = (np.array(fb, dtype=float) / BLE_SIGN).astype(float)
            if prev_degs is None:
                rads = np.deg2rad(sim_degs) * JOINT_SIGN
                for j in range(arm_dof):
                    p.resetJointState(arm_id, j, float(rads[j]))
                prev_degs = sim_degs.copy()
            else:
                diff = np.abs(sim_degs - prev_degs)
                if np.any(diff >= args.deadband):
                    rads = np.deg2rad(sim_degs) * JOINT_SIGN
                    for j in range(arm_dof):
                        if diff[j] >= args.deadband:
                            p.resetJointState(arm_id, j, float(rads[j]))
                            prev_degs[j] = sim_degs[j]
            time.sleep(0.002)
    except KeyboardInterrupt:
        pass
    finally:
        shutdown_evt.set()
        p.disconnect()


if __name__ == "__main__":
    main()
