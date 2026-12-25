# Arduino Soil Monitoring Node

This folder contains the ESP32 firmware for the project's soil-monitoring node. It reads soil and air conditions, displays the measurements locally, and sends a JSON reading to the project's Supabase REST API.

## What it measures

- Soil temperature from a DS18B20 sensor
- Air temperature and relative humidity from a DHT22 sensor
- Soil moisture from an analog soil-moisture sensor

The ESP32 prints readings to the Serial Monitor and shows them on a 128 × 64 SSD1306 OLED. It attempts to upload one reading every three seconds.

## Hardware and wiring

The sketch is configured for an ESP32 board:

| Component | ESP32 connection | Notes |
| --- | --- | --- |
| DS18B20 data | GPIO 4 | Use a 4.7 kΩ pull-up resistor between data and 3.3 V. |
| DHT22 data | GPIO 27 | Connect power, ground, and data according to the sensor module. |
| Soil-moisture analog output | GPIO 34 | Use an ESP32-compatible output voltage; do not exceed the board's input limits. |
| SSD1306 OLED SDA/SCL | Default `Wire` I2C pins | Commonly GPIO 21 (SDA) and GPIO 22 (SCL) on ESP32 boards; check your board. |
| SSD1306 OLED address | `0x3C` | The sketch expects a 128 × 64 display. |

Connect all component grounds to ESP32 ground. Check each component's voltage requirements and your particular ESP32 board's pinout before wiring.

## Arduino IDE setup

1. Install the ESP32 board support package in Arduino IDE and select your ESP32 board and its connected port.
2. Install these libraries using **Tools → Manage Libraries**:
   - OneWire
   - DallasTemperature
   - DHT sensor library (Adafruit)
   - Adafruit GFX Library
   - Adafruit SSD1306
3. Open `arduinoproject1.ino`, configure the Wi-Fi and Supabase settings as described below, then compile and upload it.
4. Open **Tools → Serial Monitor** and set the baud rate to `115200` to view connection status and readings.

`WiFi`, `WiFiClientSecure`, `HTTPClient`, and `Wire` are provided by the ESP32 Arduino core.

## Configure credentials

Before uploading, configure the Wi-Fi SSID/password and the Supabase project URL and API key for your own environment. The current sketch has these values directly in its source; do not commit real Wi-Fi passwords, service-role keys, or other private credentials to this collaborative repository. Use only a properly restricted key suitable for device use, and follow your team's process for keeping local credentials out of Git.

The firmware posts records to the Supabase `sensor_readings` REST endpoint. Ensure the table and access policies allow the device's intended inserts. Each JSON record contains:

```text
device_id
soil_temperature
air_temperature
humidity
soil_moisture
soil_raw
```

Sensor values that cannot be read are sent as JSON `null` where supported by the sketch.

## Soil-moisture calibration

The sketch maps the analog reading to a percentage using `SOIL_DRY` and `SOIL_WET` near the top of the file. The current values are starting points, not universal calibration values. Measure the sensor's raw readings in the intended dry and wet conditions and adjust these constants for your sensor and soil.

## Troubleshooting

- **OLED not found:** Check power, ground, I2C wiring, display size, and I2C address (`0x3C`).
- **Wi-Fi does not connect:** Check the configured network name/password and that the network is available to the ESP32.
- **Sensor errors or implausible readings:** Check wiring, sensor power, library installation, and soil-moisture calibration.
- **Supabase rejects uploads:** Check the project URL, device-appropriate API key, `sensor_readings` table columns, and insert policies. Review the HTTP status in the Serial Monitor.

For development, the sketch currently disables TLS certificate verification. Do not treat this as production-ready; configure certificate verification before deploying devices outside a controlled test environment.