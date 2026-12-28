"""Drawing tools shared by every film. Every shot is one fragment shader drawn on a full-screen triangle.

Coordinates: y runs from -1 to 1, x from -1.78 to 1.78. The film crop shows y between about -0.74 and 0.74.
A[] and B[] hold the joints of Daro and Imri, computed in poses.py.
"""

VERTEX = """
#version 330
in vec2 v;
void main(){ gl_Position = vec4(v, 0.0, 1.0); }
"""

COMMON = """
#version 330
uniform vec2 res;
uniform float t;
uniform vec2 A[14];
uniform vec2 B[14];
uniform vec4 fig_info;   // Daro size, Imri size, Daro facing, Imri facing
out vec4 frag;

float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){
    vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y);
}
float fbm(vec2 p){
    float a = 0.5, s = 0.0;
    for(int i=0;i<5;i++){ s += a*noise(p); p = mat2(1.6,1.2,-1.2,1.6)*p + 3.1; a *= 0.5; }
    return s;
}
float smin(float a, float b, float k){ float h = clamp(0.5+0.5*(b-a)/k, 0.0, 1.0); return mix(b,a,h)-k*h*(1.0-h); }
float cap(vec2 p, vec2 a, vec2 b, float r1, float r2){
    vec2 pa = p-a, ba = b-a; float h = clamp(dot(pa,ba)/max(dot(ba,ba),1e-6), 0.0, 1.0);
    return length(pa-ba*h) - mix(r1, r2, h);
}
float box(vec2 p, vec2 b){ vec2 d = abs(p)-b; return length(max(d,0.0))+min(max(d.x,d.y),0.0); }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c,-s,s,c); }
float cover(float d){ float w = 1.6/res.y; return smoothstep(w, -w, d); }

vec3 fire(float x){
    x = clamp(x, 0.0, 1.0);
    return vec3(1.0,0.22,0.03)*x*1.3 + vec3(1.0,0.55,0.12)*pow(x,3.0)*1.7 + vec3(0.7,0.6,0.4)*pow(x,8.0);
}
// Flames rising from height 0 to about 1, for y measured from the burning edge.
float flames(float x, float y, float seed){
    float n = fbm(vec2(x*3.2+seed, y*1.7 - t*2.3));
    n += 0.35*noise(vec2(x*9.0+seed, y*4.0 - t*5.0)) - 0.15;
    return clamp((n*1.75 - y - 0.25)*1.5, 0.0, 1.0) * smoothstep(-0.12, 0.05, y);
}
float flicker(){ return 0.82 + 0.18*noise(vec2(t*7.0, 2.0)) + 0.08*sin(t*19.0); }

vec3 embers(vec2 p, float speed){
    vec3 c = vec3(0.0);
    for(int i=0;i<4;i++){
        float k = 2.5 + float(i)*1.7;
        vec2 q = p*k + vec2(float(i)*7.3 + t*0.5*speed, -t*(0.9+0.25*float(i))*speed);
        q.x += 0.35*sin(q.y*1.3 + float(i));
        vec2 id = floor(q), f = fract(q)-0.5;
        float h = hash(id + float(i)*17.0);
        f += 0.32*vec2(sin(h*40.0+t), cos(h*61.0+t*0.8));
        float on = step(0.80, h) * (0.5+0.5*sin(t*6.0+h*90.0));
        c += vec3(1.0,0.42,0.1) * on * 0.0011/(dot(f,f)+0.0006);
    }
    return c;
}
float rain(vec2 p, float slant){
    float s = 0.0;
    for(int i=0;i<3;i++){
        float k = 1.0 + float(i)*0.7;
        vec2 q = p; q.x += q.y*slant; q *= vec2(26.0, 1.5)*k;
        q.y += t*(6.5+float(i)) + hash(vec2(floor(q.x), float(i)))*20.0;
        float h = hash(floor(q)+float(i)*9.0);
        vec2 f = fract(q);
        s += step(0.72,h) * smoothstep(0.10,0.0,abs(f.x-0.5)) * smoothstep(0.0,0.5,f.y)*smoothstep(1.0,0.5,f.y) * (0.5/k);
    }
    return s;
}

float figure(vec2 p, vec2 J[14], float s, float face){
    if(distance(p, J[2]) > 1.1*s) return 1.0;
    float d = length((p-J[0])*vec2(1.08,0.95)) - 0.066*s;                                // head
    d = smin(d, length(p-J[0]-vec2(-0.022*face, 0.022)*s) - 0.062*s, 0.02*s);             // hair
    d = smin(d, cap(p, J[0]+vec2(-0.02*face,0.03)*s, J[0]+vec2(-0.092*face,0.012)*s, 0.040*s, 0.010*s), 0.012*s); // loose hair
    d = smin(d, cap(p, J[0]+vec2(-0.03*face,0.00)*s, J[0]+vec2(-0.082*face,-0.045)*s, 0.040*s, 0.010*s), 0.012*s);
    d = smin(d, cap(p, J[0]+vec2(-0.02*face,0.045)*s, J[0]+vec2(-0.050*face,0.088)*s, 0.034*s, 0.008*s), 0.014*s);
    d = smin(d, cap(p, J[1]+vec2(-0.035*face,0.028)*s, J[1]+vec2(0.035*face,0.020)*s, 0.034*s, 0.030*s), 0.02*s); // collar
    d = min(d, cap(p, J[0]+vec2(0.055*face,-0.010)*s, J[0]+vec2(0.074*face,-0.018)*s, 0.012*s, 0.006*s)); // nose
    d = smin(d, cap(p, J[0], J[1], 0.026*s, 0.034*s), 0.02*s);
    d = smin(d, cap(p, mix(J[1],J[2],0.10), J[2], 0.082*s, 0.070*s), 0.03*s);             // chest
    d = smin(d, cap(p, J[2], J[11], 0.072*s, 0.098*s), 0.04*s);                           // coat
    vec2 sh = mix(J[1], J[2], 0.10);
    float a1 = min(cap(p, sh, J[3], 0.044*s, 0.036*s), cap(p, J[3], J[4], 0.036*s, 0.026*s));
    float a2 = min(cap(p, sh, J[5], 0.044*s, 0.036*s), cap(p, J[5], J[6], 0.036*s, 0.026*s));
    a1 = min(a1, length(p-J[4])-0.023*s); a2 = min(a2, length(p-J[6])-0.023*s);
    d = smin(d, min(a1,a2), 0.014*s);
    float l1 = min(cap(p, J[2], J[7], 0.060*s, 0.045*s), cap(p, J[7], J[8], 0.045*s, 0.032*s));
    float l2 = min(cap(p, J[2], J[9], 0.060*s, 0.045*s), cap(p, J[9], J[10], 0.045*s, 0.032*s));
    l1 = min(l1, cap(p, J[8], J[12], 0.027*s, 0.018*s));
    l2 = min(l2, cap(p, J[10], J[13], 0.027*s, 0.018*s));
    return smin(d, min(l1,l2), 0.014*s);
}
// Draws one person as a dark shape with fire light along the edges that face the light.
vec3 draw(vec3 bg, vec2 p, vec2 J[14], float s, float face, vec2 light, vec3 rim, vec3 body){
    float d = figure(p, J, s, face);
    if(d > 0.02) return bg;
    vec2 e = vec2(0.003*s+0.001, 0.0);
    vec2 n = normalize(vec2(figure(p+e.xy,J,s,face)-d, figure(p+e.yx,J,s,face)-d)+1e-5);
    float edge = smoothstep(-0.017*s-0.002, 0.0, d);
    float lit = max(dot(n, normalize(light)), 0.0);
    vec3 c = body + rim*edge*edge*lit*lit*0.95;
    return mix(bg, c, cover(d));
}
float roof_edge;   // 0 at the side walls of a house, 1 further in
// A row of houses. Returns roof height at x; id is written out for variety.
float roofline(float x, float w, float seed, out float id, out float lx){
    float c = x/w; id = floor(c); lx = fract(c)-0.5;
    float h = 0.30 + 0.32*hash(vec2(id, seed));
    float hw = 0.36 + 0.10*hash(vec2(id, seed+4.0));
    roof_edge = smoothstep(0.0, 0.13, hw-abs(lx) + 0.05*(noise(vec2(x*14.0,t*3.0))-0.5));
    if(abs(lx) > hw) return -1.0;
    return h + (0.42+0.25*hash(vec2(id,seed+2.0)))*(hw-abs(lx))*w;
}
"""

POST = """
#version 330
uniform sampler2D img;
uniform sampler2D text;
uniform vec2 res;
uniform float t;
uniform float fade;
uniform float drain;    // colour leaving the picture
uniform float text_a;
out vec4 frag;
float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
vec3 blur(vec2 uv, float lod){
    vec2 o = exp2(lod)/res; vec3 s = vec3(0.0);
    for(int i=0;i<8;i++){ float a = float(i)*0.7854+0.3; s += textureLod(img, uv+vec2(cos(a),sin(a))*o*0.9, lod).rgb; }
    return s/8.0;
}
void main(){
    vec2 uv = gl_FragCoord.xy/res; vec2 p = (uv*2.0-1.0)*vec2(res.x/res.y,1.0);
    vec2 ca = (uv-0.5)*0.0016;
    vec3 c = vec3(texture(img,uv+ca).r, texture(img,uv).g, texture(img,uv-ca).b);
    c += blur(uv,3.0)*0.07 + blur(uv,4.5)*0.06 + blur(uv,6.0)*0.05;
    c *= 1.0-0.30*smoothstep(0.7,1.9,length(p));
    c = c*0.92; c = (c*(2.51*c+0.03))/(c*(2.43*c+0.59)+0.14);       // film-like tone curve
    c = pow(clamp(c,0.0,1.0), vec3(1.0/1.55));
    c = mix(c, vec3(dot(c,vec3(0.3,0.55,0.15)))*vec3(0.82,0.93,1.10), drain);
    c += (hash(gl_FragCoord.xy+fract(t)*613.0)-0.5)*0.030;
    c *= fade;
    float bar = 1.0-(res.x/res.y)/2.39;
    c *= step(bar*0.5, uv.y)*step(uv.y, 1.0-bar*0.5);
    vec4 tx = texture(text,uv);
    c = mix(c, tx.rgb, tx.a*text_a);
    frag = vec4(c,1.0);
}
"""
