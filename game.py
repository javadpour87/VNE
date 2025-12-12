import random 
from system import *

class Game:
	def __init__(self, N, sys=None):
		if sys == None:
			self.sys = System(N, 1)
		else:
			self.sys = sys
		self.original_sys = self.sys
		self.successful_mappings = 0
		self.action_space_n = self.sys.N
	def reset(self):
		self.sys = self.original_sys
		self.successful_mappings = 0
		self.move = 0
		self.score = 0
		return self.state
	@property
	def done(self):
		return (self.move >= self.sys.V)
	def render(self):
		return
	def step(self, action):
		new_system = self.sys.minor_mapping(action, self.move)
		reward = 0
		for i in range(new_system.N):
			for j in range(new_system.N):
				reward += new_system.l[i][j]
		if sum(self.sys.n) != sum(new_system.n):
			self.successful_mappings += 1
		self.sys = new_system
		self.move += 1
		self.score += reward
		return self.state, reward, self.done
	def rank(self, values):
		visited = []
		for i in range(self.sys.N):
			max_index = None
			for j in range(self.sys.N):
				if j in visited:
					continue
				if max_index == None or values[j] > values[max_index]:
					max_index = j
			visited.append(max_index)
		out = [0] * self.sys.N
		for i in range(self.sys.N):
			out[visited[i]] = i
		return out
	def gfeatures(self, C):
		assigned = []
		for c in range(1, C + 1):
			assigned.append([])
			size = int(self.sys.N / C)
			extra = 0
			if size * C < self.sys.N and c == C:
				extra = self.sys.N - size * C
			for i in range((c - 1) * size, c * size + extra):
				assigned[-1].append(i)
		g = []
		for c in range(C):
			node_sum = 0
			for node in assigned[c]:
				node_sum += self.sys.n[node]
			g.append(node_sum)
		for c in range(C - 1):
			for cc in range(c + 1, C):
				link_sum = 0
				for node in assigned[c]:
					for nodee in assigned[cc]:
						link_sum += self.sys.l[node][nodee]
				g.append(link_sum)
		return g		

class TRLVNE(Game):
	def __init__(self, N, C, sys=None):
		super().__init__(N, sys)
		self.C = C
		self.observation_space_n = self.sys.N * 6 + int(self.C * (self.C + 1) / 2)
		self.reset()
	@property
	def state(self):
		state = []
		n_values = self.sys.n
		n_ranks = self.rank(n_values)
		deg_values = [self.sys.deg(i) for i in range(self.sys.N)]
		deg_ranks = self.rank(deg_values)
		wdeg_values = [self.sys.wdeg(i) for i in range(self.sys.N)]
		wdeg_ranks = self.rank(wdeg_values)
		wnei_values = [self.sys.wnei(i) for i in range(self.sys.N)]
		wnei_ranks = self.rank(wnei_values)
		max_values = [self.sys.max(i) for i in range(self.sys.N)]
		max_ranks = self.rank(max_values)
		leaf_values = [self.sys.leaf(i) for i in range(self.sys.N)]
		leaf_ranks = self.rank(leaf_values)
		gs = self.gfeatures(self.C)
		state = n_ranks + deg_ranks + wdeg_ranks + wnei_ranks + max_ranks + leaf_ranks + gs
		return state

class MLRL(Game):
	def __init__(self, N, sys=None):
		super().__init__(N, sys)
		self.observation_space_n = self.sys.N * 2
		self.reset()
	@property
	def state(self):
		state = []
		n_values = self.sys.n
		n_ranks = self.rank(n_values)
		wdeg_values = [self.sys.wdeg(i) for i in range(self.sys.N)]
		wdeg_ranks = self.rank(wdeg_values)
		state = n_ranks + wdeg_ranks
		return state

class PNVNE(Game):
	def __init__(self, N, sys=None):
		super().__init__(N, sys)
		self.observation_space_n = self.sys.N * 2 + 2
		self.reset()
	@property
	def state(self):
		state = []
		n_values = self.sys.n
		n_ranks = self.rank(n_values)
		wdeg_values = [self.sys.wdeg(i) for i in range(self.sys.N)]
		wdeg_ranks = self.rank(wdeg_values)
		max_l = 0
		min_l = System.max_l
		for i in range(self.sys.N):
			for j in range(self.sys.N):
				if self.sys.l[i][j] > max_l:
					max_l = self.sys.l[i][j]
				if self.sys.l[i][j] < min_l:
					min_l = self.sys.l[i][j]
		state = n_ranks + wdeg_ranks + [max_l, min_l]
		return state

class DeepViNE(Game):
	def __init__(self, N, sys=None):
		super().__init__(N, sys)
		self.observation_space_n = self.sys.N * 1
		self.reset()
	@property
	def state(self):
		state = []
		n_values = self.sys.n
		n_ranks = self.rank(n_values)
		state = n_ranks
		return state
