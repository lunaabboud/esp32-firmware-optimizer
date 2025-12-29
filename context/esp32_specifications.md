# ESP32-WROOM-32 Technical Specifications

## CPU Frequencies & Power Consumption

### 80 MHz
- Active current: 30-50 mA
- Performance: Low
- Use case: Power-critical applications

### 160 MHz (Default)
- Active current: 60-90 mA
- Performance: Medium
- Use case: Balanced applications

### 240 MHz
- Active current: 100-140 mA
- Performance: High
- Use case: Performance-critical tasks

## WiFi Power Save Modes

### None (Always Active)
- Current: 160-260 mA
- Latency: 5-15 ms
- Use case: Real-time applications

### Minimum Modem Sleep
- Current: 80-120 mA
- Latency: 20-50 ms
- DTIM beacon intervals
- Use case: Balanced IoT devices

### Maximum Modem Sleep
- Current: 20-40 mA
- Latency: 100-300 ms
- Deep modem sleep between beacons
- Use case: Battery-powered devices

## TX Power Levels

### 8 dBm (Low)
- Additional current: 15-25 mA
- Range: Reduced
- Use case: Close-range, low-power

### 13 dBm (Medium - Default)
- Additional current: 40-60 mA
- Range: Standard
- Use case: Normal WiFi operation

### 20 dBm (Maximum)
- Additional current: 80-120 mA
- Range: Maximum
- Use case: Long-range requirements

## Sensor Reading Overhead

### 100 ms interval
- Average overhead: 5-10 mA
- Wake-ups: Frequent
- Use case: High-frequency monitoring

### 500 ms interval
- Average overhead: 2-5 mA
- Wake-ups: Moderate
- Use case: Balanced monitoring

### 1000 ms interval
- Average overhead: 1-2 mA
- Wake-ups: Infrequent
- Use case: Low-power monitoring

## Power Calculation Formula
```
Total Power = CPU_base + WiFi_mode + TX_power + Sensor_overhead
```

## References
- ESP32 Technical Reference Manual v4.8
- ESP32 Datasheet v3.9
- ESP-IDF Power Management Guide
