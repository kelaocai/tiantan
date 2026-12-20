"""祈谷坛东长廊。里数取自公园景点说明，参考《燕都丛考》校勘本27+45间。
开间、起坡、间宽分度、转折线与附属院落位置仅作场面复原。
"""
from geom import *
from palette import *
L=295./72
A=80.57
RUNS=(18,9,37,8)
B=A+L*RUNS[0];C=RUNS[1]*L;D=B+RUNS[2]*L;E=C+RUNS[3]*L
CENTERS=((B,C+29.32),(D,E+20.19))
def reserved(x,y):
    if A-8<x<B+5.66 and abs(y)<7:return True
    if B-7<x<B+7 and -6<y<C+6:return True
    if B-6<x<D+6 and abs(y-C)<7:return True
    if D-7<x<D+7 and C-6<y<E+5:return True
    for px,py in CENTERS:
        if abs(x-px)<37 and abs(y-py)<33:return True
    return False
def way():
    for j,(x,y,az) in enumerate([(A,0.,0),(B,0.,pi/2),(B,C,0.),(D,C,pi/2)]):
        for k in range(RUNS[j]):
            yield j,k,T(x,y,0)@Rz(az)@T(L*k,0,0)
@lru_cache(None)
def bay():
    b=Mesh('长廊 · 一间')
    # 地坪白石沿口与青砖
    b.box((L/2,0,-1.462),(L,5.,2.896),MASON,uv=(2.,1.31))
    b.plane(L/2,0,.008,L,4.998,ROAD,(1.321,1.636))
    for sign in (1,-1):
        b.box((L*.5,2.429*sign,.004),(L,.143,.099),ST2)
        y=2.18*sign
        b.box((0,y,.033),(.565,.578,.158),ST2,.021)
        b.lathe((0,y,.107),[(0,0),(.267,0),(.264,.075),(.239,.081),(.237,.135),(0,.135)],ST3,24)
        b.cyl((0,y,.22),.176,3.026,RED,24,.148)
        b.ring((0,y,.234),.157,.181,.084,DEEP,24)
        b.ring((0,y,2.921),.137,.159,.131,TEAL,24)
        b.ring((0,y,3.057),.14,.18,.08,INDIGO,24)
        b.box((L/2,y,3.185),(L,.254,.38),INDIGO,.006)
        for side in (-1,1):
            b.add(Mesh().screen(0,-.13,0,L,.368,FORM),T(L*.5,y,3.001)@Rz(pi if side>0 else 0))
            # 雀替二片，替木随小梁渐收
            for depth,width,h in [(.042,.721,3.01),(.056,.541,2.949),(.048,.383,2.904),(.047,.27,2.857)]:
                b.box((width*.5*side,y,h),(width,.154,depth),TEAL if depth>.05 else INDIGO,.006)
            points=[(side*x,y-.082,2.816+.165*(x/.604)**1.227) for x in np.linspace(.15,.624,11)]
            b.tube(points,.014,JADE,7)
        b.box((L*.5,y,3.406),(L,.335,.088),TEAL)
        b.rod((0,y,3.522),(L,y,3.522),.108,INDIGO,18)
    # 枋心正反双面，卷云绿枋、青箍头，尺度参照2023年修缮记录之实景。
    b.box((0,0,3.249),(.285,4.495,.459),INDIGO,.008)
    for side in (-1,1):
        b.add(Mesh().screen(0,-.145,0,4.301,.451,FORM),T(0,0,3.023)@Rz(side*pi/2))
        b.box((0,side*1.236,3.621),(.211,.34,.31),TEAL,.012)
        b.box((0,side*1.236,3.745),(.285,.451,.103),INDIGO,.008)
        b.box((0,side*1.236,3.826),(.345,.521,.064),JADE,.006)
        b.rod((0,side*1.23,3.957),(L,side*1.23,3.957),.118,INDIGO,18)
        b.rod((0,side*1.23,3.806),(L,side*1.23,3.806),.056,TEAL,12)
        for h in (3.817,3.854):b.rod((0,side*1.289,h),(L,side*1.289,h),.012,JADE,6)
    b.box((0,0,4.0),(.21,2.561,.237),INDIGO)
    for side in (-1,1):b.add(Mesh().screen(0,-.11,0,2.527,.221,FORM),T(0,0,3.887)@Rz(side*pi/2))
    b.box((0,0,4.202),(.246,.39,.255),TEAL,.012)
    b.rod((0,0,4.381),(L,0,4.381),.132,INDIGO,18)
    # 红望板、椽木、檐条与瓦面
    for side in (-1,1):
        slope=.366
        for height,width,thickness,material in [(4.643,3.303,.083,DEEP),(4.739,3.322,.142,GREEN)]:
            b.add(Mesh().box((0,0,0),(L,width,thickness),material),T(L/2,1.525*side,height-1.525*slope)@Rx(-side*atan(slope)))
        for k in range(15):
            x=L*(k+.5)/15
            b.rod((x,0,4.519),(x,side*3.014,4.519-3.014*slope),.068,CIN,11)
            b.rod((x,0,4.831),(x,side*3.096,4.831-3.096*slope),.076,GLITE,9)
            b.rod((x,side*3.089,3.684),(x,side*3.133,3.682),.083,GREEN,10)
        for z,w,h,mat0 in [(3.336,.11,.218,DEEP),(3.463,.112,.073,TEAL),(3.514,.128,.05,RED)]:
            b.box((L*.5,side*3.0,z),(L,w,h),mat0)
    b.rod((0,0,4.869),(L,0,4.869),.154,GREEN,13)
    return b
def gallery(simple_hall,wallLine,hip):
    with place(group='祈谷坛 · 七十二连房'):
        # 早期远景保留廊的走向。近景用1937年后的敞廊。
        wall=Mesh('北墙 · 灰白抹面')
        wall.box((L*.5,2.215,1.533),(L,.351,3.007),MISTWALL,uv=(1.,.75))
        wall.box((L*.5,2.215,.349),(L,.395,.691),MASON,uv=(1.75,.36))
        wall.box((L*.5,2.215,.711),(L,.405,.041),ST3)
        seat=Mesh('通长坐凳')
        seat.box((L*.5,-2.004,.489),(L,.403,.10),UMBER,.009)
        seat.box((L*.5,-2.193,.946),(L,.087,.085),RED,.014)
        for j in range(18):
            x=L*(j+.5)/18
            seat.box((x,-2.18,.729),(.052,.054,.391),DEEP,.004)
        for j in range(4):
            x=L*(j+.5)/4
            seat.box((x,-2.004,.232),(.09,.338,.441),RED,.005)
        closed=Mesh('旧时暖房 · 门窗')
        for j in range(6):
            x=L*(j+.5)/6
            closed.box((x,-2.19,1.535),(L/6,.112,2.935),RED)
            closed.screen(x,-2.251,1.,L/6-.069,1.925,GRID)
            closed.add(Mesh().screen(0,-.062,0,L/6-.069,1.925,GRID),T(x,-2.19,1.)@Rz(pi))
        for idx,(j,k,tf) in enumerate(way()):
            obj(bay(),tf,name='供菜廊 · %02d'%int(idx+1))
            if k not in (0,RUNS[j]-1) and not (j==2 and k<3):
                obj(wall,tf)
                obj(seat,tf,life=(115,125))
                obj(closed,tf,life=(-1,115))
    # 三进折点以连脊小转角衔接。
    for u,v in [(B,0),(B,C),(D,C)]:
        obj(hip(3.29,3.29,1.36,GREEN),T(u,v,3.753),group='长廊 · 转折')
    with place(group='祈谷坛 · 北神厨与宰牲亭'):
        for i,(x,y) in enumerate(CENTERS):
            w,h=((31.,26.78),(19.95,17.72))[i]
            with place(T(x,y,0)):
                a=Mesh('院地')
                a.box((0,0,-1.387),(2*w,2*h,2.779),PAVE,uv=(17,13))
                a.plane(0,0,.008,2*w,2*h,ROAD,(13,13))
                a.plane(0,0,.014,3.269,h*2,PAVE,(1.1,14))
                obj(a)
                wallLine((-w,h,0),(w,h,0),3.98,GREEN)
                for s in [-1,1]:
                    wallLine((s*w,-h,0),(s*w,h,0),3.98,GREEN)
                    wallLine((s*w,-h,0),(s*3.733,-h,0),3.35,GREEN)
                    if not i:
                        obj(simple_hall(5,19.72,8.26,5.13,GREEN),T(s*(w-7.),-1.89,.041)@Rz(-s*pi/2),name=('左' if s>0 else '右')+'神厨',life=(25. if s<0 else -1.,125))
                if not i:
                    # 神库按五间、绿瓦悬山处理。
                    g=Mesh('北神库')
                    for j in range(6):
                        for s in [-1,1]:g.cyl(((j-2.5)*4.49,s*4.24,.852),.207,5.325,RED,21)
                    g.box((0,0,.422),(25.478,10.47,.862),ST3)
                    g.box((0,0,.856),(25.69,10.691,.172),ST2)
                    g.box((0,0,3.46),(22.253,8.11,5.018),WALL)
                    g.box((0,0,5.98),(23.5,8.82,.668),INDIGO)
                    g.screen(0,-4.413,5.719,23.41,.531,FORM,(5,1))
                    for j in range(5):g.screen((j-2)*4.49,-4.116,1.163,3.881,4.36,GRID,(4,1))
                    for j in range(6):g.box((0,-5.43-j*.299,.078*(6-j)),(8.52,.328,.156*(6-j)),ST2)
                    for s in (-1,1):
                        g.add(Mesh().box((0,0,0),(24.85,7.1,.225),GREEN),T(0,s*3.126,7.85)@Rx(-s*.486))
                        for j in range(91):
                            v=(j-45)*.272;g.rod((v,0,9.633),(v,6.26*s,6.308),.083,GLITE,6)
                        g.face([(11.114*s,-4.052,6),(11.114*s,4.052,6),(11.114*s,0,9.441)],WALL)
                    g.rod((-12.51,0,9.656),(12.51,0,9.656),.215,GREEN,10)
                    obj(g,T(0,17.,.03))
                    # 井亭的位置在东殿前
                    g=Mesh('甘泉井 · 井亭')
                    for s in (-1,1):
                        for t in (-1,1):g.cyl((s*1.662,t*1.662,.0),.158,3.5,RED,15)
                    g.cyl((0,0,.074),.771,.819,ST,28)
                    g.add(hip(2.65,2.65,1.389,GREEN),T(0,0,3.594))
                    obj(g,T(13.77,-2.29,.02))
                else:
                    obj(simple_hall(3,14.05,9.77,4.944,GREEN,True),T(0,2.66,.031),name='北宰牲亭')
