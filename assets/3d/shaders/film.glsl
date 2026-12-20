#version 330
in vec2 uv;uniform sampler2D img;
uniform float grade;uniform float time;
out vec4 color;
float grain(vec2 p){return fract(52.982*.99999*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 film(vec3 x){return clamp((x*(2.51*x+0.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){
 vec3 light=texture(img,uv).rgb;
 vec3 bloom=vec3(0.);
 for(int i=2;i<=6;i++){vec3 blur=textureLod(img,uv,float(i)).rgb;
 bloom+=max(blur-.16,vec3(0.))*.026+blur*.009;
 }
 vec2 q=(uv-.5)*vec2(.94,1.14);
 float vign=1.-smoothstep(.045,.57,dot(q,q))*.65;
 vec3 l=(light+bloom)*vign*grade;
 float y=dot(l,vec3(.25,.66,.09));
 vec3 g=mix(vec3(y),l,1.015);
 g=film(max(g,vec3(.0)));
 g=pow(g,vec3(.475));
 g=g*vec3(.965,.983,.996)+vec3(.008,.015,.022)*(1.-g);
 g+=(grain(gl_FragCoord.xy+mod(floor(time*30.+.1)*vec2(18.,8.),121.))-.5)*(.017+.029*sqrt(max(0.,g.g)));
 color=vec4(g,1.);
}
