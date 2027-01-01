import bpy,math,bmesh,random,sys,os
from mathutils import Vector,Euler,Matrix
T=os.path.abspath('tex')+'/'; OUT=os.environ.get('OUT','out/')
NAVY='#0c0c44';ROSE='#e88f9d';MINT='#6cc7b9';SKY='#4aa9d6';SUN='#f5ad25';WHITE='#f4f3f0';SKIN='#f0dcd2';WOOD='#c98a52';RED='#c8434f'
def lin(c):
    h=[int(c[i:i+2],16)/255 for i in (1,3,5)]; return [(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in h]+[1]
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(c=WHITE,rough=.38,metal=0,img=None,coat=.25,emit=0,glass=False,bump=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if img:
        t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+img); N.links.new(t.outputs[0],b.inputs['Base Color'])
        if emit: N.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if glass: b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.45
    if bump:
        n=N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; k=N.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value=bump; N.links.new(n.outputs[0],k.inputs['Height']); N.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def add(me,m,bev=0,seg=5,smooth=True,name='o'):
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    if bev: z=o.modifiers.new('b','BEVEL'); z.width=bev; z.segments=seg; z.limit_method='ANGLE'; z.angle_limit=math.radians(40)
    if smooth:
        for p in me.polygons: p.use_smooth=True
        o.modifiers.new('wn','WEIGHTED_NORMAL').keep_sharp=True
    return o
def rr(w,h,r,n=12):
    P=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(n+1): a=math.radians(a0+k*90/n); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def extr(P,t,m,bev=.015,seg=5,name='o'):
    """outline P in XZ plane (front faces -Y), thickness t along Y, centred"""
    bm=bmesh.new(); v=[bm.verts.new((x,t/2,z)) for x,z in P]; f=bm.faces.new(v)
    e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,-t,0),verts=[q for q in e['geom'] if isinstance(q,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return add(me,m,bev,seg)
def slab(w,h,t,r,m,bev=.015,seg=5): return extr(rr(w,h,r),t,m,bev,seg)
def box(w,d,h,m,bev=.02,seg=4):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(w,d,h),verts=bm.verts); me=bpy.data.meshes.new('b'); bm.to_mesh(me); return add(me,m,bev,seg)
def cyl(r,h,m,bev=.01,r2=None,n=72,seg=4):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); me=bpy.data.meshes.new('c'); bm.to_mesh(me); return add(me,m,bev,seg)
def ball(r,m,sx=1,sy=1,sz=1):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=r); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts); me=bpy.data.meshes.new('s'); bm.to_mesh(me); return add(me,m)
def torus(R,r,m,arc=360,n=96):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.use_fill_caps=True; sp=cu.splines.new('POLY'); k=n if arc==360 else n+1; sp.points.add(k-1)
    for i in range(k): a=math.radians(arc*i/n); sp.points[i].co=(R*math.cos(a),0,R*math.sin(a),1)
    sp.use_cyclic_u=arc==360; o=bpy.data.objects.new('t',cu); S.collection.objects.link(o); cu.materials.append(m); return o
def tube(P,r,m,cyc=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(P)-1)
    for p,b in zip(P,sp.bezier_points): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    sp.use_cyclic_u=cyc; o=bpy.data.objects.new('t',cu); S.collection.objects.link(o); cu.materials.append(m); return o
def pic(w,h,img,r=0,emit=0,rough=.35,coat=.2):
    """textured rounded panel in XZ, facing -Y"""
    P=rr(w,h,r) if r else [(w/2,h/2),(-w/2,h/2),(-w/2,-h/2),(w/2,-h/2)]
    bm=bmesh.new(); v=[bm.verts.new((x,0,z)) for x,z in P]; f=bm.faces.new(v); uv=bm.loops.layers.uv.new()
    for l in f.loops: l[uv].uv=(l.vert.co.x/w+.5,l.vert.co.z/h+.5)
    f.normal_update()
    if f.normal.y>0: f.normal_flip()
    me=bpy.data.meshes.new('p'); bm.to_mesh(me); return add(me,mat(img=img,emit=emit,rough=rough,coat=coat),0,smooth=False)
def grp(objs,loc=(0,0,0),rot=(0,0,0),sc=1):
    e=bpy.data.objects.new('g',None); S.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]; e.scale=(sc,)*3; return e
def at(o,x=0,y=0,z=0,rx=0,ry=0,rz=0): o.location=(x,y,z); o.rotation_euler=[math.radians(a) for a in (rx,ry,rz)]; return o

H=2.0; DEP=1.25; R=.2
WALL={'#0c0c44':'#1d1d6e','#e88f9d':'#eda3ae','#f5ad25':'#fbc658','#4aa9d6':'#56b0da'}
def niche(W,wall,floor=None):
    wall=WALL.get(wall,wall)
    """opening in the plane y=0, going back to +Y. z 0..H, x -W/2..W/2"""
    P=rr(W,H,R,16); rb=.16
    bm=bmesh.new(); rings=[]
    prof=[(0,0),(.001,0)]+[(DEP-rb+rb*math.sin(a),rb*(1-math.cos(a))) for a in [math.radians(i*90/10) for i in range(11)]]
    for y,ins in prof:
        ring=[]
        for (x,z) in P:
            sx=(W/2-ins)/(W/2); sz=(H/2-ins)/(H/2); ring.append(bm.verts.new((x*sx,y,z*sz+H/2)))
        rings.append(ring)
    n=len(P)
    for a,b in zip(rings[1:],rings[2:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('n'); bm.to_mesh(me); return add(me,mat(wall,rough=.62,coat=0),0)
def light(kind,loc,rot,size,power,col='#ffffff',sy=None):
    l=bpy.data.lights.new('l','AREA'); l.energy=power; l.color=lin(col)[:3]; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; return o
CAMD=5.2
def setup(W,px,spp):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#dcecf5'); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    # key: big softbox high front-left; strip light inside the top of the niche
    light('k',(-3.2,-4.2,4.6),(52,0,-36),2.6,300,'#fff3e2')
    light('f',(3.6,-3.5,1.2),(80,0,46),2.5,55,'#d8ecff')
    light('i',(0,.38,H-.03),(0,0,0),W*.7,9*W,'#fff0dc',.16)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o
    c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.lens=36*CAMD/W; o.rotation_euler=(math.radians(90),0,0)
    S.render.engine='CYCLES'; cy=S.cycles; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=7; cy.transparent_max_bounces=8; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
    S.render.resolution_x=int(px*W/2); S.render.resolution_y=px; S.render.film_transparent=True; S.render.use_persistent_data=True
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
    return o
def aim(o,W,cx,cz=.16):
    """window view: the opening stays pinned while the camera slides"""
    o.location=(cx,-CAMD,H/2+cz); o.data.shift_x=-cx/W; o.data.shift_y=-cz/W

# ---------- objects ----------
def forms():
    random.seed(7); W=4.16; niche(W,ROSE)
    pm=[mat(c,rough=.8,coat=0) for c in ('#fbfaf5','#f3efe2','#ece6d6')]
    def stack(x,y,n,tilt):
        z=.01
        for i in range(n):
            t=random.choice([.012,.016,.022,.03]); s=slab(.86,1.02,t,.012,pm[i%3],.003,2); k=i/n
            at(s,x+random.gauss(0,.018)+tilt*k*k,y+random.gauss(0,.012),z+t/2,90,0,random.gauss(0,3.5)); z+=t+.002
        return z
    z=stack(-1.42,.62,58,.1); stack(-.62,.78,27,-.05)
    top=pic(.86,1.17,'form.png',rough=.8,coat=0); at(top,-1.33,.6,z+.012,-90,0,9); 
    f=grp([slab(.9,1.224,.02,.015,pm[0],.004,2),at(pic(.9,1.224,'form.png',rough=.75,coat=0),0,-.0115,0)]); at(f,-.3,.33,.665,-13,0,7)
    # magnifier
    ring=torus(.37,.055,mat(NAVY,.25,coat=.6)); gl=cyl(.35,.03,mat(WHITE,glass=True),.01); gl.rotation_euler=(math.radians(90),0,0)
    hd=cyl(.062,.62,mat(SUN,.3,coat=.6),.03); hd.location=(0,0,-.72); nk=cyl(.04,.12,mat('#c9ccd6',.25,1),.005); nk.location=(0,0,-.42)
    at(grp([ring,gl,hd,nk]),.3,.14,.9,-8,34,-8)
    # tidy database
    for i,c in enumerate((NAVY,MINT,WHITE)):
        d=cyl(.44,.34,mat(c,.3,coat=.5),.06,seg=8); d.location=(1.36,.6,.18+i*.385)
        g=torus(.442,.008,mat(SUN if i!=2 else ROSE,.3)); g.rotation_euler=(math.radians(90),0,0); g.location=(1.36,.6,.18+i*.385-.07)
        for k in range(3): at(ball(.022,mat(SUN,.3)),1.36+.446*math.sin(math.radians(-22+k*13)),.6-.446*math.cos(math.radians(-22+k*13)),.18+i*.385+.05)
    chk=extr([(-.2,0),(-.13,.07),(-.05,-.01),(.15,.19),(.22,.12),(-.05,-.15)],.07,mat(SUN,.25,coat=.6),.018); at(chk,1.36,.56,1.38)
    return W
def shield():
    W=2.0; niche(W,NAVY)
    def sh(s):
        P=[]
        for i in range(25): t=i/24; P.append((s*.62*(1-t*0)*(1 if t<.35 else math.cos((t-.35)/.65*math.pi/2)**.72),s*(.62-t*1.42)))
        L=[(-x,z) for x,z in reversed(P[:-1])]; top=[(-s*.3,s*.69),(0,s*.78),(s*.3,s*.69)]; return [*P,*L,*top]
    a=extr(sh(1),.2,mat(SUN,.22,.0,coat=.8),.055,8); b=extr(sh(.8),.1,mat(ROSE,.3,coat=.7),.03,6); b.location=(0,-.1,0)
    c=extr([(-.3,.02),(-.19,.13),(-.07,.01),(.22,.3),(.33,.19),(-.07,-.21)],.1,mat(WHITE,.25,coat=.7),.03,6); c.location=(0,-.17,.02)
    at(grp([a,b,c]),0,.62,1.0,-4,0,-14)
    at(cyl(.5,.14,mat(MINT,.35,coat=.4),.04,seg=6),0,.62,.075)
    for k,(x,y,s) in enumerate([(-.66,.3,.1),(.68,.34,.075)]): at(ball(s,mat([MINT,ROSE][k],.25,coat=.7)),x,y,s)
    return W
def assets():
    W=2.0; niche(W,MINT)
    gm=mat('#dfe3ea',.28,.15,coat=.5)
    base=slab(1.34,.92,.07,.08,gm,.02); base.rotation_euler=(math.radians(90),0,0); base.location=(0,0,.04)
    kb=slab(1.14,.42,.012,.03,mat(NAVY,.5),.004); kb.rotation_euler=(math.radians(90),0,0); kb.location=(0,.14,.078)
    tp=slab(.36,.22,.008,.03,mat('#c2c8d4',.35),.003); tp.rotation_euler=(math.radians(90),0,0); tp.location=(0,-.25,.077)
    lid=slab(1.34,.9,.05,.07,gm,.02); scr=pic(1.24,.775,'assets.png',.03,emit=.55); scr.location=(0,-.027,.01); L=grp([lid,scr],(0,.52,.5),(-10,0,0))
    G=grp([base,kb,tp,L],(-.1,.42,.01),(0,0,8),1.04)
    tag=slab(.52,.33,.03,.05,mat(WHITE),.008); tp2=pic(.5,.289,'tag.png',.03); tp2.location=(0,-.017,0); hole=torus(.03,.012,mat(SUN,.3)); hole.location=(-.2,-.018,.12)
    at(grp([tag,tp2],sc=1.05),.52,.08,.42,-6,-10,-10); tube([(.5,.5,.99),(.63,.3,1.06),(.66,.1,.8),(.36,.06,.58)],.012,mat(RED,.5))
    return W
def webcam():
    W=2.0; niche(W,SUN)
    body=ball(.5,mat(WHITE,.25,coat=.8)); face=cyl(.37,.12,mat(NAVY,.25,coat=.8),.04,seg=8); at(face,0,-.42,0,90); r=torus(.3,.022,mat(SKY,.2,coat=.8)); r.location=(0,-.485,0)
    lens=ball(.2,mat('#101030',.04,coat=1),1,.5,1); lens.location=(0,-.47,0); hl=ball(.045,mat(WHITE,.1,emit=0)); hl.location=(-.075,-.555,.08); led=ball(.022,mat(RED,.2)); led.location=(.2,-.475,.2)
    at(grp([body,face,r,lens,hl,led]),-.16,.66,1.02,8,0,-16)
    at(cyl(.07,.4,mat('#c9ccd6',.2,1),.01),-.16,.66,.34); at(cyl(.4,.1,mat(NAVY,.3,coat=.6),.035,seg=6),-.16,.66,.055)
    bub=slab(.62,.42,.1,.13,mat(ROSE,.3,coat=.6),.03); tail=extr([(-.1,.06),(.1,.06),(-.14,-.16)],.09,mat(ROSE,.3,coat=.6),.02); tail.location=(-.12,0,-.22); dots=[]
    for k in (-1,0,1): q=ball(.042,mat(WHITE,.3)); q.location=(k*.14,-.055,0); dots.append(q)
    at(grp([bub,tail,*dots]),.52,.2,1.42,0,0,10); tube([(-.16,.9,.1),(.2,1.0,.06),(.5,.8,.03),(.8,.95,.03)],.02,mat(NAVY,.5))
    return W
def pay():
    W=2.0; niche(W,WHITE)
    p=slab(.98,1.26,.06,.06,mat(SKY,.2,coat=.8),.018); q=pic(.9,1.17,'standee.png',.035); q.location=(0,-.0315,0); at(grp([p,q]),-.16,.66,.77,-9,0,9)
    at(slab(1.08,.44,.12,.08,mat(NAVY,.3,coat=.6),.035),-.16,.68,.065,90,0,9)
    random.seed(2); z=.005
    for i in range(7): at(cyl(.17,.046,mat(SUN,.22,.55,coat=.5),.01),.62+random.gauss(0,.014),.3+random.gauss(0,.012),z+.023); z+=.047
    z=.005
    for i in range(3): at(cyl(.15,.044,mat('#cfd3dc',.2,.8,coat=.5),.01),.28+random.gauss(0,.01),.16,z+.022); z+=.045
    at(cyl(.17,.046,mat(SUN,.22,.55,coat=.5),.01),.78,.02+.12,.17,78,0,24)
    return W
def idcard():
    W=2.0; niche(W,SKY)
    k=slab(.96,1.34,.05,.09,mat(WHITE,.25,coat=.8),.016); q=pic(.92,1.288,'id.png',.07); q.location=(0,-.026,0)
    clip=slab(.2,.13,.07,.03,mat('#d5d9e2',.2,1),.015); clip.location=(0,0,.72); rg=torus(.06,.016,mat('#d5d9e2',.2,1)); rg.location=(0,0,.82)
    at(grp([k,q,clip,rg]),.02,.5,.83,-3,5,13)
    m=mat(ROSE,.6,coat=0)
    for s in (-1,1):
        o=slab(.13,1.0,.018,.005,m,.003); at(o,.02-.07+s*.1,.52+s*.02,2.08,0,s*11,0)
    return W
def phone():
    W=2.0; niche(W,ROSE)
    b=slab(.74,1.46,.09,.12,mat(NAVY,.2,coat=.9),.03,8); q=pic(.67,1.34,'phone.png',.085,emit=.45); q.location=(0,-.0465,0); at(grp([b,q]),-.26,.66,.8,-8,0,10)
    at(slab(.6,.5,.12,.1,mat(SUN,.3,coat=.6),.04),-.26,.68,.065,90,0,10)
    hd=cyl(.085,.5,mat(MINT,.3,coat=.7),.03,n=6); hd.location=(0,0,.28); nb=cyl(.1,.06,mat(NAVY,.3),.015); nb.location=(0,0,.05); sh=cyl(.026,.55,mat('#d5d9e2',.18,1),.004); sh.location=(0,0,-.26); tip=box(.07,.014,.07,mat('#d5d9e2',.2,1),.003); tip.location=(0,0,-.55)
    at(grp([hd,nb,sh,tip]),.56,.5,.6,-14,14,0)
    P=[]; n=10
    for i in range(n*4): a=2*math.pi*i/(n*4); r=.24 if i%4 in (1,2) else .185; P.append((r*math.cos(a),r*math.sin(a)))
    g=extr(P,.1,mat(WHITE,.3,coat=.6),.015); h=cyl(.08,.13,mat(SKY,.3),.01); h.rotation_euler=(math.radians(90),0,0); at(grp([g,h]),.4,.24,.27,-12,8,-8)
    return W
def drawings():
    W=4.16; niche(W,SKY)
    b=slab(1.72,1.34,.07,.1,mat('#23234f',.25,coat=.8),.025,8); q=pic(1.6,1.2,'art-skater.jpg',.04,emit=.5); q.location=(0,-.0365,0); at(grp([b,q]),-.92,.72,.74,-15,0,8)
    at(box(1.1,.34,.07,mat(WOOD,.5,coat=.2),.02),-.94,.55,.04,0,0,8)
    c=cyl(.042,1.0,mat(WHITE,.3,coat=.6),.012); t=cyl(.042,.13,mat('#d9d9e2',.3),.002,r2=.008); t.location=(0,0,-.56); bn=cyl(.0425,.04,mat(ROSE,.3),.002); bn.location=(0,0,.4); at(grp([c,t,bn]),.18,.28,.062,90,0,66)
    # skateboard, deck along X, curved nose and tail, as in the drawing
    n=60; L=1.72; wd=.44; bm=bmesh.new(); rows=[]
    for i in range(n+1):
        u=i/n*2-1; x=u*L/2; k=abs(u); lift=0 if k<.62 else ((k-.62)/.38)**1.7*.2; w=wd/2*(1 if k<.72 else math.sqrt(max(0,1-((k-.72)/.28)**2))*1); w=max(w,.05)
        rows.append([bm.verts.new((x,-w+2*w*j/10,lift+.03*((j/5-1)**2))) for j in range(11)])
    for a,c2 in zip(rows,rows[1:]):
        for j in range(10): bm.faces.new((a[j],a[j+1],c2[j+1],c2[j]))
    
    for f in bm.faces:
        f.normal_update()
        if f.normal.z<0: f.normal_flip()
    me=bpy.data.meshes.new('deck'); bm.to_mesh(me); dk=add(me,mat(NAVY,.55,coat=.1,bump=.2),0); me.materials.append(mat(WOOD,.35,coat=.5)); z=dk.modifiers.new('s','SOLIDIFY'); z.thickness=.045; z.offset=-1; z.material_offset=1; z.material_offset_rim=1; dk.modifiers.move(1,0)
    parts=[dk]
    for sx in (-1,1):
        tr=box(.16,.2,.08,mat('#d5d9e2',.2,1),.02); tr.location=(sx*.48,0,-.09); ax=cyl(.022,.42,mat('#d5d9e2',.2,1),.003); ax.rotation_euler=(math.radians(90),0,0); ax.location=(sx*.48,0,-.15); parts+=[tr,ax]
        for sy in (-1,1): w=cyl(.085,.09,mat(SUN,.3,coat=.6),.025,seg=6); w.rotation_euler=(math.radians(90),0,0); w.location=(sx*.48,sy*.2,-.15); parts.append(w)
    at(grp(parts),1.0,.6,.98,38,-22,4)
    return W
def novel():
    W=2.0; niche(W,MINT); random.seed(5)
    cv=slab(.9,1.3,.03,.02,mat(NAVY,.4,coat=.4),.006); cv.location=(0,-.09,0); bk=slab(.9,1.3,.03,.02,mat(NAVY,.4,coat=.4),.006); bk.location=(0,.09,0); sp=box(.03,.2,1.3,mat(NAVY,.4,coat=.4),.01); sp.location=(-.44,0,0); pg=box(.85,.15,1.24,mat('#f7f1e2',.9,coat=0),.004); pg.location=(.005,0,0); q=pic(.88,1.276,'book.png',rough=.4); q.location=(.005,-.1058,0)
    at(grp([cv,bk,sp,pg,q]),-.24,.7,.68,-6,0,16)
    v=ball(.17,mat(WHITE,.25,coat=.8),1,1,.92); v.location=(.58,.38,.155); nk=cyl(.06,.14,mat(WHITE,.25,coat=.8),.015); nk.location=(.58,.38,.34)
    top=Vector((.64,.34,1.22)); tube([(.58,.38,.2),(.585,.38,.7),tuple(top)],.014,mat('#4f9a62',.5)); at(ball(.045,mat('#8a7a4f',.7)),*top)
    me=bpy.data.meshes.new('fluff'); V=[];E=[]; cu=bpy.data.curves.new('f','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0022; cu.bevel_resolution=1; cu.materials.append(mat('#ffffff',.6,coat=0))
    def seg(a,b): s=cu.splines.new('POLY'); s.points.add(1); s.points[0].co=(*a,1); s.points[1].co=(*b,1)
    N=170
    def seed(o,d,L):
        e=o+d*L; seg(o,e); u=d.orthogonal().normalized(); w=d.cross(u)
        for k in range(9): a=2*math.pi*k/9; seg(e,e+(d*.55+(u*math.cos(a)+w*math.sin(a))).normalized()*.065)
    for i in range(N):
        y=1-2*(i+.5)/N; r=math.sqrt(1-y*y); a=i*2.39996; d=Vector((r*math.cos(a),r*math.sin(a),y)); seed(top+d*.045,d,.19)
    for p,d in (((.14,.12,1.62),(.3,0,1)),((-.18,.2,1.78),(-.3,.1,1)),((.3,.05,1.42),(.5,-.1,1))): seed(Vector(p),Vector(d).normalized(),.15)
    o=bpy.data.objects.new('f',cu); S.collection.objects.link(o)
    return W
def manga():
    W=2.0; niche(W,NAVY); random.seed(11); x=-.78; cs=[ROSE,WHITE,SKY,SUN,MINT,ROSE,WHITE,SKY]; hs=[1.2,1.2,1.2,1.34,1.06,1.06,1.06]; ws=[.15,.15,.15,.22,.13,.13,.17]
    for i in range(7):
        c=cs[i] if i>2 else ROSE; w=ws[i]; h=hs[i]; b=box(w,.78,h,mat(c,.4,coat=.35),.014); b.location=(x+w/2,.62,h/2+.005)
        y=.62-.39-.002; im=mat(NAVY if c!=NAVY else WHITE,.4)
        if i<3:
            s=slab(w*.62,.34,.004,.01,mat(WHITE,.5),.001); s.location=(x+w/2,y,.78); d=cyl(w*.3,.006,mat([SUN,MINT,SKY][i],.4),.001); at(d,x+w/2,y-.004,.24,90)
        elif i==3: s=slab(w*.5,.8,.004,.05,im,.001); s.location=(x+w/2,y,.76); d=cyl(.05,.006,mat(WHITE),.001); at(d,x+w/2,y,.18,90)
        else: s=slab(w*.55,.5,.004,.02,im,.001); s.location=(x+w/2,y,.62)
        x+=w+.006
    b=box(.16,.78,1.16,mat(MINT,.4,coat=.35),.014); s=slab(.09,.5,.004,.02,mat(WHITE),.001); s.location=(0,-.392,.1); at(grp([b,s]),x+.235,.62,.61,0,15.5,0)
    # four-point star from her SP mark
    P=[]; r=.3; 
    for q in range(4):
        for k in range(12): t=math.pi/2*k/12; cx,cz=[(1,1),(-1,1),(-1,-1),(1,-1)][q]; a0=[1.5*math.pi,0,.5*math.pi,math.pi][q]; a=a0-t; P.append((r*(cx+math.cos(a)),r*(cz+math.sin(a))))
    st=extr(P,.12,mat(SUN,.2,coat=.9),.02); at(st,.56,.2,.37,-8,8,-12)
    return W
ALL=dict(forms=forms,shield=shield,assets=assets,webcam=webcam,pay=pay,idcard=idcard,phone=phone,drawings=drawings,novel=novel,manga=manga)
if __name__=='__main__':
    names,px,spp,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    for n in (ALL if names=='all' else names.split(',')):
        reset(); W=ALL[n](); cam=setup(W,px,spp)
        if len(sys.argv)>5: S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[5])
        if mode=='still': aim(cam,W,0); S.render.filepath=os.path.abspath(OUT)+'/'+n; bpy.ops.render.render(write_still=True)
        else:
            K=int(mode)
            for i in range(K):
                f=os.path.abspath(OUT)+'/'+f'{n}_{i:02d}.png'
                if os.path.exists(f): continue
                aim(cam,W,(i/(K-1)*2-1)*1.3); S.render.filepath=f; bpy.ops.render.render(write_still=True)
        print('done',n,flush=True)
