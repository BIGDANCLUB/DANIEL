"""Smoke test the distributed collections, independently of scene names."""
from gallery import *
from expression import presets

def audit():
    rows=[]
    for name in HEIGHT:
        reset()
        r=load(name,False)
        assert r['actor']==name
        assert {'LeftEye','RightEye','Head','Hips','LeftHandThumb3','RightHandPinky3'}<=set(r.pose.bones.keys())
        imgs=[im for im in bpy.data.images if im.source=='FILE' and im.users]
        assert imgs and all(im.packed_file for im in imgs)
        hair=part(r,'Hair')
        assert hair.parent_bone=='Head'
        preview=part(r,'Hair.preview')
        if name in ('mike','emily'):
            assert set(presets)<=set(part(r,'Skin').data.shape_keys.key_blocks.keys())
            lite(r)
            assert hair.hide_render and not preview.hide_render
            lite(r,False)
            assert not hair.hide_render and preview.hide_render
            expression(r,Smile=.5,Blink=.18)
            if name=='emily':
                for value in (.33,1,0):
                    expression(r,JoyTears=value)
                    for label in ('Skin','Teeth','Waterline','Lashes'):
                        key=part(r,label).data.shape_keys.key_blocks['JoyTears']
                        assert abs(key.value-value)<1e-5,(label,key.value)
                assert not r['Tear'] and part(r,'Tear').hide_render
                r['Tear']=True
                r.update_tag()
                bpy.context.view_layer.update()
                assert not part(r,'Tear').hide_render
                keys=part(r,'Flow controls').data.shape_keys.key_blocks
                assert {'SwayRight','SwayLeft','FallForward','TuckBack','DrapeRight'}<=set(keys.keys())
            else:
                assert 'JoyTears' not in part(r,'Skin').data.shape_keys.key_blocks
                assert part(r,'Henley')['continuous_edges']==4
                shirt=part(r,'Henley').data.shape_keys.key_blocks
                flex=part(r,'Skin').data.shape_keys.key_blocks
                for side in ('Left','Right'):
                    pose(r,'rest')
                    rotate(r,side+'ForeArm',xyz_rotation(118))
                    bpy.context.view_layer.update()
                    assert flex['Flex.'+side].value>.95 and shirt['Flex.'+side].value>.95
                    pose(r,'rest')
                    bpy.context.view_layer.update()
                    assert flex['Flex.'+side].value<.001 and shirt['Flex.'+side].value<.001
                assert not r['Rescue']
                r['Rescue']=True
                r.update_tag()
        for action in ['stand','walk','run','sit','squat','crawl','hang','pushup','hug','rest']:
            pose(r,action)
            assert np.isfinite(np.array([b.matrix[:] for b in r.pose.bones])).all()
        rows.append(f"|{name}|{HEIGHT[name]}|{r['base_faces']}|{len(r.pose.bones)}|{len(imgs)}|{len(hair.data.curves)}|{len(preview.data.curves) if preview else '—'}|")
        print(rows[-1],flush=True)
    (OUT/'assets.md').write_text('# 保存ファイルの再読込検査\n\n全員のコレクション、目と指の骨、画像のパック、頭への髪の接続、9姿勢と初期姿勢の骨行列を検査。主役は表情と軽量表示の切替も検査。左右の前腕を個別に118度曲げて力こぶと袖のキーを調べ、初期位置に戻して解除を確認。Emily の JoyTears を 0.33、1、0 と変え、肌・歯・まつげ・涙のふちの連動を検査。目尻の涙の表示と非表示も確認。面数はモディファイア適用前のメッシュ合計。高さは素体の設定値。\n\n|人物|cm|面|骨|内蔵画像|毛髪|軽量版|\n|---|---:|---:|---:|---:|---:|---:|\n'+'\n'.join(rows)+'\n')
if __name__=='__main__':audit()
