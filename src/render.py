"""TIANGONG. Native resolution off-screen OpenGL 3.3 → BT.709 → libav.
All geometry, optics and lighting are functions of the integer film frame.
"""
from pathlib import Path
import sys, argparse, time, gc, subprocess as sp
from fractions import Fraction
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
sys.path.insert(0,str(ROOT/'.lib'))
import numpy as np
import moderngl as gl
from PIL import Image
import av
from edit import timeline, FPS, pose, total
from particles import Swarm
from finish import CREDIT
WORK=ROOT/'work'
OUT=ROOT/'output'
for d in (WORK,OUT): d.mkdir(exist_ok=True)
VTX="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
def clip(x):return max(0.,min(1.,x))
def smooth(x):
    x=clip(x)
    return x*x*(3.-2.*x)
class Stage:
    def __init__(self,width):
        self.size=size=(width,width*9//16)
        self.ctx=c=gl.create_standalone_context(require=330)
        print('OpenGL',c.info['GL_RENDERER'],size,flush=True)
        self.screen=c.framebuffer(color_attachments=[c.renderbuffer(size,components=4)])
        self.screen.use()
        self.cam=c.program(vertex_shader=VTX,fragment_shader=(SRC/'camera.frag').read_text('utf8'))
        self.image=c.vertex_array(self.cam,[])
        self.title=c.program(vertex_shader=VTX,fragment_shader=(SRC/'letters.frag').read_text('utf8'))
        self.typo=c.vertex_array(self.title,[])
        self.fx=Swarm(c)
        self.nz=c.texture((1024,1024),3,(SRC/'noise.bin').read_bytes())
        self.nz.use(2)
        self.cam['sheet'].value=0
        self.cam['after'].value=1
        self.cam['noiseMap'].value=2
        self.title['mask'].value=3
        self.title['noiseMap'].value=2
        self.cache={}
        self.mask=None
    def texture(self,path,mask=False):
        with Image.open(path) as im:
            pic=im.convert('RGBA' if mask else 'RGB')
            if not mask:
                # One reconstruction filter per take, not per animation frame.
                from PIL import ImageFilter
                pic=pic.resize((2880,1620),Image.Resampling.LANCZOS)
                pic=pic.filter(ImageFilter.UnsharpMask(radius=1.55,percent=58,threshold=3))
        tx=self.ctx.texture(pic.size,len(pic.getbands()),pic.tobytes())
        tx.repeat_x=tx.repeat_y=False
        tx.filter=(gl.LINEAR,gl.LINEAR)
        return tx
    def load(self,k):
        nxt=min(k+1,len(timeline))
        for j in list(self.cache):
            if j not in (k,nxt): self.cache.pop(j).release()
        for i,j in enumerate((k,nxt)):
            if j not in self.cache:
                self.cache[j]=self.texture(ROOT/'art'/f'{j:02}.png')
            self.cache[j].use(i)
        if self.mask:self.mask.release()
        self.mask=None
        mask=ROOT/'type'/f'{k:02}.png'
        if mask.exists():
            self.mask=self.texture(mask,True)
            self.mask.use(3)
        self.cam['k'].value=k
        self.cam['future'].value=pose(nxt,0)
    def frame(self,k,start,length,j,clean=False,target=None):
        u=j/(length-1)
        t=j/FPS
        s=(start+j)/FPS
        alpha=smooth(s/.78)*smooth((total/FPS-s)/.76)
        self.cam['cam'].value=pose(k,u)
        self.cam['clock'].value=(u,t,s,alpha)
        self.image.render(gl.TRIANGLES,vertices=3)
        self.fx.paint(k,t,s,u,alpha)
        if self.mask and not clean:
            fade=.60 if k in (1,35,36) else .19
            opacity=smooth((t+.02)/fade)*smooth((length/FPS-t)/fade)*alpha
            if k==35:opacity*=smooth((t-1.16)/.52)
            if k in (1,2,8,9,15,17,22,25,27,29,33,34,35):opacity*=smooth((.84-u)*9.)
            self.title['control'].value=(float(k),u,t,opacity)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
            self.typo.render(gl.TRIANGLES,vertices=3)
            self.ctx.disable(gl.BLEND)
        if target is None:return self.screen.read(components=4,alignment=1)
        self.screen.read_into(target,components=4,alignment=1)
class Reel:
    """One closed GOP sequence per shot. No audio re-encode at cut points."""
    def __init__(self,path,size,crf):
        self.size=size
        self.path=path
        self.file=path.with_suffix('.tmp')
        self.handle=self.file.open('wb')
        enc=self.enc=av.CodecContext.create('libx264','w')
        enc.width,enc.height=size
        enc.pix_fmt='yuv420p'
        enc.time_base=Fraction(1,FPS)
        enc.framerate=Fraction(FPS,1)
        enc.thread_count=2
        enc.colorspace=enc.color_primaries=enc.color_trc=1
        enc.color_range=1
        enc.options={'crf':str(crf),'preset':'veryfast','tune':'zerolatency',
                     'x264-params':'keyint=48:min-keyint=1:ref=1:aq-mode=3:aq-strength=0.82:repeat-headers=1:annexb=1'}
        enc.open()
        self.rgba=av.VideoFrame(*size,'rgba')
    def push(self,j):
        y=self.rgba.reformat(format='yuv420p',dst_colorspace='ITU709',threads=1)
        y.pts=j
        y.time_base=Fraction(1,FPS)
        for packet in self.enc.encode(y):self.handle.write(packet)
    def close(self):
        for packet in self.enc.encode():self.handle.write(packet)
        self.handle.close()
        self.file.replace(self.path)
def assemble(folder,task):
    parts='concat:'+'|'.join(f'{i:02}.h264' for i,*_ in timeline)
    sp.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-f','h264','-i',parts,
            '-i',str(ROOT/'audio/score.wav'),'-c:v','copy','-video_track_timescale',str(FPS),'-c:a','aac','-b:a','320k',
            '-metadata','title=天宫·三十三天  /  TIANGONG · THE THIRTY-THREE HEAVENS',
            '-metadata','comment='+CREDIT,'-movflags','+faststart',str(task)],cwd=folder,check=True)

def run(opt):
    start=time.perf_counter()
    mode=opt.mode
    width=opt.width or (3840 if mode in ('master','stills') else 960)
    movie=mode in ('master','draft')
    destination=(OUT/'TIANGONG_4K.mp4' if mode=='master' else WORK/'draft.mp4')
    task=destination.with_suffix('.rendering.mp4')
    if movie and destination.exists() and not opt.replace: raise FileExistsError('use --replace for '+str(destination))
    if mode=='master': assert width==3840
    stage=Stage(width)
    reels=WORK/f'{mode}-{width}'
    if movie:reels.mkdir(exist_ok=True)
    folder=ROOT/'UHD' if mode in ('stills','master') else WORK/mode
    folder.mkdir(exist_ok=True)
    nframes=0
    for k,first,count,name in timeline:
        if not movie and opt.only and k not in opt.only:continue
        clipfile=reels/f'{k:02}.h264'
        if movie and opt.resume and clipfile.is_file() and clipfile.stat().st_size and (mode!='master' or (folder/f'{k:02}.png').exists()):
            continue
        stage.load(k)
        if movie:enc=Reel(clipfile,stage.size,16 if mode=='master' else 18)
        if movie:frames=range(count)
        elif mode=='samples':frames=[1,count//3,round(count*.68),count-3]
        else:frames=[count//2]
        for j in frames:
            if mode=='master' and j==count//2:
                clean=stage.frame(k,first,count,j,True)
                Image.frombytes('RGBA',stage.size,clean).convert('RGB').save(folder/f'{k:02}.png',compress_level=2)
                del clean
                gc.collect()
            data=stage.frame(k,first,count,j,mode=='stills',enc.rgba.planes[0] if movie else None)
            if movie:enc.push(j)
            else:
                suffix='_'+str(j).zfill(3) if mode=='samples' else ''
                Image.frombytes('RGBA',stage.size,data).convert('RGB').save(folder/f'{k:02}{suffix}.png',compress_level=2)
            del data
            nframes+=1
        if movie:
            enc.close()
            del enc
            gc.collect()
        elapsed=time.perf_counter()-start
        print(f'{k:02d} {name} | {first:04d} + {count} | {elapsed:.1f}s | {nframes/elapsed:.2f} fps',flush=True)
    if movie:
        assemble(reels,task)
        task.replace(destination)
        print(destination,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['proof','samples','stills','draft','master'])
    parser.add_argument('--width',type=int)
    parser.add_argument('--only',type=int,nargs='+')
    parser.add_argument('--resume',action='store_true',help='Reuse completed takes of the same cut and width')
    parser.add_argument('--replace',action='store_true')
    run(parser.parse_args())
