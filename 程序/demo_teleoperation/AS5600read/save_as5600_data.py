import serial
import csv
from datetime import datetime

# 选择你的 COM 口，例如 COM5，Mac/Linux 为 /dev/ttyUSB0
ser = serial.Serial("COM19", 115200)

filename = "as5600_data.csv"

# 检查文件是否存在，如果不存在则写入表头
try:
    with open(filename, "r") as f:
        pass
except FileNotFoundError:
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "samples[3]", "samples[4]", "samples[5]", "ADC Raw", "I2C_Angle"])

with open(filename, "a", newline="") as f:
    writer = csv.writer(f)

    while True:
        line = ser.readline().decode().strip()
        # 将串口输出内容显示在终端上
        print(line)
        
        try:
            # 解析类似这样的行: "samples[3] = 1234  samples[4] = 1235  samples[5] = 1236  ADC Raw=1235 | I2C_Angle=90.50°"
            if "samples[3]" in line and "ADC Raw=" in line and "I2C_Angle=" in line:
                # 提取 samples[3], samples[4], samples[5] 的值
                parts = line.split()
                sample3 = parts[2]  # samples[3] = XXXX 中的 XXXX
                sample4 = parts[5]  # samples[4] = XXXX 中的 XXXX
                sample5 = parts[8]  # samples[5] = XXXX 中的 XXXX
                
                # 提取 ADC Raw 和 I2C_Angle 值
                adc_part = line[line.find("ADC Raw=")+8:line.find(" |")]
                angle_part = line[line.find("I2C_Angle=")+10:line.find("°")]
                
                # 写入CSV文件，包括时间戳
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([timestamp, sample3, sample4, sample5, adc_part, angle_part])
                print("Saved:", timestamp, sample3, sample4, sample5, adc_part, angle_part)
                f.flush()  # 确保数据立即写入文件
        except Exception as e:
            print("Error processing line:", e)
            pass   # 过滤无效行