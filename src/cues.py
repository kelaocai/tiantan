"""统一三处声学示演的声画时点。长度单位米，延时单位秒。
模型用平面声路估算传播时间。首声按东西配殿，次声及第三声按圆墙。
用摄氏20度附近的近似音速。声响演示保留正常速度，图中第二次按比例展开。
"""
from measures import ECHO_R,ECHO_W
EV=480+1/24
SKY_T=490.3815
SPEED=343.
SIDE=16.95
ARC=ECHO_R-ECHO_W*.5
STONE_R=11.576
RETURN=tuple(2*r/SPEED for r in (SIDE,ARC,2*ARC))
HEART=2*STONE_R/SPEED
