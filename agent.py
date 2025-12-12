import torch 
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.distributions import Categorical
import os
import math

class Actor(nn.Module):
	def __init__(self, env):
		super(Actor, self).__init__()
		self.observations = env.observation_space_n
		self.actions = env.action_space_n
		self.layer1 = nn.Linear(self.observations, 128)
		self.layer2 = nn.Linear(128, 256)
		self.layer3 = nn.Linear(256, 256)
		self.layer4 = nn.Linear(256, self.actions)
		self.optimizer = optim.Adam(self.parameters())
	def forward(self, state, env=None):
		l1 = F.relu(self.layer1(state))
		l2 = F.relu(self.layer2(l1))
		l3 = F.relu(self.layer3(l2))
		probs = F.softmax(self.layer4(l3), dim=-1)
		return Categorical(probs)

class Critic(nn.Module):
	def __init__(self, env):
		super(Critic, self).__init__()
		self.observations = env.observation_space_n
		self.layer1 = nn.Linear(self.observations, 128)
		self.layer2 = nn.Linear(128, 256)
		self.layer3 = nn.Linear(256, 256)
		self.layer4 = nn.Linear(256, 1)
		self.optimizer = optim.Adam(self.parameters())
	def forward(self, state):
		l1 = F.relu(self.layer1(state))
		l2 = F.relu(self.layer2(l1))
		l3 = F.relu(self.layer3(l2))
		l4 = self.layer4(l3)
		return l4

class Agent:
	actor_path = 'model/actor-'
	critic_path = 'model/critic-'
	model_postfix = '.pkl'
	def __init__(self, env, name):
		self.env = env
		self.name = name
		self.scores = []
	def train(self, episodes, gamma=0.99, log=True):
		actor = Actor(self.env)
		critic = Critic(self.env)
		avg_score = 0
		first_avg_score = None
		last_avg_score = None
		for e in range(episodes):
			log_probs = []
			values = []
			rewards = []
			masks = []
			state = self.env.reset()
			while True:
				state = torch.FloatTensor(state)
				dist = actor(state, self.env)
				value = critic(state)
				action = dist.sample()
				next_state, reward, done = self.env.step(action)
				log_prob = dist.log_prob(action).unsqueeze(0)
				log_probs.append(log_prob)
				values.append(value)
				rewards.append(torch.tensor([reward], dtype=torch.float))
				masks.append(torch.tensor([1 - done], dtype=torch.float))
				state = next_state
				if done:
					score = self.env.score
					avg_score = e * avg_score + score
					avg_score = avg_score / (e + 1)
					if (e + 1) % 100 == 0:
						last_avg_score = avg_score
						if first_avg_score == None:
							first_avg_score = avg_score
					if log:
						message = f"\rTraining {self.name}: {e+1}/{episodes}"
						if first_avg_score != None:
							message += f" -- firstAvgScore: {first_avg_score:.2f}"
						if last_avg_score != None:
							message += f" -- lastAvgScore: {last_avg_score:.2f}"
						message += f" -- avgScore: {avg_score:.2f}       "
						print(message, end="")
					break
			next_state = torch.FloatTensor(next_state)
			next_value = critic(next_state)
			returns = []
			R = next_value
			for step in reversed(range(len(rewards))):
				R = rewards[step] + gamma * R * masks[step]
				returns.insert(0, R)
			log_probs = torch.cat(log_probs)
			returns = torch.cat(returns).detach()
			values = torch.cat(values)
			advantage = returns - values
			actor_loss = -1 * (log_probs * advantage.detach()).mean()
			critic_loss = advantage.pow(2).mean()
			actor.optimizer.zero_grad()
			critic.optimizer.zero_grad()
			actor_loss.backward()
			critic_loss.backward()
			actor.optimizer.step()
			critic.optimizer.step()
			self.scores.append(self.env.score)
		torch.save(actor, Agent.actor_path + self.name + Agent.model_postfix)
		torch.save(critic, Agent.critic_path + self.name + Agent.model_postfix)
		if log:
			print("\nTraining " + str(self.name) + " finished!")	
	def test(self, log=False):
		if not os.path.exists(Agent.actor_path + self.name + Agent.model_postfix) or not os.path.exists(Agent.critic_path + self.name + Agent.model_postfix):
			print('You should first train the model!')
			return
		actor = torch.load(Agent.actor_path + self.name + Agent.model_postfix)
		state = self.env.state
		while True:
			state = torch.FloatTensor(state)
			action = actor(state, self.env).sample()
			next_state, reward, done = self.env.step(action)
			state = next_state
			if done:
				if log:
					print(f"Test score for {self.name}: {self.env.score}")
				break
		if log:
			print("Agent " + str(self.name) + " finished!")
