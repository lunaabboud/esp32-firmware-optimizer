"""
Q-Learning Agent for ESP32 Firmware Optimization
Learns optimal firmware configuration through trial and error
"""

import numpy as np
from typing import List, Dict
import itertools


class QLearningAgent:
    """
    Q-Learning agent that explores firmware configurations
    and learns which ones maximize reward (minimize power & latency)
    """
    
    def __init__(
        self,
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 1.0,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01
    ):
        """
        Initialize Q-Learning agent
        
        Args:
            learning_rate: How much to update Q-values (alpha)
            discount_factor: Future reward importance (gamma)
            epsilon: Exploration rate (1.0 = full exploration)
            epsilon_decay: How fast to reduce exploration
            epsilon_min: Minimum exploration rate
        """
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        
        # Define action space (all possible configurations)
        self.action_space = self._create_action_space()
        
        # Q-table: stores value for each action
        # Q(action) = expected reward for taking that action
        self.q_table = np.zeros(len(self.action_space))
        
        # Statistics
        self.action_counts = np.zeros(len(self.action_space))
        self.total_episodes = 0
    
    def _create_action_space(self) -> List[Dict]:
        """
        Create discrete action space: all combinations of parameters
        
        Returns:
            List of all possible configurations
        """
        cpu_freqs = [80, 160, 240]
        wifi_modes = ['none', 'min_modem', 'max_modem']
        tx_powers = [8, 13, 20]
        sensor_intervals = [100, 500, 1000]
        
        # Generate all combinations
        action_space = []
        for cpu, wifi, tx, sensor in itertools.product(
            cpu_freqs, wifi_modes, tx_powers, sensor_intervals
        ):
            action_space.append({
                'cpu_freq': cpu,
                'wifi_power_save': wifi,
                'tx_power': tx,
                'sensor_read_interval': sensor
            })
        
        print(f"Action space created: {len(action_space)} possible configurations")
        return action_space
    
    def select_action(self) -> int:
        """
        Select action using epsilon-greedy policy
        
        Returns:
            Index of selected action in action_space
        """
        # Epsilon-greedy: explore vs exploit
        if np.random.random() < self.epsilon:
            # EXPLORE: Choose random action
            action_idx = np.random.randint(0, len(self.action_space))
        else:
            # EXPLOIT: Choose best known action
            action_idx = np.argmax(self.q_table)
        
        self.action_counts[action_idx] += 1
        return action_idx
    
    def update(self, action_idx: int, reward: float):
        """
        Update Q-value based on received reward
        
        Q-Learning update rule:
        Q(a) = Q(a) + α * [reward - Q(a)]
        
        Since we don't have states (configuration is the action),
        we use a simplified Q-learning approach
        
        Args:
            action_idx: Index of action taken
            reward: Reward received from environment
        """
        # Current Q-value
        old_q = self.q_table[action_idx]
        
        # Q-learning update
        # We update towards the reward (no next state in this formulation)
        self.q_table[action_idx] = old_q + self.learning_rate * (reward - old_q)
        
        # Decay exploration rate
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        
        self.total_episodes += 1
    
    def get_best_action(self) -> tuple[int, Dict]:
        """
        Get the best action according to current Q-values
        
        Returns:
            Tuple of (action_index, configuration_dict)
        """
        best_idx = np.argmax(self.q_table)
        best_config = self.action_space[best_idx]
        return best_idx, best_config
    
    def get_top_k_actions(self, k: int = 5) -> List[tuple]:
        """
        Get top K actions by Q-value
        
        Returns:
            List of (action_idx, config, q_value) tuples
        """
        top_indices = np.argsort(self.q_table)[-k:][::-1]
        
        results = []
        for idx in top_indices:
            results.append((
                idx,
                self.action_space[idx],
                self.q_table[idx]
            ))
        
        return results
    
    def get_statistics(self) -> Dict:
        """Get agent statistics"""
        explored_actions = np.sum(self.action_counts > 0)
        exploration_rate = explored_actions / len(self.action_space) * 100
        
        return {
            'total_episodes': self.total_episodes,
            'explored_actions': explored_actions,
            'total_actions': len(self.action_space),
            'exploration_rate': f"{exploration_rate:.1f}%",
            'current_epsilon': f"{self.epsilon:.3f}",
            'best_q_value': float(np.max(self.q_table)),
            'mean_q_value': float(np.mean(self.q_table))
        }
    
    def print_policy(self, top_k: int = 5):
        """Print learned policy (top configurations)"""
        print("\n" + "="*60)
        print(f"LEARNED POLICY (Top {top_k} Configurations)")
        print("="*60)
        
        top_actions = self.get_top_k_actions(top_k)
        
        for rank, (idx, config, q_value) in enumerate(top_actions, 1):
            times_tried = int(self.action_counts[idx])
            print(f"\nRank {rank} (Q-value: {q_value:.2f}, Tried: {times_tried} times)")
            print(f"  CPU: {config['cpu_freq']} MHz")
            print(f"  WiFi: {config['wifi_power_save']}")
            print(f"  TX Power: {config['tx_power']} dBm")
            print(f"  Sensor Interval: {config['sensor_read_interval']} ms")
        
        print("\n" + "="*60)


# For standalone testing
if __name__ == "__main__":
    print("Testing Q-Learning Agent...")
    
    agent = QLearningAgent()
    
    print(f"\nAction space size: {len(agent.action_space)}")
    print(f"Example configurations:")
    for i in range(3):
        print(f"  {i}: {agent.action_space[i]}")
    
    # Simulate some learning
    print("\nSimulating learning...")
    for episode in range(100):
        action_idx = agent.select_action()
        # Fake reward (in real scenario comes from simulator)
        reward = np.random.uniform(-10, 10)
        agent.update(action_idx, reward)
    
    print(f"\nAgent statistics:")
    stats = agent.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    agent.print_policy(top_k=3)
