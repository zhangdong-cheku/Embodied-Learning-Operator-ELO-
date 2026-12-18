# 负责机械臂摇操做
#WIFI UDP通讯，延迟较低

import os
import sys
import time
import threading
import re
import numpy as np
import pybullet as p
import pybullet_data
import socket
import struct

try:
    import msvcrt
    HAS_MSVCRT = True
except ImportError:
    HAS_MSVCRT = False

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
PYTOOLS_DIR = os.path.join(REPO_ROOT, "Current_Sense", "python_tools")
if PYTOOLS_DIR not in sys.path:
    sys.path.insert(0, PYTOOLS_DIR)
JOINT_ORDER_IDS = [1, 2, 3, 4, 5]
BLE_SIGN = np.array([1.0, 1.0, 1.0, 1.0, 1.0], dtype=float)
JOINT_SIGN = np.array([-1.0, 1.0, 1.0, -1.0, 1.0], dtype=float)

latest_degs = {}
latest_lock = threading.Lock()
shutdown_evt = threading.Event()
UDP_PORT = 40001
udp_ready = threading.Event()

def udp_worker():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    except Exception:
        pass
    sock.setblocking(False)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 128)
    except Exception:
        pass
    sock.bind(("0.0.0.0", UDP_PORT))
    udp_ready.set()
    try:
        while not shutdown_evt.is_set():
            try:
                data, addr = sock.recvfrom(1024)
            except Exception:
                time.sleep(0.002)
                continue
            if not data or len(data) < 6:
                continue
            if data[0] != 0xAA or data[1] != 0x55 or data[2] != 0x03 or data[3] != 0x01:
                continue
            count = data[4]
            dev_id = data[5]
            if len(data) != 6 + count * 2:
                continue
            angles = []
            for i in range(count):
                raw = struct.unpack(">h", data[6 + i * 2: 8 + i * 2])[0]
                angle_deg = raw / 10.0
                angles.append(angle_deg)
            with latest_lock:
                for i, angle in enumerate(angles):
                    jid = i + 1
                    if 1 <= jid <= 5:
                        latest_degs[jid] = float(angle)
    finally:
        try:
            sock.close()
        except Exception:
            pass

import argparse


def main():
    global UDP_PORT
    parser = argparse.ArgumentParser(description="ELO Wi-Fi UDP -> PyBullet real-time URDF teleoperation")
    parser.add_argument("--port", type=int, default=UDP_PORT, help="UDP listen port (default: 40001)")
    parser.add_argument("--urdf", default=os.path.join(HERE, "assembled_arm", "urdf", "assembled_arm.urdf"), help="Path to robot URDF")
    parser.add_argument("--deadband", type=float, default=0.5, help="Angle update deadband in degrees (default: 0.5)")
    args = parser.parse_args()

    UDP_PORT = args.port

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
    arm_id = p.loadURDF(args.urdf, baseOrientation=p.getQuaternionFromEuler([0.0, np.pi, 0.0]), useFixedBase=1, flags=p.URDF_USE_SELF_COLLISION | p.URDF_USE_SELF_COLLISION_EXCLUDE_PARENT)
    arm_dof = 5
    prev_degs = None
    try:
        while True:
            if HAS_MSVCRT and msvcrt.kbhit():
                ch = msvcrt.getch()
                if ch in (b"\x1b",):
                    break
            with latest_lock:
                fb = [latest_degs.get(i, 0.0) for i in JOINT_ORDER_IDS]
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
