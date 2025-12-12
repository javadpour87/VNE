import matplotlib.pyplot as plt
import csv

colors = ['darkslateblue', 'coral', 'seagreen', 'mediumvioletred', 'tab:brown', 'crimson', 'lightgreen', 'darkmagenta', 'slategray', 'gold', 'maroon']
markers = ['o', 'D', 's', '*', '>', 'X', '^', 'H', '<', 'v', 'p']
styles = ['-', '--', '-.', '-', '--', '-.', '-', '--', '-.']

def get_rows(name):
	filename = f"result/best-{name}.csv"
	f = open(filename, 'r') 
	reader = csv.reader(f, delimiter=',')
	rows = []
	for r in reader:
		rows.append(r)
	f.close()
	return rows

def common_graph(name, rows, ncols):
	plt.xlabel(rows[0][0])
	plt.ylabel(rows[0][1])
	if ncols != 0:
		plt.legend(bbox_to_anchor=(0., 1.01, 1., .102), loc='lower left', ncol=ncols, mode="expand", borderaxespad=0., fontsize=8)
	plt.savefig(f"result/{name}.pdf")
	plt.close()

def line_graph(name):
	rows = get_rows(name)
	categories = rows[2][1:]
	x = []
	for row in rows[3:]:
		x.append(int(row[0]))
	y = []
	for c in range(len(categories)):
		y.append([])
	for i in range(3, len(rows)):
		for j in range(1, len(rows[i])):
			y[j - 1].append(float(rows[i][j]))
	for c in range(len(categories)):
		plt.plot(x, y[c], label=categories[c], color=colors[c % len(colors)], linestyle=styles[c % len(styles)])
	common_graph(name, rows, 4)

def bar_graph(name):
	rows = get_rows(name)
	for r in range(1, len(rows)):
		rect = plt.bar(rows[r][0], float(rows[r][1]), color=colors[r % len(colors)])
		rect = rect[0]
		height = rect.get_height()
		label = f"{float(rows[r][1]):.2f}"
		plt.text(rect.get_x() + rect.get_width() / 2, height, label, ha="center", va="bottom", fontsize=9)
	plt.xticks(fontsize=6)
	common_graph(name, rows, 0)
