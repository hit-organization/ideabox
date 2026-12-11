import sys, time, numpy as np, subprocess
from scipy.io import wavfile
import songs
SR=44100
names=sys.argv[1:] or list(songs.SONGS)
for n in names:
  t=time.time();y=songs.SONGS[n]();L=y.shape[1]
  rms=np.sqrt((y**2).mean());g=10**(-19/20)/rms;y=y*g
  pk=np.abs(y).max()
  if pk>.95:y=y*.95/pk
  pad=int(.5*SR);full=np.concatenate([y[:,-pad:],y,y[:,:pad]],1)
  wavfile.write(f'{n}.wav',SR,(full.T*32767).astype(np.int16))
  subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{n}.wav','-c:a','libmp3lame','-b:a','112k',f'bgm_{n}.mp3'])
  print(n,'len %.2fs'%(L/SR),'gain %.2f'%g,'peak %.2f'%min(pk,.95),'%.1fs'%(time.time()-t),flush=True)
