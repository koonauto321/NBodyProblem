import vpython as vp

vp.scene.background = vp.color.black
vp.scene.autoscale = True   

class NBodySimulation:
    constant = {"G": 6.67e-11, "solar_mass": 1.99e30, "dt": 1e4}

    def __init__(self, mass=None, pos=[None,None,None], vel=[None,None,None]):
        self.mass = mass

        # ---- FIX HERE ----
        self.pos = vp.vector(*pos)
        self.vel = vp.vector(*vel)
        self.acc = vp.vector(0,0,0)

        # Store the sphere so you can update it later
        self.sphere = vp.sphere(
            pos=self.pos,
            radius=7e24,
            color=vp.color.yellow,
            make_trail=True,
            trail_type='points',
            interval=10,
            retain=50
        )

    @staticmethod
    def update(array):
        for i in range(len(array)):
            pos_1 = array[i].pos
            acc_total = vp.vector(0,0,0)

            for j in range(len(array)):
                if i != j:
                    pos_2 = array[j].pos
                    mass_2 = array[j].mass
                    r = pos_2 - pos_1
                    r_mag = vp.mag(r)
                    acc_total += (
                        NBodySimulation.constant["G"]
                        * mass_2
                        * r
                        / r_mag**3
                    )

            dt = NBodySimulation.constant["dt"]

            array[i].vel += acc_total * dt
            array[i].pos += array[i].vel * dt
            array[i].acc = acc_total

            # update sphere drawing
            array[i].sphere.pos = array[i].pos



if __name__ == "__main__":
    p1 = NBodySimulation(1e26, [0,2e11,1e11], [0,0,0])
    p2 = NBodySimulation(1e26, [0,1e11,1e11], [0,0,0])
    p3 = NBodySimulation(1e26, [0,3e11,1e11], [0,0,0])

    array_of_bodies = [p1,p2,p3]

    while True:
        vp.rate(200)   # prevents program from freezing
        NBodySimulation.update(array_of_bodies)
        print(array_of_bodies[1].vel)
