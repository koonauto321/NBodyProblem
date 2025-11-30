import vpython as vp
import math

#Useful constant and parameter
G = 6.7e-11       # Newton gravitational constant
t = 0            # time in second
dt = 1e3         # time interval
re = 1.496e11    # Semi-major axis of Earth's orbit (1 AU)
rm = 1.52 * re   # Semi-major axis of Mars's orbit

vp.scene.background = vp.color.black
vp.scene.autoscale = False

# Axis (for debugging)
AxisX = vp.box(
    pos=vp.vector(0, 0, 0),
    axis=vp.vector(1, 0, 0),
    size=vp.vector(2e12, 1, 1e9),
    color=vp.color.yellow
)

# -----------------------------------
# Sun
# -----------------------------------
Sun = vp.sphere(
    pos=vp.vector(0, 0, 0),
    radius=7e8,
    color=vp.color.yellow,
    make_trail=True,
    trail_type='points',
    interval=10,
    retain=50
)
Sun.mass = 1.99e30

# -----------------------------------
# Earth
# -----------------------------------
Earth = vp.sphere(
    pos=vp.vector(re, 0, 0),
    radius=6.4e6,
    texture=vp.textures.earth,
    make_trail=True,
    interval=10,
    retain=1000
)
Earth.mass = 5.97e24

# -----------------------------------
# Mars (Hohmann Transfer Setup)
# -----------------------------------
a = (re + rm) / 2

# Time to reach Mars (standard formula)
ts = math.sqrt(4 * math.pi**2 * (re + rm)**3 / (8 * G * Sun.mass)) / 2 - 200000

# Mars year
Tm = math.sqrt(4 * math.pi**2 * rm**3 / (G * Sun.mass))

# Launch angle difference
angle = (2 * math.pi) * ts / Tm

Mars = vp.sphere(
    pos=vp.vector(rm * math.sin(angle), 0, rm * math.cos(angle)),
    radius=3.4e6,
    color=vp.color.red,
    make_trail=True,
    interval=10,
    retain=1000
)
Mars.mass = 6.39e23

# -----------------------------------
# Starship
# -----------------------------------
Starship = vp.sphere(
    pos=Earth.pos + vp.vector(4e7, 0, 0),
    radius=1e6,
    color=vp.color.green,
    make_trail=True,
    interval=10,
    retain=1000
)
Starship.mass = 5e6

# -----------------------------------
# Create UFO compound
# -----------------------------------
def make_UFO():
    head = vp.sphere(pos=Mars.pos, radius=1e6, color=vp.color.white, opacity=0.5)
    body = vp.cylinder(pos=Mars.pos, axis=vp.vector(0, 1, 0), length=1e5, radius=2e6, color=vp.color.yellow)

    alien_body = vp.sphere(size=4e5*vp.vector(1,1,1), pos=Mars.pos + vp.vector(0,1.4e5,0), color=vp.color.green)
    alien_eye1 = vp.sphere(size=1e5*vp.vector(1,1,1), pos=Mars.pos + vp.vector(1e5,3e5,0), color=vp.color.white)
    alien_eye2 = vp.sphere(size=1e5*vp.vector(1,1,1), pos=Mars.pos + vp.vector(0.5e5,3e5,0.5e5), color=vp.color.white)
    alien_eye3 = vp.sphere(size=1e5*vp.vector(1,1,1), pos=Mars.pos + vp.vector(0,3e5,1e5), color=vp.color.white)

    parts = [head, body, alien_body, alien_eye1, alien_eye2, alien_eye3]
    return vp.compound(parts, pos=Mars.pos)

UFO = make_UFO()
UFO.mass = 5e6
UFO.vel = vp.vector(0,0,0)

trail_sphere = vp.sphere(
    pos=UFO.pos,
    radius=1e2,
    color=vp.color.blue,
    make_trail=True,
    interval=10,
    retain=1000
)

# -----------------------------------
# Initial Momenta
# -----------------------------------
v_orbit_earth = -math.sqrt(G * Sun.mass / re)
dv_to_Mars = (vp.vector(0,0,v_orbit_earth) * (-1 + math.sqrt(2*rm/(re+rm))))

Earth.p = vp.vector(0,0,v_orbit_earth) * Earth.mass
v_orbit_Mars = -math.sqrt(G * Sun.mass / rm)

Mars.p = vp.vector(-v_orbit_Mars * math.cos(angle), 0, v_orbit_Mars * math.sin(angle)) * Mars.mass
Starship.p = (dv_to_Mars + vp.vector(0,0,v_orbit_earth)) * Starship.mass
UFO.p = vp.vector(-v_orbit_Mars*math.cos(angle), 0, v_orbit_Mars*math.sin(angle)) * UFO.mass

# -----------------------------------
# Functions
# -----------------------------------
def pos_update(obj):
    r = obj.pos - Sun.pos
    F = -(G * Sun.mass * obj.mass * r.hat / vp.mag(r)**2)
    obj.p = obj.p + F * dt
    obj.pos = obj.pos + (obj.p / obj.mass) * dt

def control_UFO(event):
    key = event.key
    amount = 5e3

    if key in ['up','w','W','i','I']:
        UFO.vel += vp.vector(-amount,0,0)
    elif key in ['left','a','A','j','J']:
        UFO.vel += vp.vector(0,0,amount)
    elif key in ['down','s','S','k','K']:
        UFO.vel += vp.vector(amount,0,0)
    elif key in ['right','d','D','l','L']:
        UFO.vel += vp.vector(0,0,-amount)
    elif key in ['r','R']:
        UFO.vel = vp.vector(0,0,0)
    elif key in ['u','U']:
        UFO.vel = 1e-2 * (Starship.pos - UFO.pos) / dt

vp.scene.bind("keydown", control_UFO)

def Marstransfer():
    rt = vp.mag(Mars.pos - Starship.pos)
    if (rt <= 4 * Mars.radius) and t <= 2.33e7:
        Starship.p = (Mars.p/Mars.mass) * Starship.mass
        print("You lose, Mars is colonized by Earth")
        return True
    return False

def starship_collide():
    DISTANCE = 100 * Starship.radius
    diff = Starship.pos - UFO.pos

    if vp.mag(diff) < DISTANCE and vp.mag(UFO.pos - Mars.pos) > 1:
        tangent = vp.rotate(diff, math.pi/2, vp.vector(0,1,0))

        ps = Starship.p
        pu = UFO.p

        ps_rad = vp.proj(ps, diff)
        ps_tan = vp.proj(ps, tangent)
        pu_rad = vp.proj(pu, -diff)
        pu_tan = vp.proj(pu, tangent)

        Starship.p = pu_rad + ps_tan
        UFO.p = ps_rad + pu_tan

        print("YOU WIN! You saved Mars from colonization!")
        return True

    return False

# -----------------------------------
# MAIN LOOP
# -----------------------------------
while True:
    vp.rate(1000)

    pos_update(Earth)
    pos_update(Mars)
    pos_update(Starship)
    pos_update(UFO)

    Marstransfer()
    starship_collide()

    trail_sphere.pos = UFO.pos
    UFO.pos += UFO.vel * dt

    # camera follows UFO
    vp.scene.center = UFO.pos

    t += dt
