import vpython as vp

vp.scene.background = vp.color.black
vp.scene.autoscale = True

class NBodySimulation():
    #Dictionary of constant 
    constant = {"G": 6.67*(10e-11), "solar_mass": 1.99*10e30, "dt":10e2}

    """
    Constructor: 
        mass = Solar Mass 
        pos =  AU [3Dvector]
        vel = m/s [3Dvector]
    """
    def __init__(self, mass = None, pos = [None,None,None], vel = [None,None,None]):
        self.mass = mass
        self.vel = vp.vec(vel[0],vel[1],vel[2])
        self.acc = vp.vector(0,0,0)
        self.obj = vp.sphere(pos=vp.vector(pos[0],pos[1],pos[2]), radius=7e9, color=vp.color.yellow,
                  make_trail=True, trail_type='points', interval=10, retain=10000)

    """
    Numerical Function 
    """
    @staticmethod
    def update_all_object(array):
        '''
        Updating pos of every obj in the system.
        '''
        for i in range(len(array)):
            pos_1 = array[i].obj.pos
            acc_total = vp.vector(0,0,0)
            for j in range(len(array)):
                if j != i:
                    pos_2 = array[j].obj.pos
                    mass_2 = array[j].mass
                    r = pos_2 - pos_1 
                    r_mag = vp.mag(r)
                    rmin = vp.vec(1e9,1e9,1e9)
                    rmin_mag = vp.mag(rmin)
                    acc = NBodySimulation.constant["G"]*(mass_2/(r_mag**3+rmin_mag**3)) * r
                    acc_total = acc_total + acc
            dt = NBodySimulation.constant["dt"]
            array[i].vel += acc_total * dt
            array[i].obj.pos += array[i].vel * dt
        
        

if __name__ == "__main__":
    vp.rate(1)
    p1 = NBodySimulation(10e26, [1e11,1e11,0], (-1e3,0,0))
    p2 = NBodySimulation(10e26, [3e11,-3e11,0], (-2e3,0,0))
    p3 = NBodySimulation(10e26, [0,0,0], (-3e3,0,0))
    array_of_bodies = [p1,p2,p3]
    
    while True:
        NBodySimulation.update_all_object(array_of_bodies)
        vp.scene.center = p2.obj.pos
        


