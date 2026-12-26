#version 330
in vec2 uv;
out vec4 color;
uniform int k;
uniform vec4 cam, future, clock;
uniform sampler2D sheet, after, noiseMap;
const vec2 aspect=vec2(1.7777778,1.);
const vec3 gold=vec3(1.,.72,.39);
mat2 spin(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float n(vec2 p){return texture(noiseMap,p).r;}
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
vec2 lens(vec2 p,vec4 lensPos){
    vec2 q=spin(lensPos.w)*((p-.5)*aspect)/lensPos.z;
    return lensPos.xy+q/aspect;
}
float luma(vec3 c){return dot(c,vec3(.24,.67,.09));}
float rad(vec2 p){return dot(p*aspect,p*aspect);}
// Track the bent cylinder in local coordinates until the moment of impact.
float ashDist(vec2 p){
    float x=clamp(p.x,455.,521.);
    return length(p-vec2(x,299.-.0059*sq(x-464.)));
}
vec3 landing(sampler2D film, vec2 q, float t){
    vec3 base=texture(film,q).rgb;
    if(t>=.875)return base;
    vec2 px=vec2(836.,470.5);
    vec2 p=q*px;
    float h=clamp((.875-t)/.69,0.,1.);
    float fall=(2.-h)*h;
    vec2 centre=vec2(488.,294.);
    vec2 local=spin(-1.93*fall)*(p-centre+vec2(39.*h,375.*fall))+centre;
    float depth=ashDist(p);
    float cover=1.-smoothstep(10.,17.,depth);
    vec3 dust=texture(film,q+vec2(.014,.066)).rgb;
    base=mix(base,dust,cover);
    base*=1.-.37*exp(-19.*fall)*bell(ashDist(p-vec2(0.,6.))/10.);
    float mask=1.-smoothstep(6.25,8.5,ashDist(local));
    return mix(base,texture(film,local/px).rgb,mask);
}

void main(){
    float u=clock.x,t=clock.y,s=clock.z;
    vec2 q=lens(uv,cam),w=(uv-.5)*aspect;
    float edge=dot(w,w);
    vec3 c=texture(sheet,q).rgb;
    if(k==35)c=landing(sheet,q,t);
    float y=luma(c);
    // Three distinct depths of wind-driven mist crossing the optical axis.
    float a=n(w*.43+vec2(.028*s,.014*t));
    float b=n(w*vec2(.77,1.19)+vec2(-.039*s,.021*t));
    float d=n(q*vec2(.68,.32)+vec2(.102*s,.108*t));
    float veil=smoothstep(.32,1.,a*.60+b*.4)*smoothstep(.45,.99,uv.y);
    float glint=pow(max(0.,d*.6+b*.4),4.);
    float high=smoothstep(.42,.94,y);
    vec3 sky=mix(vec3(.77,.89,1.),vec3(1.,.884,.708),smoothstep(.0,.48,c.r-c.b));
    if(k==1||k==34){
        // Warm coal light and a second, independently rising thin smoke filament.
        vec2 source=k==1?vec2(.493,.567):vec2(.499,.607);
        vec2 delta=q-source;
        float hot=.69+.11*sin(7.*t)+.20*sin(2.2*t);
        c+=vec3(.96,.283,.045)*hot*(.23*exp(-281.*rad(delta))+.41*exp(-2200.*rad(delta)));
        float h=-delta.y-(k==1?.065:.486);
        float flow=2.9*t-13.2*h;
        float f=delta.x+.18*h*sin(flow*.66)+.044*h*sin(2.67*flow+2.*a);
        float smoke=bell(f/(.003+.024*max(0.,h)))*smoothstep(.0,.085,h)*(.26+.73*b);
        c+=sky*.16*smoke*(1.-smoothstep(.21,.52,h));
    }
    if(k==2||k==4||k==7||k==9||k==12||k==15||k==18||k==19||k==20||k==30||k==31){
        c=mix(c,sky,.245*veil);
        // Moving shafts of sunlight through breaks in high clouds.
        float shaft=n(vec2((q.x-.35)*.58+q.y*.22-.012*t,.11+.018*t));
        c+=sky*(1.-c)*(.136*sq(shaft)+.185*glint)*smoothstep(.01,.68,y);
    }
    if(k==3||k==6||k==18||k==24||k==25||k==30){
        vec2 wave=q*vec2(.73,5.1);
        float ripple=texture(noiseMap,wave+vec2(.15*t,-.39*t)).g;
        float water=smoothstep(.56,.91,q.y);
        if(k==3)water=bell((q.x-.75+.39*q.y)*5.);
        c+=vec3(.72,.92,1.)*water*(.26*high*sq(ripple)+.159*glint);
    }
    if(k==8||k==9||k==10||k==27||k==33){
        vec2 v=(q-vec2(.5,.46))*aspect;
        float r=length(v);
        float arc=n(spin(-.21*t)*v*1.42+.5);
        c+=gold*(.17+.42*high)*sq(arc)*bell(4.8*(r-.22));
        c+=gold*exp(-19.*r*r)*(.084-.058*cos(6.2832*u));
    }
    if(k==13||k==14){
        float thunder=bell(20.*(t-.33))+.44*bell(33.*(t-.5))+.64*bell(15.*(t-1.69));
        if(k==14)thunder*=.56;
        c+=vec3(.61,.78,1.)*thunder*(.17+.49*high)*(1.-smoothstep(.34,.97,q.y));
    }
    if(k==11||k==13||k==24||k==29){
        // A wavefront follows the percussion across the air or water.
        float fr=length((q-vec2(.5,.53))*aspect)-.78*(t-.22);
        c+=sky*.058*bell(18.*fr);
    }
    if(k==16||k==17||k==21||k==22||k==28||k==32||k==33||k==35){
        float sun=n(vec2(.14*s,.44*q.x+.18*q.y+.057*t));
        c*=.972+.082*sun;
        c+=gold*.16*glint*high;
    }
    // Subtle catchlights and soft falloff, including a pool for the vertical captions.
    c+=sky*(.081*glint+.023*a)*high;
    c*=1.029-.206*edge;
    if(k>=2&&k<=34){
        c*=1.-.28*bell((uv.x-.066)*9.6)*bell((uv.y-.46)*2.6);
    }
    if(k==36)c*=.68;
    float blend=0.;
    if(k==1||k==2||k==8||k==9||k==15||k==17||k==22||k==25||k==27||k==29||k==33||k==34||k==35){
        float speed=(k==34||k==35||k==1)?.185:.132;
        float amount=smoothstep(1.-speed,1.,u);
        if(amount>0.){
            float field=clamp(.45*a+.3*b+.25*(1.-edge),0.,1.);
            float gate=amount*1.78+.78*field-.78;
            blend=smoothstep(0.,1.,gate);
            vec3 nxt=texture(after,lens(uv,future)).rgb;
            if(k==34)nxt=landing(after,lens(uv,future),0.);
            c=mix(c,nxt,blend);
            if(k==2||k==9||k==15||k==29)c+=vec3(1.,.893,.741)*(.74*blend*(1.-blend));
        }
    }
    float grain=texture(noiseMap,gl_FragCoord.xy/1024.+fract(s*vec2(.7253,.4112))).b;
    color=vec4(clamp(c+(grain-.5)*.018,0.,1.)*clock.w,1.);
}
