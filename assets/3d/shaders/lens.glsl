#version 330
in vec2 uv;
uniform sampler2D img;
uniform vec2 size;
uniform float focus;
uniform float iris;
uniform float ssao;
uniform vec3 sky;
uniform vec3 sunlight;
uniform vec2 hotspot;
uniform float atmosphere;
out vec4 color;
float blur(float z){return min(43.,abs(1.-focus/max(z,.0001))*iris);}
vec3 atmosphereCol(vec2 p){
 vec2 q=(p-hotspot)*vec2(.5625,1.);
 return sky*(.48+.65*p.y)+sunlight*exp(-dot(q,q)*11.)*atmosphere;
}
void main(){
 vec4 c=texture(img,uv);float z=c.a;
 float bg=float(z<.0001);if(bg==1.){c=vec4(atmosphereCol(uv),300.);z=300.;}
 float coc=blur(z)*size.x/1080.;
 vec2 dp=vec2(.707,.707);
 vec3 acc=c.rgb;
 float tot=1.;
 if(coc>.9){
   for(int j=0;j<110;j++){
     float d=sqrt((float(j)+.8)/110.);
     vec2 loc=uv+dp*(coc*d)/size;
     vec4 n=texture(img,loc);
     if(n.a<.0001)n=vec4(atmosphereCol(loc),300.);
     float w=1.-smoothstep(.8,1.25,d*coc/(blur(n.a)*size.x/1080.+.63));
     if(n.a>z)w=1.;
     w*=1.+min(.82,dot(n.rgb,vec3(.13)));
     acc+=n.rgb*w;tot+=w;dp=mat2(-.73737,-.67549,.67549,-.73737)*dp;
   }
 }
 vec3 l=acc/tot;
 float occlusion=0.;
 if(bg<.5&&coc<14.){
   for(int j=0;j<12;j++){
     float dist=(float(j)+1.)*1.84;
     float cur=texture(img,uv+dp*dist/vec2(1080.,1920.)).a;
     float delta=(z-cur)/max(.001,z);
     occlusion+=smoothstep(.001+dist*.00059,.0047+dist*.00098,delta)*(1.-smoothstep(.028,.112,delta));
     dp=mat2(-.73737,-.67549,.67549,-.73737)*dp;
   }
 }
 l*=1.-min(.66,occlusion*ssao/12.);
 vec2 to=(uv-hotspot)*vec2(.5625,1.);
 l+=sunlight*atmosphere*.057*exp(-dot(to,to)*8.2);
 color=vec4(l,1.);
}
