#include "WiFi_Handler.h"

static WiFiUDP s_udp;
static IPAddress s_broadcast(192, 168, 4, 255);
static uint16_t s_port = 0;
static String s_ssid = String(STA_SSID);
static String s_password = String(STA_PASSWORD);
static uint8_t s_device_id = 1;

static IPAddress computeBroadcastIP() {
  IPAddress ip = WiFi.localIP();
  IPAddress mask = WiFi.subnetMask();
  uint32_t ip_u = ((uint32_t)ip[0] << 24) | ((uint32_t)ip[1] << 16) | ((uint32_t)ip[2] << 8) | (uint32_t)ip[3];
  uint32_t mask_u = ((uint32_t)mask[0] << 24) | ((uint32_t)mask[1] << 16) | ((uint32_t)mask[2] << 8) | (uint32_t)mask[3];
  uint32_t bcast = (ip_u & mask_u) | (~mask_u);
  return IPAddress((bcast >> 24) & 0xFF, (bcast >> 16) & 0xFF, (bcast >> 8) & 0xFF, bcast & 0xFF);
}

void wifiScanPrint() {
  WiFi.mode(WIFI_STA);
  int n = WiFi.scanNetworks();
  Serial.printf("WiFi found: %d\n", n);
  for (int i = 0; i < n; i++) {
    Serial.printf("%d: %s RSSI=%d CH=%d\n", i + 1, WiFi.SSID(i).c_str(), WiFi.RSSI(i), WiFi.channel(i));
  }
}

void wifiSetCredentials(const char* ssid, const char* password) {
  s_ssid = String(ssid ? ssid : "");
  s_password = String(password ? password : "");
}

bool wifiInit() {
  bool connected = false;
  if (NET_MODE == NET_MODE_STA) {
    Serial.printf("NET_MODE=STA\n");
    Serial.printf("STA target SSID=%s PASSWORD=***\n", s_ssid.c_str());
    if (s_ssid.length() == 0) {
      Serial.println("STA_SSID is empty. Please set STA_SSID/STA_PASSWORD macros in your sketch.");
    }
    WiFi.persistent(false);
    WiFi.setAutoReconnect(true);
    WiFi.disconnect(true, true);
    WiFi.mode(WIFI_STA);
    int bestChannel = 0;
    uint8_t bestBSSIDCopy[6] = {0};
    bool haveBestBSSID = false;
    int bestRSSI = -1000;
    int n = WiFi.scanNetworks();
    for (int i = 0; i < n; i++) {
      if (WiFi.SSID(i) == s_ssid) {
        int ch = WiFi.channel(i);
        int rssi = WiFi.RSSI(i);
        if (ch >= 1 && ch <= 13) {
          if (!haveBestBSSID || rssi > bestRSSI) {
            const uint8_t* b = WiFi.BSSID(i);
            for (int k = 0; k < 6; ++k) bestBSSIDCopy[k] = b[k];
            bestChannel = ch;
            bestRSSI = rssi;
            haveBestBSSID = true;
          }
        }
      }
    }
    if (haveBestBSSID && bestChannel > 0) {
      Serial.printf("Locking SSID=%s CH=%d RSSI=%d\n", s_ssid.c_str(), bestChannel, bestRSSI);
      WiFi.begin(s_ssid.c_str(), s_password.c_str(), bestChannel, bestBSSIDCopy);
    } else {
      Serial.println("No 2.4GHz BSSID match, using default begin");
      WiFi.begin(s_ssid.c_str(), s_password.c_str());
    }
    unsigned long start = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
      delay(200);
      Serial.print(".");
    }
    if (WiFi.status() == WL_CONNECTED) {
      s_broadcast = computeBroadcastIP();
      Serial.printf("\nWiFi connected IP=%s broadcast=%s\n", WiFi.localIP().toString().c_str(), s_broadcast.toString().c_str());
      connected = true;
    } else {
      if (bestChannel > 0) {
        Serial.println("\nRetry with channel-only begin");
        WiFi.begin(s_ssid.c_str(), s_password.c_str(), bestChannel);
        start = millis();
        while (WiFi.status() != WL_CONNECTED && millis() - start < 8000) {
          delay(200);
          Serial.print(".");
        }
        if (WiFi.status() == WL_CONNECTED) {
          s_broadcast = computeBroadcastIP();
          Serial.printf("\nWiFi connected IP=%s broadcast=%s\n", WiFi.localIP().toString().c_str(), s_broadcast.toString().c_str());
          connected = true;
        }
      }
      if (!connected) Serial.println("\nWiFi connect failed, fallback AP");
    }
  }
  if (!connected) {
    WiFi.mode(WIFI_AP);
    const char* ap_ssid = "ESP32-AP";
    if (WiFi.softAP(ap_ssid)) {
      s_broadcast = IPAddress(192, 168, 4, 255);
      Serial.printf("AP started SSID=%s broadcast=%s\n", ap_ssid, s_broadcast.toString().c_str());
      connected = true;
    }
  }
  return connected;
}

bool wifiIsConnected() { return WiFi.status() == WL_CONNECTED || WiFi.getMode() == WIFI_AP; }
IPAddress wifiBroadcastIP() { return s_broadcast; }
bool wifiStartUDP(uint16_t port) { s_port = port; return s_udp.begin(port); }
WiFiUDP& wifiGetUDP() { return s_udp; }
void wifiPrintStatus() {
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("WiFi connected IP=%s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("WiFi AP active");
  }
}

void wifiSetDeviceId(uint8_t id) { s_device_id = id; }
bool wifiSendHeartbeat() {
  if (s_port == 0) return false;
  char buf[32];
  int n = snprintf(buf, sizeof(buf), "%d:HEARTBEAT", (int)s_device_id);
  s_udp.beginPacket(s_broadcast, s_port);
  s_udp.write((const uint8_t*)buf, (size_t)n);
  s_udp.endPacket();
  return true;
}
bool wifiSendText(const char* s) {
  if (s_port == 0 || !s) return false;
  s_udp.beginPacket(s_broadcast, s_port);
  s_udp.write((const uint8_t*)s, strlen(s));
  s_udp.endPacket();
  return true;
}
static int16_t f2i(float v, float scale) {
  int32_t t = (int32_t)(v * scale);
  if (t > 32767) t = 32767;
  if (t < -32768) t = -32768;
  return (int16_t)t;
}
bool wifiSendMultiStructAngle(float angle_deg) {
  if (s_port == 0) return false;
  uint8_t buf[8];
  buf[0] = 0xAA;
  buf[1] = 0x55;
  buf[2] = PACKET_TYPE_MULTI_STRUCT;
  buf[3] = DATA_TYPE_ANGLE;
  buf[4] = 1;
  buf[5] = s_device_id;
  int16_t raw = f2i(angle_deg, ANGLE_SCALE);
  buf[6] = (uint8_t)((raw >> 8) & 0xFF);
  buf[7] = (uint8_t)(raw & 0xFF);
  s_udp.beginPacket(s_broadcast, s_port);
  s_udp.write(buf, sizeof(buf));
  s_udp.endPacket();
  return true;
}

bool wifiSendMultiStructAngles(const float* angles_deg, uint8_t count) {
  if (s_port == 0 || !angles_deg || count == 0) return false;
  if (count > 8) count = 8;
  const size_t header = 6;
  const size_t total = header + (size_t)count * 2;
  uint8_t buf[header + 16];
  buf[0] = 0xAA;
  buf[1] = 0x55;
  buf[2] = PACKET_TYPE_MULTI_STRUCT;
  buf[3] = DATA_TYPE_ANGLE;
  buf[4] = count;
  buf[5] = s_device_id;
  for (uint8_t i = 0; i < count; ++i) {
    int16_t raw = f2i(angles_deg[i], ANGLE_SCALE);
    buf[header + i * 2] = (uint8_t)((raw >> 8) & 0xFF);
    buf[header + i * 2 + 1] = (uint8_t)(raw & 0xFF);
  }
  s_udp.beginPacket(s_broadcast, s_port);
  s_udp.write(buf, total);
  s_udp.endPacket();
  return true;
}
