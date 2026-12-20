#version 330
out vec2 uv;
void main(){
 vec2 pt=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(pt*2.-1.,.0,1.);uv=pt;
}
