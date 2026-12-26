"""Instanced paper, peach petals, snow, rain, ash, star trails and gold leaf."""
from pathlib import Path
import moderngl as gl
import numpy as np
from edit import pose
P=Path(__file__).resolve().parent
class Swarm:
    def __init__(self,c):
        self.c=c
        self.p=c.program(vertex_shader=(P/'flight.vert').read_text('utf8'),fragment_shader=(P/'flight.frag').read_text('utf8'))
        rng=np.random.default_rng(1806)
        seeds=c.buffer(rng.random((5400,4),dtype='f4').tobytes())
        self.obj=c.vertex_array(self.p,[(seeds,'4f/i','seed')])
    def draw(self,kind,n,mult=1.):
        self.p['kind'].value=kind
        self.p['strength'].value=mult
        self.obj.render(gl.TRIANGLE_STRIP,vertices=26 if kind==3 else 4,instances=n)
    def paint(self,k,t,s,u,alpha):

        if k in (1,2,8,9,15,17,22,25,27,29,33,34,35):
            alpha*=min(1.,(1.-u)*6.)
        self.c.enable(gl.BLEND)
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.p['clock'].value=(t,s,u,alpha)
        self.p['cam'].value=pose(k,u)
        self.p['shot'].value=k
        if k in (13,14,15):self.draw(2,{13:780,14:1640,15:420}[k])
        if k==28:self.draw(3,95)
        if k in (16,17,18,20,26):self.draw(6,{16:175,17:42,18:70,20:86,26:720}[k])
        if k==35:self.draw(8,145)
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE
        if k in (8,9,27,33):self.draw(1,980,.83)
        if k in (3,8,30):self.draw(5,2600,.48 if k==3 else .67)
        if k in (10,22,34):self.draw(9,490,.65)
        if k not in (9,13,14,15,26):
            count=175 if k in (1,4,6,17,21,24,25,30,35,36) else 610
            self.draw(0,count,.52 if k in (1,21,35,36) else .82)
        self.c.disable(gl.BLEND)
