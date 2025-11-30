import vpython as vp
import random as rd

vp.scene.background = vp.color.black
vp.scene.autoscale = True

class NBodySimulationEulerCromerMethod():
    #Dictionary of constant 
    constant = {"G": 6.67*(10e-11), "solar_mass": 1.99*10e30, "dt":10e5}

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
        self.obj = vp.sphere(pos=vp.vector(pos[0],pos[1],pos[2]), radius=7e9, color=vp.color.white,
                  emissive = True, make_trail=False, trail_type='points', interval=10, retain=100)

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
            for j in range(i+1):
                if j != i:
                    pos_2 = array[j].obj.pos
                    mass_2 = array[j].mass
                    r = pos_2 - pos_1 
                    r_mag = vp.mag(r)
                    # r_softened 
                    rmin = vp.vec(1e10,1e10,1e10) 
                    rmin_mag = vp.mag(rmin)
                    # acc
                    acc = NBodySimulationEulerCromerMethod.constant["G"]*(mass_2/(r_mag**3+rmin_mag**3)) * r
                    acc_total = acc_total + acc
            dt = NBodySimulationEulerCromerMethod.constant["dt"]
            #Euler-Cromer-method 
            vel_ini = array[i].vel 
            array[i].vel = array[i].vel + acc_total * dt
            array[i].obj.pos += 0.5 * ( vel_ini + array[i].vel) * dt
        
        

if __name__ == "__main__":
    array_of_bodies = []
    for i in range(500):
        r1 = rd.randint(-100, 100)
        r2= rd.randint(-100, 100)
        r3 = rd.randint(-100, 100)
        p = NBodySimulationEulerCromerMethod(10e26, [r1*1e10,r2*1e10,r3*1e10], (0,0,0))
        array_of_bodies.append(p)

    while True:
        NBodySimulationEulerCromerMethod.update_all_object(array_of_bodies)
        


