#ifndef WIFI_HANDLER_H
#define WIFI_HANDLER_H
#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>

#define NET_MODE_AP 0
#define NET_MODE_STA 1
#ifndef NET_MODE
#define NET_MODE NET_MODE_STA
#endif
#ifndef STA_SSID
#define STA_SSID ""
#endif
#ifndef STA_PASSWORD
#define STA_PASSWORD ""
#endif

bool wifiInit();
void wifiScanPrint();
bool wifiIsConnected();
IPAddress wifiBroadcastIP();
bool wifiStartUDP(uint16_t port);
WiFiUDP& wifiGetUDP();
void wifiPrintStatus();
void wifiSetCredentials(const char* ssid, const char* password);
void wifiSetDeviceId(uint8_t id);
bool wifiSendHeartbeat();
bool wifiSendText(const char* s);
bool wifiSendMultiStructAngle(float angle_deg);
bool wifiSendMultiStructAngles(const float* angles_deg, uint8_t count);

#endif
#define ANGLE_SCALE 10.0f
#define PACKET_TYPE_MULTI_STRUCT 0x03
#define DATA_TYPE_ANGLE 0x01
