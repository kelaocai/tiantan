import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from works import *
from time import perf_counter as clock
def build():
    print('北坛木构',flush=True)
    hall();qigu();dasi()
    print('南坛与院落',flush=True)
    mound(ROUND);site()
    if 'world' in globals():world()
    if 'workshop' in globals():workshop()
    save([])
if __name__=='__main__':build()
