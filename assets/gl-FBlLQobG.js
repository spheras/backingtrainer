import{ac as e}from"./index-MZMCItj0.js";var t=26,n=8,r=`
precision highp float;
uniform vec2 uView;
vec4 seen(vec3 p){
  float k = 1500.0 / (1500.0 - p.z);
  vec2 s = (uView * .5 + (p.xy - uView * .5) * k) / uView * 2. - 1.;
  return vec4(s.x, -s.y, 0., 1.);
}`,i=`${r}
attribute vec2 a;
uniform vec4 uAt;     // x, y, height, turn
uniform vec2 uHalf;   // half of its size
uniform vec4 uAir;    // height of the wave, where it is, corners, how many waves
uniform vec2 uTilt;
uniform float uShade; // 1: its shadow
uniform float uBleed; // what the shadow adds around it
varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec2 vPaper; varying float vH;
float lift(vec2 p){
  p = clamp(p, -1., 1.);
  float x = abs(p.x), w = sin(p.x * uAir.w + p.y * .8 - uAir.y) + .35 * sin(p.x * uAir.w * 2.1 - p.y * 1.3 - uAir.y * 1.7);
  float c = p.x * p.y > 0. ? 1. : .45;
  return uAir.x * (w + 1.) * (.4 + .6 * x) + uAir.z * (x * x * x * (.35 + .65 * p.y * p.y) * c + .12 * p.y * p.y);
}
vec3 at(vec2 p){
  vec3 q = vec3(p * uHalf, lift(p));
  float c = cos(uTilt.x), s = sin(uTilt.x);
  q = vec3(q.x, q.y * c - q.z * s, q.y * s + q.z * c);
  c = cos(uTilt.y); s = sin(uTilt.y);
  q = vec3(q.x * c + q.z * s, q.y, -q.x * s + q.z * c);
  c = cos(uAt.w); s = sin(uAt.w);
  return vec3(uAt.x + q.x * c - q.y * s, uAt.y + q.x * s + q.y * c, uAt.z + q.z);
}
void main(){
  vec2 b = a * (1. + uShade * uBleed / uHalf);
  vec3 p = at(b);
  vec2 e = vec2(b.x > 0. ? -.03 : .03, b.y > 0. ? -.06 : .06);
  vN = cross((at(b + vec2(e.x, 0.)) - p) * sign(e.x), (at(b + vec2(0., e.y)) - p) * sign(e.y));
  vH = p.z;
  if (uShade > .5) p = vec3(p.xy + vec2(.42, .7) * max(p.z, 0.) + vec2(1.5, 2.5), 0.);
  vP = p;
  vUv = a * .5 + .5;
  vPaper = a * uHalf;
  gl_Position = seen(p);
}`,a=`
uniform sampler2D uSun; uniform vec3 uSky; uniform vec3 uRay;
uniform vec2 uField; // the screen, in the picture of the light
float sun(vec2 p){ return texture2D(uSun, clamp(p / uField, .002, .998)).r; }`,o=`
precision highp float;
varying vec2 vUv; varying vec3 vN; varying vec3 vP; varying vec2 vPaper; varying float vH;
uniform sampler2D uCut; uniform sampler2D uPaper;
uniform vec4 uLit; uniform vec4 uMix; // seed x, seed y, alpha, glow
${a}
void main(){
  vec3 t = texture2D(uCut, vUv, -.7).rgb;
  if (t.g < .02) discard;
  vec2 q = (vPaper + uMix.xy) / 560.;
  vec3 paper = texture2D(uPaper, q).rgb;
  float grain = dot(paper - texture2D(uPaper, q + vec2(.0016, .0022)).rgb, vec3(.6));
  vec3 n = normalize(vN);
  bool back = n.z < 0.;
  if (back) n = -n;
  // The core of the paper is whiter, and it is seen where it was torn
  float print = back ? 1. : smoothstep(.35, .75, t.b);
  vec3 c = mix(vec3(1., .985, .95), paper * vec3(1., .985, .955), print);
  vec2 l = (vUv - uLit.xy) / max(uLit.zw, vec2(.0001));
  float red = step(0., l.x) * step(l.x, 1.) * step(0., l.y) * step(l.y, 1.);
  c = mix(c, mix(vec3(.13, .095, .07), vec3(.80, .12, .06), red), t.r * (back ? .09 : .95));
  vec3 L = normalize(vec3(-.42, -.7, .95));
  float lean = max(dot(n, L), 0.) / L.z, m = sun(vP.xy - vec2(.42, .7) * vP.z);
  vec3 lit = uSky * (.8 + .2 * n.z + .16 * (n.x * -.4 + n.y * -.7)) + uRay * m * lean;
  c *= lit * (1. + grain * (.5 + .8 * m));
  // Against the light, thin paper lets some through
  c += uRay * m * .05 * (1. - n.z);
  c += uMix.w * vec3(.20, .12, .03);
  float a = smoothstep(.12, .6, t.g) * uMix.z;
  gl_FragColor = vec4(c * a, a);
}`,s=`
precision highp float;
varying vec2 vUv; varying vec3 vP; varying float vH;
uniform sampler2D uCut; uniform vec4 uMix;
${a}
void main(){
  vec2 s = texture2D(uCut, vUv).rg;
  float h = max(vH, 0.), m = sun(vP.xy);
  float a = mix(s.r, s.g, smoothstep(2., 60., h));
  // In the shade there is hardly any, only where the paper touches
  a *= mix(.3 * exp(-h / 26.), .66 * (.35 + .65 * exp(-h / 190.)), m);
  a *= uMix.z;
  gl_FragColor = vec4(vec3(.055, .028, .012) * a, a);
}`,c=`${r}
attribute vec2 a;
uniform vec4 uAt; uniform vec2 uHalf;
varying vec2 vUv; varying vec2 vP;
void main(){
  float c = cos(uAt.w), s = sin(uAt.w); vec2 q = a * uHalf;
  vP = vec2(uAt.x + q.x * c - q.y * s, uAt.y + q.x * s + q.y * c);
  vUv = a * .5 + .5;
  gl_Position = seen(vec3(vP, 0.));
}`,l=`
precision highp float;
varying vec2 vUv; varying vec2 vP;
uniform sampler2D uTex; uniform float uWhat; uniform vec2 uHalf; uniform vec4 uMix; uniform vec2 uView;
${a}
float box(vec2 p, vec2 b, float r){ vec2 d = abs(p) - b + r; return length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r; }
void main(){
  float m = sun(vP);
  vec3 lit = uSky + uRay * m;
  if (uWhat < .5) {
    vec2 p = vP - uView * .5; p = vec2(p.x * .9986 + p.y * .0523, p.y * .9986 - p.x * .0523);
    vec3 w = texture2D(uTex, p / 660. + vec2(.13, .31)).rgb;
    // Seen from above, the corners of the room are darker
    vec2 v = vP / uView - .5; float d = 1. - .5 * dot(v, v);
    w = mix(vec3(dot(w, vec3(.4, .45, .15))), w, .74);
    gl_FragColor = vec4((w * w * .95 + w * .2) * lit * d + uRay * m * .018, 1.);
  } else if (uWhat < 1.5) {
    vec2 p = (vUv - .5) * 2. * uHalf; float d = box(p, uHalf, 7.);
    vec3 w = texture2D(uTex, p / 420.).rgb;
    // Its corners have leather
    vec2 q = uHalf - abs(p); float k = smoothstep(.6, -.6, q.x + q.y - 34.);
    w = mix(w * .92, vec3(.30, .17, .10) * (.86 + .5 * w.g), k);
    w *= 1. - .3 * smoothstep(3.2, .4, abs(q.x + q.y - 35.));
    float up = clamp(-(p.x + p.y * 1.6) / (abs(p.x) + abs(p.y) * 1.6 + 1.), -1., 1.);
    w *= 1. + .5 * up * smoothstep(-2.6, -.6, d) - .18 * smoothstep(-9., -3., d);
    float a = smoothstep(.6, -.6, d);
    gl_FragColor = vec4(w * lit * a, a);
  } else if (uWhat < 2.5) {
    vec4 t = texture2D(uTex, vUv);
    float a = uMix.z * smoothstep(0., .012, uMix.x - vUv.x);
    gl_FragColor = vec4(t.rgb * min(lit * 1.02, vec3(1.15)), t.a) * a;
  } else {
    vec2 p = (vUv - .5) * 2. * uHalf; float d = box(p, uHalf - 30., 9.);
    float a = smoothstep(26., -8., d) * mix(.42, .8, m);
    gl_FragColor = vec4(vec3(.05, .025, .01) * a, a);
  }
}`,u=class{constructor(r,a){e(this,`el`,void 0),e(this,`stuff`,void 0),e(this,`gl`,void 0),e(this,`sheet`,void 0),e(this,`shade`,void 0),e(this,`flat`,void 0),e(this,`net`,void 0),e(this,`order`,void 0),e(this,`many`,0),e(this,`quad`,void 0),e(this,`made`,new Map),e(this,`sun`,void 0),e(this,`W`,1),e(this,`H`,1),e(this,`k`,1),e(this,`room`,{sky:[1,1,1],sun:[0,0,0]}),e(this,`two`,void 0),this.el=r,this.stuff=a;let u={alpha:!1,antialias:!0,powerPreference:`low-power`,failIfMajorPerformanceCaveat:!1},d=r.getContext(`webgl2`,u),f=d??r.getContext(`webgl`,u);if(!f)throw Error(`There is no graphics card to draw with`);this.gl=f,this.two=!!d,this.sheet=this.program(i,o),this.shade=this.program(i,s),this.flat=this.program(c,l);let p=[],m=[];for(let e=0;e<=n;e++)for(let r=0;r<=t;r++)p.push(r/t*2-1,e/n*2-1);for(let e=0;e<n;e++)for(let n=0;n<t;n++){let r=e*27+n;m.push(r,r+1,r+t+1,r+1,r+t+2,r+t+1)}this.net=this.buffer(f.ARRAY_BUFFER,new Float32Array(p)),this.order=this.buffer(f.ELEMENT_ARRAY_BUFFER,new Uint16Array(m)),this.many=m.length,this.quad=this.buffer(f.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]));for(let e of[a.floor,a.cloth,a.paper])this.texture(e,!0);this.sun=f.createTexture(),f.enable(f.BLEND),f.blendFunc(f.ONE,f.ONE_MINUS_SRC_ALPHA)}program(e,t){let n=this.gl,r=n.createProgram();for(let[i,a]of[[n.VERTEX_SHADER,e],[n.FRAGMENT_SHADER,t]]){let e=n.createShader(i);if(n.shaderSource(e,a),n.compileShader(e),!n.getShaderParameter(e,n.COMPILE_STATUS)&&!n.isContextLost())throw Error(n.getShaderInfoLog(e)??`shader`);n.attachShader(r,e),n.deleteShader(e)}if(n.bindAttribLocation(r,0,`a`),n.linkProgram(r),!n.getProgramParameter(r,n.LINK_STATUS)&&!n.isContextLost())throw Error(n.getProgramInfoLog(r)??`program`);let i={};for(let e=0;e<n.getProgramParameter(r,n.ACTIVE_UNIFORMS);e++){let t=n.getActiveUniform(r,e).name;i[t]=n.getUniformLocation(r,t)}return{p:r,u:i}}buffer(e,t){let n=this.gl,r=n.createBuffer();return n.bindBuffer(e,r),n.bufferData(e,t,n.STATIC_DRAW),r}texture(e,t=!1,n=!1){let r=this.made.get(e);if(r)return r;let i=this.gl,a=i.createTexture(),o=this.two||t;i.bindTexture(i.TEXTURE_2D,a),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,n),i.texImage2D(i.TEXTURE_2D,0,i.RGBA,i.RGBA,i.UNSIGNED_BYTE,e),o&&i.generateMipmap(i.TEXTURE_2D),i.texParameteri(i.TEXTURE_2D,i.TEXTURE_MIN_FILTER,o?i.LINEAR_MIPMAP_LINEAR:i.LINEAR),i.texParameteri(i.TEXTURE_2D,i.TEXTURE_MAG_FILTER,i.LINEAR);for(let e of[i.TEXTURE_WRAP_S,i.TEXTURE_WRAP_T])i.texParameteri(i.TEXTURE_2D,e,t?i.REPEAT:i.CLAMP_TO_EDGE);return this.made.set(e,a),a}size(e,t,n){[this.W,this.H,this.k]=[e,t,n],this.el.width=Math.round(e*n),this.el.height=Math.round(t*n),this.gl.viewport(0,0,this.el.width,this.el.height)}light(e,t){let n=this.gl;this.room=t,n.activeTexture(n.TEXTURE1),n.bindTexture(n.TEXTURE_2D,this.sun),n.pixelStorei(n.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),n.texImage2D(n.TEXTURE_2D,0,n.RGBA,n.RGBA,n.UNSIGNED_BYTE,e);for(let e of[n.TEXTURE_MIN_FILTER,n.TEXTURE_MAG_FILTER])n.texParameteri(n.TEXTURE_2D,e,n.LINEAR);for(let e of[n.TEXTURE_WRAP_S,n.TEXTURE_WRAP_T])n.texParameteri(n.TEXTURE_2D,e,n.CLAMP_TO_EDGE);n.activeTexture(n.TEXTURE0)}use({p:e,u:t}){let n=this.gl;n.useProgram(e),n.uniform2f(t.uView,this.W,this.H);let r=Math.max(this.W,this.H);return n.uniform2f(t.uField,r,r),n.uniform3fv(t.uSky,this.room.sky),n.uniform3fv(t.uRay,this.room.sun),n.uniform1i(t.uSun,1),t}flatly(e,t,n,r=[1,0,1,0]){let i=this.gl,a=this.use(this.flat);i.bindBuffer(i.ARRAY_BUFFER,this.quad),i.enableVertexAttribArray(0),i.vertexAttribPointer(0,2,i.FLOAT,!1,0,0),n&&i.bindTexture(i.TEXTURE_2D,n),i.uniform1i(a.uTex,0),i.uniform1f(a.uWhat,e),i.uniform4f(a.uAt,t.x+t.w/2,t.y+t.h/2,0,t.rot??0),i.uniform2f(a.uHalf,t.w/2,t.h/2),i.uniform4fv(a.uMix,r),i.drawArrays(i.TRIANGLE_STRIP,0,4)}floor(){this.flatly(0,{x:0,y:0,w:this.W,h:this.H},this.texture(this.stuff.floor,!0))}board(e){this.flatly(3,{x:e.x-26,y:e.y-18,w:e.w+60,h:e.h+56},null),this.flatly(1,e,this.texture(this.stuff.cloth,!0))}decal(e){this.flatly(2,e,this.texture(e.of,!1,!0),[e.upto??1,0,e.alpha??1,0])}clip(e){let t=this.gl,n=this.k;if(!e)return t.disable(t.SCISSOR_TEST);t.enable(t.SCISSOR_TEST),t.scissor(e.x*n,(this.H-e.y-e.h)*n,e.w*n,e.h*n)}sheets(e){let t=this.gl;t.bindBuffer(t.ARRAY_BUFFER,this.net),t.bindBuffer(t.ELEMENT_ARRAY_BUFFER,this.order),t.enableVertexAttribArray(0),t.vertexAttribPointer(0,2,t.FLOAT,!1,0,0);for(let n of e)for(let e of[!0,!1]){let r=this.use(e?this.shade:this.sheet),{w:i,h:a,pad:o,seed:s}=n.cut;if(t.bindTexture(t.TEXTURE_2D,this.texture(e?n.cut.shade:n.cut.mask)),t.uniform1i(r.uCut,0),t.uniform4f(r.uAt,n.x,n.y,n.z,n.rot),t.uniform2f(r.uHalf,(i/2+o)*n.scale,(a/2+o)*n.scale),t.uniform4f(r.uAir,n.wave,n.phase,n.curl,Math.min(4.6,1.5+i/a)),t.uniform2f(r.uTilt,n.pitch,n.roll),t.uniform1f(r.uShade,+!!e),t.uniform1f(r.uBleed,e?42*n.scale:0),t.uniform4f(r.uMix,s*131,s*57,n.alpha,n.glow),!e){t.activeTexture(t.TEXTURE2),t.bindTexture(t.TEXTURE_2D,this.texture(this.stuff.paper,!0)),t.activeTexture(t.TEXTURE0),t.uniform1i(r.uPaper,2);let e=i+2*o,s=a+2*o,c=n.lit;c?t.uniform4f(r.uLit,(o+c[0]*i)/e,(o+c[1]*a)/s,c[2]*i/e,c[3]*a/s):t.uniform4f(r.uLit,-9,-9,.001,.001)}t.drawElements(t.TRIANGLES,this.many,t.UNSIGNED_SHORT,0)}}drop(e){for(let t of`mask`in e?[e.mask,e.shade]:[e]){let e=this.made.get(t);e&&this.gl.deleteTexture(e),this.made.delete(t)}}end(){this.gl.getExtension(`WEBGL_lose_context`)?.loseContext(),this.made.clear()}};export{u as Gl};