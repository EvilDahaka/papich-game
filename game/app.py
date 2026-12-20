import math
import random
import json
from pathlib import Path
import pygame

WIDTH, HEIGHT = 1280, 800
FPS = 60
SAVE_PATH = Path.home() / "Documents" / "LegendsOfTheFallenKingdom" / "save.json"

CLASSES = {
    "Cavalier": {"hp": 180, "mana": 65, "damage": 28, "color": (70, 145, 245), "skill": "Whirlwind"},
    "Arcanist": {"hp": 115, "mana": 150, "damage": 20, "color": (170, 100, 245), "skill": "Arcane Nova"},
    "Ranger": {"hp": 135, "mana": 95, "damage": 24, "color": (75, 190, 105), "skill": "Piercing Shot"},
}
RARITIES = [
    ("Common", (205, 205, 205), 1),
    ("Magic", (90, 150, 255), 1.25),
    ("Rare", (245, 210, 65), 1.6),
    ("Epic", (190, 90, 245), 2.1),
    ("Legendary", (255, 130, 45), 3.0),
]

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def iso(x, y):
    return int(WIDTH * .5 + (x-y) * 34), int(HEIGHT * .49 + (x+y) * 17)

class GameApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Legends of the Fallen Kingdom")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("segoeui", 19)
        self.small = pygame.font.SysFont("segoeui", 14)
        self.big = pygame.font.SysFont("segoeui", 42, bold=True)
        self.running = True
        self.state = "menu"
        self.hero_class = "Cavalier"
        self.reset()

    def reset(self):
        c = CLASSES[self.hero_class]
        self.hero = [0.0, 0.0]
        self.level, self.xp, self.gold, self.crystals = 1, 0, 0, 0
        self.hp, self.max_hp = c["hp"], c["hp"]
        self.mana, self.max_mana = c["mana"], c["mana"]
        self.damage = c["damage"]
        self.kills = 0
        self.enemies = []
        self.drops = []
        self.inventory = []
        self.quests = {"Mossling Menace": 0, "A Shard of Hope": 0}
        self.spawn_pack(7)

    def spawn_pack(self, count):
        for _ in range(count):
            a = random.random() * math.tau
            r = random.uniform(7, 11)
            self.enemies.append({"x": math.cos(a)*r, "y": math.sin(a)*r,
                                 "hp": 55 + self.level*8, "max": 55+self.level*8,
                                 "speed": random.uniform(1.0, 1.7), "hit": 0})

    def text(self, s, x, y, color=(240, 240, 245), font=None):
        surf = (font or self.font).render(str(s), True, color)
        self.screen.blit(surf, (x, y))

    def panel(self, rect, color=(18, 24, 39, 225), border=(105, 130, 165)):
        s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        s.fill(color)
        self.screen.blit(s, rect[:2])
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)

    def draw_world(self):
        self.screen.fill((34, 53, 66))
        # colorful layered hills and checker-like grass tiles
        for y in range(-12, 13):
            for x in range(-15, 16):
                sx, sy = iso(x-self.hero[0], y-self.hero[1])
                pts = [(sx,sy), (sx+34,sy+17), (sx,sy+34), (sx-34,sy+17)]
                col = (58, 119 + ((x*y)%3)*5, 72) if (x+y)%2 else (65, 132, 79)
                pygame.draw.polygon(self.screen, col, pts)
                pygame.draw.polygon(self.screen, (44, 92, 59), pts, 1)
        # trees and rocks
        for x, y in [(-8,-5),(8,-7),(-10,5),(10,4),(-4,10),(5,11)]:
            sx, sy = iso(x-self.hero[0], y-self.hero[1])
            pygame.draw.ellipse(self.screen, (30,45,38), (sx-20,sy+5,42,16))
            pygame.draw.rect(self.screen, (105,67,42), (sx-5,sy-28,10,34))
            pygame.draw.circle(self.screen, (40,145,72), (sx,sy-38), 27)
            pygame.draw.circle(self.screen, (72,185,90), (sx-12,sy-48), 15)
        # loot
        for d in self.drops:
            sx, sy = iso(d["x"]-self.hero[0], d["y"]-self.hero[1])
            col = (255,200,50) if d["kind"] == "gold" else (65,220,245)
            pygame.draw.polygon(self.screen, col, [(sx,sy-9),(sx+9,sy),(sx,sy+9),(sx-9,sy)])
        # enemies
        for e in self.enemies:
            sx, sy = iso(e["x"]-self.hero[0], e["y"]-self.hero[1])
            pygame.draw.ellipse(self.screen,(35,45,35),(sx-19,sy+7,38,13))
            pygame.draw.circle(self.screen,(50,165,75),(sx,sy-8),18)
            pygame.draw.circle(self.screen,(110,220,100),(sx-6,sy-15),8)
            pygame.draw.circle(self.screen,(20,30,20),(sx-5,sy-9),2)
            pygame.draw.circle(self.screen,(20,30,20),(sx+6,sy-9),2)
            pygame.draw.rect(self.screen,(55,30,30),(sx-19,sy-34,38,5))
            pygame.draw.rect(self.screen,(235,70,65),(sx-19,sy-34,int(38*max(0,e["hp"])/e["max"]),5))
        # hero
        hx, hy = iso(0,0)
        pygame.draw.ellipse(self.screen,(25,35,40),(hx-22,hy+9,44,15))
        pygame.draw.polygon(self.screen,(40,75,145),[(hx,hy-36),(hx+18,hy-5),(hx+12,hy+12),(hx-12,hy+12),(hx-18,hy-5)])
        pygame.draw.circle(self.screen, CLASSES[self.hero_class]["color"], (hx,hy-29), 13)
        pygame.draw.circle(self.screen,(245,215,175),(hx,hy-30),7)

    def draw_hud(self):
        self.panel((18,16,390,112))
        self.text(f"{self.hero_class}  •  Level {self.level}",34,28,(255,220,145))
        self.text(f"HP  {self.hp}/{self.max_hp}",34,58)
        pygame.draw.rect(self.screen,(60,35,45),(150,61,225,13),border_radius=5)
        pygame.draw.rect(self.screen,(205,55,65),(150,61,int(225*self.hp/self.max_hp),13),border_radius=5)
        self.text(f"MP  {self.mana}/{self.max_mana}",34,88)
        pygame.draw.rect(self.screen,(30,40,65),(150,91,225,13),border_radius=5)
        pygame.draw.rect(self.screen,(65,130,235),(150,91,int(225*self.mana/self.max_mana),13),border_radius=5)
        self.panel((890,16,370,75))
        self.text(f"Gold: {self.gold}     Crystals: {self.crystals}",910,30,(255,220,120))
        self.text(f"XP: {self.xp}/{self.level*100}     Kills: {self.kills}",910,59)
        self.panel((350,690,580,88))
        self.text("[WASD] Move   [SPACE] Attack   [Q] Skill   [I] Inventory   [J] Quests   [F5] Save",370,706)
        self.text("Mossling Menace: defeat 10 Mosslings",370,739,(180,220,180),self.small)

    def draw_overlay(self, title, lines):
        self.panel((300,160,680,470),(12,17,30,240),(190,160,95))
        self.text(title,340,190,(255,215,135),self.big)
        for i, line in enumerate(lines):
            self.text(line,345,265+i*38)

    def attack(self, skill=False):
        if skill:
            if self.mana < 25: return
            self.mana -= 25
            radius, dmg = 5.8, self.damage*2
        else:
            radius, dmg = 2.8, self.damage
        hits = 0
        for e in list(self.enemies):
            if math.hypot(e["x"]-self.hero[0],e["y"]-self.hero[1]) <= radius:
                e["hp"] -= dmg
                hits += 1
                if e["hp"] <= 0:
                    self.kills += 1
                    self.quests["Mossling Menace"] += 1
                    self.xp += 35
                    self.drops.append({"x":e["x"],"y":e["y"],"kind":"gold"})
                    if random.random() < .22:
                        self.drops.append({"x":e["x"]+.25,"y":e["y"]+.2,"kind":"crystal"})
                    self.enemies.remove(e)
        if self.xp >= self.level*100:
            self.xp -= self.level*100
            self.level += 1
            self.max_hp += 15
            self.hp = self.max_hp
            self.damage += 4

    def update(self, dt):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_d] - keys[pygame.K_a])
        dy = (keys[pygame.K_s] - keys[pygame.K_w])
        if dx or dy:
            length = math.hypot(dx,dy)
            self.hero[0] += dx/length*dt*5
            self.hero[1] += dy/length*dt*5
        self.mana = min(self.max_mana, self.mana + dt*5)
        for e in self.enemies:
            dx,dy = self.hero[0]-e["x"],self.hero[1]-e["y"]
            dist = math.hypot(dx,dy)
            if dist > 1.25 and dist:
                e["x"] += dx/dist*e["speed"]*dt
                e["y"] += dy/dist*e["speed"]*dt
            else:
                e["hit"] -= dt
                if e["hit"] <= 0:
                    self.hp -= 7
                    e["hit"] = 1.1
                    if self.hp <= 0:
                        self.hp = self.max_hp
                        self.gold = max(0,self.gold-50)
                        self.hero = [0,0]
        for d in list(self.drops):
            if math.hypot(d["x"]-self.hero[0],d["y"]-self.hero[1]) < 1.0:
                if d["kind"] == "gold": self.gold += random.randint(10,25)
                else: self.crystals += 1
                self.drops.remove(d)
        if not self.enemies:
            self.spawn_pack(7+self.level)

    def save(self):
        SAVE_PATH.parent.mkdir(parents=True,exist_ok=True)
        data = {k:getattr(self,k) for k in ["hero_class","hero","level","xp","gold","crystals","hp","max_hp","mana","max_mana","damage","kills","quests"]}
        SAVE_PATH.write_text(json.dumps(data,indent=2),encoding="utf-8")

    def load(self):
        if not SAVE_PATH.exists(): return
        data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
        self.hero_class = data["hero_class"]
        for k,v in data.items():
            setattr(self,k,v)
        self.enemies = []
        self.drops = []
        self.spawn_pack(7+self.level)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS)/1000,0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: self.running = False
                if event.type == pygame.KEYDOWN:
                    if self.state == "menu":
                        if event.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                            self.hero_class = ["Cavalier","Arcanist","Ranger"][event.key-pygame.K_1]
                            self.reset()
                            self.state = "game"
                    else:
                        if event.key == pygame.K_ESCAPE: self.running = False
                        elif event.key == pygame.K_SPACE: self.attack(False)
                        elif event.key == pygame.K_q: self.attack(True)
                        elif event.key == pygame.K_i: self.state = "inventory" if self.state!="inventory" else "game"
                        elif event.key == pygame.K_j: self.state = "quests" if self.state!="quests" else "game"
                        elif event.key == pygame.K_F5: self.save()
                        elif event.key == pygame.K_F9: self.load()
            if self.state == "menu":
                self.screen.fill((20,32,48))
                self.text("LEGENDS OF THE",390,170,(255,205,125),self.big)
                self.text("FALLEN KINGDOM",390,225,(235,240,250),self.big)
                self.text("Choose your hero",520,340,(190,220,255))
                self.text("1  CAVALIER     2  ARCANIST     3  RANGER",390,400,(255,220,145))
                self.text("Colorful isometric action RPG • prototype build",390,480,(180,195,210))
            else:
                self.update(dt)
                self.draw_world()
                self.draw_hud()
                if self.state == "inventory":
                    self.draw_overlay("CHARACTER & INVENTORY",[
                        f"{self.hero_class} — Level {self.level}",
                        f"Damage: {self.damage}",
                        f"Gold: {self.gold}   Crystals: {self.crystals}",
                        "Equipment: Weapon | Helm | Armor | Gloves",
                        "Boots | Amulet | Ring | Off-hand",
                        "I — close inventory"
                    ])
                elif self.state == "quests":
                    self.draw_overlay("QUEST JOURNAL",[
                        f"Mossling Menace: {self.quests['Mossling Menace']}/10",
                        "A Shard of Hope: collect 5 crystals",
                        "",
                        "Explore the wilds and defeat the Mossling packs.",
                        "J — close journal"
                    ])
            pygame.display.flip()
        pygame.quit()
