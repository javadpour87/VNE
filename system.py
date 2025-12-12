import random

class System:
	max_n = 30
	max_np = 10 
	max_l = 10
	max_lp = 7
	no_edge_prob = 2
	def __init__(self, N, V, n=None, l=None):
		self.N = N
		self.V = V
		if n == None:
			self.n = []
			for i in range(self.N):
				self.n.append(random.randint(1, System.max_n))
		else:
			self.n = n
		if l == None:
			self.l = []
			for i in range(self.N):
				self.l.append([])
				for j in range(self.N):
					self.l[-1].append(0)
			for i in range(self.N):
				for j in range(i + 1, self.N):
					if i != j:
						r = random.randint(0,System.no_edge_prob)
						if r == 0:
							self.l[i][j] = 0
						else:
							self.l[i][j] = random.randint(0, System.max_l)
						self.l[j][i] = self.l[i][j]
		else:
			self.l = l
		self.v = []
		for i in range(self.V):
			self.v.append([random.randint(1, System.max_np), random.randint(1, System.max_lp), 0])
	def copy(self):
		new_system = System(self.N, self.V)
		new_system.n = []
		for i in self.n:
			new_system.n.append(i)
		new_system.l  = []
		for i in self.l:
			new_system.l.append(i)
		new_system.v = []
		for i in self.v:
			new_system.v.append(i)
		return new_system
	def minor_mapping(self, a, v):
		new_system = self.copy()
		if self.n[a] >= self.v[v][0]:
			new_system.v[v][2] = a
			new_system.n[a] = new_system.n[a] - self.v[v][0]
		else:
			remained = self.v[v][0] - self.n[a]
			for i in range(self.N - 1):
				neighbors = self.nei(a, i)
				for ne in neighbors:
					shortest = self.path(a, ne)
					if self.min(shortest) < self.v[v][1]:
						continue
					if remained >= self.n[ne]:
						new_system.n[ne] = 0
						remained -= self.n[ne]
					else:
						new_system.n[ne] = new_system.n[ne] - remained
						remained = 0
					for j in range(len(shortest) - 1):
						new_system.l[shortest[j]][shortest[j+1]] = new_system.l[shortest[j]][shortest[j+1]] - self.v[v][1]
					if remained == 0:
						break
				if remained == 0:
					break
			if remained != 0:
				new_system = self.copy()
			else:
				new_system.v[v][2] = a
		return new_system
	def adj(self, i, j):
		if self.l[i][j] != 0:
			return 1
		return 0
	def deg(self, i):
		out = 0
		for j in range(self.N):
			out += self.adj(i, j)
		return out
	def wdeg(self, i):
		out = 0
		for j in range(self.N):
			out += self.l[i][j]
		return out
	def leaf(self, i):
		if self.deg(i) == 1:
			return 1
		return 0
	def max(self, i):
		max_l = 0
		for j in range(self.N):
			for k in range(j + 1, self.N):
				if self.l[j][k] > max_l:
					max_l = self.l[j][k]
		for j in range(self.N):
			if self.l[i][j] == max_l:
				return 1
		return 0
	def min(self, p):
		min_l = System.max_l
		for i in range(len(p) - 1):
			if self.l[p[i]][p[i+1]] < min_l:
				min_l = self.l[p[i]][p[i+1]]
		return min_l
	def get_all_paths_recursive(self, source, destination, visited, path, paths):
		visited[source] = True
		path.append(source)
		if source == destination:
			paths.append([])
			for p in path:
				paths[-1].append(p)
		else:
			for i in range(self.N):
				if self.adj(source, i) == 1:
					if not visited[i]:
						self.get_all_paths_recursive(i, destination, visited, path, paths)
		path.pop()
		visited[source] = False
	def get_all_paths(self, source, destination):
		paths = []
		path = []
		visited = [False]*(self.N)
		self.get_all_paths_recursive(source, destination, visited, path, paths)
		return paths
	def get_unweighted_shortest_path(self, source, destination):
		paths = self.get_all_paths(source, destination)
		min_length = self.N
		shortest_path = []
		for path in paths:
			if len(path) < min_length:
				min_length = len(path)
				shortest_path = path
		return shortest_path
	def get_weighted_shortest_path(self, source, destination):
		paths = self.get_all_paths(source, destination)
		min_length = self.N * System.max_l
		shortest_path = []
		for path in paths:
			path_length = 0
			for i in range(len(path) - 1):
				path_length += self.l[path[i]][path[i+1]]
			if path_length < min_length:
				min_length = path_length
				shortest_path = path
		return shortest_path
	def path(self, i, j):
		paths = self.get_all_paths(i, j)
		min_length = self.N
		shortest_path = []
		for path in paths:
			if len(path) < min_length:
				min_length = len(path)
				shortest_path = path
			elif len(path) == min_length:
				if self.min(path) > self.min(shortest_path):
					shortest_path = path
		return shortest_path
	def len(self, i, j):
		return len(self.path(i, j))
	def wlen(self, i, j):
		out = 0
		path = self.path(i, j)
		for k in range(len(path) - 1):
			out += self.l[path[k]][path[k + 1]]
		return out
	def nei(self, i, j):
		out = []
		for k in range(self.N):
			if self.len(i, k) == j:
				out.append(k)
		for k in range(len(out) - 1):
			for m in range(k + 1, len(out)):
				len1 = self.wlen(out[k], i)
				len2 = self.wlen(out[m], i)
				if len1 < len2:
					temp = out[m]
					out[m] = out[k]
					out[k] = temp
				elif len1 == len2:
					if self.n[k] < self.n[m]:
						temp = out[m]
						out[m] = out[k]
						out[k] = temp 
		return out
	def wnei(self, i):
		out = 0
		for j in range(self.N):
			if self.adj(i, j) == 1:
				out += self.n[j]
		return out
	
