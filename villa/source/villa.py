"""街角别墅 / mm / Run python3 villa.py <1..6> <revision> in source."""
import sys, os, json, math, random
from pathlib import Path
from math import cos,sin,pi,radians,sqrt
os.chdir(Path(__file__).resolve().parent)
stage=int(sys.argv[1])
revision=sys.argv[2] if len(sys.argv)>2 else 'a'
assert 1<=stage<=6
P={'units':'mm','format':'vff','attributes':{'Villa':{'Basis':'图8-165 · 确认草图01/02 · 外观复建，尺寸估算','Axes':'X右 / Y向后 / Z向上 · 地坪0','Rear':'推测，低体后伸1200，后墙无洞'}},'tags':[],'materials':[],'definitions':[],'instances':[],'scenes':[]}
def mat(n,c,alpha=1,tex=None,w=None,h=None):
    m=dict(name=n,color=c,opacity=alpha)
    if tex and stage>=5: m['texture']=dict(path='assets/'+tex+'.png',width_mm=w,height_mm=h or w)
    P['materials'].append(m)
    return n
white=mat('01 矿物白墙','#fffdf6',1,'lime',2400)
soffit=mat('02 柔白檐口','#fbfaf5')
floor=mat('03 暖灰楼地面','#c5bbac')
brick=mat('04 米灰长砖','#c3ad96',1,'clay',2400,1200)
pave=mat('05 浅灰铺地','#c5c6bd',1,'walk',1800)
drive=mat('06 细骨料混凝土','#acaea9',1,'cast',2600)
road=mat('07 沥青','#686e73',1,'asphalt',2400)
edge=mat('08 预制石路缘','#d7d6cc')
steel=mat('11 石墨灰金属','#333e45')
anod=mat('12 深灰铝框','#25333c')
blade=mat('13 灰铝百叶','#4b565a')
wood=mat('14 柚木内衬','#a06e49')
glass=mat('15 海蓝半透玻璃','#79afbd',.42)
clear=mat('16 超白栏板玻璃','#9bced3',.27)
nickel=mat('17 缎面镍','#879494')
light=mat('18 乳白灯罩','#fff2cb')
stem=mat('21 树皮','#796148')
leaves=[mat('22'+str(i)+' 叶色',c) for i,c in enumerate(['#6a8657','#597757','#73945f','#8da568','#a3b976','#4a684e'])]
soil=mat('23 种植池覆土','#706453')
lawn=mat('24 地被','#8b9e72',1,'grass',1400)
tags=['01 首层','02 二层','03 屋盖','04 门廊及挑板','05 门窗','06 遮阳百叶','07 玻璃栏杆','08 院墙','09 庭院门及围栏','10 建筑灯具','11 场地','12 街灯','13 乔木']
def box(x,y,z,X,Y,Z,m=white):
    assert x<X and y<Y and z<Z,(x,y,z,X,Y,Z)
    return dict(type='box',min=[x,y,z],max=[X,Y,Z],material=m)
def rect(a,b,c,d):return [(a,b),(c,b),(c,d),(a,d)]
def ext(poly,z,Z,m=white,plane='xy',holes=None):
    v={'xy':[0,0,1],'xz':[0,1,0],'yz':[1,0,0]}[plane]
    return dict(type='extrude',points=poly,plane=plane,origin=[i*z for i in v],vector=[i*(Z-z) for i in v],holes=holes or [],material=m)
def tube(p,q,r,m=steel,n=12,R=None):
    opt={'type':'cylinder','radius':r} if R is None else {'type':'cone','bottom_radius':r,'top_radius':R}
    return dict(**opt,start=p,end=q,segments=n,smooth=True,material=m)
def ball(p,r,m,n=16,k=8):return dict(type='sphere',radius=r,center=p,material=m,segments=n,rings=k,smooth=True)
def arc(x,y,r,aa,bb,n=10):return [(round(x+r*cos(radians(a)),4),round(y+r*sin(radians(a)),4)) for a in [aa+i*(bb-aa)/n for i in range(n+1)]]
D={}
def define(key,parts,group=False,faces=None):
    assert key not in D,key
    d=dict(name=key,is_group=group,instances=[x for x in parts if 'definition' in x],shapes=[x for x in parts if 'definition' not in x])
    if faces:d.update(faces=faces)
    P['definitions'].append(d);D[key]=d
    return key
def inst(key,name=None,x=0,y=0,z=0,rot=0,tag=0,sc=None,**kwargs):
    d=dict(definition=key,name=name or key,translation=[x,y,z],**kwargs)
    if tag:d['tag']=tags[tag-1]
    if rot:d['rotation']=dict(axis=[0,0,1],angle_deg=rot)
    if sc:d['scale']=sc
    return d
def group(name,parts,*args,**kw):
    return inst(define('组·'+name,parts,True),name,*args,**kw)
def one(name,item,*args,**kw):return group(name,[item],*args,**kw)
def root(n,ls,t,**kw):
    if ls:P['instances'].append(group(n,ls,tag=t,**kw))
def scene(name,e,t,lens=40,hide=(),up=(0,0,1),ortho=False):
    P['scenes'].append(dict(name=name,eye=e,target=t,up=up,perspective=not ortho,hidden_tags=[tags[j-1] for j in hide if any(a.get('tag')==tags[j-1] for a in P['instances'])],**({'ortho_height':lens} if ortho else {'fov':lens})))
# 01 | wall profiles with real portals, gallery and upper-level recesses
def doorwall(a,b,h,x,X,H,u,v,m=white,pl='xz'):
    return ext([(a,0),(x,0),(x,H),(X,H),(X,0),(b,0),(b,h),(a,h)],u,v,m,pl)
A=[one('首层前墙·五格通洞',doorwall(2300,9100,3200,3600,8100,3050,0,240)),
   one('车棚内壁·高窗',ext(rect(240,0,4860,3200),2300,2540,brick,'yz',[rect(2420,1840,4110,2560)])),
   one('首层东墙',box(8860,240,0,9100,4860,3200)),
   one('廊底回墙·入户门洞',doorwall(0,2540,3200,540,1500,2300,4860,5100)),
   one('东侧回墙',box(8860,4860,0,12600,5100,3200)),
   one('推测·后部三面墙',ext([(0,5100),(240,5100),(240,8760),(12360,8760),(12360,5100),(12600,5100),(12600,9000),(0,9000)],0,3200)),
   one('推测·低体屋面后伸1200',box(0,7800,3200,12600,9000,3720,soffit))]
root('A 首层与后翼',A,1)
B=[one('二层整板',box(0,0,-600,12600,7800,0,soffit)),
   one('西墙·窄窗',ext(rect(240,0,7560,4350),0,240,white,'yz',[rect(2340,250,3360,2340)])),
   one('东墙·侧门洞',doorwall(240,7560,4350,670,1670,2450,12360,12600,white,'yz')),
   one('推测·二层后墙',box(0,7560,0,12600,7800,4350)),
   one('前墙·左实墙与过梁',ext([(0,0),(3600,0),(3600,3100),(12600,3100),(12600,4350),(0,4350)],0,240,white,'xz')),
   one('前墙·右段窗下墙',box(8100,0,0,12600,240,1980))]
root('B 二层与悬挑',B,2,z=3800)
roofp=[(0,0),(3600,0),(3600,-1000),(13600,-1000),(13600,2700),(12600,2700),(12600,7800),(0,7800)]
root('C 平屋盖',[one('折角屋顶板',ext(roofp,8150,8700,soffit))],3)
port=[one('门廊西柱',box(-4000,-1200,0,-3500,420,3200)),
      one('门廊横梁',box(-4000,-1200,3200,9000,0,3800,soffit)),
      one('门廊柱顶内折',box(-4000,0,3200,-3500,420,3800,soffit)),
      one('东挑台',box(12600,0,3500,13400,2500,3800,soffit))]
root('D 临街门廊与东挑台',port,4)
# paving and L-shaped street
L=arc(-5350,-5550,450,180,270)+arc(-4450,-5550,450,270,360)+[(-4000,9950),(-5800,9950)]
F=arc(1650,-5350,650,180,270)+[(15600,-6000),(15600,-4200),(1000,-4200)]
Li=arc(-5350,-5550,325,180,270)+arc(-4450,-5550,325,270,360)+[(-4125,9950),(-5675,9950)]
Fi=arc(1650,-5350,525,180,270)+[(15475,-5875),(15475,-4325),(1125,-4325)]
beds=[(-2550,4980,1070),(10280,-1660,1070),(13900,-2590,1260)]
garden=[(1000,-4200),(15600,-4200),(15600,9950),(-4000,9950),(-4000,-1200),(1000,-1200)]
site=[one('街角道路',box(-13700,-14000,-330,15600,9950,-120,road)),
      one('西路缘',ext(L,-120,-45,edge)),one('前路缘',ext(F,-120,-45,edge)),
      one('西人行道',ext(Li,-45,0,pave)),one('前人行道',ext(Fi,-45,0,pave)),
      one('院落地坪',ext(garden,-120,0,drive,holes=[rect(x-r,y-r,x+r,y+r) for x,y,r in beds])),
      one('车行缓坡',ext([(-6000,-120),(-1200,-120),(-1200,0)],-4000,1000,drive,'yz'))]
for i,(x,y,r) in enumerate(beds):
    site.append(one('树池地被'+str(i+1),box(x-r,y-r,-120,x+r,y+r,0,lawn)))
root('K 街道与庭院',site,11)
limits=[(2200,4800),(7500,9950),(12450,13950)]
walls=[one('入口转角墙',box(1000,-4200,0,1260,-1200,1400,brick))]
for i,(a,b) in enumerate(limits):
    walls.append(one('前院砖墙'+str(i+1),box(a,-4200,0,b,-3940,1400,brick)))
root('H 砖砌围墙',walls,8)
W=[];Screens=[];Rails=[];Gates=[];Lights=[];Lamp=[];Trees=[]
# 02 | one installed pair at the actual opening, shared louvre and fence prototypes
def framed(w,h,b,d,gm=glass):
    return [ext(rect(0,0,w,h),0,d,anod,'xz',[rect(b,b,w-b,h-b)]),box(b,d/2-6,b,w-b,d/2+6,h-b,gm)]
def screen(key,w,h,count):
    b=39
    length=w-b*2; pitch=(h-2*b)/count
    rise=round(pitch*.70); low=round((pitch-rise)/2)
    bladeid='翼片·'+str(w)+'×'+str(rise)
    if bladeid not in D:
        # folded blades with warm recessed underside
        define(bladeid,
               [ext([(0,0),(0,15),(53,rise),(67,rise),(67,rise-12),(12,0)],0,length,blade,'yz'),
                ext([(10,-4),(12,0),(67,rise-12),(67,rise-18)],5,length-5,wood,'yz')])
    return define(key,[ext(rect(0,0,w,h),0,84,steel,'xz',[rect(b,b,w-b,h-b)])]+[inst(bladeid,'叶片%02d'%(i+1),b,7,round(b+low+i*pitch,3)) for i in range(count)])
def fence(key,w,h,count,ground=55,b=42,bar=25):
    sk='竖杆·'+str(h-b*2-ground)+'×'+str(bar)
    if sk not in D: define(sk,[box(-bar/2,0,0,bar/2,34,h-b*2-ground,steel)])
    return define(key,[ext(rect(0,ground,w,h),0,52,steel,'xz',[rect(b,b+ground,w-b,h-b)])]+[inst(sk,'竖杆%02d'%(i+1),b+(w-2*b)*i/(count+1),9,ground+b) for i in range(1,count+1)])
if stage>=2:
    define('落地推拉扇·900',[*framed(900,3050,38,92)])
    screen('落地百叶·900',900,3050,30)
    fence('车门扇·2240',2240,1400,17)
    define('檐下筒灯',[tube((0,0,0),(0,0,-16),79,anod,24),tube((0,0,-16),(0,0,-22),56,light,24)])
    define('栏板标准跨',[box(0,-7,82,1010,7,941,clear),
         box(0,-28,0,1010,28,82,steel)]+[box(0,-29,z,1010,-7,z+25,anod) for z in (195,398,601)]+[box(0,-32,941,1010,32,984,steel),box(0,-30,984,1010,30,1000,nickel)])
    define('栏板柱',[box(-25,-34,0,25,34,1000,steel)])
    W.append(group('首层五联门',[inst('落地推拉扇·900','首层门扇%02d'%(i+1),i*900,64+34*(i%2)) for i in range(2 if stage==2 else 5)],3600,0,0))
    Screens.extend([inst('落地百叶·900','首层百叶'+a,x,-36) for a,x in [('西',3600),('东',7200)][:1 if stage==2 else 2]])
    Gates.append(inst('车门扇·2240','车行门西扇',-3495,-1200,0))
    Rails+=[inst('栏板柱','前栏柱01',3650,-1130,3800),inst('栏板标准跨','正面栏板01',3675,-1130,3800),inst('栏板柱','前栏柱02',4710,-1130,3800)]
    Lights.append(inst('檐下筒灯','前檐灯01',4150,-570,8150))

# 03 | arrays, beginning after the prototype. The leaf remains the unit of edit.
def lightwells(node,outline,z0,z1,locations):
    def pt(poly,z):return [(x,y,z) for x,y in poly]
    def face(poly,**kw):return dict(points=poly,material=soffit,**kw)
    paths=[arc(x,y,80,0,360,24)[:-1] for x,y in locations]
    faces=[face(pt(outline,z1)),face(pt(outline[::-1],z0),holes=[pt(r,z0) for r in paths])]
    for path,top in [(outline,z1)]+[(r[::-1],z0+22) for r in paths]:
        if top!=z1:faces.append(face(pt(path,top)))
        for a,b in zip(path,path[1:]+path[:1]):
            faces.append(face(pt([a,b],z0)+pt([b,a],top)))
    node['shapes']=[];node['faces']=faces
if stage>=3:
    for j in range(1,5):
        Rails.extend([inst('栏板标准跨','正面栏板%02d'%(j+1),3675+1060*j,-1130,3800),inst('栏板柱','前栏柱%02d'%(j+2),3650+1060*(j+1),-1130,3800)])
    Gates[0]['translation'][1]=-1226
    Gates.append(inst('车门扇·2240','车行门东扇',-1245,-1226,0))
    define('合页·筒形',[tube((0,0,0),(0,0,112),17,n=12),box(-32,8,12,32,25,100,steel)])
    for side,x in [('西',-3498),('东',998)]:
        for j,z in enumerate([145,1150]):
            Gates.append(inst('合页·筒形','门轴'+side+str(j+1),x,-1234,z))
    fence('围栏标准跨·1822',1822,1390,16,45,34)
    define('侧墙方柱',[box(-35,-35,0,35,35,1410,anod),box(-41,-41,1410,41,41,1432,steel)])
    Gates.append(group('西侧透空围栏',[inst('侧墙方柱','方柱%02d'%j,-3945,455+j*1892) for j in range(6)]+[inst('围栏标准跨·1822','侧栏%02d'%j,-3919,490+j*1892,0,90) for j in range(5)]))
    rloc=[(4150+1770*j,-570) for j in range(6)]
    ploc=[(-2750+1800*j,-655) for j in range(7)]
    lightwells(D['组·门廊横梁'],rect(-4000,-1200,9000,0),3200,3800,ploc)
    lightwells(D['组·折角屋顶板'],roofp,8150,8700,rloc)
    Lights[0]['translation'][2]=8172
    Lights.extend([inst('檐下筒灯','前檐灯%02d'%(i+1),x,y,8172) for i,(x,y) in list(enumerate(rloc))[1:]])
    Lights.extend([inst('檐下筒灯','门廊灯%02d'%(i+1),x,y,3222) for i,(x,y) in enumerate(ploc)])

# 04 | site-specific corners and non-standard bays
def railpiece(length):
    key='转角栏段·'+str(length)
    if key not in D:
        bits=[]
        for q in D['栏板标准跨']['shapes']:
            bits.append(box(*q['min'],length,*q['max'][1:],q['material']))
        define(key,bits)
    return key
def fixed(name,w,h,x,y,z,rot=0,b=44):
    W.append(group(name,framed(w,h,b,96),x,y,z,rot))
if stage>=4:
    define('上层门扇·900',framed(900,1980,35,92))
    W.append(group('二层四联门',[inst('上层门扇·900','阳台门扇%02d'%(i+1),i*900,64+32*(i%2)) for i in range(4)],4500,0,3800))
    fixed('上层西端固定扇',900,3100,3600,66,3800)
    fixed('窄上亮',900,1120,4500,66,5780)
    fixed('宽上亮',2700,1120,5400,66,5780)
    fixed('东侧高窗',3300,1120,8100,66,5780)
    fixed('东端窄窗',1200,1120,11400,66,5780)
    fixed('廊下高窗',1690,720,2360,4110,1840,-90,40)
    fixed('二层西侧窄窗',1020,2090,72,3360,4050,-90)
    fixed('二层东侧门',1000,2450,12532,670,3800,90,55)
    fixed('入户门',960,2300,540,4925,0,0,58)
    for name,x,y,z,w,h,rot in [('入户边梃',704,4919,58,34,2184,0),('高窗边梃',2354,3820,1880,38,640,-90),('西侧边梃',66,3120,4094,38,2002,-90),('东窗边梃',12360,60,5824,39,1032,0)]:
        W.append(one(name,box(0,0,0,w,16,h,anod),x,y,z,rot))
    Screens.append(inst(screen('通高遮阳·900',900,3100,31),'二层西竖屏',3600,-36,3800))
    Screens.append(inst(screen('窗楣遮阳·3300',3300,1120,11),'二层东横屏',8100,-36,5780))
    Rails.extend([inst(railpiece(1060),'西折栏',3650,-36,3800,-90),inst(railpiece(1096),'前阳台东折栏',8950,-1096,3800,90)])
    Rails.append(group('东挑台短栏',[
        inst(railpiece(716),'短栏前',12600,50,3800),
        inst(railpiece(716),'短栏后',13316,2450,3800,180),
        *[inst('栏板柱','短栏柱%d'%i,13350,50+1200*i,3800,90) for i in range(3)],
        *[inst(railpiece(1150),'侧面跨%d'%i,13350,75+1200*i,3800,90) for i in range(2)]]))
    Gates.append(inst(fence('人行扇·930',930,1400,9,48),'人行门',1265,-4140,0))
    for i,(a,b) in enumerate([(4800,7500),(9950,12450)]):
        w=(b-a-80)/2
        key=fence('临街栏片·%d'%w,w,1400,12,48,36)
        Gates.append(group('前围栏%d'%(i+1),[inst(key,'左跨',a,-4140),inst(key,'右跨',a+w+80,-4140),box(a+w,-4154,0,a+w+80,-4074,1410,steel)]))
    Gates.extend([inst('合页·筒形','小门铰链%d'%i,1262,-4150,z) for i,z in enumerate((155,1130))])

# 05 | fittings, paving, lights and material mapping
def globe():
    # one 4000 mm fixture, flanged footing, telescoping mast and caged globe
    a=[tube((0,0,0),(0,0,26),131,steel,24),tube((0,0,26),(0,0,82),93,anod,20,72),tube((0,0,82),(0,0,1170),70,steel,20,60),
       tube((0,0,1170),(0,0,1210),74,anod,20),tube((0,0,1210),(0,0,3420),46,steel,18,36),
       tube((0,0,3420),(0,0,3470),62,steel,20,100),tube((0,0,3470),(0,0,3494),110,anod,20),
       ball((0,0,3740),260,light,24,14)]
    # the diffuser is cradled by curved cast ribs and a split ring
    a.append(dict(type='revolve',profile=[(265,-29),(282,-29),(289,4),(278,32),(265,32)],origin=[0,0,3760],axis=[0,0,1],segments=32,material=steel))
    for j in range(5):
        ang=j*2*pi/5+.36
        path=[(276*cos(ang)*sin(radians(t)),276*sin(ang)*sin(radians(t)),3740-276*cos(radians(t))) for t in range(20,97,9)]
        a.append(dict(type='sweep',path=path,radius=14,segments=8,smooth=True,material=steel))
    for x in [-65,65]:
        for y in [-65,65]:a.append(tube((x,y,26),(x,y,40),11,n=6))
    return define('街灯·球罩H4000',a)
if stage>=5:
    # return the kerb to sidewalk level and retain driveway cuts
    for k,a,b in [('侧',L,Li),('正',F,Fi)]:
        Pave=D['组·K 街道与庭院']['instances']
        Pave.append(one(k+'面弧形压顶',ext(a[-1:]+a[:-1]+b[-2::-1]+b[-1:],-45,0,edge) if k=="侧" else ext(a,-45,0,edge,holes=[b])))
    for i,(x,y,r) in enumerate(beds):
        Pave.append(one('树池石边%02d'%i,ext(rect(x-r,y-r,x+r,y+r),0,56,edge,holes=[rect(x-r+84,y-r+84,x+r-84,y+r-84)])))
    for name in ('入户边梃','高窗边梃','西侧边梃','东窗边梃'):
        D['组·'+name]['shapes'][0]['max'][1]=48
    define('拉手·U形',[tube((0,-55,-150),(0,-55,150),12,n=12),tube((0,0,-128),(0,-55,-128),10,n=12),tube((0,0,128),(0,-55,128),10,n=12)])
    for i,(x,y,z) in enumerate([(1450,4925,1030),(5369,98,1040),(5431,64,1040),(6271,96,4820),(6329,64,4820)]):
        W.append(inst('拉手·U形','门拉手%02d'%i,x,y,z))
    Gates.append(inst('拉手·U形','院门拉手',2154,-4140,923))
    Gates.append(one('小门锁板',box(2070,-4154,742,2195,-4086,1092,steel)))
    for x,name in [(3600,'首层'),(4500,'二层')]:
        z=0 if name=='首层' else 3800
        W.append(one(name+'门槛',box(x,14,z,x+(4500 if not z else 3600),64,z+22,nickel)))
    define('方形壁灯',[box(-78,-26,-117,78,0,117,steel),box(-36,-112,-193,36,-26,163,anod),box(-68,-176,-102,68,-112,137,light),box(-85,-192,137,85,-82,167,steel),box(-85,-192,-137,85,-82,-102,steel)])
    for j,y in enumerate((780,1780)):Lights.append(inst('方形壁灯','廊壁灯%d'%j,2300,y,1680,-90))
    define('低位导光灯',[box(-106,-23,-48,106,0,48,steel),box(-84,-30,-24,84,-23,21,light),box(-102,-50,22,102,-23,40,anod)])
    for i,y in enumerate((-1700,-2670,-3640)):Lights.append(inst('低位导光灯','矮墙灯%d'%i,1000,y,280,-90))
    define('车道矮灯',[tube((0,0,0),(0,0,15),102,steel,18),tube((0,0,15),(0,0,760),61,steel,16),tube((0,0,760),(0,0,800),72,anod,16),tube((0,0,675),(144,0,675),74,steel),tube((144,0,675),(152,0,675),56,light)])
    for i,y in enumerate((-1450,-2670)):Lights.append(inst('车道矮灯','入口矮灯%d'%i,-3610,y,0,-25))
    globe()
    for i,y in enumerate((-5490,-660,4040,9040)):Lamp.append(inst('街灯·球罩H4000','侧街路灯%d'%(i+1),-5480,y,0))
    for i,x in enumerate((4110,11750)):Lamp.append(inst('街灯·球罩H4000','前街路灯%d'%(i+1),x,-5520,0))

# Three full 3-D trees, with a shared editable crown and clustered foliage.
def tree():
    rng=random.Random(8165)
    R=rng.uniform
    def pt(a,r,h):return (cos(a)*r,sin(a)*r,h)
    def add(a,b):return tuple(u+v for u,v in zip(a,b))
    # four separate tonal variants of an irregular, closed leaf cluster
    for k,c in enumerate((1,0,2,3)):
        faces=[]
        def tri(*v):
            faces.append(dict(points=v,material=leaves[rng.choice([c,c,c,2,3 if k>0 else 5])],soft_edges=True,smooth_edges=True))
        for j in range(10):
            a=2*pi*j/9
            O=pt(a,R(136,261),R(-83,115)) if j else (0,0,22)
            rad=R(120,196) if j else 245
            lo=[add(O,pt(a+i*2*pi/5,R(.68,1.14)*rad,R(-.42,-.15)*rad)) for i in range(5)]
            hi=[add(O,pt(a+(i+.38)*2*pi/5,R(.7,1.07)*rad,R(.16,.56)*rad)) for i in range(5)]
            top=add(O,pt(a+.4,.26*rad,.9*rad));bot=add(O,pt(a,.17*rad,-.75*rad))
            for i in range(5):
                tri(bot,lo[i],lo[i-1]);tri(lo[i-1],lo[i],hi[i-1]);tri(hi[i-1],lo[i],hi[i]);tri(top,hi[i-1],hi[i])
        define('叶簇%d'%k,[],faces=faces)
    limbs=[];tips=[]
    def twig(p,q,r,s):limbs.append(tube(p,q,r,stem,7,s))
    trunk=[(0,0,0),(0,0,240),(-39,38,1030),(20,-21,1720),(-45,-92,2600),(53,32,3250),(20,50,3720)]
    for i,(u,v) in enumerate(zip(trunk,trunk[1:])):
        twig(u,v,[144,97,75,51,39,24][i],[94,76,51,39,24,14][i])
    for j in range(15):
        a=2.39996*j
        base=trunk[2+j//5]
        length=R(926,1170)*(1-j*.037)
        height=1950+119*j+R(-125,125)
        p=pt(a+.16,length*.65,(height+base[2])*.5)
        twig(base,p,R(28,41),20)
        for i in range(5):
            b=a+R(-.62,.62)
            q=pt(b,R(.62,1.23)*length,height+R(-160,194))
            m=tuple(t*.41+u*.59 for t,u in zip(p,q))
            twig(p,q,17,4)
            s=R(.74,1.13)
            tips.append(inst('叶簇%d'%rng.choice([0,1,2,3 if j>7 else 2]),'树梢%02d'%len(tips),*q,R(0,359),sc=[s,s,s*R(.82,1.32)]))
    tips.append(inst('叶簇3','冠顶',20,50,3770,87))
    return define('庭树·分枝乔木',[group('主干与枝条',limbs),group('树冠',tips)])
if stage>=5:
    tree()
    for i,(x,y,r) in enumerate(beds):
        w,h=[(.93,1.04),(.78,.82),(.94,1.06)][i]
        Trees.append(inst('庭树·分枝乔木',['西院乔木','前院乔木','东院乔木'][i],x,y,0,12+i*108,sc=[w,w,h]))

# Recheck 05. Orient the brickwork by modelling the wall in local XY,
# so that cap texture U follows the horizontal direction in world space.
if stage>=5:
    D['组·车棚内壁·高窗']['shapes']=[ext(rect(0,240,3200,4860),-2540,-2300,brick,'xy',[rect(1840,2420,2560,4110)])]
    A[1]['matrix3x3']=[0,0,-1,0,1,0,1,0,0]
    # The ramp rises 120 over 4800. Splayed pads have level tops.
    for j,y in enumerate((-1450,-2670)):
        z1=(y-116+1200)/40; z2=(y+116+1200)/40
        Lights.append(one('斜坡灯座%d'%j,ext([(y-116,z1),(y+116,z2),(y+116,0),(y-116,0)],-3726,-3494,steel,'yz')))

# 06 | end closures, coping, end jamb and plinth alignment
if stage>=6:
    for i,n in enumerate(['入口转角墙','前院砖墙1','前院砖墙2','前院砖墙3']):
        wall=D['组·'+n]['shapes'][0]
        wall['max'][2]=1366
        x,y,z=wall['min'];xx,yy,zz=wall['max']
        D['组·H 砖砌围墙']['instances'].append(one('压顶·'+n,box(x,y-10,zz,xx,yy,1400,edge)))
    W.append(one('东窗转角收边',box(12560,162,5780,12600,240,6900,anod)))
    W.append(one('推拉门上轨',box(3600,18,3000,8100,64,3050,steel)))
    W.append(one('上层推拉门上轨',box(4500,18,5746,8100,64,5780,steel)))
    for k in [l for l in Lamp if l['name']=='前街路灯1']: k['translation'][0]=4770
    # South-facing streetlamp group and walkway tags are independent.

# INSERT
root('E 门窗系统',W,5)
root('F 遮阳构件',Screens,6)
root('G 安全栏板',Rails,7)
root('I 栅栏与庭院门',Gates,9)
root('J 住宅灯具',Lights,10)
root('L 球形街灯',Lamp,12)
root('M 庭院乔木',Trees,13)
P['instances'].sort(key=lambda i:i['tag'])
P['tags']=[i['tag'] for i in P['instances']]
scene('01 街角',[-6750,-12000,1650],[5200,4050,2150],57)
scene('02 正立面',[4800,-27000,4150],[4800,0,4150],13000,[8,9,10,11,12,13],ortho=True)
scene('03 鸟瞰',[-15300,-23400,16700],[4520,760,2450],36)
scene('04 东挑台',[22600,-11400,7600],[8220,830,3750],44,[12,13])
scene('05 推测背面',[20500,24700,12500],[5460,4520,3200],36,[12,13])
scene('06 门廊',[-5950,-8250,1340],[3500,1230,1900],52,[12,13])
if stage>=6:
    scene("07 西侧外墙",[-27100,3720,4200],[1200,3720,4200],11800,[8,9,10,11,12,13],ortho=True)
    scene("08 屋顶与场地",[4900,1750,32500],[4900,1750,0],18300,[13],up=(0,1,0),ortho=True)
for d in D.values():
    for f in d['shapes']+d.get('faces',[]):
        if f['material'] in (glass,clear):f['back_material']=f['material']
used={j['material'] for d in D.values() for j in d['shapes']+d.get('faces',[])}
P['materials']=[m for m in P['materials'] if m['name'] in used]
assert set(D)=={i['definition'] for d in list(D.values())+[P] for i in d['instances']}, 'Unused component'
json.dump(P,open(f's{stage}{revision}.json','w'),ensure_ascii=False,indent=1)
