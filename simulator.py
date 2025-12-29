"""
ESP32 Simulator using Generative AI (LLM)
This module transforms an LLM into a technical simulator for ESP32 firmware
"""

import json
import re
from typing import Dict, Optional

# ESP32 Technical Context - Used to ground the LLM
ESP32_CONTEXT = """
ESP32 TECHNICAL SPECIFICATIONS (Espressif ESP32-WROOM-32):

CPU FREQUENCIES & POWER CONSUMPTION:
- 80 MHz: ~30-50 mA active, low performance
- 160 MHz: ~60-90 mA active, medium performance (default)
- 240 MHz: ~100-140 mA active, high performance

WIFI POWER SAVE MODES:
- none: WiFi always active, ~160-260 mA, latency: 5-15 ms
- min_modem: Light sleep between DTIM beacons, ~80-120 mA, latency: 20-50 ms
- max_modem: Deep modem sleep, ~20-40 mA, latency: 100-300 ms

TX POWER (WiFi Transmission):
- 8 dBm: Low power, ~15-25 mA additional, may reduce range
- 13 dBm: Medium power, ~40-60 mA additional (default)
- 20 dBm: Max power, ~80-120 mA additional, best range

SENSOR READING INTERVALS:
- 100 ms: High frequency, more CPU wake-ups, adds ~5-10 mA average
- 500 ms: Medium frequency, balanced, adds ~2-5 mA average
- 1000 ms: Low frequency, power efficient, adds ~1-2 mA average

GENERAL RULES:
1. Total power = CPU base + WiFi mode + TX power contribution + sensor overhead
2. Latency primarily determined by WiFi power save mode + network conditions
3. Higher CPU frequency reduces processing latency but increases power
4. Trade-off: Performance vs Battery Life
"""


class ESP32Simulator:
    """
    LLM-based simulator for ESP32 firmware configurations
    Acts as the 'environment' for the RL agent
    """
    
    def __init__(self):
        """Initialize the simulator"""
        self.context = ESP32_CONTEXT
        self.call_count = 0
        self.valid_responses = 0
        
    def _create_system_prompt(self) -> str:
        """Create the system prompt that transforms LLM into a simulator"""
        return f"""You are a precise ESP32 firmware simulator. Your role is to estimate performance metrics based on technical specifications.

{self.context}

INSTRUCTIONS:
1. You will receive a firmware configuration as input
2. Based on the technical specifications above, estimate:
   - power_consumption_mA: Total average power consumption in milliamps
   - avg_latency_ms: Average response latency in milliseconds
3. Your estimates must be:
   - Technically plausible based on the specifications
   - Consistent (same config = same result)
   - Within realistic ranges
4. Return ONLY a valid JSON object with this exact format:
{{
  "power_consumption_mA": <number>,
  "avg_latency_ms": <number>
}}

NO additional text, NO markdown code blocks, ONLY the JSON object.
"""
    
    def _create_user_prompt(self, config: Dict) -> str:
        """Create user prompt with the configuration to simulate"""
        return f"""Simulate this ESP32 configuration:

CPU Frequency: {config['cpu_freq']} MHz
WiFi Power Save: {config['wifi_power_save']}
TX Power: {config['tx_power']} dBm
Sensor Read Interval: {config['sensor_read_interval']} ms

Return the estimated power consumption and latency as JSON."""
    
    def simulate(self, config: Dict) -> Optional[Dict]:
        """
        Simulate ESP32 behavior for given configuration using Claude API
        
        Args:
            config: Dictionary with firmware parameters
            
        Returns:
            Dictionary with simulation results or None if LLM fails
        """
        self.call_count += 1
        
        try:
            # Call Ollama API (local, free)
            response = self._call_ollama_api(config)
            
            if response:
                self.valid_responses += 1
                return response
            else:
                print(f"⚠️ LLM returned invalid response")
                return None
                
        except Exception as e:
            print(f"❌ Simulation error: {e}")
            return None
    
    def _call_ollama_api(self, config: Dict) -> Optional[Dict]:
        """
        Call Ollama API to get simulation results
        This is where the LLM acts as our digital twin
        """
        import requests
        
        try:
            # Ollama API endpoint (default local)
            url = "http://localhost:11434/api/generate"
            
            # Combine system and user prompts for Ollama
            full_prompt = f"""{self._create_system_prompt()}

{self._create_user_prompt(config)}"""
            
            # Ollama API request
            payload = {
                "model": "llama3.2",  # or "mistral", "gemma2", etc.
                "prompt": full_prompt,
                "stream": False,
                "format": "json",  # Force JSON output
                "options": {
                    "temperature": 0.1,  # Low temperature for consistency
                    "num_predict": 200   # Limit tokens
                }
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            # Extract response
            data = response.json()
            response_text = data.get('response', '').strip()
            
            # Parse JSON response
            result = self._parse_llm_response(response_text)
            
            return result
            
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to Ollama. Is it running? Run: ollama serve")
            return None
        except requests.exceptions.Timeout:
            print("⚠️ Ollama request timed out")
            return None
        except Exception as e:
            print(f"API call failed: {e}")
            return None
    
    def _parse_llm_response(self, response_text: str) -> Optional[Dict]:
        """
        Parse LLM response and extract metrics
        Handles various response formats robustly
        """
        try:
            # Remove markdown code blocks if present
            response_text = re.sub(r'```json\s*|\s*```', '', response_text)
            response_text = response_text.strip()
            
            # Parse JSON
            result = json.loads(response_text)
            
            # Validate required fields
            if 'power_consumption_mA' in result and 'avg_latency_ms' in result:
                # Ensure values are numeric and reasonable
                power = float(result['power_consumption_mA'])
                latency = float(result['avg_latency_ms'])
                
                # Sanity checks
                if 10 <= power <= 500 and 1 <= latency <= 1000:
                    return {
                        'power_consumption_mA': power,
                        'avg_latency_ms': latency
                    }
                else:
                    print(f"⚠️ Unrealistic values: power={power}, latency={latency}")
                    return None
            else:
                print(f"⚠️ Missing required fields in response")
                return None
                
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON parsing error: {e}")
            print(f"Response was: {response_text[:200]}")
            return None
        except Exception as e:
            print(f"⚠️ Unexpected error parsing response: {e}")
            return None
    
    def get_statistics(self) -> Dict:
        """Get simulator reliability statistics"""
        success_rate = (self.valid_responses / self.call_count * 100) if self.call_count > 0 else 0
        return {
            'total_calls': self.call_count,
            'valid_responses': self.valid_responses,
            'success_rate': f"{success_rate:.1f}%"
        }
    
    def test_simulation(self):
        """Test the simulator with a sample configuration"""
        print("\n🧪 Testing simulator...")
        
        test_config = {
            'cpu_freq': 160,
            'wifi_power_save': 'min_modem',
            'tx_power': 13,
            'sensor_read_interval': 500
        }
        
        print(f"Test config: {test_config}")
        result = self.simulate(test_config)
        
        if result:
            print(f"✅ Simulation successful!")
            print(f"   Power: {result['power_consumption_mA']:.2f} mA")
            print(f"   Latency: {result['avg_latency_ms']:.2f} ms")
        else:
            print(f"❌ Simulation failed")
        
        return result


# For standalone testing
if __name__ == "__main__":
    simulator = ESP32Simulator()
    simulator.test_simulation()
    print(f"\nStatistics: {simulator.get_statistics()}")
