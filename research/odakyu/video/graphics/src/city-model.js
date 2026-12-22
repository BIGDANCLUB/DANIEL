import {at as wordAt} from './cues.js';
import {heightField} from './city-light.js';
import {facade as realFacade} from './city-facade.js';
import * as T from 'three';

export const V = (x, y, z) => new T.Vector3(x, y, z);
export const smooth = (a, b, t) => T.MathUtils.smoothstep(t, a, b);
export const mix = T.MathUtils.lerp;
export const mint = 0x82c224;

// A separate seed per station keeps composition independent of GLB availability.
export function seedFor(name) {
  let u = 7;
  for (const c of name) u = Math.imul(u ^ c.charCodeAt(0), 16777619);
  return () => {
    u = (Math.imul(1664525, u) + 1013904223) >>> 0;
    return u / 4294967296;
  };
}

const box = new T.BoxGeometry();
const crown = new T.IcosahedronGeometry(.5, 1);
const baseMaterial = new T.MeshLambertMaterial();
const lightMaterial = new T.MeshBasicMaterial();
const facade = new T.MeshPhongMaterial({ specular: 0x355c70, shininess: 28 });

// Project glass bays onto the wall tangent in metres. This also works for
// PLATEAU's UV-less consolidated buildings and differently oriented facades.
facade.onBeforeCompile = shader => {
  shader.vertexShader = 'varying vec3 vCity;\n' + shader.vertexShader.replace(
    '#include <project_vertex>', `
    vec4 cityLocal = vec4(transformed, 1.);
    #ifdef USE_INSTANCING
      cityLocal = instanceMatrix * cityLocal;
    #endif
    vCity = (modelMatrix * cityLocal).xyz;
    #include <project_vertex>`);
  shader.fragmentShader = `
    varying vec3 vCity;
    float hashBay(vec2 p) {
      vec3 v = fract(vec3(p.xyx) * vec3(.1031,.0973,.1253));
      v += dot(v, v.yzx + 33.33);
      return fract((v.x + v.y) * v.z);
    }
    ` + shader.fragmentShader.replace('#include <emissivemap_fragment>', `
    #include <emissivemap_fragment>
    vec3 n = inverseTransformDirection(normal, viewMatrix);
    vec2 tangent = vec2(n.z, -n.x) / max(length(n.xz), .01);
    float u = dot(vCity.xz, tangent);
    float wall = floor(dot(vCity.xz, n.xz) + .025);
    float style = hashBay(vec2(wall, floor(n.x * 8. + .5)));
    vec2 cell = vec2(u / mix(2.2,3.2,style), vCity.y / mix(3.25,4.1,style));
    vec2 aa = clamp(fwidth(cell) * .53, .005, .48);
    vec2 trim = vec2(style < .35 ? .32 : .45, style < .75 ? .345 : .42);
    vec2 pane = 1. - smoothstep(trim-aa, trim+aa, abs(fract(cell)-.5));
    float windows = pane.x * pane.y;
    float lit = hashBay(floor(cell)+wall);
    float unit = hashBay(vec2(floor(cell.x/5.)+wall, floor(cell.y)));
    float upper = smoothstep(1., 80., vCity.y);
    if(abs(n.y) < .5) {
      float edge = pow(1.-abs(dot(normalize(cameraPosition-vCity), n)), 3.);
      vec3 sky = vec3(.025,.081,.151) * (.25+upper+edge);
      vec3 phosphor = mix(vec3(.32,.75,1.),vec3(1.,.61,.25),step(.38,unit));
      float room = step(.84 - .34*unit,lit) * (.04 + .91*pow(unit,3.));
      float dim = mix(.14,1.,smoothstep(0.,17.,vCity.y));
      diffuseColor.rgb *= (.65+.51*upper) * mix(1.,.34,windows) * (.4+.6*dim);
      totalEmissiveRadiance += windows * (sky + phosphor*room) * (.8+.2*dim);
    }
    `);
};
// Batch opaque architecture, foliage, and emitters separately. The geometry
// of a building or a train car can still be animated as one local group.
export class Kit {
  constructor(parent) {
    this.root = new T.Group();
    parent.add(this.root);
    this.batches = new Map();
  }
  put(x,y,z,w,h,d,color,angle=0,mat=baseMaterial,geo=box,light=1) {
    const id = geo.id + '-' + mat.id;
    if (!this.batches.has(id)) this.batches.set(id, {geo, mat, items:[]});
    this.batches.get(id).items.push([
      new T.Matrix4().makeRotationY(angle).scale(V(w,h,d)).setPosition(x,y,z),
      new T.Color(color).multiplyScalar(light)
    ]);
  }
  light(x,y,z,w,h,d,color,power=1.7,angle=0) {
    this.put(x,y,z,w,h,d,color,angle,lightMaterial,box,Math.min(.72,power));
  }
  wall(x,y,z,w,h,d,color,angle=0) {
    this.put(x,y,z,w,h,d,color,angle,facade);
  }
  finish() {
    for (const {geo, mat, items} of this.batches.values()) {
      const inst = new T.InstancedMesh(geo, mat, items.length);
      items.forEach(([m,c],i) => { inst.setMatrixAt(i,m); inst.setColorAt(i,c); });
      inst.castShadow = inst.receiveShadow = mat !== lightMaterial;
      this.root.add(inst);
    }
    this.batches.clear();
    return this.root;
  }
}

function tree(k,r,x,z,big=1) {
  const h = (3+r()*3)*big;
  k.put(x,h*.38,z,.32,h*.76,.32,0x474340);
  k.put(x,h*.83,z,h*.83,h,h*.78,r()>.33 ? 0x396829 : 0x68913d, r(),baseMaterial,crown);
  k.put(x+h*.2,h*.75,z+h*.22,h*.6,h*.68,h*.54,0x5c8531,r(),baseMaterial,crown);
  for(let i=0;i<5;i++){
    const a=x+z+i*2.4;
    k.put(x+Math.cos(a)*h*.326,h*(.82+.21*Math.sin(i)),z+Math.sin(a)*h*.32,
      h*.49,h*.46,h*.433,i%2?0x44742c:0x64932f,a,baseMaterial,crown);
  }
}

// 竣工後の街を全カットで共有し、屋根に結んだ名札が建物より先に出ないようにする。
export function realBuildings(data,glb,meta) {
  const envelope=realFacade(data);
  const {scene,station} = data;
  glb.scene.traverse(obj=>{
    if (!obj.isMesh) return;
    obj.material = envelope;
    obj.castShadow = obj.receiveShadow = true;
    // GLTFLoader sanitizes ':' in node names. Read the original from the GLB.
    const ids = glb.parser.associations.get(obj);
    const json = glb.parser.json;
    const namesInFile = [json.nodes?.[ids?.nodes]?.name,json.meshes?.[ids?.meshes]?.name,obj.name];
    const landmark = meta?.landmarks?.find(l=>l.mesh && namesInFile.includes(l.mesh));
    const raw = namesInFile.find(n=>n?.startsWith('lm:'));
    if (!raw && !landmark) return;
    const title = landmark?.name ?? raw.slice(3);
    if(station==='東京' && title.includes('丸の内駅舎')) {
      const at=wordAt('T1-3',3);
      obj.material=realFacade(data,true);

      const duration=6;
      data.rises.push({name:'丸の内駅舎の強調',at,duration});
      data.updates.push(t=>{
        const pulse=smooth(at,at+1.6,t)*(1-smooth(at+3.2,at+duration,t));
        obj.material.emissive.setRGB(.174*pulse,.051*pulse,.008*pulse);
      });
      return;
    }
  });
  scene.add(glb.scene);
}

export function district(data, glb, meta) {
  const {scene,station} = data, r = seedFor(station);
  const k = new Kit(scene);

  if(glb) {
    // 追加の GLB に _bldg がなければ、棟単位のメッシュの高さと固定色で代用する。
    glb.scene.traverse(obj=>{
      if(!obj.isMesh)return;
      const geom=obj.geometry;
      if(!geom.attributes.normal)geom.computeVertexNormals();
      if(geom.attributes._bldg)return;
      geom.computeBoundingBox();
      const height=Math.max(.01,geom.boundingBox.max.y);
      const style=r(),attr=new T.BufferAttribute(new Float32Array(geom.attributes.position.count*2),2);
      for(let j=0;j<attr.count;j++)attr.setXY(j,height,style);
      geom.setAttribute('_bldg',attr);
    });
    const floors=meta.floors;
    function lift(sign){
      if(floors)glb.scene.traverse(o=>{
        if(!o.isMesh)return;
        if(sign<0)o.geometry.setAttribute('groundY',new T.BufferAttribute(floors,1));
        const p=o.geometry.attributes.position;
        for(let i=0;i<p.count;i++)p.setY(i,p.getY(i)+sign*floors[i]);
      });
    }
    lift(-1);
    heightField(data,glb,k);
    lift(1);
    realBuildings(data,glb,meta);
    if(station==='東京'){
      // Paving, recessed lights and two rows of trees at the western entrance.
      const plaza=new Kit(scene);
      plaza.root.rotation.y=-.294;
      plaza.put(-124,.12,0,102,.22,94,0x575d67);
      plaza.put(-132,.28,0,115,.14,35,0x979790);
      for(const sign of [-1,1]){
        for(let i=0;i<13;i++){
          const x=-83-i*8;
          plaza.put(x,.37,sign*8.6,.16,.045,17.2,0xd6cebf);
          plaza.put(x,2.1,sign*17.7,.16,4.2,.16,0x748998);
          plaza.light(x,4.2,sign*17.7,.75,.44,.75,0xffdf9c,4);
          tree(plaza,r,x,sign*22,1.24);
        }
        plaza.put(-128,.36,sign*22,96,.47,6.7,0x4c6b53);
      }
      for(let i=0;i<46;i++){
        const x=-164+r()*78,z=r()*35-17;
        plaza.put(x,.79,z,.41,.88,.37,0x1f2b3b);
        plaza.put(x,1.5,z,.52,.72,.34,i%3===0?0xd4d1c2:0x3b546a);
        plaza.put(x,2,z,.39,.41,.36,0x704937,0,baseMaterial,crown);
      }
      for(let i=-8;i<=8;i++)plaza.put(-130,.361,i*1.95,107,.025,.082,0x777878);
      plaza.finish();
    }

    if(data.alt)for(const {items} of k.batches.values())for(const [m] of items)m.elements[13]+=data.floorAt(m.elements[12],m.elements[14]);
    return k.finish();
  }
  throw Error(station+" の GLB がありません");
}
