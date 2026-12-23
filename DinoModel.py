from collections import deque
from DinoRunner import DinoGame as DG
from ObjectManager import Object as Obj
import torch
import torch.optim as optim
import torch.nn as nn
import time
import os
import sys
import random 




class DinoMdel:
    def __init__(self,is_training, difficulty):
        self.policy_net = DinoNeuralNetwork([6, 128, 128, 2])
        self.target_net = DinoNeuralNetwork([6, 128, 128, 2])
        self.target_net.load_state_dict(self.policy_net.state_dict())
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=0.001, 
        weight_decay=0.0005) 
        self.batch_size = 64
        self.step_count = 0
        self.network_sync_rate = 200
        self.gamma = 0.99
        self.is_training = is_training

        self.difficulty = difficulty
        self.game = DG(difficulty=self.difficulty)
        self.replay_buffer = deque(maxlen=400000)
        self.data = self.game.get_result()
        self.point = self.data['point']
        self.dinosaur_coordinate = self.data['dinosaur coordinate']
        self.objects_coordinate = self.data['objects coordinate']
        self.number_of_objects = self.data['number of objects']
        self.epsilon = 1
        self.random_count = random.uniform(0, 1) 
        self.epsilon_min = 0.001

    def playing(self, action, bool=False):
        self.game.playing(action, bool, self.is_training)

    def epsilon_greedy(self, state):
        self.epsilon = max(
            self.epsilon_min,
            self.epsilon - 0.000005
        )

        if random.random() < self.epsilon:
            return random.randint(0, 1)

        with torch.no_grad():
            q_values = self.policy_net(state)

        return q_values.argmax(dim=1).item()

   
    def get_state(self):
        dino = self.game.dinosaur
        
        # Берём ближайшее препятствие
        if self.game.Obj.obstacles:
            obstacles = sorted(self.game.Obj.obstacles, key=lambda o: o[1].x)
            rect = obstacles[0][1]
            dist = (rect.x - dino.x) / 900.0
            obs_y = rect.y / 300.0
            obs_h = rect.height / 100.0
        else:
            dist = 1.5     
            obs_y = 0.0
            obs_h = 0.0

        state = [
            dino.y / 300.0,
            float(self.game.Obj.jump),
            self.game.Obj.jump_frame / 40.0,   
            dist,                             
            obs_y,
            obs_h,
        ]

        return torch.tensor(state, dtype=torch.float32).unsqueeze(0)
        
    def update_data(self):
        self.data = self.game.get_result()
        self.point = self.data['point']
        self.dinosaur_coordinate = self.data['dinosaur coordinate']
        self.objects_coordinate = self.data['objects coordinate']
        self.number_of_objects = self.data['number of objects']

    def store_transition(self, state, action, reward, next_state, done):
        self.replay_buffer.append((state, action, reward, next_state, done)) 

    def update_target(self):
        self.target_net.load_state_dict(self.policy_net.state_dict())

    def train_step(self):
        if not self.is_training:
            return 
        
        if self.batch_size > len(self.replay_buffer):
            return

        batch = random.sample(self.replay_buffer, self.batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        states = torch.cat(states)

        actions = torch.tensor(actions, dtype=torch.long).unsqueeze(1)

        rewards = torch.tensor(rewards, dtype=torch.float32).unsqueeze(1)

        next_states = torch.cat(next_states)

        dones = torch.tensor(dones, dtype=torch.float32).unsqueeze(1)

        
        current_q_values = self.policy_net(states).gather(
            1, actions.long().view(-1, 1)
        )

        with torch.no_grad():
            next_actions = self.policy_net(next_states).argmax(
                dim=1, keepdim=True
            )

            next_q_values = self.target_net(next_states).gather(
                1, next_actions
            )

            target_q_values = rewards.view(-1, 1) + (
                self.gamma
                * next_q_values
                * (1 - dones.view(-1, 1))
            )

        loss = self.criterion(current_q_values, target_q_values)

        self.optimizer.zero_grad()
        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            self.policy_net.parameters(), 10
        )

        self.optimizer.step()

            

class DinoNeuralNetwork(nn.Module):
    def __init__(self, layer_size):
        super().__init__()
        self.layers = nn.ModuleList()
        self.activations = nn.ModuleList()
        for i in range(len(layer_size) - 1):
            self.layers.append(nn.Linear(layer_size[i], layer_size[i+1]))
            if i < len(layer_size) - 2:
                self.activations.append(nn.ReLU())
            else:
                self.activations.append(nn.Identity())

    def forward(self, X):
        out = X
        for layer, activation in zip(self.layers, self.activations):
            out = layer(out)
            out = activation(out)

        return out
    
