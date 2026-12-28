"""The pictures for each shot of the prologue (GLSL). Shared tools are in engine/shader_base.py."""

SHOTS = {}

# 1. A lantern in a window, seen through rain. The flame grows until it becomes the fire.
SHOTS["window"] = """
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    float z = mix(1.12, 0.50, smoothstep(0.0, 17.0, t));
    vec2 q = p*z + vec2(0.0, -0.10*(1.0-z));
    // water drops on the glass in front of the camera bend the picture
    vec2 dr = p*vec2(5.0, 3.6); vec2 did = floor(dr); vec2 df = fract(dr)-0.5;
    float dh = hash(did); df += 0.28*vec2(sin(dh*50.0), fract(dh*7.0 - t*0.05*dh)*2.0-1.0);
    float drop = smoothstep(0.075, 0.035, length(df*vec2(1.0,0.75)))*step(0.55, dh);
    q -= df*drop*0.5;

    float on = smoothstep(4.0, 4.5, t);
    float strike = smoothstep(4.0,4.12,t)*exp(-max(t-4.12,0.0)*2.2);
    float L = on*flicker()*(1.0 + 2.0*strike);

    vec3 col = vec3(0.010,0.014,0.022) + vec3(0.012,0.018,0.030)*fbm(q*vec2(3.0,14.0));
    col += vec3(0.30,0.12,0.03)*L*0.10/(0.12+dot(q,q));
    float win = box(q-vec2(0.0,0.05), vec2(0.40,0.50));
    float frame = abs(win)-0.030;
    vec3 inside = vec3(0.004,0.005,0.008) + vec3(1.0,0.45,0.13)*L*0.075/(0.05+dot(q+vec2(0,0.13),q+vec2(0,0.13)));
    inside *= 0.75+0.35*fbm(q*4.0);
    // curtains
    float cur = smoothstep(0.20,0.34,abs(q.x)+0.03*sin(q.y*9.0));
    inside *= mix(1.0, 0.30+0.25*sin(q.x*110.0), cur*0.8);
    col = mix(col, inside, cover(win));
    float bars = min(box(q-vec2(0.0,0.30), vec2(0.40,0.012)), frame);
    col = mix(col, vec3(0.012,0.010,0.010)+vec3(0.25,0.10,0.03)*L*0.25, cover(bars));
    float sill = box(q-vec2(0.0,-0.485), vec2(0.50,0.035));
    col = mix(col, vec3(0.02,0.015,0.013)+vec3(0.55,0.24,0.07)*L*0.35*exp(-6.0*abs(q.x)), cover(sill));

    // the lantern
    vec2 l = q-vec2(0.0,-0.27);
    float glass = box(l, vec2(0.095,0.145));
    col += vec3(1.0,0.50,0.16)*L*0.22*cover(glass);
    float metal = min(abs(glass)-0.007, box(l-vec2(0.0,-0.160), vec2(0.125,0.016)));
    metal = min(metal, box(l-vec2(0.0,0.155), vec2(0.115,0.012)));
    metal = min(metal, max(abs(l.x)-0.10+(l.y-0.165)*0.9, max(0.165-l.y, l.y-0.225)));
    metal = min(metal, max(abs(length(l-vec2(0.0,0.235))-0.055)-0.007, 0.225-l.y));
    float bend = 0.30*smoothstep(11.2,11.8,t)*smoothstep(14.0,12.2,t)*(1.0+0.3*sin(t*15.0));
    float grow = 1.0 + 0.35*strike;
    vec2 f = (l-vec2(0.0,-0.115))/(0.21*grow);
    f.x -= bend*f.y*f.y*2.0 + 0.05*sin(t*8.0+f.y*4.0)*f.y;
    float yy = clamp(f.y,0.0,1.0);
    float fw = 0.80*sqrt(yy)*(1.0-yy);
    float fl = smoothstep(0.05,-0.10,abs(f.x)-fw)*step(0.0,f.y)*step(f.y,1.0);
    col += on*fl*(vec3(1.9,0.95,0.30) + vec3(1.0,0.9,0.6)*smoothstep(0.35,0.0,length(f-vec2(0,0.25))));
    col = mix(col, vec3(0.010)+vec3(0.35,0.15,0.04)*L*0.35, cover(metal));

    col += vec3(0.25,0.32,0.45)*rain(p,0.10)*0.13;
    col += drop*vec3(0.05,0.06,0.08)*(0.4+L);
    // fire takes the screen
    float g = smoothstep(13.2, 17.0, t);
    float r = length((q-vec2(0,-0.2))*vec2(0.9,0.7));
    float n = fbm(q*4.0 - vec2(0.0,t*2.4));
    float m = smoothstep(0.0, 0.35, g*2.6 - r*1.7 - (1.0-n)*0.9);
    col = mix(col, fire(0.35+n*0.85), m);
    frag = vec4(col,1.0);
}
"""

# 2. Inside the burning house.
SHOTS["house"] = """
uniform float beam;   // 0 = still in the roof, 1 = on the floor
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    vec2 q = p*(1.0-0.004*t) + 0.004*vec2(sin(t*1.7),cos(t*2.1));
    q += 0.02*beam*vec2(sin(t*60.0),cos(t*53.0))*smoothstep(1.0,0.4,beam);
    float F = flicker();
    // wall planks
    float pl = abs(fract(q.x*4.5)-0.5);
    vec3 col = vec3(0.060,0.026,0.014)*(0.55+0.7*fbm(q*vec2(16.0,2.0)))*smoothstep(0.5,0.46,pl);
    col += vec3(0.75,0.26,0.06)*F*0.13*smoothstep(1.7,-0.6,distance(q,vec2(-1.2,0.75)));
    // window with fire outside
    vec2 w = q-vec2(0.36,0.16); float win = box(w, vec2(0.27,0.27));
    vec3 outc = fire(0.25+0.85*fbm(vec2(w.x*4.0, w.y*3.0-t*1.8)))*0.95;
    col = mix(col, outc, cover(win));
    col = mix(col, vec3(0.012,0.006,0.005), cover(min(abs(win)-0.022, min(box(w,vec2(0.010,0.27)),box(w,vec2(0.27,0.010))))));
    col += vec3(1.0,0.36,0.08)*0.075*F/(0.12+dot(w,w))*(1.0-cover(win));
    // shelf with jars
    float sh = box(q-vec2(1.12,0.28), vec2(0.24,0.012));
    for(int i=0;i<4;i++) sh = min(sh, box(q-vec2(0.96+0.105*float(i),0.325+0.012*float(i%2)), vec2(0.030,0.035+0.012*float(i%2)))-0.006);
    col = mix(col, vec3(0.014,0.007,0.005), cover(sh));
    // floor
    float fy = -0.50;
    if(q.y < fy){
        float dep = (fy-q.y);
        col = vec3(0.045,0.018,0.009)*(0.6+0.6*noise(vec2(q.x/(0.4+dep)*7.0,3.0)));
        col += vec3(0.85,0.28,0.06)*F*0.22*exp(-3.0*abs(q.x-0.36+dep*0.3))*exp(-dep*3.0);
    }
    // chest
    vec2 c = q-vec2(0.80,-0.40); float ch = box(c, vec2(0.17,0.10));
    float lid = box(rot(-1.15)*(c-vec2(0.17,0.10))+vec2(0.15,0.0), vec2(0.15,0.022));
    col = mix(col, vec3(0.020,0.009,0.005)+vec3(0.5,0.18,0.04)*F*0.25*smoothstep(-0.02,0.0,ch)*step(0.0,c.y), cover(min(ch,lid)));
    // people
    vec3 rim = vec3(1.0,0.40,0.10)*F;
    col = draw(col, q, B, fig_info.y, fig_info.w, vec2(-0.6,0.8), rim, vec3(0.009,0.005,0.005));
    col = draw(col, q, A, fig_info.x, fig_info.z, vec2(0.8,0.55), rim, vec3(0.009,0.005,0.005));
    // roof beams, burning only on the left
    float roof = min(box(q-vec2(0.0,0.72),vec2(2.0,0.05)), box(vec2(mod(q.x+0.3,0.6)-0.3,q.y-0.80),vec2(0.035,0.13)));
    col = mix(col, vec3(0.012,0.006,0.005), cover(roof));
    float left = smoothstep(-0.35,-0.85,q.x);
    float hang = (0.70-q.y);
    float fr = clamp((fbm(vec2(q.x*4.0, hang*2.5+t*1.9))*1.7 - hang*3.2 - 0.12)*1.6,0.0,1.0)*left;
    col = mix(col, fire(fr)*1.2, smoothstep(0.0,0.35,fr));
    // the falling beam
    vec2 bp = q-mix(vec2(-0.25,0.85), vec2(-0.13,-0.37), beam);
    bp = rot(mix(0.0,0.42,beam))*bp;
    float bm = box(bp, vec2(0.52,0.045));
    if(beam > 0.0){
        col = mix(col, vec3(0.015,0.007,0.005)+fire(0.55*fbm(bp*vec2(8.0,14.0)-vec2(0,t)))*0.5, cover(bm));
        float bf = flames(bp.x, (bp.y-0.03)*3.2, 7.0)*step(abs(bp.x),0.52);
        col = mix(col, fire(bf)*1.2, smoothstep(0.0,0.4,bf));
    }
    // smoke under the ceiling
    float sm = fbm(q*vec2(1.5,2.6)+vec2(t*0.18,-t*0.10));
    col = mix(col, vec3(0.055,0.024,0.014)*(0.8+F*0.5), smoothstep(0.0,0.9,q.y+0.25)*sm*0.85);
    col += embers(p,0.7)*0.8;
    frag = vec4(col,1.0);
}
"""

# 3. Close on the carved fox in Imri's palm.
SHOTS["fox"] = """
float fox(vec2 p){
    float d = length(p*vec2(0.78,1.12))-0.185;                                 // a rather potato-like body
    d = smin(d, length((p-vec2(-0.205,0.105))*vec2(0.95,1.1))-0.100, 0.055);      // head
    d = smin(d, cap(p, vec2(-0.27,0.085), vec2(-0.345,0.055), 0.045, 0.016), 0.03); // snout
    d = smin(d, cap(p, vec2(-0.235,0.175), vec2(-0.262,0.255), 0.032, 0.008), 0.012);
    d = smin(d, cap(p, vec2(-0.155,0.175), vec2(-0.140,0.252), 0.032, 0.008), 0.012);
    d = smin(d, cap(p, vec2(0.19,-0.02), vec2(0.335,0.105), 0.050, 0.030), 0.04);  // tail
    return d;
}
float hand(vec2 p){
    float d = cap(p, vec2(0.95,-0.62), vec2(0.30,-0.27), 0.17, 0.125);
    d = smin(d, cap(p, vec2(0.28,-0.27), vec2(-0.12,-0.275), 0.125, 0.105), 0.06);
    for(int i=0;i<3;i++){ float k=float(i);
        d = smin(d, min(cap(p, vec2(-0.14,-0.235-0.045*k), vec2(-0.36+0.02*k,-0.225-0.05*k),0.046,0.040), cap(p, vec2(-0.36+0.02*k,-0.225-0.05*k), vec2(-0.47+0.035*k,-0.135-0.05*k),0.040,0.030)), 0.012);
    }
    return smin(d, min(cap(p, vec2(0.30,-0.20), vec2(0.36,-0.04), 0.060,0.048), cap(p, vec2(0.36,-0.04), vec2(0.28,0.07),0.048,0.036)), 0.03);
}
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    float F = flicker();
    vec2 q = p*(1.0-0.012*t) + vec2(0.01*sin(t*1.3),0.008*sin(t*1.9)+0.03);
    float n = fbm(q*1.6-vec2(0.0,t*0.5));
    vec3 col = fire(0.10+0.42*n*n)*0.38*smoothstep(1.8,0.1,length(q-vec2(-0.6,0.4)));
    // soft out-of-focus lights
    for(int i=0;i<9;i++){ float k=float(i); vec2 c=vec2(-1.5+0.38*k, 0.28+0.30*sin(k*2.4)+0.02*sin(t+k));
        col += vec3(1.0,0.35,0.08)*0.10*smoothstep(0.17,0.13,length(q-c))*(0.5+0.5*noise(vec2(t*2.0,k*5.0))); }
    vec2 L = normalize(vec2(-0.7,0.65)); vec2 e = vec2(0.004,0.0);
    float h = hand(q); vec2 hn = normalize(vec2(hand(q+e.xy)-h,hand(q+e.yx)-h)+1e-5);
    vec3 hc = vec3(0.020,0.010,0.008) + vec3(0.95,0.40,0.15)*F*(pow(smoothstep(-0.10,0.0,h),2.0)*max(dot(hn,L),0.0)*0.75+0.025);
    float d = fox(q); vec2 fnn = normalize(vec2(fox(q+e.xy)-d,fox(q+e.yx)-d)+1e-5);
    col = mix(col, hc, cover(h));
    float bulge = smoothstep(-0.13,0.0,d);
    float grain = 0.72+0.28*sin((q.y*1.0+0.05*sin(q.x*9.0)+0.05*noise(q*8.0))*95.0);
    float facet = 0.80+0.35*noise(floor(q*22.0+noise(q*9.0)*1.4));
    float li = clamp(0.42 + 0.85*bulge*dot(fnn,L), 0.0, 1.3);
    vec3 fc = vec3(0.60,0.29,0.105)*li*F*grain*facet;
    fc *= 1.0-0.9*cover(length(q-vec2(-0.232,0.118))-0.012);
    fc *= 1.0-0.55*smoothstep(0.012,0.0,abs(cap(q,vec2(-0.02,-0.12),vec2(0.06,-0.01),0.055,0.075)))*step(q.y,0.06);
    col = mix(col, fc, cover(d));
    // thumb and fingertips in front
    float th = min(cap(q, vec2(0.36,-0.04), vec2(0.215,0.045),0.046,0.034), cap(q, vec2(-0.40,-0.16), vec2(-0.30,-0.10),0.034,0.028));
    col = mix(col, vec3(0.030,0.014,0.010)+vec3(0.9,0.38,0.14)*F*0.40*smoothstep(-0.045,0.0,th)*smoothstep(-0.1,0.2,q.y+0.15), cover(th));
    col += embers(p,0.5)*0.9;
    frag = vec4(col,1.0);
}
"""

# 4 and 5. The empty burning street. The camera follows the brothers.
SHOTS["street"] = """
uniform float scroll;
uniform float zoom;
uniform float calm;   // 0 = running, 1 = the quiet moment
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    float F = flicker();
    float shake = (1.0-calm)*0.006;
    vec2 q = (p+shake*vec2(sin(t*17.0),sin(t*23.0)))/zoom + vec2(0.0,-0.20*(zoom-1.0)/zoom);
    float gy = -0.52;
    vec2 m = q; float refl = 0.0;
    if(q.y < gy){ refl = 1.0; m.y = gy + (gy-q.y)*1.25; m.x += 0.030*(noise(vec2(q.x*9.0+scroll*4.0,q.y*46.0+t*0.8))-0.5); }
    float sm = fbm(vec2(m.x*0.9+scroll*0.05+t*0.05, m.y*1.4-t*0.16));
    vec3 col = mix(vec3(0.30,0.085,0.030), vec3(0.024,0.012,0.018), smoothstep(-0.5,1.0,m.y+0.35*(sm-0.5)))*(0.65+0.8*sm);
    // three rows of houses, far to near
    for(int i=0;i<3;i++){
        float k = float(i), par = 0.16+0.24*k, w = 0.62+0.28*k, seed = 3.0+k*11.0;
        float x = m.x + scroll*par + k*3.7, id, lx;
        float hh = roofline(x, w, seed, id, lx)*(0.70+0.30*k);
        float y = m.y-(gy+0.10-0.05*k);
        float burning = step(0.22, hash(vec2(id,seed+9.0)));
        vec3 wall = mix(vec3(0.115,0.040,0.022), vec3(0.018,0.009,0.009), k*0.5);
        wall *= 0.7+0.5*noise(vec2(x*20.0,y*6.0));
        if(hh > 0.0){
            // windows lit from inside by fire
            vec2 wp = vec2(lx*w, y); float wn = 1.0;
            for(int j=-1;j<=1;j+=2) wn = min(wn, box(wp-vec2(0.13*w*float(j)*1.15,0.20+0.06*k), vec2(0.042,0.058)*(0.8+0.3*k)));
            float door = box(wp-vec2(0.0,0.07),vec2(0.045,0.10)*(0.8+0.3*k));
            float fw = 0.35+0.75*fbm(vec2(x*6.0,y*5.0-t*2.0));
            wall = mix(wall, fire(fw)*0.9*(0.25+0.75*burning), cover(wn));
            // crossed planks over the doors
            float bar = min(box(rot(0.5)*(wp-vec2(0.0,0.08)),vec2(0.085,0.009)), box(rot(-0.5)*(wp-vec2(0.0,0.08)),vec2(0.085,0.009)));
            wall = mix(wall, vec3(0.008), cover(door)); wall = mix(wall, wall*0.4+vec3(0.16,0.055,0.018), cover(bar));
            col = mix(col, wall, cover(y-hh));
        }
        float top = hh > 0.0 ? hh : -0.3;
        float fl = flames(x*1.5, (y-top)/(0.42+0.16*k), seed)*burning*step(0.0,hh);
        fl = clamp(fl - (1.0-roof_edge)*(0.25+1.6*max(y-top,0.0)/(0.42+0.16*k)), 0.0, 1.0)*0.90;
        col = mix(col, fire(fl)*(1.05+0.1*k), smoothstep(0.02,0.45,fl));
        // smoke and heat between the rows
        col = mix(col, vec3(0.22,0.070,0.028)*(0.6+0.7*sm), (0.32-0.10*k)*smoothstep(0.7,-0.2,y));
    }
    if(refl > 0.5){
        float dep = gy-q.y;
        float pud = smoothstep(0.35,0.70,fbm(vec2((q.x+scroll)*1.6, q.y*9.0)));
        col = col*mix(0.16,0.62,pud) + vec3(0.012,0.007,0.007);
        col *= exp(-dep*1.0);
    }
    vec3 rim = vec3(1.0,0.42,0.12)*F*1.1;
    vec3 body = vec3(0.007,0.004,0.005);
    if(refl > 0.5){
        float fa = min(figure(m,A,fig_info.x,fig_info.z), figure(m,B,fig_info.y,fig_info.w));
        col = mix(col, body, cover(fa)*0.70);
    }
    col = draw(col, q, B, fig_info.y, fig_info.w, vec2(-0.35,0.95), rim, body);
    col = draw(col, q, A, fig_info.x, fig_info.z, vec2(-0.35,0.95), rim, body);
    // dark posts passing close to the camera
    float fx = q.x*0.8 + scroll*1.55; float fid = floor(fx/3.4); float ff = (fract(fx/3.4)-0.5)*3.4;
    float post = min(box(vec2(ff,q.y+0.35),vec2(0.05,0.62)), box(rot(0.25)*vec2(ff+0.2,q.y+0.28),vec2(0.42,0.024)));
    col = mix(col, vec3(0.006,0.004,0.005), smoothstep(0.02,-0.02,post)*(1.0-calm));
    float fog = fbm(vec2(q.x*1.3+scroll*0.8,q.y*2.2-t*0.22));
    col = mix(col, vec3(0.19,0.062,0.026), smoothstep(0.42,0.95,fog)*0.55*(1.0-0.5*calm));
    col += embers(p+vec2(scroll*0.35,0.0), 1.0-0.55*calm);
    frag = vec4(col,1.0);
}
"""

GORGE = """
vec3 gorge(vec2 q, float glow){
    float sm = fbm(q*vec2(1.0,1.8)+vec2(t*0.05,0.0));
    vec3 col = mix(vec3(0.050,0.036,0.042), vec3(0.010,0.013,0.024), smoothstep(-0.2,0.9,q.y))*(0.5+sm);
    col += vec3(0.95,0.27,0.06)*glow*flicker()*0.16/(0.16+0.5*dot(q-vec2(-1.5,0.05),q-vec2(-1.5,0.05)));
    // the burning town far away on the left
    float id, lx; float hh = roofline(q.x*1.0+9.0, 0.19, 5.0, id, lx)*0.24;
    float gate = smoothstep(-0.45,-0.75,q.x);
    float y = q.y-0.02;
    float fl = flames(q.x*5.0,(y-0.10)/0.17,2.0)*gate;
    col = mix(col, fire(fl)*0.85*glow, smoothstep(0.02,0.5,fl));
    if(hh > 0.0) col = mix(col, vec3(0.030,0.012,0.010), cover(y-hh)*gate);
    col = mix(col, vec3(0.018,0.010,0.010), smoothstep(0.07,0.04,q.y)*gate*0.9);
    // far hills
    float hill = 0.05+0.16*fbm(vec2(q.x*1.2+4.0,1.0));
    col = mix(col, vec3(0.017,0.016,0.022), cover(q.y-hill)*(1.0-gate*0.85));
    return col;
}
float cliffx(float y, float x0, float seed){ return x0 + 0.10*(fbm(vec2(y*3.5,seed))-0.5) + 0.035*(noise(vec2(y*17.0,seed))-0.5); }
"""

# 6. The bridge, wide.
SHOTS["bridge"] = GORGE + """
uniform float brk;     // seconds since the bridge broke; negative before
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    vec2 q = p*(0.80-0.012*t) + vec2(-0.36+0.040*t, -0.10);
    q += 0.012*step(0.0,brk)*exp(-max(brk,0.0)*2.5)*vec2(sin(t*70.0),cos(t*61.0));
    vec3 col = gorge(q, 1.0);
    // river
    float ry = -0.56;
    if(q.y < ry+0.16){
        float dep = clamp((ry+0.16-q.y)*2.0,0.0,1.0);
        float wv = fbm(vec2(q.x*2.5-t*0.9, q.y*16.0+0.5*sin(q.x*3.0+t)));
        vec3 riv = vec3(0.008,0.012,0.020)+vec3(0.10,0.12,0.16)*pow(wv,4.0)*2.2;
        riv += vec3(0.95,0.28,0.06)*pow(wv,3.0)*1.1*exp(-1.6*abs(q.x+1.15));
        col = mix(col, riv, smoothstep(0.0,0.12,dep));
    }
    float mist = fbm(vec2(q.x*2.2+t*0.12,q.y*4.5));
    col += (vec3(0.16,0.070,0.045)*exp(-0.9*abs(q.x+0.9))+vec3(0.022,0.028,0.042))*mist*smoothstep(-0.62,-0.20,q.y)*smoothstep(0.25,-0.05,q.y);
    // banks
    float right = cliffx(q.y,0.45,1.0)-q.x, left = q.x-cliffx(q.y,-1.12,6.0);
    float tr = max(right, q.y+0.12-0.010*noise(vec2(q.x*30.0,1.0))), tl = max(left, q.y+0.12);
    float tx = fbm(q*vec2(9.0,5.0));
    vec3 rock = vec3(0.013,0.012,0.016)*(0.5+tx) + vec3(0.75,0.24,0.06)*0.12*smoothstep(-0.06,0.0,tr)*tx;
    col = mix(col, rock, cover(min(tr,tl)));
    // posts
    float post = min(box(q-vec2(0.50,-0.03),vec2(0.013,0.12)), box(q-vec2(-1.16,-0.03),vec2(0.013,0.12)));
    // deck planks and ropes
    float d = post;
    for(int i=0;i<40;i++){
        float u = (float(i)+0.5)/40.0, x = mix(-1.12,0.45,u);
        float s = 2.0*u-1.0, y = -0.13-0.075*(1.0-s*s);
        float a = 0.09*s; vec2 c = vec2(x,y);
        float tm = max(brk-0.45*abs(u-0.62),0.0)*step(0.0,brk);
        c.y -= 1.35*tm*tm; c.x += (hash(vec2(float(i),2.0))-0.5)*0.25*tm; a += (hash(vec2(float(i),5.0))-0.5)*7.0*tm;
        vec2 l = q-c; if(dot(l,l) < 0.02) d = min(d, box(rot(-a)*l, vec2(0.0165,0.0065)));
    }
    if(brk < 0.0){
        float s = clamp((q.x+0.335)/0.785,-1.0,1.0);
        float ry2 = -0.13-0.075*(1.0-s*s);
        float in_ = step(-1.16,q.x)*step(q.x,0.50);
        float rope = abs(q.y-(ry2+0.155+0.02*s*s))-0.0038;
        float vert = max(abs(fract(q.x*12.0)-0.5)/12.0-0.0018, abs(q.y-ry2-0.08)-0.08);
        d = min(d, mix(1.0, min(rope,vert), in_));
    } else {
        float sw = 0.10*exp(-brk*0.7)*sin(brk*4.0);
        d = min(d, cap(q, vec2(0.50,0.05), vec2(0.40+sw,-0.33), 0.004, 0.004));
        d = min(d, cap(q, vec2(-1.16,0.05), vec2(-1.08-sw,-0.40), 0.004, 0.004));
    }
    vec3 rim = vec3(1.0,0.38,0.10)*0.95;
    col = mix(col, vec3(0.009,0.007,0.009)+rim*0.02, cover(d));
    col = draw(col, q, B, fig_info.y, fig_info.w, vec2(-1.0,0.35), rim, vec3(0.006,0.005,0.007));
    col = draw(col, q, A, fig_info.x, fig_info.z, vec2(-1.0,0.35), rim, vec3(0.006,0.005,0.007));
    col += vec3(0.30,0.36,0.48)*rain(p,0.16)*0.22;
    col += embers(p+vec2(0.6,0.0),0.8)*0.35*smoothstep(0.3,-1.0,q.x);
    frag = vec4(col,1.0);
}
"""

# 7. At the edge: Daro holds Imri.
SHOTS["edge"] = GORGE + """
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    vec2 q = p*(0.98-0.010*t) + 0.004*vec2(sin(t*5.1),sin(t*6.7)) + vec2(0.0,-0.02);
    vec3 col = gorge(q*0.75+vec2(-0.05,0.0), 1.25);
    col = mix(col, vec3(0.010,0.013,0.020)+vec3(0.05,0.06,0.08)*pow(fbm(vec2(q.x*2.0-t*0.5,q.y*7.0)),3.0)*3.0, smoothstep(-0.10,-0.55,q.y));
    float cx = cliffx(q.y,0.075,1.0);
    float cl = max(cx-q.x, q.y-0.250-0.018*noise(vec2(q.x*13.0,2.0)));
    float tx = fbm(q*vec2(7.0,4.0));
    vec3 rock = vec3(0.016,0.014,0.018)*(0.4+1.2*tx) + vec3(0.95,0.32,0.08)*0.42*smoothstep(-0.07,0.0,cl)*tx*tx*flicker();
    col = mix(col, rock, cover(cl));
    // the bridge post and its rope
    float post = box(rot(0.06)*(q-vec2(0.98,0.36)),vec2(0.045,0.34));
    float sw = 0.02*sin(t*1.4);
    float rp = min(cap(q,vec2(0.98,0.42),vec2(0.55,0.250),0.012,0.012), cap(q,vec2(0.55,0.250),vec2(0.42,0.245),0.012,0.012));
    vec3 wood = vec3(0.013,0.009,0.009)+vec3(0.9,0.32,0.08)*0.25*smoothstep(0.02,-0.05,q.x-0.98)*noise(q*vec2(60.0,5.0));
    col = mix(col, wood, cover(post));
    col = mix(col, vec3(0.10,0.045,0.020)*(0.6+0.6*sin((q.x*1.0+q.y*2.0)*190.0)), cover(rp));
    vec3 rim = vec3(1.0,0.40,0.11)*flicker()*1.1;
    vec3 body = vec3(0.008,0.006,0.008);
    col = draw(col, q, B, fig_info.y, fig_info.w, vec2(-1.0,0.30), rim, body);
    col = draw(col, q, A, fig_info.x, fig_info.z, vec2(-1.0,0.45), rim, body);
    col += vec3(0.30,0.36,0.48)*rain(p,0.16)*0.26;
    col += embers(p+vec2(0.5,0.0),0.7)*0.45;
    frag = vec4(col,1.0);
}
"""

# 8. The two hands.
SHOTS["hands"] = GORGE + """
uniform float slip;   // 0 = firm grip, 1 = fingertips, above 1 = gone
float upper(vec2 p){
    float d = cap(p, vec2(0.62,1.15), vec2(0.13,0.30), 0.175, 0.105);
    d = smin(d, cap(p, vec2(0.12,0.28), vec2(0.03,0.10), 0.115, 0.100), 0.05);
    for(int i=0;i<4;i++){ float k=float(i);
        vec2 a = vec2(-0.045+0.055*k, 0.055-0.020*k), b = a+vec2(-0.045+0.012*k,-0.125), c = b+vec2(0.035,-0.085);
        d = smin(d, min(cap(p,a,b,0.037,0.032),cap(p,b,c,0.032,0.024)), 0.010); }
    return smin(d, min(cap(p,vec2(0.13,0.16),vec2(0.205,0.00),0.050,0.040),cap(p,vec2(0.205,0.00),vec2(0.165,-0.105),0.040,0.027)),0.03);
}
float lower(vec2 p){
    float d = cap(p, vec2(-0.34,-1.25), vec2(-0.045,-0.36), 0.155, 0.090);
    d = smin(d, cap(p, vec2(-0.04,-0.33), vec2(0.025,-0.12), 0.095, 0.092), 0.05);
    for(int i=0;i<4;i++){ float k=float(i);
        vec2 a = vec2(-0.035+0.047*k,-0.075+0.010*k), b = a+vec2(0.020,0.120), c = b+vec2(0.012,0.080);
        d = smin(d, min(cap(p,a,b,0.032,0.028),cap(p,b,c,0.028,0.021)), 0.010); }
    return smin(d, cap(p,vec2(-0.09,-0.20),vec2(-0.155,-0.02),0.042,0.026),0.03);
}
vec3 limb(vec3 bg, float d, vec2 n, vec3 tint){
    vec2 L = normalize(vec2(-1.0,0.25)); float F = flicker();
    float e = smoothstep(-0.075,0.0,d);
    vec3 c = tint*0.035 + tint*F*(e*e*max(dot(n,L),0.0)*1.25 + 0.05*max(dot(n,L)+0.4,0.0)) + vec3(0.10,0.14,0.22)*e*e*max(-dot(n,L),0.0)*0.55;
    return mix(bg, c, cover(d));
}
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    vec2 q = p*0.92 + (0.004+0.004*slip)*vec2(sin(t*31.0),sin(t*37.0));
    vec3 col = gorge(q*0.4+vec2(-0.45,0.10),1.0)*0.75;
    float n = fbm(q*1.2+vec2(t*0.1,0.0)); col = mix(col, vec3(0.030,0.020,0.022)*(0.5+n), 0.55);
    for(int i=0;i<8;i++){ float k=float(i); vec2 c=vec2(-1.75+0.17*k,0.12+0.16*sin(k*3.1));
        col += vec3(1.0,0.32,0.07)*0.13*smoothstep(0.16,0.11,length(q-c))*(0.4+0.6*noise(vec2(t*3.0,k*7.0))); }
    float s = min(slip,1.0)*0.27 + max(slip-1.0,0.0)*2.2;
    vec2 a = q-vec2(0.0,0.02), b = q-vec2(-0.02*slip,0.02-s);
    vec2 e = vec2(0.004,0.0);
    float lo = lower(b), up = upper(a);
    vec2 ln = normalize(vec2(lower(b+e.xy)-lo,lower(b+e.yx)-lo)+1e-5), un = normalize(vec2(upper(a+e.xy)-up,upper(a+e.yx)-up)+1e-5);
    vec3 skin = vec3(1.0,0.44,0.17);
    col = limb(col, lo, ln, skin);
    col = mix(col, col*0.35, smoothstep(0.05,0.0,up)*cover(lo));
    // sleeve of Daro's coat
    col = limb(col, up, un, a.y > 0.52+0.02*sin(a.x*30.0) ? skin*vec3(0.45,0.40,0.45) : skin);
    // rain water running over the skin
    float w = smoothstep(0.80,0.95,noise(vec2(q.x*38.0,q.y*7.0+t*2.6)));
    col += vec3(0.8,0.50,0.30)*w*0.16*max(cover(lo),cover(up));
    col += vec3(0.30,0.36,0.48)*rain(p*0.6,0.16)*0.30;
    frag = vec4(col,1.0);
}
"""

# 9. Looking down as he falls.
SHOTS["fall"] = """
float reach(vec2 p){
    float d = cap(p, vec2(0.62,1.25), vec2(0.22,0.56), 0.16, 0.085);
    d = smin(d, cap(p, vec2(0.21,0.54), vec2(0.15,0.42), 0.090, 0.080), 0.04);
    for(int i=0;i<4;i++){ float k=float(i); vec2 a = vec2(0.085+0.045*k,0.385-0.012*k), b = a+vec2(-0.050+0.022*k,-0.155+0.012*k);
        d = smin(d, cap(p,a,b,0.028,0.017), 0.010); }
    return smin(d, cap(p,vec2(0.24,0.48),vec2(0.335,0.33),0.036,0.020),0.02);
}
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    float r = length(p), an = atan(p.y,p.x);
    // black water far below, turning slowly
    vec2 w = rot(0.05*t)*p*(1.0+0.10*t);
    float wv = fbm(vec2(w.x*3.0+t*0.35, w.y*6.0)+1.6*fbm(w*2.0));
    vec3 col = vec3(0.006,0.009,0.016)+vec3(0.16,0.20,0.28)*pow(wv,5.0)*1.2;
    col += vec3(0.9,0.26,0.05)*pow(wv,4.0)*0.9*smoothstep(0.8,-1.4,p.x);
    // gorge walls
    float wall = smoothstep(0.0,0.35,abs(p.x+0.12*sin(p.y*2.0))-0.95+0.25*fbm(vec2(p.y*3.0,sign(p.x)*4.0)));
    col = mix(col, vec3(0.011,0.010,0.013)*(0.5+fbm(p*6.0)), wall);
    // rain falling away from the camera
    float a = an*38.0, id = floor(a), h = hash(vec2(id,3.0));
    float z = fract(h*9.0 - t*1.5*(0.6+h) + 0.25*log(r+0.02)*-1.0);
    col += vec3(0.30,0.36,0.46)*0.35*step(0.55,h)*smoothstep(0.18,0.0,abs(fract(a)-0.5))*smoothstep(0.12,0.0,abs(z-0.5))*smoothstep(0.05,0.8,r);
    col = draw(col, p, B, fig_info.y, fig_info.w, vec2(-0.8,0.6), vec3(1.0,0.40,0.12)*0.9*fig_info.y*1.6, vec3(0.010,0.008,0.010));
    col = mix(col, col*0.4, smoothstep(0.02,0.0,length(p-B[2])-0.02)*smoothstep(0.10,0.04,fig_info.y));
    float d = reach(p+vec2(0.0,0.02*sin(t*2.0))); vec2 e = vec2(0.004,0.0);
    vec2 q = p+vec2(0.0,0.02*sin(t*2.0));
    vec2 n = normalize(vec2(reach(q+e.xy)-d,reach(q+e.yx)-d)+1e-5);
    float ed = smoothstep(-0.06,0.0,d);
    col = mix(col, vec3(0.010,0.007,0.008)+vec3(1.0,0.42,0.15)*ed*ed*max(dot(n,normalize(vec2(-1.0,0.1))),0.0)*0.9, cover(d));
    frag = vec4(col,1.0);
}
"""

# 10. Black, then one small light behind the title.
SHOTS["title"] = """
void main(){
    vec2 p = (gl_FragCoord.xy*2.0-res)/res.y;
    float on = smoothstep(4.0,8.0,t)*smoothstep(24.0,21.5,t);
    float n = fbm(p*1.4+vec2(t*0.06,-t*0.04));
    vec3 col = vec3(1.0,0.42,0.12)*on*flicker()*0.030*(0.4+1.2*n)/(0.22+dot(p*vec2(0.55,1.1),p*vec2(0.55,1.1)));
    col += embers(p,0.35)*on*0.30;
    frag = vec4(col,1.0);
}
"""
