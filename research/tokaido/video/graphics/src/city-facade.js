import * as T from 'three';

// Attribute values are constant across each building. Never use interpolated
// model time or the screen position as the seed of a window.
const header=`
varying vec3 world;
flat varying vec2 bldg;
uniform sampler2D heights;
uniform float market, landmarkSeed, glow, styleCode;
uniform float historic, signature, terminal;
uniform vec3 solar;

float hash(vec2 p) {
  vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
  v+=dot(v,v.yzx+33.33);
  return fract((v.x+v.y)*v.z);
}
float band(float x,float radius,float aa) {
  return 1.-smoothstep(radius-aa,radius+aa,abs(x));
}
float mass(vec2 p,float y,float lod) {
  float h=textureLod(heights,p/1536.+.50065104,lod).r*255.;
  return smoothstep(-3.,6.,h-y);
}
`;
const shade=`
vec3 N=inverseTransformDirection(normal,viewMatrix);
float h=max(bldg.x,1.);
float seed=bldg.y;
float style=fract(seed*19.019);
float alt=fract(seed*139.17);
float height=world.y;
float grade=smoothstep(12.,95.,h);
float up=smoothstep(0.,h,height);
vec3 eye=normalize(cameraPosition-world);
vec3 refl=reflect(-eye,N);
vec2 tangent=vec2(N.z,-N.x)/max(.001,length(N.xz));
float u=dot(world.xz,tangent)+seed*17.;
float facing=dot(N.xz,normalize(solar.xz));
float fadeNear=1.-smoothstep(480.,940.,length(world.xz));
float rim=pow(max(0.,1.-abs(dot(N,eye))),3.);
float baseOcc=1.-smoothstep(0.,mix(6.,31.,grade),height);
float key=seed*417.;
// 棟の属性は flat のまま使う。同一棟の三角形の境で色が変わらない。
vec3 offWhite=mix(vec3(.60,.54,.464),vec3(.92,.925,.90),alt);
vec3 stone=style<.24?offWhite:style<.44?vec3(.37,.416,.45):
  style<.63?vec3(.60,.472,.34):style<.74?vec3(.36,.231,.153):
  style<.83?vec3(.30,.095,.055):style<.94?vec3(.24,.32,.405):vec3(.172,.166,.15);
stone*=.77+.34*alt;
float tower=step(.5,signature);
float pearl=step(1.5,signature);
float fins=max(step(.23,seed)*step(seed,.54),pearl)*grade;
float floorH=mix(3.1+style*.52,3.91+style*.38,grade);
float pitch=mix(2.23+alt*1.4,1.44+.67*style,grade);
vec2 cell=vec2(u/pitch,height/floorH);
vec2 grid=abs(fract(cell)-.5);
vec2 footprint=fwidth(cell);
vec2 aa=clamp(footprint*.53,.012,.45);
vec2 id=floor(cell);
float hd=1.-smoothstep(.26,.92,max(footprint.x,footprint.y));
float facadeNoise=hash(vec2(id.x+key,id.y+key));
float floorNoise=hash(vec2(key,id.y));
float groupNoise=hash(vec2(floor(id.x/mix(2.,7.,seed)),id.y+key));
float wide=mix(mix(.235,.40,style),.474,grade);
float tall=mix(.24+.067*alt,.32+.127*seed,grade);
float stripe=mix(.30,.49,grade);
float sill=band(grid.y,stripe,aa.y);
float post=band(grid.x,.5-mix(.026,.08,step(.64,alt)),aa.x);
float bay=band(grid.x,wide,aa.x)*band(grid.y,tall,aa.y);
float glazing=mix(4.*wide*tall,bay,hd);
vec3 reflectedSky=vec3(0.);
float topStrip=band(h-height-.75,.43,max(fwidth(height)*.55,.03));
if(abs(N.y)<.45){
  // Vision glass, dark spandrel and slender polished mullions. On the
  // lower floors neighbouring buildings block the sky in reflection.
  vec3 foil=mix(vec3(.086,.113,.149),vec3(.53,.52,.48),style);
  foil=mix(foil,mix(vec3(.17,.231,.27),vec3(.8,.81,.76),pearl),tower*.85);
  vec3 wall=mix(stone,foil,grade);
  float balcony=step(.46,alt)*(1.-grade)*step(10.,h);
  float ledge=band(grid.y-.38,.045,aa.y)*hd;
  float fin=band(grid.x-.48,.027,aa.x)*hd;
  // 庇、腰壁、袖壁、窓の見込み。細い部材は遠方で平均被覆率に寄せる。
  wall*=1.-.46*balcony*hd*band(fract(cell.y)-.82,.095,aa.y);
  wall*=1.-.39*grade*(1.-bay)*post;
  wall+=ledge*(.09+.24*balcony)+.13*topStrip;
  wall=mix(wall,offWhite,fin*fins);
  float panel=band(fract(cell.x*.25)-.5,.475,aa.x*.25);
  wall=mix(wall,offWhite,(1.-panel)*(.34+.6*tower)*hd);
  glazing*=mix(1.,panel,grade);
  float canopy=mass(world.xz+N.xz*9.,height+6.,1.);
  float neighbor=mass(world.xz+refl.xz*37.,height+refl.y*37.,1.5);
  float deep=mass(world.xz+refl.xz*85.,height+refl.y*85.,2.);
  float reflection=(1.-.59*neighbor-.32*deep)*(1.-.48*canopy);
  vec3 horizon=mix(vec3(.069,.17,.35),vec3(.20,.39,.65),smoothstep(.0,.97,facing));
  vec3 glass=mix(vec3(.019,.04,.057),vec3(.028,.083,.101),alt);
  glass=mix(glass,vec3(.082,.064,.052),.74*step(.76,style));
  glass*=.60+.43*facadeNoise*hd+.26*floorNoise;
  // 上空と向かいの棟の明暗を分ける。光源の反射だけが鋭く輝く。
  float sunspot=pow(max(0.,dot(normalize(refl.xz),normalize(solar.xz))),44.);
  float glint=pow(max(0.,dot(eye,reflect(-solar,normalize(N+vec3(0.,.46,0.))))),90.);
  vec3 blue=mix(horizon,vec3(.043,.241,.51),tower*.78);
  float reflectedUpper=up*(.48+.52*reflection);
  float bayLight=.78+.13*floorNoise+.09*facadeNoise;
  reflectedSky=blue*(.039+.118*rim+.60*grade*reflectedUpper+.086*tower)*bayLight;
  reflectedSky*=.46+.54*smoothstep(.15,.72,up);
  reflectedSky+=vec3(1.,.89,.73)*grade*up*(.115*sunspot+1.75*glint);
  reflectedSky*=glazing*reflection;
  float draw=step(.67,groupNoise)*step(.46,floorNoise)*hd;
  float blinds=draw*smoothstep(.08,.15,fract(cell.y)-.40+.46*facadeNoise);
  float mullion=band(grid.x,.017,aa.x)*hd*step(.44,seed);
  glass+=blinds*vec3(.169,.159,.138)+mullion*.14;
  // 近い壁には窓枠の影、透明な腰壁と反射する横桟を加える。
  float detail=hd*(1.-smoothstep(160.,430.,distance(cameraPosition,world)));
  float rail=band(fract(cell.y)-.36,.021,aa.y);
  float jamb=band(grid.x-wide,.024,aa.x)+band(grid.y-tall,.024,aa.y);
  glass=mix(glass,glass*.39+vec3(.028,.055,.081),balcony*detail*step(fract(cell.y),.37));
  glass+=detail*(.18*rail*balcony+.07*mullion+.018*floorNoise);
  wall*=1.-.22*min(jamb,1.)*detail;
  float occlusion=1.-.37*baseOcc-.19*canopy;
  diffuseColor.rgb=mix(wall,glass,glazing)*(.81+.19*up)*occlusion;
  roughnessFactor=mix(.74,.19+.12*style,glazing);
  metalnessFactor=mix(.018,.22+.31*grade,glazing);
  float mechanical=step(14.,mod(floor(cell.y)+floor(13.*seed),15.))*grade*step(.56,seed);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.12,.144,.16)*(.36+.64*sill),mechanical);
  reflectedSky*=1.-mechanical;
  if(height<9.){
    vec3 fascia=mix(vec3(.065,.41,.55),vec3(.72,.166,.033),step(.44,style));
    float sign=band(height-floorH-.3,.47,max(.04,fwidth(height)*.57));
    diffuseColor.rgb=mix(diffuseColor.rgb,fascia,sign*(.26+.52*market)*fadeNear);
  }
}else{
  // Standing seams on pitched roofs, expansion joints and subtle changes
  // in concrete / bitumen / zinc finish on flat terraces.
  vec2 roof=mat2(.972,.235,-.235,.972)*world.xz;
  vec2 tile=roof/vec2(4.6,6.2);
  vec2 joint=abs(fract(tile)-.5);
  vec2 fw=clamp(.55*fwidth(tile),.005,.32);
  float panel=band(joint.x,.488,fw.x)*band(joint.y,.49,fw.y);
  float neighbor=mass(world.xz,height+3.,.8);
  float seam=band(fract(roof.x*.92)-.5,.42,clamp(fwidth(roof.x)*.36,.015,.42));
  // 陸屋根は防水層と設備の基礎。小住宅では水平の簡略面にも瓦・鋼板色を配る。
  vec3 concrete=seed<.19?vec3(.145,.227,.195):seed<.33?vec3(.11,.143,.164):
    seed<.47?vec3(.272,.213,.147):seed<.77?vec3(.233,.239,.26):
    seed<.91?vec3(.485,.493,.483):vec3(.736,.761,.754);
  concrete*=.66+.46*style;
  vec3 zinc=alt<.39?vec3(.052,.058,.066):alt<.55?vec3(.09,.047,.032):
    alt<.69?vec3(.036,.078,.143):alt<.82?vec3(.245,.059,.035):
    alt<.92?vec3(.15,.18,.188):vec3(.118,.183,.177);
  float high=step(.958,N.y)*max(step(11.,h),step(.68,style));
  float noise=hash(floor(tile)+seed);
  float jointLight=1.-smoothstep(.055,.30,max(fw.x,fw.y));
  float joints=mix(.955,.51+.49*panel,jointLight);
  float ridge=mix(.91,.64+.36*seam,1.-smoothstep(.36,1.3,fwidth(roof.x)));
  diffuseColor.rgb=mix(zinc*ridge,concrete*joints*(.79+.23*noise),high);
  float roofAA=clamp(fwidth(roof.x),.02,.45);
  float ribsNear=band(fract(roof.x*.78)-.5,.037,roofAA*.5);
  diffuseColor.rgb*=1.-.12*ribsNear*(1.-smoothstep(.14,.43,roofAA))*high;
  float fringe=1.-mass(world.xz,height-6.,1.1);
  diffuseColor.rgb*=1.-.46*neighbor;
  diffuseColor.rgb+=vec3(.018,.021,.024)*fringe;
  // 東京の駅上屋は長手方向に沿った折板と、連続する青灰色の採光帯。
  vec2 railway=vec2(dot(world.xz,vec2(.957,.29)),dot(world.xz,vec2(-.29,.957)));
  if(terminal>.5&&railway.x>1.&&railway.x<136.&&abs(railway.y)<276.&&h<32.&&N.y>.85){
    vec2 shed=railway/vec2(12.,4.);
    vec2 pixel=clamp(.5*fwidth(shed),.005,.45);
    float skylight=band(fract(shed.x)-.53,.112,pixel.x)*band(fract(shed.y)-.5,.43,pixel.y);
    float ribs=band(fract(shed.x*8.)-.5,.07,pixel.x*8.);
    float patina=hash(vec2(floor(shed.x),floor(shed.y*.28)));
    vec3 tin=mix(vec3(.201,.22,.22),vec3(.49,.477,.425),seed);
    diffuseColor.rgb=mix(tin*(.93-.25*ribs+.14*patina),vec3(.076,.125,.152),skylight);
  }
  #ifdef SHINAGAWA
  // 構内の大きな一枚屋根は、折板の重ね目と明かり取りが分かる仕上げに。
  float crossTrack=world.x+.14*world.z;
  if(h<16.&&N.y>.94&&crossTrack> -42.&&crossTrack<178.&&abs(world.z)<390.){
    vec2 bay=vec2(crossTrack,world.z-.14*world.x)/vec2(10.5,7.4);
    vec2 width=clamp(.51*fwidth(bay),.002,.40);
    float strip=band(fract(bay.x)-.5,.082,width.x)*band(fract(bay.y)-.5,.445,width.y);
    float groove=band(fract(bay.x*3.)-.5,.07,width.x*3.);
    float weathering=hash(floor(bay)+seed);
    vec3 metal=mix(vec3(.135,.16,.18),vec3(.35,.361,.342),style);
    diffuseColor.rgb=mix(metal*(.88+.21*weathering-.26*groove),vec3(.057,.111,.145),strip);
  }
  #endif
  metalnessFactor=mix(.225,.06,high);
  roughnessFactor=.54+.19*style;
}
// 名称点を含む面の棟 ID と比較。隣のビルや上空の別の屋根を光らせない。
if(abs(seed-landmarkSeed)<.000001){
  float shopping=step(.5,styleCode)*step(styleCode,3.5);
  if(shopping>.5){
    float terrace=1.-step(1.5,styleCode);
    float roofLight=step(.45,N.y);
    if(roofLight>.5){
      vec2 a=world.xz/vec2(10.,15.);
      vec2 seam=abs(fract(a)-.5);
      vec2 aa=max(vec2(.012),.55*fwidth(a));
      float joint=band(seam.x,.49,aa.x)*band(seam.y,.49,aa.y);
      vec3 deck=mix(vec3(.105,.122,.142),vec3(.40,.383,.338),terrace);
      diffuseColor.rgb=deck*(.74+.20*joint+.09*hash(floor(a)));
      roughnessFactor=.8;metalnessFactor=.02;
    }else{
      float top=step(.68,up);
      vec3 cladding=mix(vec3(.499,.415,.301),vec3(.81,.746,.584),terrace);
      vec3 wall=mix(cladding,vec3(.12,.153,.16),top);
      float strut=band(fract(u*.25)-.5,.058,.022);
      float strip=band(fract(height/4.21)-.46,.202,.028);
      wall=mix(wall,vec3(.019,.058,.08),strip*(1.-strut)*(.94-.57*top));
      wall+=band(fract(height/4.21)-.04,.043,.024)*vec3(.33,.295,.244);
      diffuseColor.rgb=mix(diffuseColor.rgb,wall,.85);
    }
  }
  if(styleCode==4.&&N.y<.25)diffuseColor.rgb=mix(vec3(.82,.77,.69),vec3(.026,.041,.051),.91*bay);
  totalEmissiveRadiance+=vec3(.34,.128,.009)*glow;
}
if(historic>.5) {
  // The dedicated, unmodified station mesh includes both rotundas and wings.
  float along=dot(world.xz,vec2(-.29,.957));
  float transverse=dot(world.xz,vec2(.957,.29));
  float drum=length(vec2(abs(along)-100.,transverse+46.));
  vec2 k=vec2(u/4.05,height/5.54);
  vec2 p=fract(k)-.5;
  vec2 width=clamp(fwidth(k)*.44,.008,.16);
  float arch=max(abs(p.x)-.184,max(-.296-p.y,length(vec2(p.x,max(0.,p.y-.102)*.95))-.184));
  float pane=1.-smoothstep(-width.x,width.x,arch);
  float border=band(arch-.03,.032,width.x);
  float bands=band(abs(p.y)-.45,.054,width.y);
  float pier=band(abs(p.x)-.40,.041,width.x);
  float slate=max(step(mix(17.,21.,1.-smoothstep(16.,21.,drum)),height),step(.35,N.y));
  // Thin brass glazing bars, arched reveals and warm pools of courtyard
  // light. Resolve the finer joints analytically at grazing angles.
  float paneSeed=hash(floor(k)+7.);
  float masonry=hash(floor(k*vec2(2.,6.)));
  float reveal=band(arch+.005,.022,width.x);
  float keyStone=band(p.x,.036,width.x)*band(p.y-.316,.069,width.y);
  float lintel=band(p.y+.345,.024,width.y)*band(p.x,.255,width.x);
  float stringer=band(p.y-.368,.019,width.y);
  float frame=max(band(p.x,.013,width.x),max(band(p.y-.108,.013,width.y),band(p.y+.133,.011,width.y)));
  float transom=smoothstep(.077-width.y,.122+width.y,p.y);
  float trim=max(pier*.82,max(max(bands,border),max(lintel,keyStone)));
  vec3 clay=vec3(.491,.077,.037)*(.87+.19*masonry);
  vec3 stone=vec3(.77,.646,.517)*(.86+.10*p.y);
  vec3 brick=mix(clay,stone,trim);
  brick*=1.-.46*reveal-.39*stringer;
  vec3 paneGlass=vec3(.055,.105,.14)*(.69+.45*paneSeed)*(1.-.52*transom)*(1.-.66*frame);
  float rib=band(fract(u*.76)-.5,.427,clamp(fwidth(u)*.39,.02,.44));
  diffuseColor.rgb=mix(mix(brick,paneGlass,pane),vec3(.045,.071,.092)*(.59+.41*rib),slate);
  roughnessFactor=.71-.31*slate;
  metalnessFactor=.042+.32*slate;
  reflectedSky=vec3(0.);
  totalEmissiveRadiance=emissive*.30;
}
`;

export function facade(data,historic=false,signature=0){
  const mat=new T.MeshStandardMaterial({roughness:.58,metalness:.12});
  if(data.station==='品川')mat.defines.SHINAGAWA=1;
  mat.onBeforeCompile=shader=>{
    shader.uniforms.heights={value:data.heightMap};
    shader.uniforms.landmarkSeed={value:data.meta.key};
    shader.uniforms.glow=data.glow;
    shader.uniforms.styleCode={value:({辻堂:1,川崎:2,平塚:3,小田原:4})[data.station]??0};
    shader.uniforms.market={value:data.meta?.market?1:0};
    // 地区ごとの方位は定数にし、ドライバの最適化段階で値を変えない。
    const dir=data.sun.toArray().map(n=>n.toFixed(8)).join(',');
    shader.uniforms.signature={value:signature};
    shader.uniforms.terminal={value:+(data.station==='東京')};
    shader.uniforms.historic={value:+historic};
    shader.vertexShader='attribute vec2 _bldg; flat varying vec2 bldg; varying vec3 world;\n'+
      shader.vertexShader.replace('#include <project_vertex>',`
        bldg=_bldg;
        world=(modelMatrix*vec4(transformed,1.)).xyz;
        #include <project_vertex>`);
    if(data.alt)shader.vertexShader='attribute float groundY;\n'+shader.vertexShader.replace('world=(modelMatrix*vec4(transformed,1.)).xyz;', 'world=(modelMatrix*vec4(transformed,1.)).xyz; world.y-=groundY;');
    shader.fragmentShader=header.replace('uniform vec3 solar;', 'const vec3 solar=vec3('+dir+');')+shader.fragmentShader.replace('#include <emissivemap_fragment>',shade)
      .replace('#include <opaque_fragment>','outgoingLight+=reflectedSky;\n#include <opaque_fragment>');
  };
  mat.customProgramCacheKey=()=>'glass-'+data.station;
  return mat;
}
