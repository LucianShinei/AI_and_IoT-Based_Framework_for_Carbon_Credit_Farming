#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <DHT.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>

// ================= SENSOR PINS =================
#define DS18B20_PIN 4
#define DHT_PIN     27
#define SOIL_PIN    34

#define DHT_TYPE DHT22

// ================= OLED =================
#define SCREEN_WIDTH  128
#define SCREEN_HEIGHT 64
#define OLED_ADDRESS  0x3C

// ================= SOIL CALIBRATION =================
const int SOIL_DRY = 3000;
const int SOIL_WET = 1300;
// =========================
// Wi-Fi
// =========================

const char* WIFI_SSID = "RishiRaj";
const char* WIFI_PASSWORD = "ENNU4883";

const char* SUPABASE_URL = "https://wijfhumqthuibtthctkk.supabase.co/rest/v1/sensor_readings";
const char* SUPABASE_KEY = "sb_publishable_WaH8_sFY0QpQtbn4b6We5g_C7kz-3aC";

const char* DEVICE_ID = "ESP32_SOIL_01";

// ================= OBJECTS =================
OneWire oneWire(DS18B20_PIN);
DallasTemperature soilTempSensor(&oneWire);

DHT dht(DHT_PIN, DHT_TYPE);

Adafruit_SSD1306 display(
  SCREEN_WIDTH,
  SCREEN_HEIGHT,
  &Wire,
  -1
);

// ======================================================
// SETUP
// ======================================================

void setup() {

  Serial.begin(115200);
  delay(1000);

  Serial.println();
  Serial.println("================================");
  Serial.println("   SOIL MONITORING NODE");
  Serial.println("================================");

  // Start sensors
  soilTempSensor.begin();
  dht.begin();

  // Start OLED
  if (!display.begin(
        SSD1306_SWITCHCAPVCC,
        OLED_ADDRESS)) {

    Serial.println(
      "ERROR: OLED not found."
    );

    while (true) {
      delay(1000);
    }
  }

  // OLED startup message
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);

  display.println("SOIL NODE");
  display.println();
  display.println("Starting WiFi...");

  display.display();

  // ================= WIFI =================

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {

    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("WiFi connected!");

  Serial.print("ESP32 IP address: ");
  Serial.println(WiFi.localIP());

  // OLED WiFi status
  display.clearDisplay();
  display.setCursor(0, 0);

  display.println("SOIL NODE");
  display.println();
  display.println("WiFi connected");
  display.println(WiFi.localIP());

  display.display();

  delay(2000);

  Serial.println("System ready.");
}

// ======================================================
// MAIN LOOP
// ======================================================

void loop() {

  // Read sensors
  float soilTemp  = readSoilTemp();
  float airTemp   = dht.readTemperature();
  float humidity  = dht.readHumidity();

  int soilRaw = readSoilRaw();

  float soilMoist = rawToPercent(soilRaw);

  // Print locally
  printToSerial(
    soilTemp,
    airTemp,
    humidity,
    soilRaw,
    soilMoist
  );

  // OLED
  showOnDisplay(
    soilTemp,
    airTemp,
    humidity,
    soilMoist
  );

  // Send to Supabase
  sendToSupabase(
    soilTemp,
    airTemp,
    humidity,
    soilRaw,
    soilMoist
  );

  // Wait 3 seconds
  delay(3000);
}

// ======================================================
// READ SOIL TEMPERATURE
// ======================================================

float readSoilTemp() {

  soilTempSensor.requestTemperatures();

  float t =
    soilTempSensor.getTempCByIndex(0);

  if (t == DEVICE_DISCONNECTED_C) {
    return NAN;
  }

  return t;
}

// ======================================================
// READ SOIL MOISTURE RAW ADC
// ======================================================

int readSoilRaw() {

  long total = 0;

  for (int i = 0; i < 10; i++) {

    total += analogRead(SOIL_PIN);

    delay(20);
  }

  return total / 10;
}

// ======================================================
// CONVERT ADC → MOISTURE %
// ======================================================

float rawToPercent(int raw) {

  if (raw < SOIL_WET)
    raw = SOIL_WET;

  if (raw > SOIL_DRY)
    raw = SOIL_DRY;

  return
    (float)(SOIL_DRY - raw)
    * 100.0
    / (float)(SOIL_DRY - SOIL_WET);
}

// ======================================================
// SERIAL OUTPUT
// ======================================================

void printToSerial(
  float soilTemp,
  float airTemp,
  float humidity,
  int soilRaw,
  float soilMoist
) {

  Serial.println("--------------------");

  Serial.print("Soil temp    : ");

  if (isnan(soilTemp))
    Serial.println("SENSOR ERROR");
  else {

    Serial.print(soilTemp, 1);
    Serial.println(" C");
  }

  Serial.print("Air temp     : ");

  if (isnan(airTemp))
    Serial.println("SENSOR ERROR");
  else {

    Serial.print(airTemp, 1);
    Serial.println(" C");
  }

  Serial.print("Humidity     : ");

  if (isnan(humidity))
    Serial.println("SENSOR ERROR");
  else {

    Serial.print(humidity, 1);
    Serial.println(" %");
  }

  Serial.print("Soil raw ADC : ");
  Serial.println(soilRaw);

  Serial.print("Soil moisture: ");
  Serial.print(soilMoist, 1);
  Serial.println(" %");

  Serial.print("WiFi status  : ");

  if (WiFi.status() == WL_CONNECTED)
    Serial.println("CONNECTED");
  else
    Serial.println("DISCONNECTED");
}

// ======================================================
// OLED DISPLAY
// ======================================================

void showOnDisplay(
  float soilTemp,
  float airTemp,
  float humidity,
  float soilMoist
) {

  display.clearDisplay();

  display.setCursor(0, 0);

  display.println("SOIL NODE");
  display.println();

  display.print("Soil T : ");

  if (isnan(soilTemp))
    display.println("ERR");
  else {

    display.print(soilTemp, 1);
    display.println(" C");
  }

  display.print("Air T  : ");

  if (isnan(airTemp))
    display.println("ERR");
  else {

    display.print(airTemp, 1);
    display.println(" C");
  }

  display.print("Humid  : ");

  if (isnan(humidity))
    display.println("ERR");
  else {

    display.print(humidity, 1);
    display.println(" %");
  }

  display.print("Moist  : ");

  display.print(soilMoist, 1);

  display.println(" %");

  display.display();
}

// ======================================================
// SEND DATA TO SUPABASE
// ======================================================

void sendToSupabase(
  float soilTemp,
  float airTemp,
  float humidity,
  int soilRaw,
  float soilMoist
) {

  // Check WiFi first
  if (WiFi.status() != WL_CONNECTED) {

    Serial.println(
      "Supabase: WiFi disconnected"
    );

    return;
  }

  WiFiClientSecure client;

  // ------------------------------------------------
  // TEMPORARY FOR DEVELOPMENT
  // ------------------------------------------------
  // This skips certificate verification.
  //
  // Later, for the final capstone version,
  // we should replace this with proper CA
  // certificate verification.
  // ------------------------------------------------

  client.setInsecure();

  HTTPClient https;

  Serial.println();
  Serial.println("Sending data to Supabase...");

  // Start HTTPS connection
  if (!https.begin(client, SUPABASE_URL)) {

    Serial.println(
      "ERROR: HTTPS connection failed"
    );

    return;
  }

  // ------------------------------------------------
  // HEADERS
  // ------------------------------------------------

  https.addHeader(
    "Content-Type",
    "application/json"
  );

  https.addHeader(
    "apikey",
    SUPABASE_KEY
  );

  https.addHeader(
    "Prefer",
    "return=minimal"
  );

  // ------------------------------------------------
  // JSON BODY
  // ------------------------------------------------

  String json = "{";

  json += "\"device_id\":\"";
  json += DEVICE_ID;
  json += "\",";

  // Soil temperature
  json += "\"soil_temperature\":";

  if (isnan(soilTemp))
    json += "null";
  else
    json += String(soilTemp, 2);

  json += ",";

  // Air temperature
  json += "\"air_temperature\":";

  if (isnan(airTemp))
    json += "null";
  else
    json += String(airTemp, 2);

  json += ",";

  // Humidity
  json += "\"humidity\":";

  if (isnan(humidity))
    json += "null";
  else
    json += String(humidity, 2);

  json += ",";

  // Soil moisture
  json += "\"soil_moisture\":";
  json += String(soilMoist, 2);

  json += ",";

  // Raw ADC
  json += "\"soil_raw\":";
  json += String(soilRaw);

  json += "}";

  Serial.print("JSON: ");
  Serial.println(json);

  // ------------------------------------------------
  // POST
  // ------------------------------------------------

  int httpCode =
    https.POST(json);

  // ------------------------------------------------
  // RESPONSE
  // ------------------------------------------------

  Serial.print(
    "Supabase HTTP code: "
  );

  Serial.println(httpCode);

  if (httpCode > 0) {

    String response =
      https.getString();

    Serial.print(
      "Supabase response: "
    );

    Serial.println(response);

    if (httpCode >= 200 &&
        httpCode < 300) {

      Serial.println(
        "SUCCESS: Data uploaded!"
      );
    }
    else {

      Serial.println(
        "ERROR: Supabase rejected data."
      );
    }

  }
  else {

    Serial.print(
      "POST failed: "
    );

    Serial.println(
      https.errorToString(httpCode)
    );
  }

  https.end();

  Serial.println(
    "--------------------"
  );
}