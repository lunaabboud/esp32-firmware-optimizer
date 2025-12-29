# ESP32 Power Optimization Best Practices

## General Guidelines

1. **CPU Frequency Selection**
   - Use lowest frequency that meets performance needs
   - Dynamic frequency scaling when possible
   - 80 MHz sufficient for many IoT tasks

2. **WiFi Power Management**
   - Enable modem sleep for battery devices
   - Use max_modem for maximum savings
   - Trade-off: Latency increases with sleep depth

3. **TX Power Optimization**
   - Use minimum power that maintains connection
   - 8 dBm often sufficient for indoor use
   - Test range requirements before production

4. **Sensor Reading Strategy**
   - Batch readings when possible
   - Use longest acceptable interval
   - Consider interrupt-based reading

## Typical Configurations

### Ultra Low Power (Battery)
- CPU: 80 MHz
- WiFi: max_modem
- TX: 8 dBm
- Sensor: 1000 ms
- **Expected: 30-45 mA**

### Balanced
- CPU: 160 MHz
- WiFi: min_modem
- TX: 13 dBm
- Sensor: 500 ms
- **Expected: 80-120 mA**

### High Performance
- CPU: 240 MHz
- WiFi: none
- TX: 20 dBm
- Sensor: 100 ms
- **Expected: 300+ mA**
