import socket
import struct

PORT = 40001
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", PORT))
print(f"Listening on UDP port {PORT} ...")

while True:
    data, addr = sock.recvfrom(1024)
    if len(data) < 6:
        continue
    # header: 0xAA 0x55, type=0x03, dtype=0x01, count, dev_id
    if data[0] != 0xAA or data[1] != 0x55 or data[2] != 0x03 or data[3] != 0x01:
        continue
    count = data[4]
    dev_id = data[5]
    if len(data) != 6 + count * 2:
        continue
    angles = []
    for i in range(count):
        # big-endian int16
        raw = struct.unpack(">h", data[6 + i*2: 8 + i*2])[0]
        angle_deg = raw / 10.0
        angles.append(angle_deg)
    print(f"from {addr}, dev={dev_id}, angles(deg)={angles}")