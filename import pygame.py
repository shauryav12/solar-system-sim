import pygame
import math
import random
import datetime


pygame.init()

WIDTH, HEIGHT = 1600, 1000
CENTER = (WIDTH // 2 - 200, HEIGHT // 2)
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Interactive Solar System Explorer")


def rgb(r, g, b): return (r, g, b)
BLACK = rgb(0, 0, 0)
WHITE = rgb(255, 255, 255)
YELLOW = rgb(255, 255, 0)
BLUE = rgb(100, 149, 237)
RED = rgb(188, 39, 50)
GREY = rgb(169, 169, 169)
ORANGE = rgb(255, 165, 0)
PURPLE = rgb(147, 112, 219)
CYAN = rgb(0, 255, 255)
BROWN = rgb(139, 69, 19)
DARK_GREEN = rgb(0, 100, 0)
LIGHT_GREY = rgb(211, 211, 211)


FONT = pygame.font.SysFont("Arial", 14)
BIGFONT = pygame.font.SysFont("Arial", 20)
speed_multiplier = 1.0
paused = False
STEFAN_BOLTZMANN = 5.67e-8


def pulse_radius(base, speed):
    t = pygame.time.get_ticks() / 1000.0
    return base + math.sin(t * speed) * (base * 0.1)


class Celestial:
    def __init__(self, name, color, orbit_radius, orbit_speed, size):
        self.name = name
        self.color = color
        self.orbit_radius = orbit_radius
        self.orbit_speed = orbit_speed
        self.size = size
        self.angle = random.uniform(0, 2 * math.pi)
        self.selected = False
    def update(self):
        self.angle += self.orbit_speed * speed_multiplier


class Moon(Celestial):
    def __init__(self, name, color, orbit_radius, orbit_speed, size):
        super().__init__(name, color, orbit_radius, orbit_speed, size)
    def draw(self, surface, center, show_label):
        
        if show_label or self.selected:
            orbit_rect = pygame.Rect(
                center[0] - self.orbit_radius,
                center[1] - self.orbit_radius,
                self.orbit_radius*2,
                self.orbit_radius*2
            )
            pygame.draw.ellipse(surface, LIGHT_GREY, orbit_rect, 1)
      
        x = center[0] + math.cos(self.angle)*self.orbit_radius
        y = center[1] + math.sin(self.angle)*self.orbit_radius
        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.size)
     
        if show_label or self.selected:
            label = FONT.render(f"{self.name}: speed {self.orbit_speed:.4f}", True, LIGHT_GREY)
            surface.blit(label, (x + 5, y + 5))
        return x, y


class Planet(Celestial):
    def __init__(self, name, color, orbit_radius, orbit_speed, size,
                 axial_tilt=0, temperature=0, eccentricity=0, moons=None):
        super().__init__(name, color, orbit_radius, orbit_speed, size)
        self.axial_tilt = axial_tilt
        self.temperature = temperature
        self.eccentricity = eccentricity
        self.moons = moons or []

    def draw(self, surface, center):
      
        width = self.orbit_radius * 2
        height = int(self.orbit_radius * (1 - self.eccentricity) * 2)
        rect = pygame.Rect(
            center[0] - width//2,
            center[1] - height//2,
            width, height
        )
        pygame.draw.ellipse(surface, GREY, rect, 1)
        
        x = center[0] + self.orbit_radius * math.cos(self.angle)
        y = center[1] + self.orbit_radius * math.sin(self.angle)
        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.size)
       
        label = FONT.render(f"{self.name}: speed {self.orbit_speed:.4f}", True, WHITE)
        surface.blit(label, (x + 5, y + 5))
        
        if self.name == "Jupiter":
            spot_r = pulse_radius(self.size//2, 2)
            pygame.draw.circle(surface, RED, (int(x + self.size//2), int(y)), int(spot_r), 2)
     
        for m in self.moons:
            m.draw(surface, (x, y), self.selected)
        return x, y

    def update(self):
        super().update()
        for m in self.moons:
            m.update()

    def energy_output(self):
        r = self.size * 1e5
        return 4 * math.pi * r**2 * STEFAN_BOLTZMANN * (self.temperature + 273.15)**4

    def info_panel(self, surface, x, y):
        lines = [
            f"Name: {self.name}",
            f"Orbit speed: {self.orbit_speed:.4f}",
            f"Axial tilt: {self.axial_tilt:.1f}°",
            f"Eccentricity: {self.eccentricity:.3f}",
            f"Temp: {self.temperature}°C",
            f"Moons: {len(self.moons)}",
            f"Energy: {self.energy_output()/1e16:.2f} x10^16 W"
        ]
        pygame.draw.rect(surface, WHITE, (x, y, 380, len(lines)*22+20), border_radius=10)
        for i, l in enumerate(lines):
            surface.blit(FONT.render(l, True, BLACK), (x+10, y+10+i*22))


class Satellite(Celestial):
    def __init__(self, name, orbit_radius, orbit_speed):
        super().__init__(name, DARK_GREEN, orbit_radius, orbit_speed, 3)

    def draw(self, surface, center):
        x = center[0] + math.cos(self.angle)*self.orbit_radius
        y = center[1] + math.sin(self.angle)*self.orbit_radius
        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.size)
        label = FONT.render(f"{self.name}: {self.orbit_speed:.4f}", True, WHITE)
        surface.blit(label, (x+5, y+5))
        return x, y


class Asteroid(Celestial):
    def __init__(self, name, orbit_radius):
        super().__init__(name, GREY, orbit_radius, 0.001, 2)

    def draw(self, surface, center, mouse_pos):
        x = center[0] + math.cos(self.angle)*self.orbit_radius
        y = center[1] + math.sin(self.angle)*self.orbit_radius
        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.size)
        if mouse_pos and (mouse_pos[0]-x)**2+(mouse_pos[1]-y)**2 < (self.size*4)**2:
            label = FONT.render(self.name, True, WHITE)
            surface.blit(label, (x+5, y))
        return x, y


class Comet(Celestial):
    def __init__(self, name, orbit_radius, orbit_speed):
        super().__init__(name, WHITE, orbit_radius, orbit_speed, 4)

    def draw(self, surface, center):
        x = center[0] + math.cos(self.angle)*self.orbit_radius
        y = center[1] + math.sin(self.angle)*self.orbit_radius
        tail_len = 30
        tx = x - math.cos(self.angle)*tail_len
        ty = y - math.sin(self.angle)*tail_len
        pygame.draw.line(surface, LIGHT_GREY, (x, y), (tx, ty), 2)
        pygame.draw.circle(surface, self.color, (int(x), int(y)), self.size)
        label = FONT.render(f"{self.name}: {self.orbit_speed:.4f}", True, WHITE)
        surface.blit(label, (x+5, y+5))
        return x, y


def generate_moons(count):
    return [Moon(f"Moon{i+1}", random.choice([GREY, LIGHT_GREY, CYAN]),
                 random.randint(20,80), random.uniform(0.01,0.05), random.randint(1,3))
            for i in range(count)]


moon_counts = {"Mercury":0,"Venus":0,"Earth":1,"Mars":2,
               "Jupiter":100,"Saturn":150,"Uranus":50,"Neptune":40}


planets = []
orbit_map = {"Mercury":60,"Venus":100,"Earth":140,"Mars":180,
             "Jupiter":240,"Saturn":300,"Uranus":360,"Neptune":420}
color_map = {"Mercury":GREY,"Venus":ORANGE,"Earth":BLUE,"Mars":RED,
             "Jupiter":BROWN,"Saturn":LIGHT_GREY,"Uranus":CYAN,"Neptune":PURPLE}
for name,count in moon_counts.items():
    spd = random.uniform(0.002,0.03)
    size = random.randint(5,12)
    tilt = random.uniform(0,100)
    ecc = random.uniform(0,0.3)
    moons = generate_moons(count)
    planets.append(Planet(name, color_map[name], orbit_map[name], spd, size,
                          axial_tilt=tilt, temperature=random.randint(-200,500),
                          eccentricity=ecc, moons=moons))


satellites = [Satellite("ISS",145,0.035),Satellite("Hubble",148,0.031),Satellite("Voyager 1",900,0.0015)]
asteroids = [Asteroid(n,r) for n,r in [("Ceres",210),("Vesta",215),("Pallas",220),("Hygiea",225)]]
comets = [Comet("Halley",600,0.004),Comet("Hale-Bopp",650,0.0035),Comet("NEOWISE",700,0.003)]

sun = Planet("Sun", YELLOW, 0, 0, 30)
selected_sun = False
selected_moon = None


running = True
clock = pygame.time.Clock()
while running:
    clock.tick(60)
    SCREEN.fill(BLACK)
    mx,my = pygame.mouse.get_pos()

   
    pygame.draw.ellipse(SCREEN, GREY, (CENTER[0]-200, CENTER[1]-200,400,400),1)

  
    SCREEN.blit(FONT.render(datetime.datetime.utcnow().strftime("UTC: %Y-%m-%d %H:%M:%S"),True,WHITE),(20,HEIGHT-30))
    SCREEN.blit(FONT.render("Controls: ↑/↓ Speed, P Pause, Click bodies",True,WHITE),(WIDTH//2-200,HEIGHT-30))


    pygame.draw.circle(SCREEN, YELLOW, CENTER, sun.size)
    pygame.draw.circle(SCREEN, YELLOW, CENTER, int(pulse_radius(sun.size,1)),1)
    SCREEN.blit(FONT.render("Sun",True,WHITE),(CENTER[0]+35,CENTER[1]))

    for event in pygame.event.get():
        if event.type==pygame.QUIT: running=False
        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_UP: speed_multiplier*=1.2
            elif event.key==pygame.K_DOWN: speed_multiplier*=0.8
            elif event.key==pygame.K_p: paused=not paused
        elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            
            if (mx-CENTER[0])**2+(my-CENTER[1])**2<sun.size**2:
                selected_sun = not selected_sun
           
            for p in planets:
                px=CENTER[0]+math.cos(p.angle)*p.orbit_radius
                py=CENTER[1]+math.sin(p.angle)*p.orbit_radius
                p.selected = (mx-px)**2+(my-py)**2 < p.size**2
           
            selected_moon=None
            for p in planets:
                px=CENTER[0]+math.cos(p.angle)*p.orbit_radius
                py=CENTER[1]+math.sin(p.angle)*p.orbit_radius
                for m in p.moons:
                    x = px + math.cos(m.angle)*m.orbit_radius
                    y = py + math.sin(m.angle)*m.orbit_radius
                    if (mx-x)**2+(my-y)**2 < m.size**2:
                        selected_moon=m
           
            for a in asteroids:
                ax=CENTER[0]+math.cos(a.angle)*a.orbit_radius
                ay=CENTER[1]+math.sin(a.angle)*a.orbit_radius
                a.selected = (mx-ax)**2+(my-ay)**2 < (a.size*4)**2

    if not paused:
        for p in planets: p.update()
        for s in satellites: s.update()
        for a in asteroids: a.update()
        for c in comets: c.update()

    
    for p in planets: p.draw(SCREEN,CENTER)
    for s in satellites: s.draw(SCREEN,CENTER)
    for a in asteroids: a.draw(SCREEN,CENTER,(mx,my))
    for c in comets: c.draw(SCREEN,CENTER)

 
    x0,y0=WIDTH-400,50
    if selected_sun:
        pygame.draw.rect(SCREEN,WHITE,(x0,y0,380,100),border_radius=10)
        ss=["Sun Info:","Fusion: H->He (pp-chain)","Temp: 5,505°C","Luminosity: 3.828e26 W"]
        for i,l in enumerate(ss): SCREEN.blit(FONT.render(l,True,BLACK),(x0+10,y0+10+i*22))
    for p in planets:
        if p.selected:
            p.info_panel(SCREEN,x0,y0)
    if selected_moon:
        m=selected_moon
        pygame.draw.rect(SCREEN,WHITE,(x0,y0+200,380,80),border_radius=10)
        mm=[f"Moon: {m.name}",f"Speed: {m.orbit_speed:.4f}",f"Orbit radius: {m.orbit_radius}"]
        for i,l in enumerate(mm): SCREEN.blit(FONT.render(l,True,BLACK),(x0+10,y0+200+10+i*20))

    pygame.display.flip()
pygame.quit()