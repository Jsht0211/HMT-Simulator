#fake HMT simulator
#Joe 12 - 2 - 2026

#modules
import os
import time
import random
import math



#constants
HEAD = [1]
ERROR = [1, 3, 31]
SUCCESS = [1, 32]
CAMWID = 10
CAMHEI = 15

LOADL = 7 #lower bound of dropping load
LOADU = 18
FRUITL = 3
FRUITU = 8



#variables not using classes
obj = [] #use list to store the objects
load = 0
fruit = 0
trBound = [CAMWID - 1, CAMHEI - 1] #top right bound
blBound = [0, 0] #bottom left bound
camX = 0 #camera X
camY = 0 #camera Y



#functions not using classes
def clr():
    os.system("cls" if os.name == "nt" else "clear")

def style(s, st: list):
    s = str(s)
    return f"\033[{';'.join(map(str, st))}m{s}\033[0m"
    
def ln():
    print("-"*30)
    
def prt(msg, const=[0]):
    ln()
    print(style(msg, const))
    ln()

def quit(msg="Press enter to quit"):
    prt(msg, [3])
    input()
    
def scan(cls=int, msg="Please enter: ", l=None, r=None):
    while True:
        try:
            res = cls(input(msg))
            if (l is None): return res
            if (res >= l and res <= r): return res
            prt("Input out of range, please input again", ERROR)
        except:
            prt("Data invalid, please input again", ERROR)

def genPos():
    used = set()
    for i in obj:
        used.add((i.x, i.y))
    while True:
        x = random.randint(blBound[0], trBound[0])
        y = random.randint(blBound[1], trBound[1])
        if (x, y) not in used:
            return (x, y)
            


#classes
class ShopItem:
    def __init__(self, name, price, left, description):
        self.name = name
        self.price = price
        self.left = left
        self.description = description

class Obj:
    def __init__(self, x, y, maxhp, dmg, name, movable):
        self.x = x
        self.y = y
        self.maxhp = maxhp
        self.hp = maxhp
        self.dmg = dmg
        self.name = name
        self.movable = movable
        self.defR = 1 #defence rate, lower -> lower damage received
        self.dmgR = 1 #damage rate, higher -> higher damage caused
        self.enemy = None
    
    @classmethod
    def randInit(cls):
        return cls(*genPos(), random.randint(1, 100), random.randint(1, 15), f"Obj#{len(obj)}", True)
    
    def __eq__(self, val):
        if type(val) == tuple or type(val) == list:
            return self.x == val[0] and self.y == val[1]
        elif type(val) == type(self):
            return vars(self) == vars(val)
        else:
            return False
            
    def __str__(self):
        res = ""
        for k, v in vars(self).items():
            if k == "enemy":
                res += f"{k}: {"None" if v is None else v.name}\n"
            else:
                res += f"{k}: {round(v, 3) if type(v) == float else v}\n"
        return res[:-1]
        
    def __repr__(self):
        return style(f"<{type(self).__name__}>\n", [1]) + str(self)
    
    def fixHp(self):
        if self.hp > self.maxhp:
            self.hp = self.maxhp
        if self.hp < 0:
            self.hp = 0
    
    def move(self, x, y):
        if (self.x + x, self.y + y) not in obj:
            self.x += x
            self.y += y
            return True
        return False

    def moveTo(self, o, dir=1):
        dx = o.x - self.x
        dy = o.y - self.y
        mx = (0 if dx == 0 else dx // abs(dx)) * dir
        my = (0 if dy == 0 else dy // abs(dy)) * dir
        
        if abs(dx) >= abs(dy):
            if not self.move(mx, 0):
                self.move(0, my)
        else:
            if not self.move(0, my):
                self.move(mx, 0)

    def attack(self, o):
        o.hp -= self.dmg * self.dmgR * o.defR
        o.enemy = self
        
    def distTo(self, o):
        return math.sqrt((self.x - o.x) ** 2 + (self.y - o.y) ** 2)
        
class Labubu(Obj):
    def __init__(self, x, y, maxhp, dmg, name, load):
        super().__init__(x, y, maxhp, dmg, name, True)
        self.load = load
        self.defR = 0.9
    
    @classmethod    
    def randInit(cls):
        return cls(*genPos(), random.randint(40, 65), random.randint(5, 13), f"Labubu#{len(obj)}", random.randint(LOADL, LOADU))
        
class Tree(Obj):
    def __init__(self, x, y, maxhp, dmg, name, frt):
        super().__init__(x, y, maxhp, dmg, name, False)
        self.defR = 0.8
        self.fruit = frt
    
    @classmethod
    def randInit(cls):
        return cls(*genPos(), random.randint(10, 20), random.randint(0, 2), f"Tree#{len(obj)    }", random.randint(FRUITL, FRUITU))
        
class Hmt(Obj):
    def __init__(self, x, y, maxhp, dmg):
        super().__init__(x, y, maxhp, dmg, "Hmt", True)

class Fruit(Obj):
    def __init__(self, x, y, maxhp, dmg):
        super().__init__(x, y, maxhp, dmg, f"Fruit#{len(obj)}", False)


            
#variables using classes
shopItems = [
    ShopItem("Quit", 0, -1, "Quit the page"),
    ShopItem("Secret Array I", 1e9, -67, "Does nothing"),
    ShopItem("Shit", 1, -1, "Deduct your health by 1"),
    ShopItem("Kys", 300, 1, "Kill yourself"),
    ShopItem("Fruit", 2, -1, "Get a fruit"),
    ShopItem("Armour", 30, 3, "Decrease defR by 0.2"),
    ShopItem("Strength Potion", 40, 3, "Increase dmgR by 0.2"),
    ShopItem("Sword", 30, 2, "Increase dmg by 5"),
    ShopItem("Health Potion", 15, -1, "Increase health by 20")
]
symb = {
    Obj: chr(65532), #obj symbol
    Labubu: style('L', [93]),
    Tree: style('#', [92]),
    Hmt: style('@', [94]),
    Fruit: style('&', [35])
}
player = Hmt(CAMWID // 2, CAMHEI // 2, 100, 10)



#functions using classes
def getObj(x, y):
    for i in obj:
        if i == (x, y):
            return i
    return None    

def getSurr(x, y): #get surrounding
    return [
            (x + 1, y),
            (x + 1, y + 1),
            (x, y + 1),
            (x - 1, y + 1),
            (x - 1, y),
            (x - 1, y - 1),
            (x, y - 1),
            (x + 1, y - 1)
            ]

def genObjs(cls, num=1):
    for i in range(num):
        obj.append(cls.randInit())
        
def render(wid, hei):
    print("    ", end="")
    for i in range(wid):
        print(f"{camX + i:4}", end="")
    print()
    for j in range(hei):
        print(f"{camY + j:4}", end="")
        for i in range(wid):
            x = camX + i
            y = camY + j
            if (temp := getObj(x, y)) is not None:
                print(f"   {symb[type(temp)]}", end="")
            else:
                print("   .", end="")
        print()
        
def gametick(update):
    global load, fruit, player
    if update:
        for o in obj:
            if o is not player and type(o) != Fruit:
                if o.enemy is not None:
                    if type(o) == Labubu and o.enemy is not player and type(o.enemy) != Fruit and o.distTo(player) <= 5:
                        o.moveTo(player, -1)
                        continue
                    if o.distTo(o.enemy) < 2:
                        o.attack(o.enemy)
                    else:
                        if o.movable:
                            o.moveTo(o.enemy)
                else:
                    if type(o) == Labubu:
                        if o.distTo(player) <= 5:
                            o.moveTo(player, -1)
                            continue
                        for p in obj:
                            if type(p) == Tree:
                                if o.enemy is None:
                                    if o.distTo(p) <= 10:
                                        o.enemy = p
                                elif o.distTo(p) < o.distTo(o.enemy):
                                    o.enemy = p

            elif type(o) == Fruit:
                for p in obj:
                    if type(p) == Labubu and o.distTo(p) <= 40:
                        p.enemy = o

    for i in range(len(obj) - 1, -1, -1):
        o = obj[i]
        o.fixHp()
        if o.hp == 0:
            if o is player:
                gameover()
            else:
                if o.enemy is player:
                    if type(o) == Labubu:
                        load += o.load
                    elif type(o) == Tree:
                        fruit += o.fruit
                    elif type(o) == Fruit:
                        fruit += 1
                else:
                    o.enemy.hp += 2
                    o.enemy.fixHp()
                for j in obj:
                    if j.enemy is o:
                        j.enemy = None
                obj.pop(i)

def gameover():
    clr()
    prt("YOU LOST", [1, 3, 91])
    print(
"""\033[91mHmt's dead body was left on the ground. Maggots were crawling all over. The body remained there for a few days until some Labubus came and ate the rottening flesh. The bones became precious compost for the Trees. Hmt did not survive, but the LabubuLand still thrives.\033[0m"""
    )
    quit("Press enter to end the story")
    exit()

def helppage():
    clr()
    prt("Help Page", HEAD)
    print(
"""Commands and operations:
Move:
WASD

Attack:
E

Check out a position:
C

Use an item:
U""")
    ln()
    print(
"""Attributes:
x, y:
Coordinates of object

maxhp, hp:
Max health and current health of object

dmg:
Damage of object

name:
Name of object

movable:
Whether the object can move

defR, dmgR:
Defence rate and damage rate of object
self.dmg * self.dmgR * enemy.defR = damage caused to enemy

enemy:
Enemy of object, can be None

load: (Labubu only)
No. of loads dropped bu a Labubu when killed

fruit: (Tree only)
No. of fruit dropped by a tree when killed"""
    )
    ln()
    print(
"""Load shop:
You need to pay loads to buy things [crine emoji]"""
    )
    quit()

def checkout():
    ln()
    x = scan(int, "X position: ")
    y = scan(int, "Y position: ")
    o = getObj(x, y)
    clr()
    prt("Found Object", HEAD)
    print(repr(getObj(x, y)))
    quit()

def use():
    ln()
    c = scan(int, 
"""Choose the item to be used:
1. load
2. fruit
Please enter your choice: """, 
    1, 2)
    match c:
        case 1:
            useload()
        case 2:
            if fruit > 0:
                usefruit()
            else:
                prt("Not enough fruit", ERROR)
    quit()

def useload():
    global load, fruit, shopItems, player
    clr()
    prt("Load shop", HEAD)
    for i in range(len(shopItems)):
        item = shopItems[i]
        left = 'inf' if item.left < 0 else item.left
        print(f"{i}: {item.name} {style(f'[${item.price}]', [94])} amout left: {style(left, [92] if left else [91])}\n{style('Description:', [33])} {item.description}\n")

    c = scan(int, "Please enter the item you want to buy: ", 0, len(shopItems) - 1)
    b = shopItems[c]
    if load < b.price:
        prt("Not enough load", ERROR)
        return
    if b.left == 0:
        prt("Item already sold out", ERROR)
        return
    load -= b.price
    b.left -= 1
    match c:
        case 0:
            return
        case 1:
            return
        case 2:
            player.hp -= 1
        case 3:
            player.hp = 0
        case 4:
            fruit += 1
        case 5:
            player.defR -= 0.2
        case 6:
            player.dmgR += 0.2
        case 7:
            player.dmg += 5
        case 8:
            player.hp += 20

def usefruit():
    global fruit
    ln()
    c = scan(int, 
"""Choose how you want to use the fruit:
1. eat, heal 7 hp
2. place to attract Labubus 40 units around
Please enter your choice: """,
    1, 2)
    match c:
        case 1:
            player.hp += 7
            fruit -= 1
        case 2:
            ln()
            x = scan(int, "X position: ")
            y = scan(int, "Y position: ")
            if (temp := getObj(x, y)) is not None:
                prt("Position occupied", ERROR)
            else:
                obj.append(Fruit(x, y, 4, 0))

def ending():
    clr()
    prt("Ending", HEAD)

    print(
"""Hmt drunk the loads. He frowned, 'This tastes like unicorn's bile juice'

A change is slowly taking place on Hmt's body. First Hmt became bigger in size, and then he grew... horns? Hmt was shocked. He wanted to yell, but the voice coming out from his throat was deep and low.

'Moo, moo!' cried Hmt, but nobody responded.

Suddenly, Hmt heard a sound coming from the bushes nearby.

It was the rapper. 'Bro was really easily fooled. I told you not to trust the gay guy, but I didn't expect he may die!'

'Why did you deceive me? Was the gay man telling the truth?' asked Hmt, in deep anger and despair.

'Who knows? You've thrown him into the sea already, at least you didn't let him call you daddy' said the rapper.

'Then where is this place, isn't this LabubuLand?'

'This isn't LabubuLand, this is CradoodooLand! Nobody has ever went to the real LabubuLand... At least nobody has came back.'

'Then what are all these for? Just to troll a poor half-cow human?'

'Thats right, stupid. No one can turn a half-cow back to human. A half-cow can turn into a real cow, though. Suffer it!' said the rapper.

'What?!' Hmt cried hysterically.

At this very moment, a tray flying from miles away hit the head of the rapper. 

It was Ray!"""
    )

    quit("To be continued...")
    exit()



#main
#BG
clr()
prt("Background", HEAD)
print(
"""'Oh my,' sighed Hmt. Walking out of the hospital, he read through his body health check result again and again, still couldn't accept the fact that he had 4 stomachs.

The doctor gave him shocking news, 'I've been hesitating whether to tell you this or not, but... You have the genes of cows in your body. That's right, either your real mom or real dad mated with a cow. I'm really sorry about this (not really), but we have no idea how to make you back into pure human.'

The mind of Hmt right now is a total mess. 'Why is this happening to me? Who (what) is my actual mom/dad? What if I have the lifespan of a cow too? Oh wait I was born in 1823 and I am still alive now, so, maybe not. But what if I have a super body and never dies? Will I be caught by scientists to carry out experiments on me? Fuck!'

In the next few months, Hmt has been searching for ways to cure his so called disease, but there was no progress. Everyone was just frightened by his body. Hmt almost gave up, until he found a mysterious rapper.

'So Mr., do you really know how to turn me back to real human?' said Hmt.

'Maybe yes, maybe no, but first, let me hear your drum solo.'

Hmt went to a drum set put nearby for plot convenience and started to do a drum solo.

#$(-4:3:))#)#(*!;!$ (drum solo)

'Hmm, sounds ok, let me take my insect spray.
Insects, go away! Hip hip hooray!'

'That rap was so cringe' thought Hmt.

'Alright, if you want my secret cure, mind and body must be pure' said the rapper.

'How do you define pure?' asked Hmt.

'Let me read your mind, in there I shall find' responded the rapper.

The rapper walked close to Hmt and took out a crystal ball. He rubbed it and closed his eyes.

'Hmm... Wait what? Dare you say my rap was cringe? You will be suffering from the finge!'

'What is a finge?' thought Hmt.

'It's a... Um... Just shut the fuck up! I'm not gonna tell you the cure, never!'

'Please bro Im crine [crying emoji][crying emoji]' said Hmt.

'Ok, there's one and one only way, say \"HBD 16 years old\" 67 times and I will forgive you' said the rapper.

'SIX SEVEN!!!' yelled Hmt.

'SIX SEVEN!!!' yelled the rapper.

'I think that's reasonable. Ok, HBD 16 years old, HBD 16 years old...' Hmt repeated 67 times.

'I accept your sincerity, this is a real rarity. YOOOO!!! TRIPLE RHYME!!!' cried the rapper.

'Could you tell me the cure then?' said Hmt anxiously.

'Listen carefully to what I say. Towards West there is a way, on the road there's a lot of hay. In the end you'll find someone gay, saying that you should cross the bay. Do not believe what he says, turn to right and Ray may lay. OHHHHH THAT WAS SO FIRE!! Go ask Ray 'bout where's his prey, he shall respond with a map which's gray. Follow the map while holding a tray, into the LabubuLand there's the way. Dude I'm so fucking good at this shit.' said the rapper.

Hmt was so impressed  that his jaw dropped. He thanked the rapper and followed his instructions to the end of a road.

'Oh my god I just could't believe what I just saw' the gay man rolled his eyes, 'You mean there's literally a dull tech guy wearing a chechered shirt standing in front of me? That's just so offensive to my eyes'

Hmt's face went red but he calmed himself down. Out of curiousity, he asked the gay man how to go to LabubuLand.

'Oh my god I can't believe my ears. Are you telling me that there's someone in the world right now who doesn't know how to get to LabubuLand? I'm telling my bestie about this. Anyways, go straight across the bay and you'll find LabubuLand.' said the gay man

Hmt could't stand him anymore and threw him into the sea. He turned to the right and found a lying man.

'Hi Ray!' greeted Hmt.

Ray didn't respond.

'Umm... Where's your prey?' asked Hmt.

Ray's eyes suddently went open. He handed Hmt a gray map, which marked the position of LabubuLand.

'Thank you Ray, should I get a tray also?' questioned Hmt.

Ray didn't respond.

'Ok...' thought Hmt, 'Maybe I'll have to look for the tray myself.'

After searching for hours, there is still no clue where the tray is. Hmt decided to give up, so he went back to TST and stole a tray from the tuck shop.

Following the map while holding the tray, Hmt finally found the LabubuLand."""
)
quit("(You may scroll to the top to read from the beginning)\nPress enter to continue...")

#situation
clr()
prt("Situation", HEAD)
print(
"""You are Hmt. You are now in LabubuLand, trying to find a cure to turn you back to human. There are 2 creatures in this land: 

1. Trees. Some trees are attacktive while some are not. They don't attack you actively, unless you hit them. If you kill a tree, it drops fruit. Fruit can be used to heal your hp or attract Labubus.

2. Labubus. Labubus like to eat the fruit on Trees. Therefore, they will attack the Trees. Labubus are easily scared by you. They will always keep a distance of 5 units with you, unless you attack them or place a fruit to attract them. If you kill a Labubu, it drops loads, which is an important material. You can use it to buy items in the Load Shop, but the most important usage is to turn your body back to human. If you collect 300 loads, you can drink them to cure your body. Remember, there's only one chance!"""
)
quit("Press enter to continue...")

#start game
obj.append(player)
genObjs(Tree, 3)
indulge = False

while True:
    clr()

    if not indulge and load >= 300:
        print(
"""You have collected enough amount of loads. Would you like to: 

1. Drink them and cure your body
2. Keep indulging in the LabubuLand
"""
        )
        c = scan(int, "Please enter your choice: (This step is NOT reversable)", 1, 2)
        match c:
            case 1:
                ending()
            case 2:
                indulge = True
                clr()

    print(f"Position: ({player.x}, {player.y})")
    print(f"HP: {round(player.hp, 3)}/{player.maxhp}, DMG: {player.dmg}")
    print(f"No. of entities: {len(obj)}")
    print(f"Load: {load}, fruit: {fruit}")
    render(CAMWID, CAMHEI)
    print("\nWASD to move, E to attack, 'exit' to exit, 'help' for help page")
    c = scan(str, "Please enter your choice: ").lower()
    dx, dy = (0, 0)
    update = True
    match c:
        case 'w':
            dx, dy = (0, -1)
        case 's':
            dx, dy = (0, 1) 
        case 'a':
            dx, dy = (-1, 0)
        case 'd':
            dx, dy = (1, 0)
        case 'e':
            for x, y in getSurr(player.x, player.y):
                if (temp := getObj(x, y)) is not None:
                    player.attack(temp)
                    player.enemy = temp
        case "exit":
            exit()
        case "help":
            update = False
            helppage()
        case 'c':
            update = False
            checkout()
        case 'u':
            update = False
            use()
    player.move(dx, dy)
    rx, ry = player.x - camX, player.y - camY
    if rx < 0:
        camX -= CAMWID
    if rx >= CAMWID:
        camX += CAMWID
    if ry < 0:
        camY -= CAMHEI
    if ry >= CAMHEI:
        camY += CAMHEI
        
    if player.x > trBound[0]:
        trBound[0] += CAMWID
    if player.x < blBound[0]:
        blBound[0] -= CAMWID
    if player.y > trBound[1]:
        trBound[1] += CAMHEI
    if player.y < blBound[1]:
        blBound[1] -= CAMHEI
        
    gametick(update)
    if update:
        n = random.randint(1, 100)
        if n > 90:
            genObjs(Labubu, random.randint(1, 2))
        elif n > 73:
            genObjs(Tree, random.randint(1, 3))
