"""Layer non-tonal, timed foley over the Sound instrumental. Work at 48 kHz."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'.lib'))
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from edit import timeline, total, FPS

fs,data=wavfile.read(root/'audio'/'offering.wav')
assert fs==48000 and data.shape==(total*fs//FPS,2) and data.dtype==np.int16
mix=data.astype(np.float64)/32768
rng=np.random.default_rng(3300)
def sound(k,delay,length,low,high,db,attack,release,pan=0.0,shape=1):
    start=round((timeline[k-1][1]/FPS+delay)*fs)
    count=round(length*fs)
    t=np.arange(count)/fs
    envelope=np.minimum(1,np.minimum(t/attack,(length-t)/release))
    envelope=(.5-.5*np.cos(np.pi*envelope))**shape
    signal=rng.standard_normal((count,2))
    signal[:,1]=signal[:,0]*.72+signal[:,1]*.69
    wind=sosfilt(butter(3,(low,high),fs=fs,btype='bandpass',output='sos'),signal,axis=0)
    wind*=10**(db/20)/np.std(wind)
    wind*=envelope[:,None]
    sweep=np.linspace(-pan,pan,count)
    wind[:,0]*=np.sqrt(1.-sweep)
    wind[:,1]*=np.sqrt(1.+sweep)
    mix[start:start+count]+=wind

# Gate, crane wing passes, spinning air, drum, rain, cloth, pages and ash.
sound(2,-1.08,4.1,37,176,-32,1.26,2.84,.55)
sound(2,-1.2,5.6,410,1950,-39,1.54,4.06)
for at in (-.13,.78,1.64):sound(4,at,.86,80,755,-36,.33,.53,-.91)
sound(9,-.51,3.6,122,750,-33,1.96,1.64,.97)
sound(13,.32,3.45,31,99,-30,.076,3.374)
sound(13,1.65,2.41,45,182,-35,.134,2.276)
sound(13,.63,6.4,750,6340,-38,2.14,1.76)
sound(15,-.26,3.3,92,840,-34,.68,2.62,.65)
sound(20,-.14,2.48,152,1345,-35,1.4,1.08,-.89)
sound(22,-.26,2.8,58,458,-34,.97,1.83,.8)
sound(27,-.24,2.15,160,1054,-35,1.21,.94)
for i in range(6):sound(28,i*.23-.09,.42,510,3955,-42,.105,.315,.83*(-1)**i)
sound(31,-1.1,4.91,41,177,-33,1.4,3.51)
sound(33,-.4,3.9,34,125,-32,1.26,2.64)
sound(34,.12,4.3,172,800,-42,1.32,2.98)
for i in range(9):sound(35,.87+i*.032,.17,750,3840,-41-i,.005,.165,.17)
mix[:960]*=np.linspace(0,1,960)[:,None]
mix[-72000:]*=np.sin(np.linspace(np.pi/2,0,72000))[:,None]**2
mix*=min(10**(3.5/20),.812/np.max(abs(mix)))
print('Stereo mix',mix.shape,'sample peak',round(20*np.log10(np.max(abs(mix))),2),'dBFS')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(fs),'-ac','2','-i','pipe:0',
                '-c:a','pcm_s24le',str(root/'audio'/'score.wav')],input=mix.astype('<f4').tobytes(),check=True)
