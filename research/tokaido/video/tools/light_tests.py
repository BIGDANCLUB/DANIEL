"""各地区の仮の太陽を比較する。試写用 Chrome 内だけで方位を変える。"""
from review_v5 import chrome,stats

tests=[
    ('大崎',[6,8,84,101.4,108,832],[113,101,91,84,78,70],51),
    ('新大久保',[246,249,252,389,400.3,408],[18,7,-5,-12,-110,-125],50),
    ('東京',[431,444,451.5,468,795],[-83,-76,-72,-69,-63,-58],52),
    ('渋谷',[2.76,28.29,286,603,613,641,651.7],[-80,-71,-65,-57,-106,-120],53),
    ('品川',[210.5,235.84,667,781,785],[-9,-16,-25,-32],53),
]
with chrome() as c:
    for city,times,angles,el in tests:
        for az in angles:
            c.eval("""(()=>{
            const d=reviewFrame.cities.district('%s'),sun=d.scene.children.find(q=>q.isDirectionalLight);
            const a=%s*Math.PI/180;
            sun.position.set(Math.sin(a),Math.tan(%s*Math.PI/180),Math.cos(a)).normalize().multiplyScalar(1100);
            })()"""%(city,az,el))
            print(city,az,'  '.join(f'{t} '+','.join(map(str,stats([c.eval(f"sampleLight({t})")])[:3])) for t in times),flush=True)
