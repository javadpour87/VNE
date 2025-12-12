import time
import csv
from os import listdir

from agent import *
from game import * 
from graph import *
from system import *


episodes=2000
Ns = list(range(1, 11))
Cs = list(range(2, 6))
Vs = list(range(1, 201, 5))

def write_rows(filename, rows):
	f = open(f"result/{filename}.csv", 'w+')
	writer = csv.writer(f)
	for row in rows:
		writer.writerow(row)
	f.close()

mode = input("Enter 1 for training the models, 2 for testing them, 3 for drawing graphs, 4 for training graphs, or a sequence of them: ")

if '1' in mode:
	info = input("Enter model name or 0 for training all: ").lower()
	if info == '0' or info == 'trlvne' or info == 'trl-vne':
		for N in Ns:
			for C in Cs:
				game = TRLVNE(N, C)
				agent = Agent(game, f"TRL-VNE N={N} C={C}")
				agent.train(episodes=episodes)
	if info == '0' or info == 'mlrl':
		for N in Ns:
			game = MLRL(N)
			agent = Agent(game, f"MLRL N={N}")
			agent.train(episodes=episodes)
	if info == '0' or info == 'deepvine':
		for N in Ns:
			game = DeepViNE(N)
			agent = Agent(game, f"DeepViNE N={N}")
			agent.train(episodes=episodes)
	if info == '0' or info == 'pnvne':
		for N in Ns:
			game = PNVNE(N)
			agent = Agent(game, f"PNVNE N={N}")
			agent.train(episodes=episodes)

if '2' in mode:
	################################################## all
	N = 6
	V = 1000
	models = [f"TRL-VNE N={N} C=2", f"TRL-VNE N={N} C=3", f"TRL-VNE N={N} C=4", f"TRL-VNE N={N} C=5", f"MLRL N={N}", f"PNVNE N={N}", f"DeepViNE N={N}"]
	max_list = []
	for model in models:
		print(f"\r{models.index(model)+1}/{len(models)}     ", end='')
		best_successful_mappings = 0
		sys = System(N, V)
		if 'TRL-VNE' in model:
			if 'C=2' in model:
				C = 2
			elif 'C=3' in model:
				C = 3
			elif 'C=4' in model:
				C = 4
			else:
				C = 5
			game = TRLVNE(N, C, sys)
		elif 'MLRL' in model:
			game = MLRL(N, sys)
		elif 'PNVNE' in model:
			game = PNVNE(N, sys)
		elif 'DeepViNE' in model:
			game = DeepViNE(N, sys)
		agent = Agent(game, model)
		game.reset()
		agent.test()
		max_list.append(game.successful_mappings)
	print(max_list)
	max_rows = [['', 'Maximum number of supported requests'], [], [f"{i}" for i in models]]
	max_rows.append(max_list)
	write_rows('max-supported-bar', max_rows)
	
	################################################## different methods
	models = ['TRL-VNE', 'MLRL', 'PNVNE', 'DeepViNE']
	#time
	repeats = 10
	time_dict = dict()
	V = 1
	C = 5
	for N in Ns:
		time_dict[N] = []
		for model in models:
			sys = System(N, V)
			if model == 'TRL-VNE':
				game = TRLVNE(N, C, sys)
				agent = Agent(game, f"TRL-VNE N={N} C={C}")
			elif model == 'MLRL':
				game = MLRL(N, sys)
				agent = Agent(game, f"MLRL N={N}")
			elif model == 'PNVNE':
				game = PNVNE(N, sys)
				agent = Agent(game, f"PNVNE N={N}")
			elif model == 'DeepViNE':
				game = DeepViNE(N, sys)
				agent = Agent(game, f"DeepViNE N={N}")
			print(f"\r{Ns.index(N)+1}/{len(Ns)} {models.index(model)+1}/{len(models)}      ", end='')
			t = 0
			for r in range(repeats):
				game.reset()
				start_time = time.time()
				agent.test()
				total_time = (time.time() - start_time) * 1000
				t += total_time
			t = t * 1.0 / repeats
			time_dict[N].append(total_time)
	time_rows = [['Number of substrate nodes', 'Response time (ms)'], [], ['']+ [f"{i}" for i in models]]
	for key in time_dict:
		time_rows.append([key*10] + time_dict[key])
	write_rows('response-time-different-models-line', time_rows)
	#acceptance
	acceptance_dict = dict()
	N = 6
	C = 5
	sys = System(N, 1)
	fixed_n = []
	for n in sys.n:
		fixed_n.append(n)
	fixed_l = []
	for l in sys.l:
		fixed_l.append(l)
	for V in Vs:
		acceptance_dict[V] = []
		for model in models:
			sys = System(N, V, fixed_n, fixed_l)
			if model == 'TRL-VNE':
				game = TRLVNE(N, C, sys)
				agent = Agent(game, f"TRL-VNE N={N} C={C}")
			elif model == 'MLRL':
				game = MLRL(N, sys)
				agent = Agent(game, f"MLRL N={N}")
			elif model == 'PNVNE':
				game = PNVNE(N, sys)
				agent = Agent(game, f"PNVNE N={N}")
			elif model == 'DeepViNE':
				game = DeepViNE(N, sys)
				agent = Agent(game, f"DeepViNE N={N}")
			
			print(f"\r{Vs.index(V)+1}/{len(Vs)} {models.index(model)+1}/{len(models)}      ", end='')
			game.reset()
			agent.test()
			acceptance_dict[V].append(100.0 * game.successful_mappings / V)
	acceptance_rows = [['Number of arrived requests', 'Requests acceptance ratio (%)'], [], ['']+ [f"{i}" for i in models]]
	for key in acceptance_dict:
		acceptance_rows.append([key] + acceptance_dict[key])
	write_rows('acceptance-ratio-different-models-line', acceptance_rows)
	
	################################################## different coverings
	#time
	repeats = 10
	time_dict = dict()
	V = 1
	for N in Ns:
		time_dict[N] = []
		for C in Cs:
			sys = System(N, V)
			game = TRLVNE(N, C, sys)
			agent = Agent(game, f"TRL-VNE N={N} C={C}")
			print(f"\r{Ns.index(N)+1}/{len(Ns)} {Cs.index(C)+1}/{len(Cs)}      ", end='')
			t = 0
			for r in range(repeats):
				game.reset()
				start_time = time.time()
				agent.test()
				total_time = (time.time() - start_time) * 1000
				t += total_time
			t = t * 1.0 / repeats
			time_dict[N].append(total_time)
	time_rows = [['Number of substrate nodes', 'Response time (ms)'], [], ['']+ [f"C = {i}" for i in Cs]]
	for key in time_dict:
		time_rows.append([key*10] + time_dict[key])
	write_rows('response-time-different-c-line', time_rows)
	#acceptance
	acceptance_dict = dict()
	N = 6
	sys = System(N, 1)
	fixed_n = []
	for n in sys.n:
		fixed_n.append(n)
	fixed_l = []
	for l in sys.l:
		fixed_l.append(l)
	for V in Vs:
		acceptance_dict[V] = []
		for C in Cs:
			sys = System(N, V, fixed_n, fixed_l)
			game = TRLVNE(N, C, sys)
			agent = Agent(game, f"TRL-VNE N={N} C={C}")
			print(f"\r{Vs.index(V)+1}/{len(Vs)} {Cs.index(C)+1}/{len(Cs)}      ", end='')
			game.reset()
			agent.test()
			acceptance_dict[V].append(100.0 * game.successful_mappings / V)
	acceptance_rows = [['Number of arrived requests', 'Requests acceptance ratio (%)'], [], ['']+ [f"C = {i}" for i in Cs]]
	for key in acceptance_dict:
		acceptance_rows.append([key] + acceptance_dict[key])
	write_rows('acceptance-ratio-different-c-line', acceptance_rows)
	print("Part 2 finished.        ")

if '3' in mode:
	files = listdir('result/')
	for f in files:
		if len(f) < 4:
			continue
		if f[-4:] != '.csv':
			continue
		if 'best' in f:
			continue
		f = f[:-4]
		if 'line' in f:
			line_graph(f)
		elif 'bar' in f:
			bar_graph(f)
	print("Part 3 finished.")

if '4' in mode:
	N = 6
	V = 10
	sys = System(N, V)
	score_dict = dict()
	episodes = 10
	for e in range(episodes):
		score_dict[e] = []
	for C in Cs:
		game = TRLVNE(N, C, sys)
		agent = Agent(game, f"temp")
		agent.train(episodes=episodes)
		for e in range(episodes):
			score_dict[e].append(agent.scores[e])
	score_rows = [['Number of episodes', 'Rewarded score'], [], ['']+ [f"C = {i}" for i in Cs]]
	for key in score_dict:
		score_rows.append([key] + score_dict[key])
	write_rows('rewarded-scores-different-c-line', score_rows)
