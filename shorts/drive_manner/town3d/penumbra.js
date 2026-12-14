// Directional blocker search for three r180. At 11 m the shadow of a thin
// aerial wire should be much softer than a tyre stop touching the pavement.
import * as T from 'three'
export function sunDisk(final) {
  const src = T.ShaderChunk.shadowmap_pars_fragment
  const begin = src.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )')
  const end = src.indexOf('#elif defined( SHADOWMAP_TYPE_VSM )', begin)
  if (begin < 0 || end < begin) return
  const disk = `
  #elif defined( SHADOWMAP_TYPE_PCF_SOFT )
    vec2 seed=vec2(0.52,0.854166);
    mat2 spin=mat2(-.73736888,.67549029,-.67549029,-.73736888);
    float radius=shadowRadius;
    float lift=0.0;
    float weight=0.0;
    // Estimate distance from caster to receiver. Shadow depth spans 86.65 m.
    for(int i=0;i<12;i++){
      float s=float(i)/12.;
      vec2 uv=shadowCoord.xy+seed*mix(.00003,.041,s*s)/(radius*2.);
      float dz=shadowCoord.z-unpackRGBAToDepth(texture2D(shadowMap,uv));
      if(dz>0.){lift+=dz;weight+=1.;}
      seed=spin*seed;
    }
    float diskSize=clamp(.0051*86.65*lift/max(1.,weight)/(radius*2.),1.1/shadowMapSize.x,.056/(radius*2.));
    float sum=0.;
    float th=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.2831853;
    seed=vec2(sin(th),cos(th));
    const int count=${final ? 32 : 17};
    for(int i=0;i<count;i++){
      vec2 uv=shadowCoord.xy+seed*sqrt((float(i)+.5)/float(count))*diskSize;
      sum+=texture2DCompare(shadowMap,uv,shadowCoord.z);
      seed=spin*seed;
    }
    shadow=sum/float(count);
  `
  T.ShaderChunk.shadowmap_pars_fragment =
    src.slice(0, begin) + disk + src.slice(end)
}
