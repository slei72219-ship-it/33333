"""Read actual SAIE tree, inspect files, and native faces, UV and camera.
Usage with SAIE venv Python, from the villa directory. Optional 1st argument
is a private scratch path for the auxiliary CPU preview."""
import json,sys,os,io,hashlib,struct
import numpy as np
from pathlib import Path
from collections import Counter,defaultdict
from openskp._face_groups import compute_face_uv,face_uv_basis
from su_mcp_bridge.core.file_mode import _open_and_parse,_triangulate_face_local
from PIL import Image
C=Path('checks/s6b')
def req(n):return json.load(open(C/(n+'.json')))
tree=req('tree')
f=Path('Villa-8165.skp')
assert Path(tree['path']).resolve()==f.resolve()
_,skp,m,err=_open_and_parse(str(f))
assert not err
T=tree['nodes']
N={n['name']:n for n in T}
D=defaultdict(list)
for n in T:D[n['definition_name']].append(n)
assert not tree['page']['has_more']
assert set(n['definition_id'] for n in T)==set(m.definitions)
assert len(T)==req('info')['counts']['instances'] and not req('info')['counts']['root_faces']
assert req('build')['warnings']==[]
assert all(np.linalg.det(np.array(n['transform']['world_matrix_mm'])[:3,:3])>0 for n in T)
assert np.allclose(m.camera.eye,m.pages[0].eye) and np.allclose(m.camera.target,m.pages[0].target)
out=dict(file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),units=m.units,counts=req('info')['counts'],tree=tree['page'],geometry=req('build')['geometry_check'],camera=m.pages[0].name,scenes=[p.name for p in m.pages])
def bounds(n):
    d=req(n)
    assert d['coordinate_space']=='world' and d['is_solid'] and d['bounds_mm']==N[n]['bounds_mm']
    return d['bounds_mm']
beam=bounds('门廊横梁');roof=bounds('折角屋顶板')
res={'主体面宽及进深':bounds('二层整板')['size'][:2],'总高':roof['max'][2],'檐前挑':-roof['min'][1],'檐右挑':roof['max'][0]-bounds('二层整板')['max'][0],'屋盖厚度':roof['size'][2],'门廊净高':beam['min'][2],'门廊全长':beam['size'][0],'大门洞宽':bounds('入口转角墙')['min'][0]-bounds('门廊西柱')['max'][0],'栏板高':[bounds('正面栏板%02d'%i)['size'][2] for i in [1,3,5]],'低体后伸':bounds('推测·低体屋面后伸1200')['size'][1],'院墙含压顶':bounds('压顶·入口转角墙')['max'][2]}
assert list(res.values())==[[12600,7800],8700,1000,1000,550,3200,13000,4500,[1000]*3,1200,1400],res
out['dimensions_mm']=res
out['leaf_solids']=sum(not n['counts']['children'] and n['is_solid'] for n in T)
out['assemblies']=sum(n['counts']['children']>0 for n in T)
assert out['leaf_solids']+out['assemblies']==len(T)
out['groups']=[n['path'] for n in T if n['depth']==0]
out['repeat']={}
for name,count,x0,dx in [('落地推拉扇·900',5,3600,900),('上层门扇·900',4,4500,900),('栏板标准跨',5,3675,1060),('车门扇·2240',2,-3495,2250),('街灯·球罩H4000',6,None,None),('庭树·分枝乔木',3,None,None),('檐下筒灯',13,None,None),('围栏标准跨·1822',5,None,None)]:
    a=D[name]; assert len(a)==count and len({i['definition_id'] for i in a})==1
    if x0 is not None:assert np.allclose(sorted(i['bounds_mm']['min'][0] for i in a),np.arange(count)*dx+x0)
    out['repeat'][name]=[i['bounds_mm'] for i in a]
assert min(i['bounds_mm']['min'][2] for i in D['檐下筒灯'])==3200
assert all(i['bounds_mm']['size'][2]==4000 for i in D['街灯·球罩H4000'])
out['materials']={}
texturedata={}
for nid,a in m.materials_by_id.items():
    record=dict(id=nid,color=a.color,opacity=round(a.transparency,4))
    if a.texture:
        tex=a.texture
        path=Path('source/assets')/Path(tex.filename).name
        assert path.read_bytes()==tex.data
        img=Image.open(io.BytesIO(tex.data)).convert('RGB')
        texturedata[nid]=img
        record.update(filename=path.name,embedded_bytes=len(tex.data),image=img.size,tile_mm=[round(u*25.4,2) for u in (tex.width,tex.height)],identical=True)
    out['materials'][a.name]=record
assert len(texturedata)==6
assert abs(out['materials']['15 海蓝半透玻璃']['opacity']-.42)<.001
assert abs(out['materials']['16 超白栏板玻璃']['opacity']-.27)<.001
assert any(g['front_material']=='15 海蓝半透玻璃'==g['back_material'] for g in req('首层门扇03')['faces'])
assert any(g['front_material']=='04 米灰长砖' and g['hole_count']==1 for g in req('车棚内壁·高窗')['faces'])
assert any(g['effective_front_material']=='16 超白栏板玻璃' for g in req('正面栏板03')['faces'])
assert [g['hole_count'] for g in req('折角屋顶板')['faces']].count(6)==1
cache={};num=0;uv_check=[]
for did,d in m.definitions.items():
    arr=[]
    for face in d.faces.values():
        v,t,_=_triangulate_face_local(face,d)
        assert len(t) and not face.hidden and face.material_id
        mat=m.materials_by_id[face.material_id]
        tex=mat.texture
        if tex:
            basis=face_uv_basis(face.normal)
            def uv(q):return compute_face_uv(q,*basis,face.uv_transform,tex.width,tex.height)
            uvs=[uv(p) for p in v]
            assert face.uv_transform is not None and np.isfinite(uvs).all()
            if mat.name.startswith('04 ') and len(t)>=2:
                world=np.array(D[d.name][0]['transform']['world_matrix_mm'])[:3,:3]
                if abs((world@face.normal)[2])<.01:
                    delta=np.array(uv(np.linalg.inv(world)@[0,0,1200/25.4]))-uv((0,0,0))
                    if (abs(face.normal[2])>.99 or d.name!='组·车棚内壁·高窗'):
                        assert np.allclose(abs(delta),[0,1],atol=1e-5),(d.name,delta)
                        uv_check.append(d.name)
        else:uvs=[(0,0)]*len(v)
        for a,b,c in t:
            arr.append([*v[a],*v[b],*v[c],*uvs[a],*uvs[b],*uvs[c],mat.id])
    cache[did]=np.array(arr).reshape(-1,16)
    num+=len(arr)*len(D[d.name])
out['horizontal_brick_uv']=Counter(uv_check)
out['triangles']=num
out['unique_faces']=sum(len(d.faces) for d in m.definitions.values())
out['per_tag']=Counter(n['tag'] for n in T)
json.dump(out,open(C/'verify.json','w'),ensure_ascii=False,indent=2)
print(out['counts'],res,num,out['unique_faces'],out['horizontal_brick_uv'])
if len(sys.argv)>1:
    with open(sys.argv[1],'wb') as dest:
        def ints(*a):dest.write(struct.pack('<'+'i'*len(a),*a))
        def vec(v):dest.write(np.array(v,dtype='<f4').tobytes())
        ints(len(m.materials_by_id))
        for mid,mat in m.materials_by_id.items():
            pix=texturedata.get(mid)
            ints(mid,int(mat.name.split()[0]),*(pix.size if pix else (0,0)))
            vec([*mat.color[:3],mat.transparency])
            if pix:dest.write(pix.tobytes())
        ints(len(m.pages))
        for scene in m.pages:
            vec([*(c*25.4 for c in scene.eye),*(c*25.4 for c in scene.target),*scene.up,scene.fov])
        ints(num)
        for n in T:
            a=cache[n['definition_id']].copy()
            if len(a):
                w=np.array(n['transform']['world_matrix_mm'])
                v=a[:,:9].reshape(len(a),3,3)
                v[:]=25.4*(v@w[:3,:3].T)+w[:3,3]
                vec(a)
