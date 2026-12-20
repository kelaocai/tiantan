from geom import *
import cv2,subprocess,sys
def frame(t,eye,aim,lens=46,focus=0,blur=0,up=(0,0,1),ev=1,sun=(-.72,-.69,.78),direct=(1.77,1.47,1.06),amb=(.69,.78,.87),env=1,rot=.091,slevel=1.,fog=.0016,storm=0,flash=0,mode=0,loc=0,shadow=28):
    return [t,*eye,*aim,lens,focus,blur,*up,ev,*sun,*direct,*amb,env,rot,slevel,fog,storm,flash,mode,loc,shadow]
