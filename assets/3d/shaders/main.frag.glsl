#version 330
in vec3 pt;
in vec3 normal;
in vec3 alb;
in vec2 uv;
flat in vec4 spec;
in vec3 lp;
in float distanceZ;
uniform sampler2D material;
uniform sampler2D geoAtlas;
uniform sampler2DShadow shadow;
uniform vec3 eye;
uniform vec3 source;
uniform vec3 sky;
uniform vec3 key;
uniform vec3 sun;
uniform vec3 rim;
uniform vec3 contra;
uniform float env;
uniform float fog;
uniform float elapsed;
uniform float power;
uniform float sc;
uniform float window;
uniform int style;
out vec4 color;
float sat(float a){return clamp(a,0.,1.);}
const float PI=3.1415927;
float sombra(vec3 n){
 float k=sat(dot(n,source));
 float margin=.999-max(abs(lp.x*2.-1.),abs(lp.y*2.-1.));
 if(margin<.008||k<.001)return 1.;
 float bias=(.00014+.00063*(1.-k));
 vec3 l=vec3(lp.xy,lp.z-bias);
 float val=0.;
 vec2 g=vec2(.00055,.0002);
 for(int i=0;i<10;i++){
  val+=texture(shadow,vec3(l.xy+g*(.5+float(i)*.24),l.z));
  g=mat2(-.73737,-.67549,.67549,-.73737)*g;
 }
 return mix(1.,val*.1,smoothstep(.008,.045,margin));
}
float strip(vec3 r, vec3 target, float wide, float tall, float rough){
 vec3 ax=normalize(cross(target,vec3(.001,1.,0.))),ay=cross(target,ax);
 float d=dot(target,r);if(d<.08)return 0.;
 vec2 p=abs(vec2(dot(r,ax),dot(r,ay)))/d;
 float f=rough*rough+.018;
 vec2 a=vec2(wide,tall);
 vec2 m=(1.-smoothstep(a-f*1.6,a+f*1.6,p))*(a/(a+f*.72));
 return m.x*m.y;
}
vec3 lit(vec3 N,vec3 V,vec3 L,vec3 al,float m,float r,vec3 l){
 vec3 H=normalize(V+L);
 float nh=sat(dot(N,H)),nl=sat(dot(N,L)),nv=sat(dot(N,V)),vh=sat(dot(V,H));
 float a=r*r;float a2=a*a;
 float d=nh*nh*(a2-1.)+1.;
 float D=a2/(PI*d*d+.000004);
 float k=(r+1.)*(r+1.)*.125;
 float vis=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));
 vec3 f=mix(vec3(.055),al,m);
 f+=(1.-f)*pow(1.-vh,5.);
 return l*nl*(al*(1.-m)/PI+f*D*vis);
}
void main(){
 vec3 borda=spec.w==12.?contra:rim;
 vec3 V=normalize(eye-pt);
 vec3 N=normalize(normal);
 if (!gl_FrontFacing)N=-N;
 vec3 Q=abs(N);
 vec2 a=(Q.z>Q.x&&Q.z>Q.y)?pt.xy:(Q.x>Q.y?pt.zy:pt.xz);
 a*=sc;
 vec4 fine=texture(material,a*.77);
 vec4 grit=texture(material,a*.155+vec2(.4,.1));
 vec4 base=texture(material,a*.046);
 float pat=grit.b*.7+base.g*.3;
 float stone=float(spec.w==1.);
 float m=spec.y;
 vec3 al=alb;
 float r=spec.x;
 if(spec.w!=4.){
   float stains=.64*pat+.36*fine.g;
   float hair=max(fine.a,grit.a);
   float flaw=(.6*(grit.r-.5)+.34*(fine.r-.5)+.2*(base.g-.5));
   float db=stone>.5?.35:.085;
   if(spec.w==2.||spec.w==12.){
     vec2 radial=vec2(atan(a.y,a.x)/6.283+0.5,length(a)*.66);
     float grooves=texture(material,radial*vec2(.24,1.15)).b;
     flaw+=.44*(grooves-.5);
     r+=.15*(grooves-.5);
     db=.102;
   }
   N=normalize(N+vec3(flaw,(fine.g-.5)*.32+(grit.g-.5)*.46+hair*.55,(grit.b-.5)*.56)*db);
   r=clamp(r+(stains-.5)*.28+(grit.r-.5)*.15+hair*.22,.14,.93);
   al*=(1.+flaw*(.26+stone*.87)+hair*.33+(base.g-.5)*(.24+stone*.78));
 }
 if(spec.w==10.){
    vec3 geo=texture(geoAtlas,uv).rgb;
    vec2 delta=1./vec2(6144.,3072.);
    float ud=texture(geoAtlas,uv+vec2(delta.x*1.25,0.)).b-texture(geoAtlas,uv-vec2(delta.x*1.25,0.)).b;
    float vd=texture(geoAtlas,uv+vec2(0.,delta.y*1.25)).b-texture(geoAtlas,uv-vec2(0.,delta.y*1.25)).b;
    vec2 g=uv*vec2(36.,18.);
    vec2 a0=abs(fract(g+.5)-.5)/max(fwidth(g),vec2(.00001));
    float grid=1.-smoothstep(.12,1.32,min(a0.x,a0.y));
    vec3 lon=normalize(dFdx(pt)*dFdy(uv.y)-dFdy(pt)*dFdx(uv.y));
    vec3 lat=normalize(cross(N,lon));
    N=normalize(N-.76*(ud*lon+vd*lat));
    al=mix(vec3(.014,.028,.047),vec3(.257,.31,.348),geo.r);
    al+=geo.g*vec3(.233,.137,.087)+grid*vec3(.053,.06,.068);
    al*=.864+pat*.257;
    r=mix(.331,.514,geo.r)+.125*(grit.b-.5);m=.804;
 }
 float k=sombra(N);
 vec3 R=reflect(-V,N);
 float nv=sat(dot(N,V));
 vec3 F=mix(vec3(.047),al,m); F=F+(1.-F)*pow(1.-nv,5.)*(1.-.5*r);
 vec3 bounce=mix(vec3(.012,.015,.019),vec3(.15,.205,.26),smoothstep(-.71,.99,R.y));
 bounce+=vec3(.13,.163,.196)*pow(1.-abs(R.y),12.);
 bounce+=key*.68*strip(R,normalize(source+vec3(.03,.04,.01)),.48,.135,r);
 bounce+=key*.48*strip(R,normalize(vec3(-.78,.43,.56)),.136,.89,r);
 bounce+=borda*.76*strip(R,normalize(sun+vec3(.0,-.07,.1)),.12,1.12,r);
 bounce+=vec3(.48,.69,.91)*strip(R,normalize(vec3(.19,.84,-.56)),.80,.058,r);
 bounce+=vec3(.08,.17,.3)*pow(abs(sin(R.x*6.+R.z)),10.);
 if(spec.w==4.){
    bounce+=sky*1.65*smoothstep(-.16,.28,R.y);
 }
 vec3 l=lit(N,V,source,al,m,r,key)*k;
 l+=lit(N,V,sun,al,m,r+.035,borda);
 l+=env*(al*(1.-m)*vec3(.115,.142,.17)*(.58+.42*N.y)+F*bounce*(1.-.66*r*r)*(.54+.46*k));
 float dark=.0;
 if(style==6){
   float blinds=.57+.43*smoothstep(-.81,.32,cos((pt.y+.35*pt.x+.12*pt.z)*27.1));
   float cone=.21+.79*exp(-.47*(pt.z+3.848)*(pt.z+3.848));
   l+=lit(N,V,normalize(vec3(-3.7,2.,1.219)),al,m,min(.89,r+.086),vec3(2.63,4.06,6.29))*blinds*cone;
   l+=lit(N,V,normalize(vec3(1.52,1.47,.46)),al,m,r,vec3(.86,.68,.55));
 }
 if(style==4){
   float lamps=pow(max(0.,cos(pt.z*1.7+.12)),8.);
   l+=al*lamps*.27*vec3(.69,.88,1.)*smoothstep(.3,3.9,pt.y);
 }
 float e=spec.z;
 if(spec.w==3.)e*=power;
 if(spec.w==5.)e*=smoothstep(-.06,.06,window-(.5+.5*sin(floor(pt.y*2.6)*8.71+floor(pt.x*1.7)*19.)));
 if(spec.w==6.)e*=.84+.16*sin(elapsed*5.+pt.z*13.+pt.y*19.);
 if(spec.w==7.)e*=power*(.88+.12*sin(elapsed*11.+pt.z*2.+pt.x*12.));
 if(spec.w==8.)e*=smoothstep(-.15,.35,power-pt.x);
 if(spec.w==10.)l+=vec3(.056,.098,.135)*pow(1.-nv,3.8);
 l+=al*e;
 float haze=1.-exp(-distanceZ*fog);
 l=mix(l,sky,haze);
 color=vec4(max(vec3(.00007),l),distanceZ);
}
