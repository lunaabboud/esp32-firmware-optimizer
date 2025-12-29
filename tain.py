"""
ESP32 Firmware Optimization using RL + Generative AI Simulator
Main Training Script (train.py)
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
import json
from simulator import ESP32Simulator
from agent import QLearningAgent
import time

class FirmwareOptimizer:
    def __init__(self, simulator: ESP32Simulator, agent: QLearningAgent):
        self.simulator = simulator
        self.agent = agent
        self.training_history = {
            'episode_rewards': [],
            'episode_configs': [],
            'episode_metrics': [],
            'best_config': None,
            'best_reward': float('-inf')
        }
    
    def train(self, num_episodes: int = 500, verbose: bool = True):
        """Train the RL agent to find optimal firmware configuration"""
        print(f"🚀 Starting training for {num_episodes} episodes...")
        print(f"Action space size: {len(self.agent.action_space)}")
        
        for episode in range(num_episodes):
            # Agent selects an action (configuration)
            action_idx = self.agent.select_action()
            action_config = self.agent.action_space[action_idx]
            
            # Get simulation results from LLM
            simulation_result = self.simulator.simulate(action_config)
            
            if simulation_result is None:
                # LLM failed to respond properly, give penalty
                reward = -100
                metrics = {'power': 999, 'latency': 999, 'valid': False}
            else:
                # Calculate reward from simulation metrics
                power = simulation_result.get('power_consumption_mA', 999)
                latency = simulation_result.get('avg_latency_ms', 999)
                
                # Reward function: minimize both power and latency
                # Higher reward for lower values
                reward = 1000 / (power * latency + 1)
                
                metrics = {
                    'power': power,
                    'latency': latency,
                    'valid': True
                }
                
                # Track best configuration
                if reward > self.training_history['best_reward']:
                    self.training_history['best_reward'] = reward
                    self.training_history['best_config'] = action_config.copy()
            
            # Agent learns from this experience
            self.agent.update(action_idx, reward)
            
            # Store history
            self.training_history['episode_rewards'].append(reward)
            self.training_history['episode_configs'].append(action_config)
            self.training_history['episode_metrics'].append(metrics)
            
            # Print progress
            if verbose and (episode + 1) % 50 == 0:
                avg_reward = np.mean(self.training_history['episode_rewards'][-50:])
                print(f"Episode {episode + 1}/{num_episodes} | "
                      f"Avg Reward (last 50): {avg_reward:.2f} | "
                      f"Epsilon: {self.agent.epsilon:.3f}")
        
        print("\n✅ Training completed!")
        self._print_results()
    
    def _print_results(self):
        """Print final training results"""
        print("\n" + "="*60)
        print("TRAINING RESULTS")
        print("="*60)
        
        best_config = self.training_history['best_config']
        best_reward = self.training_history['best_reward']
        
        print(f"\n🏆 Best Configuration Found:")
        print(f"   CPU Frequency: {best_config['cpu_freq']} MHz")
        print(f"   WiFi Power Save: {best_config['wifi_power_save']}")
        print(f"   TX Power: {best_config['tx_power']} dBm")
        print(f"   Sensor Interval: {best_config['sensor_read_interval']} ms")
        print(f"   Best Reward: {best_reward:.2f}")
        
        # Find metrics for best config
        best_idx = self.training_history['episode_rewards'].index(best_reward)
        best_metrics = self.training_history['episode_metrics'][best_idx]
        
        if best_metrics['valid']:
            print(f"\n📊 Estimated Performance:")
            print(f"   Power Consumption: {best_metrics['power']:.2f} mA")
            print(f"   Average Latency: {best_metrics['latency']:.2f} ms")
        
        print("\n" + "="*60)
    
    def plot_convergence(self, save_path: str = 'convergence.png'):
        """Plot training convergence"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: Reward over episodes
        ax1 = axes[0, 0]
        episodes = range(len(self.training_history['episode_rewards']))
        ax1.plot(episodes, self.training_history['episode_rewards'], alpha=0.3, label='Raw Reward')
        
        # Moving average
        window = 50
        if len(self.training_history['episode_rewards']) >= window:
            moving_avg = np.convolve(
                self.training_history['episode_rewards'], 
                np.ones(window)/window, 
                mode='valid'
            )
            ax1.plot(range(window-1, len(episodes)), moving_avg, 
                    'r-', linewidth=2, label=f'Moving Avg ({window})')
        
        ax1.set_xlabel('Episode')
        ax1.set_ylabel('Reward')
        ax1.set_title('Reward Convergence')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Power consumption over episodes
        ax2 = axes[0, 1]
        valid_metrics = [m for m in self.training_history['episode_metrics'] if m['valid']]
        valid_powers = [m['power'] for m in valid_metrics]
        ax2.plot(valid_powers, alpha=0.5)
        ax2.set_xlabel('Episode')
        ax2.set_ylabel('Power Consumption (mA)')
        ax2.set_title('Power Consumption Over Time')
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Latency over episodes
        ax3 = axes[1, 0]
        valid_latencies = [m['latency'] for m in valid_metrics]
        ax3.plot(valid_latencies, alpha=0.5, color='orange')
        ax3.set_xlabel('Episode')
        ax3.set_ylabel('Latency (ms)')
        ax3.set_title('Latency Over Time')
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Q-values heatmap (top 10 actions)
        ax4 = axes[1, 1]
        q_values = self.agent.q_table
        top_10_idx = np.argsort(q_values)[-10:]
        top_10_values = q_values[top_10_idx]
        
        ax4.barh(range(len(top_10_idx)), top_10_values)
        ax4.set_xlabel('Q-Value')
        ax4.set_ylabel('Action Index')
        ax4.set_title('Top 10 Q-Values')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n📈 Convergence plot saved to: {save_path}")
        plt.close()
    
    def save_results(self, filepath: str = 'training_results.json'):
        """Save training results to JSON"""
        results = {
            'best_config': self.training_history['best_config'],
            'best_reward': float(self.training_history['best_reward']),
            'total_episodes': len(self.training_history['episode_rewards']),
            'final_avg_reward': float(np.mean(self.training_history['episode_rewards'][-100:])),
            'q_values': self.agent.q_table.tolist()
        }
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"💾 Results saved to: {filepath}")


def main():
    """Main training pipeline"""
    print("="*60)
    print("ESP32 FIRMWARE OPTIMIZATION")
    print("Reinforcement Learning + Generative AI Simulator")
    print("="*60)
    
    # Initialize simulator (will use Claude API)
    print("\n📡 Initializing LLM-based simulator...")
    simulator = ESP32Simulator()
    
    # Initialize RL agent
    print("🤖 Initializing Q-Learning agent...")
    agent = QLearningAgent(
        learning_rate=0.1,
        discount_factor=0.95,
        epsilon=1.0,
        epsilon_decay=0.995,
        epsilon_min=0.01
    )
    
    # Create optimizer
    optimizer = FirmwareOptimizer(simulator, agent)
    
    # Train
    optimizer.train(num_episodes=200, verbose=True)
    
    # Visualize results
    optimizer.plot_convergence()
    
    # Save results
    optimizer.save_results()
    
    print("\n✨ All done! Check 'convergence.png' and 'training_results.json'")


if __name__ == "__main__":
    main()
