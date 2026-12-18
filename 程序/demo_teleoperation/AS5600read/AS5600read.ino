#include <Wire.h>
#include "AS5600.h"
#include "WiFi_Handler.h"
#include <esp_wifi.h>

#define MY_SDA 18
#define MY_SCL 17
#define TCA_ADDR 0x70  // TCA9548A 的 I2C 地址 (7位地址)

// 选择 TCA9548A 的指定通道
void selectTCAChannel(uint8_t channel) {
    Wire.beginTransmission(TCA_ADDR);  // 启动与 TCA 的通信
    Wire.write(1 << channel);           // 选择指定通道 (将通道号的对应位设置为 1)
    Wire.endTransmission();             // 结束通信
}

// 创建四个 AS5600 传感器实例，均使用默认 I2C 地址 0x48
Sensor_AS5600 sensors[4] = {
    Sensor_AS5600(0x48),
    Sensor_AS5600(0x48),
    Sensor_AS5600(0x48),
    Sensor_AS5600(0x48)
};
float base_rad[4] = {0, 0, 0, 0};  // 存储基准角度
// 请替换为你的 2.4GHz Wi-Fi / 电脑热点名称和密码
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

void setup() {
    Serial.begin(115200);
    Wire.begin(MY_SDA, MY_SCL);     // 初始化 I2C 总线
    Wire.setClock(400000);          // 设置 I2C 快速模式 400kHz（若走线较长可降至 100000）

    wifiSetCredentials(ssid, password);
    wifiSetDeviceId(1);
    wifiInit();
    esp_wifi_set_ps(WIFI_PS_NONE);
    wifiStartUDP(40001);

    for (uint8_t i = 0; i < 4; i++) {
        selectTCAChannel(i);        // 选择 TCA 的第 i 个通道
        sensors[i].Sensor_init(&Wire);  // 初始化传感器
        sensors[i].Sensor_update();    // 读取传感器数据
        base_rad[i] = sensors[i].getMechanicalAngle();  // 获取基准角度
        delay(10);                   // 小延迟，防止冲突
    }
}

void loop() {
    static uint32_t last = millis();

    // 每 10ms 读取一次 (约 100Hz)
    if (millis() - last >= 10) {
        last = millis();

        float degs[4];
        for (uint8_t i = 0; i < 4; i++) {
            selectTCAChannel(i);      // 选择 TCA 通道 i
            sensors[i].Sensor_update();  // 读取传感器数据

            float rad = sensors[i].getMechanicalAngle();  // 获取机械角度(弧度)
            float rel = rad - base_rad[i];               // 计算相对角度

            // 将角度调整到 [0, 2π) 区间
            if (rel < 0) rel += 6.28318530718f;
            if (rel >= 6.28318530718f) rel -= 6.28318530718f;

            // 如果超过 π，转换为负角 (可选，根据应用需求)
            if (rel > 3.1415926535f) rel -= 6.28318530718f;

            degs[i] = rel * 180.0f / 3.1415926535f;

            Serial.printf("joint%d: %.2f\t", i + 1, degs[i]);
        }
        Serial.println();
        wifiSendMultiStructAngles(degs, 4);
    }
}
