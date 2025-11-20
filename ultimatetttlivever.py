import sys
from termcolor import colored, cprint

size = 3
gdepth = 3 #gdepth >4 is not supported and frankly, not recommended
cipherencoder = [7, 6, 67, 7, 67]

def iterator(l):
	while True:
		yield from l

def powercheck(a,b): #powercheck! how many times does a go into b, power-wise?
	if a == 0:
		return gdepth
	if a%b == 0:
		return powercheck(a//b,b)+1
	return 0
	
ver = ["","|","]","/","%"]
col = [0,100,150,200,255]
def verticalwallprint(a,b,white = False):
	k = powercheck(a,b)
	if k!=0:
		cprint(ver[k], (col[k],col[k],col[k]), (col[k],col[k],col[k]), end = "")

hor = ["","-","+","=",">"]
def horizontalwallprint(a,b,depth, white = False):
	k = powercheck(a,b)
	if k!=0:
		for x in range(size**(depth)+size**(depth-1)+1):
			cprint(hor[k], (col[k],col[k],col[k]), (col[k],col[k],col[k]), end = "")
		print("")


def initlist(a,c,depth):   #recursively modifies empty list c to have depth layers with a entries per layer
	if depth > 0:
		for i in range(a):
			c.append([])
			initlist(a,c[i],depth-1)

def injlist(biglist, list, injection): #injects injection into the coordinates from list, in biglist
	if len(list) == 1:
		biglist[list[0]] = injection
	else:
		injlist(biglist[list[0]],list[1:],injection)

def chkgrid(grid, list): #checks grid list, returns the grid at the coordinates
	if len(list) == 2:
		return grid.children[list[0]][list[1]]
	else:
		return chkgrid(grid.children[list[0]][list[1]],list[2:])

def backwards(k): #reverses lists for my nefarious purposes
	s = []
	for i in range(len(k)):
		s.append(k[-i-1])
	return s

#this effectively takes in the nested coord basis and returns the coordinates as lists
def finder(k): #a generator that tidies the output of the one within into tuples
	def findher(l): #a generator that yields lists: the first element is the value and the rest are the coordinates
		if type(l) != list:
			yield [l]
		else:
			for i in range(len(l)):
				yield from [t+[i] for t in findher(l[i])] #adds the coordinate onto the right, inverting them
	for i in findher(k):
		yield i[0], backwards(i[1:]) #first one is the value, second one is the coordinates back in order


def convert(l): #converts lists into x and y coordinates using exponentation
	def x(l):
		if len(l) == 1:
			return l[0]
		return l[0] + size*x(l[2:])
	
	def y(l):
		if len(l) == 2:
			return l[0]
		return l[0] + size*y(l[2:])
	
	return x(backwards(l)[1:]), y(backwards(l))

def weightavgcol(a,b,weight):
	r1,g1,b1 = a
	r2,g2,b2 = b
	return((r1+weight*r2)//(1+weight),(g1+weight*g2)//(1+weight),(b1+weight*b2)//(1+weight))

def printtile(tile, col, mix = False, weightavg= 0.5):
	if tile.parent.parentalocc():
		override = tile.parent.parentalocc().colour
		a, b, c = override
		override = a//1.8,b//1.8,c//1.8
		over = a//2,b//2,c//2
		if mix == True:
			over = weightavgcol(over,col,weightavg)
	else:
		override, over = False, False
	if tile.player:
		cprint(tile.player.letter, (override or tile.player.colour), (over or col), end = "") ##ADD COLOUR LATER!!!##
	else:
		cprint(0, (override or "black"), (over or col), end = "")

def downdiag(size):
	for i in range(size):
		yield i,i

def updiag(size):
	for i in range(size):
		yield i,size-1-i

def loadboard(k): # takes a save string and loads the board
	k = iguessshedidntdoanything(k, cipherencoder)
	k = k.split("/")
	size, depth = int(k.pop(0)), int(k.pop(0))
	playerlist = []
	a = int(k.pop(0))
	for i in range(a):
		name = k.pop(0)
		colour = (int(k.pop(0)),int(k.pop(0)),int(k.pop(0)))
		tb = int(k.pop(0))
		playerlist.append(Player(name, colour))
		playerlist[-1].tb = tb
	b = Board(depth, size, playerlist)
	g = Grid(0,0,size,depth,b,None)
	b.bindgrid(g)
	a = int(k.pop(0))
	for i in range(a):
		name = k.pop(0)
		depth = int(k.pop(0))
		c = int(k.pop(0))
		goords = []
		for i in range(c):
			goords.append(int(k.pop(0)))
		c = int(k.pop(0))
		nextlock = []
		for i in range(c):
			nextlock.append(int(k.pop(0)))
		names = [p.name for p in playerlist]
		ind = names.index(name)
		b.moves.append(Move(b,playerlist[ind],goords, depth,nextlock))
		chkgrid(g, goords).place(playerlist[ind])
		print(playerlist[ind].name)
	b.curplay = int(k.pop(0))
	return b, g

def cipheriter(lis):
	while True:
		yield from lis

def seizehercipher(text, lis):
	c = cipheriter(lis)
	b = ""
	for char in text:
		b = b+chr((ord(char) - 47 + next(c))%75+47)
	return b

def iguessshedidntdoanything(text, lis):
	c = cipheriter(lis)
	b = ""
	for char in text:
		b = b+chr((ord(char) - 47 - next(c))%75+47)
	return b		

class Grid:

	def __init__(self, x, y, size, depth, board, parent):
		self.depth = depth
		self.board = board
		self.size = size
		self.x = x
		self.y = y
		self.children = []
		self.xiblings = []
		self.yiblings = []
		self.dblings = []
		self.ublings = []
		self.parent = parent
		if self.depth > 0: #if more layers can be added, initialize children in the grid
			initlist(self.size,self.children,2)
			for a in range(self.size):
				for b in range(self.size):
					self.children[a][b] = Grid(a,b,size,depth-1,board,self) #initializes all children

			for a in range(self.size): #initializes xiblings for all children (same x-coordinate)
				for b in range(self.size):
					unused = [c for c in range(self.size) if c!=b]
					for c in unused:
						self.children[a][b].xiblings.append(self.children[a][c])

			for a in range(self.size): #initializes yiblings for all children (same y-coordinate)
				for b in range(self.size):
					unused = [c for c in range(self.size) if c!=b]
					for c in unused:
						self.children[b][a].yiblings.append(self.children[c][a])

			for a in updiag(self.size):
				for b in updiag(self.size):
					if a != b:
						x1,y1 = a
						x2,y2 = b
						self.children[x1][y1].ublings.append(self.children[x2][y2])
			
			for a in downdiag(self.size):
				for b in downdiag(self.size):
					if a != b:
						x1,y1 = a
						x2,y2 = b
						self.children[x1][y1].dblings.append(self.children[x2][y2])

		else:
			self.parent.map2board(board, [self.x, self.y], self) #if the Grid is childless, map it to the board

		self.player = None #starts empty
	
	def __repr__(self):
		return f"Grid({self.x}, {self.y})"
		
	def map2board(self, board, coords, square): #this helps the mapping recurse upwards
		if self.depth != gdepth:
			self.parent.map2board(board, [self.x,self.y]+coords, square)
		else:
			injlist(board.coords, coords, square)
	
	def goords(self): #returns a Grid's coordinates as a one-layered list of length (gdepth-depth)*2
		if self.depth == gdepth - 1:
			return [self.x,self.y]
		return self.parent.goords()+[self.x,self.y]

	def tiebreaker(self):
		d = {p:0 for p in self.board.playerlist}
		for lay1 in self.children:
			for child in lay1:
				d[child.player] += 1
		if max(d, key = d.get) == max(reversed(d), key = d.get):
			return self.capture(max(d, key=d.get))
		else:
			k = [a for a in d if d[a] == max(d.values())]
			g = min(k, key = lambda x: x.tb)
			g.tb += 1
			return self.capture(g)

	def fullparent(self):
		valid = True
		for b in self.parent.children:
			valid = valid and all([a.player for a in b])
		return valid

	def place(self, player): # the capture method for tiles with depth == 0, also returns no of capture cascades
		self.player = player
		if self.checkblings(player):
			return self.parent.capture(player)
		if self.fullparent():
			return self.parent.tiebreaker() #edge case: placing a tile causes you to lose the square???
		return (0, (self.x, self.y))

	def capture(self, player): #only triggers for tiles with depth > 0, customize later, also returns above
		if self.depth == gdepth:
			player.win()
		self.player = player
		if self.checkblings(player):
			a = self.parent.capture(player)
			return (a[0]+1, a[1])
		return (1, (self.x, self.y))

	def checkblings(self, player): #checks if the current player has won a grid
		k = False
		if self.x == self.y:
			k = k or all([b.player == player for b in self.dblings])
		if self.x == self.size-1-self.y:
			k = k or all([b.player == player for b in self.ublings])
		k = k or all([x.player == player for x in self.xiblings]) or all([y.player == player for y in self.yiblings])
		return k
	
	def parentalocc(self): #checks if any parents are occupied
		if self.player == None:
			if self.depth == gdepth:
				return None
			return self.parent.parentalocc()
		return self.parent.parentalocc() or self.player #prioritizes higher parents
			
class Board:
	def __init__(self, depth, size, playerlist):
		self.depth = depth
		self.size = size
		self.restriction = []
		self.fullrestriction = []
		self.softrestriction = []
		self.coords = []
		initlist(self.size,self.coords,depth*2)
		self.coolcoords = []
		initlist(self.size**depth,self.coolcoords,2)
		for a in range(self.size**(depth)):
			for b in range(self.size**(depth)):
				self.coolcoords[a][b] = 0 #both coords and coolcoords store Grids!!
		self.updatecoolcoords()
		self.playerlist = playerlist
		self.moves = []
		self.grid = None
		self.curplay = 0
		self.player = self.playerlist[self.curplay]

	def bindgrid(self, grid):
		self.grid = grid

	def print(self, colour, restriction): #HAHA TAKE THAT PYTHON DESIGNERS
		r,g,b = colour
		colour = (r+255)//2, (g+255)//2, (b+255)//2
		colou = r//2, g//2, b//2

		self.updatecoolcoords() #update first :)
		for y in range(self.size**(self.depth)):

			horizontalwallprint(y,self.size,self.depth)
					
			for x in range(self.size**(self.depth)):
				mix, wavg = False, 0.5
				if (self.fullrestriction[0] <= x < self.fullrestriction[0]+self.fullrestriction[2]) and (self.fullrestriction[1] <= y < self.fullrestriction[1]+self.fullrestriction[2]):
					if (restriction[0] <= x < restriction[0]+restriction[2]) and (restriction[1] <= y < restriction[1]+restriction[2]):
						col, mix, wavg = colour, True, 0.5
					else:
						col, mix, wavg  = colou, True, 0.3
				else:
					col = (0,0,0)
				verticalwallprint(x,self.size,self.depth)

				printtile(self.coolcoords[x][y], col, mix, wavg)

			verticalwallprint(self.size**self.depth,self.size,self.depth)	
			print("")

		horizontalwallprint(self.size**self.depth,self.size,self.depth)
		print("")
	
	def saveboard(self): #exports a save string
		k = f'{self.size}/{self.depth}/{len(self.playerlist)}/' #size/depth/length of player list
		for a in self.playerlist:
			k = k+f'{a.name}/{a.colour[0]}/{a.colour[1]}/{a.colour[2]}/{a.tb}/' #each player has name/colour/tiebreaker pity
		k += f'{len(self.moves)}/'#number of moves to unpack
		for a in self.moves:
			k += f'{a.player.name}/{a.depth}/{len(a.goords)}/'
			for b in a.goords:
				k += f'{b}/'
			k+= f'{len(a.nextlock)}/'
			for b in a.nextlock:
				k += f'{b}/'
		k += f'{self.curplay}/'
		return seizehercipher(k, cipherencoder)


	def updatecoolcoords(self): # this should be used exclusively for aesthetics/printing: no sane person would use this
		keygen = finder(self.coords) #im losing it
		for (a,b) in keygen:
			x,y = convert(b)
			self.coolcoords[x][y] = a

	def updaterestriction(self, list):
		self.restriction = list #restriction is the raw coordinates
		self.fullrestriction = self.restrict(list) #fullrestriction is 

	def restrict(self, list): #returns the place where the list starts, as well as a tolerance.
		b = list[:]
		tolerance = 1
		while len(b) < gdepth*2:
			tolerance *= self.size
			b.extend([0,0])
		x, y = convert(b)
		return [x,y,tolerance]
	
	def play(self):
		self.curplay += 1
		if self.curplay > len(self.playerlist) - 1:
			self.curplay = 0
		if self.moves:
			self.updaterestriction(self.moves[-1].nextlock)
		else:
			self.updaterestriction([])
		self.player = self.playerlist[self.curplay]
		locked = self.restriction
		escape = False
		while not escape:
			board.print(self.player.colour, self.restrict(locked))
			if len(locked) == gdepth*2:
				escape2 = False
				while not escape2:
					confirm = input("Type Y/y to confirm move, or N/n to cancel. Add 'save' with a space to retrieve the save string.")
					confirm = confirm.lower()
					if not confirm:
						print("Please enter as prompted.")
					else:
						if confirm[0] == 'y':
							targ = chkgrid(self.grid,locked)
							depth, location = targ.place(self.player) #win!!
							if depth == gdepth - 1:
								k = []
							else:
								k = locked[:-4-2*depth]+list(location)
								while k and chkgrid(self.grid,k).parentalocc(): #short-circuits if k is empty
									k = k[:-2]
							self.moves.append(Move(self, self.player, targ.goords(), depth, k))#adds move
							confirm = confirm.split()
							try:
								if confirm[1] == 'save':
									print(self.saveboard())
							except:
								print("", end = "")
							escape = True
							escape2 = True 
						elif confirm[0] == 'n':
							locked = locked[:-2]
							escape2 = True
						else:
							print("Please enter as prompted.")
			else:
				escape2 = False
				while not escape2:
					try:
						if len(locked)-len(self.restriction) != 0:
							coords = input("Enter x and y (separated with space, zero-indexed), or N/n to cancel.")
							coords = coords.lower().strip().split()
							if coords[0] == 'n':
								locked = locked[:-2]
								escape2 = True
								break
						else:
							coords = input("Enter x and y (separated with space, zero-indexed).")
							coords = coords.split()
						try:
							x, y = int(coords[0]), int(coords[1])
							if (0 <= x < self.size) and (0 <= y < self.size):
								if chkgrid(self.grid, locked+[x,y]).player == None:
									locked = locked+[x,y]
									escape2 = True
								else:
									print("This space is taken! Please try again.")
							else:
								print("Please follow the input instructions!")
						except:
							print("Please follow the input instructions!")
					except:
						print("Please follow the input instructions!")

class Player:
	won = False

	def __init__(self, name, colour):
		self.name = name
		self.letter = name[0]
		self.colour = colour
		self.tb = 0

	def __str__(self):
		return self.name

	def win(self):
		print(f"{self.name} wins! Great job!")
		Player.won = True
		for i in board.moves:
			print(i)
		exit()

class Move:
	def __init__(self, board, player, goords, depth, nextlock):
		self.player = player
		self.board = board
		self.goords = goords
		self.depth = depth
		self.nextlock = nextlock
	
	def report(self):
		k = f'{self.player.name} placed at {self.goords} (global basis {convert(self.goords)}). '
		p = self.depth
		c = self.goords[:]
		while p!=0:
			p -= 1
			c = c[2:]
			k += f'This captured {c}, or {convert(c)} in a x{board.size**(self.depth-p)} global basis. '
		if self.nextlock:
			k += f'The next turn was restricted to {self.nextlock}. '
		else:
			k += "There were no restrictions on the next turn. "
		return k

	def creport(self):
		k = f'{self.player.letter} -> {self.goords} ({convert(self.goords)}) '
		p = self.depth
		c = self.goords[:]
		while p!=0:
			p -= 1
			c = c[2:]
			k += f'x{c}, ({convert(c)}x{board.size**(self.depth-p)}) '
		if self.nextlock:
			k += f'R{self.nextlock}'
		else:
			k += "nR"
		return k
	
	def __str__(self):
		return self.creport()

escape = False
imp = False
while not escape:
	ans = input("Import game? N/Y: ")
	if ans.lower().strip() == "y":
		imp, escape = True, True
	if ans.lower().strip() == "n":
		escape = True
	if not escape:
		print('Please follow the prompt.')
if imp == True:
	escape = False
	while escape == False:
		try:
			ans = input("Paste import string: ")
			board, grid = loadboard(ans)
			escape = True
		except:
			print("Error - please try again or restart program")
else:
	david = Player("David", (185,130,15))
	hermione = Player("Hermione", (0, 77, 33))
	players = [hermione, david]

	board = Board(gdepth, size, players)
	grid = Grid(0,0,size,gdepth,board,None)
	board.bindgrid(grid)

while Player.won == False:
	board.play()