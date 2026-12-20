# Câmera e luz dos planos do vídeo 03 da Neovanguard, por João (github.com/joaoinky/3D-model-LIB).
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
    X=(1.,0.,0.);Y=(0.,1.,0.)
    def shot(a,b,c,d=None,f=43,**extras):
        scene.update(eye=v(a,b,w),at=v(c,d if d is not None else c,w),fov=f)
        scene.update(extras)
    if name in ('energia','volta'):
        rect=name=='energia'
        drop=sm((u-(.59 if rect else .34))/.072)
        theta=-.254+drop*.508
        m[1]=T(z=.56)*R(theta,X)*T(z=-.56)
        light=1.-sm((u-(.642 if rect else .393))/.092)
        scene.update(power=light,env=.52+.07*light,grade=.64+.136*light,iris=43,focus=(0,.4 if rect else -.845,1.014),atmosphere=.014,rim=(3.51,1.36,.397))
        if rect:
            shot((1.929,-2.47,4.615),(.375,-1.368,6.834),(.051,-.469,.874),(.04,-.12,.584),45,up=(-.091,1.,0),source=v((-3.46,1.174,2.746),(-3.97,2.433,2.117),u),sun=(3.,.07,1.1))
        else:
            shot((-3.057,2.298,4.212),(-2.63,1.45,3.416),(-.221,-.284,.948),(.01,-.78,1.012),42,up=(.173,1.,0),source=(-1.9,1.47,.97),sun=(3.,1.43,.39))
    if name in ('parada','controle','maioria'):
        for k in range(1,4):
            if name=='parada':
                x=min(1.,u/.88)
                theta=(.87*k+(x-x*x/2)*3.91)
            else:theta=1.3*k+t*(2.64 if name=='controle' else 3.735)
            m[k]=T(y=(k-2)*2.25)*R(theta)*T(y=(2-k)*2.25)
        scene.update(grade=.712,source=(-3.08,2.84,1.395),rim=(3.01,1.232,.318),env=.43,atmosphere=.012,focus=(0,0,.37),iris=23)
        if name=='parada':
            shot((.591,-.332,3.687),(.394,-.423,4.373),(.02,-.27,.195),f=45,power=1-sm(u/.42),grade=.78-.27*sm(u))
        if name=='controle':
            shot((1.172,-.476,2.073),(.851,-.32,1.595),(.02,-.056,.496),f=46,iris=39,focus=(0,.02,.528),sun=(1.86,1.42,.58))
        if name=='maioria':
            shot((-2.415,-2.573,2.659),(-2.141,-1.912,2.42),(.066,-.171,.04),(.137,.137,.42),46,iris=27,focus=(-.184,.14,.466),up=(.18,1.,0))
    if name in ('interrupcao','empresa','risco'):
        scene.update(shadow=15,style=4,iris=12,fog=.021,sky=(.047,.063,.084),source=(.643,4.96,.675),sun=(.35,1.17,-2.38),key=(2.14,2.791,3.7),rim=(.973,1.365,2.088),env=.325,grade=.716,atmosphere=.014)
        if name=='interrupcao':
            shot((.02,2.319,3.997),(-.028,2.411,2.714),(.032,2.951,-6.15),f=69,focus=(0,2.,-4.8))
            scene.update(powers={10+i:.012+.988*(1-sm((u-.039*i)/.135))for i in range(18)},grade=.79-.497*sm(u),fog=.019-.012*u)
        if name=='empresa':
            shot((-.826,.61,3.614),(-.481,.973,.932),(-.081,2.423,-3.9),(.03,2.596,-4.578),61,up=(.035,1.,0),fog=.023,env=.488)
        if name=='risco':
            shot((1.217,4.957,2.579),(1.167,4.412,.734),(-.431,2.375,-2.774),(-.25,2.871,-4.879),62,up=(.091,1.,.064),grade=.561)
    if name in ('pergunta','deslocamento','mundo','fecho'):
        scene.update(iris=13,env=.46,grade=.68,focus=(0,.19,2.61),key=(2.81,3.547,4.596),sun=(2.7,.29,-1.248),rim=(4.017,1.257,.302),sky=(.008,.016,.032),source=(-3.861,2.621,.51),atmosphere=.034,hotspot=(.08,.91),fog=.0021)
        if name=='pergunta':
            shot((.258,.613,7.272),(.484,.461,8.281),(0,-1.558,.1),(.036,-1.399,.068),55,source=(-3.874,2.435,1.278),grade=.734)
            lat,lon=32,118-15*w
        elif name=='deslocamento':
            shot((-1.04,.325,6.613),(-.671,.482,6.877),(.096,.051,.224),(.14,.135,.16),60,source=(-2.6,2.72,2.437),focus=(.03,-.2,2.49),grade=.843,iris=12)
            lat,lon=17,103-31*w
        elif name=='mundo':
            shot((.414,.394,7.711),(.177,.217,8.018),(.033,-.56,.013),(.025,-.765,.041),57,grade=.889,source=(-2.58,2.135,3.181),sun=(1.75,.21,-1.24),env=.68)
            lat,lon=2,-41-20*w
        else:
            shot((-.196,.452,8.774),(.03,.62,9.582),(0,1.613,0),(0,1.252,0),54,source=(-3.186,3.983,1.277),rim=(2.736,.861,.365),grade=.728-.12*u,env=.448)
            lat,lon=-6,5-18*w
        m[1]=R(-.119)*R(radians(lat),X)*R(radians(-90-lon),Y)
    if name in ('taxa','seleciona','ativas'):
        for j in range(25):
            r,c=divmod(j,5)
            d=math.hypot(r-2,c-2)
            if name=='taxa':p=.076+.923*sm((u-.124*d)/.19)
            elif name=='seleciona':p=.153+.85*sm((u-.13*c)/.28)
            else:p=.067+.928*sm((u-.078*(r+c))/.18)
            scene.setdefault('powers',{})[20+j]=p
        scene.update(iris=27,source=(-2.71,2.938,-3.13),key=(3.742,4.827,6.27),sun=(3.71,1.422,-.529),env=.425,atmosphere=.043,sky=(.021,.036,.055),focus=(0,.225,0),shadow=7,grade=.71)
        if name=='taxa':
            shot((2.14,1.17,2.33),(2.023,2.218,3.98),(-.271,.212,.083),(.16,.04,.264),52,iris=49)
        elif name=='seleciona':
            shot((.881,5.822,-1.419),(1.276,4.297,-1.249),(.087,.15,.038),(-.19,.086,.073),48,iris=31,sun=(1.94,1.22,2.372))
        else:
            shot((-3.767,3.462,6.882),(-4.441,4.957,7.014),(.012,-.126,.281),(.52,-.02,.528),51,iris=18)
    if name in ('espera','meta','pendente'):
        scene.update(sun=(1.872,.35,.365),source=(-3.32,1.962,.745),grade=.718,env=.546,iris=37,focus=(0,0,.15),atmosphere=.009)
        m[2]=R(-1.63-t*2*pi/3600)
        m[1]=R(-2*pi*((t+4.771)%60)/60)
        if name=='espera':
            shot((-2.768,2.61,1.735),(-1.973,2.235,1.337),(-.507,.629,.152),(-.281,.688,.155),46,focus=(-.675,.742,.141),source=(-2.15,.845,.911),grade=.801)
        if name=='meta':
            shot((1.425,-1.427,7.261),(-.458,-1.128,7.921),(.017,-.651,.122),(.003,-.631,.096),57,focus=(0,.491,.18),iris=24)
        if name=='pendente':
            shot((2.372,-2.642,2.31),(1.697,-2.184,1.71),(.791,-.465,.126),(.551,-.604,.193),51,up=(.183,1.,.097),focus=(.491,-.627,.165),iris=29)
    if name in ('demora','ajuste','caminho','propoe','recusa'):
        scene.update(iris=32,grade=.702,sun=(3.531,1.131,-1.41),rim=(4.476,1.561,.379),source=(-2.832,3.79,-1.476),env=.423,focus=(0,.385,.591),sky=(.023,.041,.065),fog=.008,shadow=5.7)
        for j in range(6,15):m[j]=T(z=.48*u-.24)
        if name=='demora':
            shot((-2.066,1.112,4.052),(-1.765,.882,3.619),(.351,.401,.127),f=48,focus=(-.312,.391,.786))
            m[40]=None
            for j in range(6,15):
                if j>10:m[j]=None
                else:m[j]=T(z=-.05+.552*w)
        if name=='ajuste':
            shot((.44,1.323,5.391),(-.126,1.527,5.884),(0,.684,.042),f=57,focus=(.0,1.22,.263))
            m[40]=T(y=-.335+.978*sm((u-.242)/.417))
            for j in range(6,15):m[j]=T(z=-1.26+2.298*sm((u-.349)/.703))
        if name=='caminho':
            shot((-2.344,4.048,4.994),(-1.748,3.97,3.78),(0,.144,.325),(.092,.314,.821),47,iris=22)
            m[40]=None
            for j in range(6,15):m[j]=T(z=-1.14+2.14*w)
        if name=='propoe':
            shot((2.866,2.989,2.239),(2.981,2.06,1.97),(.041,.625,.09),(.175,.405,.115),51)
            for j in range(6,15):m[j]=T(z=-1.529+1.538*w)
        if name=='recusa':
            a=sm((u-.41)/.395)
            shot((2.265,5.136,4.795),(.677,5.235,5.021),(.035,.566,.169),(.704,.507,.547),58,iris=19,power=1.-.933*sm((u-.314)/.09))
            # A placa já saiu da travessa antes de ser desviada para fora da fila.
            for j in range(6,15):m[j]=T(z=1.337+.235*sm(u/.28))
            m[10]=T(2.674*a,.327*math.sin(a*pi),1.337+.235*sm(u/.28))*R(-.196*a,Y)
    if name in ('verifica','local','regra','proprio'):
        scene.update(style=6,source=(-4.297,2.974,-.773),sun=(2.14,1.021,1.769),rim=(1.643,.729,.224),key=(3.36,4.351,5.68),grade=.754,env=.623,iris=28,focus=(0,.427,1.02),fog=.013,shadow=7.01,atmosphere=.079,sky=(.08,.095,.125),hotspot=(.124,.768))
        scene['powers']={10:1.,11:.45+.55*(sin(21*t)>.31),12:.23+.77*(sin(31.6*t)>.2)}
        if name=='verifica':
            shot((-2.094,2.693,6.495),(-1.197,2.442,5.346),(.033,.658,.063),(.12,.487,.101),57)
        if name=='local':
            shot((2.483,.781,2.13),(2.032,.63,2.339),(1.079,.338,1.079),(1.118,.352,1.102),49,focus=(1.232,.373,1.183),iris=42,atmosphere=.017)
        if name=='regra':
            shot((-2.794,1.185,2.813),(-2.331,.82,2.593),(-.856,.387,1.075),(-.739,.309,1.098),47,iris=34,focus=(-.85,.335,1.106))
        if name=='proprio':
            shot((2.453,1.613,4.743),(3.41,2.38,7.212),(.0,.694,.385),(-.352,1.173,.153),59,iris=24,focus=(.117,.684,.5),grade=.694)
    if name in ('emissao','quantia','unidade','limite'):
        scene.update(grade=.698,iris=46,source=(-3.706,1.85,1.527),sun=(4.52,.89,.336),rim=(3.289,1.415,.365),env=.506,atmosphere=.014,focus=(0,0,.34))
        m[1]=R(-.079+.117*w)
        if name=='emissao':shot((-2.037,-2.839,1.432),(-1.621,-2.277,1.739),(.018,-.659,.237),f=53,focus=(-.32,-1.079,.326))
        if name=='quantia':shot((-1.144,2.871,2.7),(-1.478,2.071,2.928),(.127,.221,.266),(.307,.144,.287),49,focus=(.099,.472,.328))
        if name=='unidade':shot((-.164,-2.466,6.536),(1.028,-2.554,6.118),(.119,-1.263,.125),(.139,-1.226,.112),57,grade=.794,iris=23,focus=(0,.08,.36))
        if name=='limite':shot((2.89,.181,.991),(2.623,-.293,.47),(1.352,.037,.106),(1.145,.167,.088),54,focus=(2.027,-.006,.162),iris=38)
    if name=='carga':
        shot((5.711,4.538,7.511),(4.642,4.947,6.635),(.0,2.186,.241),(-.334,2.38,-.04),64,source=(-3.751,2.993,-1.143),sun=(2.812,.572,.227),rim=(2.312,1.046,.415),key=(2.16,2.887,3.972),grade=.72,focus=(1.318,2.419,1.819),shadow=14,fog=.024,sky=(.219,.311,.436),iris=10,hotspot=(.114,.81),atmosphere=.189)
    return scene
