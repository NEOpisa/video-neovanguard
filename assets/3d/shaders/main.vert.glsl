#version 330
in vec3 p;
in vec3 n;
in vec2 tc;
in vec3 pigment;
in vec4 prop;
uniform mat4 world;
uniform mat4 vp;
uniform mat4 vm;
uniform mat4 light;
out vec3 pt;
out vec3 normal;
out vec3 alb;
out vec2 uv;
flat out vec4 spec;
out vec3 lp;
out float distanceZ;
void main() {
 vec4 q=world*vec4(p,1.);
 pt=q.xyz;normal=mat3(world)*n;alb=pigment;spec=prop;uv=tc;
 gl_Position=vp*q;
 lp=(light*q).xyz*.5+.5;distanceZ=-(vm*q).z;
}
