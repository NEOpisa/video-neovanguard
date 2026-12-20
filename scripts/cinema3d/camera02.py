# Câmera e luz dos planos do vídeo 02 da Neovanguard, por João (github.com/joaoinky/3D-model-LIB).
from glm import vec3,mat4,translate,rotate,scale,normalize,length,radians
import math
from math import sin,cos,pi
def clamp(x):return max(0,min(1,x))
def sm(x):x=clamp(x);return x*x*(3-2*x)
def ease(x):return .33*x+.67*sm(x)
def blend(a,b,u):return a+(b-a)*u
def v(a,b,u):return tuple(blend(x,y,u) for x,y in zip(a,b))
def T(x=0,y=0,z=0):return translate(mat4(1),vec3(x,y,z))
def R(a,axis=(0,0,1)):return rotate(mat4(1),a,vec3(*axis))
def setup(name,u,t):
    m={};w=ease(u)
    scene=dict(eye=(2.6,1.85,6.4),at=(0,0,0),up=(0,1,0),fov=48,source=(-3,5,2.8),sun=(4,.38,1.8),key=(3.45,4.36,5.12),rim=(3.25,1.04,.32),env=.56,sky=(.014,.024,.041),grade=.86,shadow=5,sc=1,fog=.003,focus=None,iris=21,power=1.,window=1.2,hotspot=(.22,1.02),atmosphere=.058,style=0,ssao=.89,models=m)
    if name=='hook':
        scene.update(eye=v((3.1,-4.11,5.4),(2.35,-2.66,6.54),w),at=v((.05,-1.04,0),(.02,-1.11,0),w),fov=53+3*w,
            source=v((-3.68,3.36,2.06),(-4.5,2.7,1.42),w),sun=v((4,1.45,1.4),(3.44,-.14,1.1),w),
            key=v((2.9,3.74,4.5),(1.6,2.34,3.15),sm((u-.35)/.43)),rim=(5.32,1.66,.37),env=.6,
            grade=.79-.27*sm((u-.45)/.44),iris=31,focus=(0,.05,.32),hotspot=(.94,.74),atmosphere=.021)
        m[1]=R(.13*(1-w)-.05)
    if name in ('collapse','confusion','limit','lens','fear2'):
        scene.update(iris=30,focus=(.0,.02,.338),env=.42,source=(-2.15,2.5,1.28),rim=(4.1,1.37,.38),sun=(3.78,.327,.91),atmosphere=.017,grade=.77)
        if name=='collapse':
            scene.update(eye=v((-2.02,-3.89,1.55),(-2.73,-4.16,.68),w),at=(.14,-.46,.17),fov=49,focus=(-.55,-1.11,.26),iris=35,source=(-3.,2.,1.11-.9*w),sun=(4.1,1.36,1.1-w*.91),grade=.75-.63*w,env=.28-.22*w)
        if name=='confusion':
            scene.update(eye=v((2.21,-3.22,1.18),(1.59,-3.39,2.21),w),fov=39,at=(.81,-.67,.28),focus=(.68,-.63,.32),iris=45,key=(2.62,3.41,5.8),source=(-3.,2.+w*2,1.4),grade=.56)
        if name=='limit':
            scene.update(eye=v((-2.6,-4.48,4.),(-1.1,-4.,5.28),w),at=(0,-.53,0),fov=56,grade=.58,rim=(2.06,.8,.26),key=(2.32,3.1,4.07),source=(-1.62,2.3,1.3),iris=26)
        if name=='lens':
            scene.update(eye=v((2.,1.66,3.1),(.24,1.88,4.17),w),at=(.43,.35,.24),fov=38,focus=v((1.2,1.25,.27),(.14,.28,.32),sm((u-.23)/.46)),iris=66,grade=.53,source=(-1.07,-2.7,1.06),sun=(2.,-.1,1.5))
        if name=='fear2':
            scene.update(eye=(1.9,-3.97,1.42),at=(.39,-.34,.12),fov=48,iris=35,grade=.59-.32*w,key=(1.2,2.4,3.7),sun=(2.82,.37,.81),rim=(2.*(1-w),.51*(1-w),.1*(1-w)),env=.26)
    if name in ('chain','proof3','proof7','prova','continues','final'):
        scene.update(key=(3.92,4.95,6.88),source=(-2.8,4.1,1.34),sun=(3.51,1.39,-2.02),rim=(3.35,1.06,.32),env=.59,grade=.97,sky=(.024,.036,.056),fog=.031,shadow=6,iris=28,hotspot=(.17,.91),atmosphere=.046)
        if name=='chain':
            scene.update(eye=v((3.59,2.63,5.86),(2.56,2.24,4.61),w),at=(0,.73,-.08),focus=(0,1,.24),fov=48,iris=27)
            m[20]=T(z=1.86*(1-sm((u-.17)/.57)))
            scene['powers']={20:.013+.99*sm((u-.62)/.2)}
        if name in ('proof3','proof7'):
            k=1 if name=='proof3' else -1
            scene.update(eye=v((k*3.4,3.1,4.86),(k*3.82,2.58,4.09),w),at=(0,-.96,.24),focus=(.0,1.,.22),fov=57,grade=.87,iris=29,key=(4.47,5.31,7.34),source=(-k*2.5,5,1.6),sun=(k*4.,2.,-1.51),atmosphere=.018)
            m[20]=T(z=.83*(1-sm((u-.02)/.42)))
            scene['powers']={20:.01+1.16*sm((u-.35)/.11)}
        if name=='prova':
            scene.update(eye=v((2.68,2.19,1.48),(2.46,2.41,1.76),w),at=(.56,1.22,-.29),fov=48,focus=(.88,1.46,0),iris=21,sun=(.2,1.25,-2.),grade=.92)
            scene['powers']={20:.065+.995*sm((u-.29)/.19)}
        if name=='continues':
            scene.update(eye=v((-2.6,2.41,4.98),(-3.21,2.96,5.41),w),at=(.03,.719,-.03),fov=54,focus=(0,.96,0),iris=23,grade=1.03)
            m[20]=T(z=1.24*(1-sm((u-.08)/.62)))
            scene['powers']={20:.097+.98*sm((u-.62)/.12)}
        if name=='final':
            scene.update(eye=v((1.77,2.27,4.5),(.12,3.26,6.32),w),at=(0,.53,-2.4),fov=50,focus=(0,.98,-.13),iris=15,grade=.82,env=.37,sky=(.022,.034,.048),fog=.032)
            scene['powers']={i:.18+.82*sm((u*1.6+i*.04-.78)/.22) for i in range(5,21)}
    if name in ('separation','survive','risk','fear'):
        scene.update(eye=(0,1.4,2.1),at=(0,2.32,-5),source=(-.12,4.5,1.45),sun=(1.66,2.59,-3.5),key=(4.6,6.51,9.36),rim=(.76,.98,1.32),env=.51,grade=1.,sky=(.02,.044,.071),fog=.047,shadow=9,iris=8,hotspot=(.5,.64),atmosphere=.03,style=4)
        if name=='separation':
            scene.update(eye=v((.34,1.63,4.85),(0.,1.62,1.62),w),at=(0,2.1,-11),fov=66,grade=.65+.4*w)
        if name=='survive':
            scene.update(eye=v((-1.49,1.57,3.92),(-1.54,1.72,1.91),w),at=v((-2.29,1.81,1.62),(-2.29,1.884,-.42),w),focus=v((-2.19,1.76,2.42),(-2.19,1.886,.17),w),fov=54,iris=29,source=(1.9,2.55,1.23),key=(2.42,3.31,4.7),grade=1.02)
        if name=='risk':
            scene.update(eye=v((.18,.47,1.75),(-.18,.47,-.11),w),at=(0,1.91,-6.9),fov=81,iris=12,grade=.61-.33*w,fog=.029)
        if name=='fear':
            scene.update(eye=v((1.59,2.96,2.49),(1.49,3.21,1.23),w),at=v((2.37,3.035,1.69),(2.236,3.32,.27),w),focus=v((2.224,3.09,1.899),(2.224,3.22,.352),w),iris=24,source=(-1.552,2.3,1.4),key=(1.42,2.21,3.27),fov=51,grade=.96)
    if name in ('quiet','nodes','active'):
        scene.update(eye=(2.9,2.95,4.23),at=(0,.28,0),source=(-2.68,2.7,-2.7),key=(3.2,4.34,5.9),sun=(2.12,1.21,1.35),rim=(2.41,.93,.21),env=.49,grade=.87,fog=.009,iris=28,hotspot=(.21,.803),atmosphere=.027,sc=1.8)
        if name=='quiet':
            scene.update(eye=v((1.799,1.082,2.2),(1.53,1.18,2.02),w),at=(.412,.13,.572),focus=v((.81,.04,1.22),(.08,.316,.14),sm((u-.29)/.47)),fov=44,iris=36,grade=.71)
            scene['powers']={i:.009+1.13*sm((u-.58)/.22) for i in range(1,8)}
        if name=='nodes':
            scene.update(eye=v((1.33,4.6,4.1),(-.91,5.42,3.16),w),at=(.0,.22,.136),focus=(0,.21,.0),fov=59,iris=22,grade=.92)
            scene['powers']={i:.012+1.1*sm((u-.09-.114*(i%4))/.17) for i in range(1,8)}
        if name=='active':
            scene.update(eye=v((-2.4,1.85,1.83),(-1.42,1.42,1.77),w),at=(-.19,.28,.21),focus=(0,.34,.21),fov=48,iris=30,grade=.75,key=(3.66,4.96,6.78))
            scene['powers']={i:.061+.99*sm((u-.21-.075*(i%4))/.16) for i in range(1,8)}
    if name in ('panic2','ind','verify'):
        scene.update(source=(-2.7,4.,-2.27),sun=(2.2,1.,-2.),key=(3.56,4.3,5.83),rim=(1.67,.6,.23),sky=(.016,.026,.035),grade=.91,env=.43,fog=.022,iris=21,atmosphere=.026,shadow=9)
        if name=='panic2':
            scene.update(eye=v((3.79,2.39,3.79),(2.94,1.427,3.42),w),at=(.1,.31,.16),fov=52,focus=(.36,.32,.25),iris=26)
        if name=='ind':
            scene.update(eye=v((3.21,6.32,6.16),(-.05,12.6,3.1),w),at=(.0,.17,.0),fov=56,iris=10,grade=.83)
        if name=='verify':
            scene.update(eye=v((2.68,2.33,3.82),(2.3,3.42,3.02),w),at=(.42,.38,.62),focus=(.03,.42,.07),fov=60)
        vals={}
        for i in range(1,64):
            x=((i-1)%7-3)+.5*(abs((i-1)//7-4)%2);z=(i-1)//7-4;dt=math.hypot(x,z)
            v0=sm((u-.04-dt*(.117 if name!='verify' else .179))/.123)
            vals[i]=.026+.976*v0;vals[100+i]=.008+.81*sm((v0-.18)/.72)
        if name=='panic2':vals[32]=1-sm((u-.31)/.19);vals[132]=.045
        scene['powers']=vals
    if name in ('past','years','predictions','news'):
        scene.update(source=(-3.,4.,2.1),sun=(4.,-.21,.91),key=(3.9,4.8,6.39),rim=(2.21,.95,.41),env=.41,grade=.76,iris=38,focus=(0,.12,.12),fog=.001,atmosphere=.01)
        if name=='past':
            scene.update(eye=v((-1.77,-3.89,3.16),(-.05,-3.36,4.04),w),at=v((-1.29,.01,.15),(.15,.14,.11),w),focus=v((-1.1,.14,.12),(.23,.2,.14),w),fov=42,iris=63)
        if name=='years':
            scene.update(eye=v((2.6,3.21,4.51),(1.6,2.4,5.63),w),at=v((.75,3.88,.08),(.17,1.15,.12),w),focus=(.06,2.35,.12),fov=52,iris=67,grade=.62)
        if name=='predictions':
            scene.update(eye=v((3.1,-3.41,3.09),(.63,-3.89,3.1),w),at=v((.75,1.16,.14),(.07,1.39,.18),w),focus=(.49,1.32,.113),fov=52,iris=45)
            for j in range(8):m[81+j]=T(z=-.44*sm((u-.28-j*.038)/.27))
        if name=='news':
            scene.update(eye=v((-1.68,-3.07,3.43),(-.23,-3.12,4.86),w),at=(.02,-1.167,.07),focus=(.1,-1.11,.15),iris=59,fov=51)
            for j in range(10):m[121+j]=T(z=.27*(1-sm((u-.12-j*.032)/.16)))
    if name in ('city','mt','ftx','failure','inter'):
        scene.update(source=(-2.2,4.,1.55),sun=(3.,1.2,-1.8),key=(2.47,3.12,3.68),rim=(.71,.38,.21),sky=(.092,.151,.225),fog=.012,shadow=21,sc=.24,iris=4,env=.46,hotspot=(.44,.94),atmosphere=.106,grade=.68)
        if name=='city':
            scene.update(eye=v((-.74,1.5,5.88),(.68,1.77,5.38),w),at=(.19,11.6,.3),fov=86,window=1.23-1.48*sm((u-.27)/.55))
        if name=='mt':
            scene.update(eye=v((-3.26,12.08,8.42),(-2.3,13.65,8.65),w),at=(.06,16.35,.55),fov=66,window=1.21-.89*w,grade=.61,fog=.008)
        if name=='ftx':
            scene.update(eye=v((3.43,4.291,4.318),(3.46,5.793,3.22),w),at=(5.945,15.98,-1.38),fov=67,window=1.12-1.11*sm((u-.56)/.38),grade=.68,fog=.008,hotspot=(.91,.94))
        if name=='failure':
            scene.update(eye=v((-.62,9.75,5.94),(-1.59,9.14,6.62),w),at=(.638,10.36,1.37),fov=53,window=1.2-1.41*sm((u-.13)/.46),grade=.85,iris=8,fog=.005,source=(1.,4.,.93))
        if name=='inter':
            scene.update(eye=v((1.54,3.34,5.46),(-.49,1.14,5.73),w),at=(.37,16.45,3.7),fov=91,window=1.05-1.23*sm((u-.26)/.39),grade=.71,hotspot=(.6,.68))
    if name in ('columns','bank','gov'):
        scene.update(source=(-4.22,3.66,1.527),sun=(2.96,1.76,-1.4),key=(2.85,3.6,4.7),rim=(.61,.39,.21),env=.42,sky=(.114,.148,.23),fog=.015,shadow=14,iris=12,sc=.86,grade=.82,hotspot=(.12,.975),atmosphere=.126)
        if name=='columns':
            scene.update(eye=v((1.17,1.729,2.817),(.73,1.71,2.968),w),at=(-1.95,5.62,.052),focus=(.04,4.217,.62),fov=68)
        if name=='bank':
            scene.update(eye=v((3.69,3.27,1.938),(3.43,3.92,1.517),w),at=(1.277,4.21,.043),focus=(2.51,4.07,.415),fov=58,iris=29,grade=.81)
        if name=='gov':
            scene.update(eye=v((-.04,1.217,16.77),(.093,1.132,15.2),w),at=(0,6.83,-.399),fov=64,shadow=19,grade=.91,iris=2)
    if name in ('loss','chair'):
        scene.update(source=(-4.,1.57,.62),sun=(2.53,1.82,-1.59),key=(3.3,4.108,5.07),rim=(1.26,.64,.32),env=.47,sky=(.025,.039,.056),fog=.016,shadow=8.,iris=20,sc=1.89,style=6,grade=1.13,hotspot=(.06,.67),atmosphere=.052)
        if name=='loss':
            scene.update(eye=v((.412,1.766,3.962),(-.128,1.55,2.133),w),at=(0,1.24,-3.76),fov=58,focus=(.11,1.07,-3.923),iris=12)
        if name=='chair':
            scene.update(eye=v((-1.026,1.57,-1.22),(-.219,1.451,-1.495),w),at=(.0,1.167,-3.933),focus=(.0,1.314,-4.026),fov=43,iris=29,source=(-4.,1.83,1.2),grade=1.14)
    return scene
