"""Campus plan. Points are in annotated-map pixels, offsets/widths in model metres."""
from math import cos,sin,hypot
import shapely as sh
from shapely import Polygon,LineString,Point
M=.51/.82
def world(u,v):return ((u-491.2)*M,(v-659.86)*M)
def offset(center,ang,x,z):
    u,v=center
    return (u+(x*cos(ang)-z*sin(ang))/M,v+(z*cos(ang)+x*sin(ang))/M)
def admin(z):return offset((455.12,724.64),.18,0,z)
def dining(x):return offset((565,1027),2.128,x,32.67)
def field(x,z):return offset((780.66,643.46),.535,x,z)
# Control points read on the 1072 x 1137 aerial. The west edge runs alongside the lab.
court_origin=(725,373)
court_angle=.21
def court(x,z):return offset(court_origin,court_angle,x,z)
def spur(x,z=0):return offset((655.2,620.5),.18,x,z)
def at(p):return Point(world(*p))
sw=(628,706)
gate=(671,693)
ne=(836.75,393.125)
def on_road(v):return (sw[0]+(ne[0]-sw[0])*(sw[1]-v)/(sw[1]-ne[1]),v)
turn=on_road(538.8)
axis=LineString([world(*p) for p in [sw,ne]])
# Four edges of the actual paving, not an enclosing rectangle.
depth=89.
def width(z):return 57.2-33.6*z/depth
court_edge=[(0,0),(width(0),0),(width(depth),depth),(0,depth)]
courts=[(8.2+14.7*j,2.5+29*i,13.4,26.) for i,n in enumerate([3,2,1]) for j in range(n)]
half=(22.9,60.5,12.1,13.)
tables=[(21.55,76.6),(20.37,80.55),(19.22,84.5)]
court_pad=Polygon([world(*court(*p)) for p in court_edge])
stadium=LineString([world(*field(0,z)) for z in (-42.2,42.2)]).buffer(48,quad_segs=64)

def smooth(pts,r):
    # Short quadratic fillets tangent to the original chords. Endpoints stay fixed.
    out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        dx,dy=a[0]-b[0],a[1]-b[1]
        ex,ey=c[0]-b[0],c[1]-b[1]
        l,k=hypot(dx,dy),hypot(ex,ey)
        cut=min(r,l*.46,k*.46)
        if not cut:
            out.append(b)
            continue
        for i in range(11):
            t=i/10
            out.append((b[0]+cut*((1-t)**2*dx/l+t*t*ex/k),b[1]+cut*((1-t)**2*dy/l+t*t*ey/k)))
    return out+[pts[-1]]

def merge(areas,r):
    # Close concave corners only after all branches meet, including T-junctions.
    return sh.union_all(areas).buffer(r,quad_segs=12).buffer(-r,quad_segs=12).simplify(.009)
def make(outline):
    groups={k:[] for k in ('drive','walk','garden')}
    def add(pts,w,kind='drive',radius=5):
        path=LineString(smooth([world(*q) for q in pts],radius))
        groups[kind].append(path.buffer(w/2,quad_segs=12))
    from frontage9 import entries,mouths,plaza
    def inlet(index,u):
        x,z=entries[index][0](u,0)
        return x/M+491.2,z/M+659.86
    # Connectors meet at common centre points, not at mismatched pavement ends.
    add([(173,960),(307,984),(444,1007),dining(43)],5.4)
    add([(200,885),(243,887),(295,860),inlet(3,17),inlet(3,6),inlet(3,-5),(420,877),(466,887)],4.4)
    add([(360,786),(437,796),(480,796),(547,786),sw],5.4, radius=10)
    add([(395,653),(442,666),admin(-33),(530,686),sw],5.6)
    add([admin(-33),admin(-9)],5.2)
    add([(478,488),(499,494),(526,495),(603,511),(674,525),turn],4.6)
    add([(590,334),(708.8,356.7),(813,379.5),(846,395),(920,445)],4.5)
    add([(708.8,356.7),(674,525)],4.6)
    add([(358,829),(360,805),inlet(0,-10),inlet(0,7),inlet(0,14),(393,675),(395,653)],4.6)
    add([(442,666),(459,581),(478,488),(552,405),(590,334)],4.8)
    # Single straight centreline from the SW entrance junction to the north road.
    add([sw,ne],5.6)
    add([sw,gate],6.4)
    # One through route flush with the toes of all three flights of dining steps.
    add([dining(43),dining(-43),(562,851),(610,739),sw],5.87,radius=8)
    add([(367,994),(361,1032),(350,1081),(346,1099)],3.3)
    add([(242,973),(238,1010),(237,1041),(227,1106)],3.2)
    add([(119,1069),(231,1073)],3.3)
    add([(173,960),(185,905),(200,885)],6.7)

    add([(201,965),(223.6,886.1)],4.2)
    add([(325,987),inlet(1,12),inlet(1,5),inlet(1,-9)],3.5)
    add([spur(-20),spur(17)],9.8)
    add([(323,747),(314,763),inlet(2,17),inlet(2,6),inlet(2,-6)],3.7,'walk')
    add([(353,729),(370,733)],3.3,'walk')
    add([(654,484),(682,490)],3.6,'walk')
    add([(544,433),(689,459)],3.2,'walk')
    add([(146,1007),(217,1015),(238,1022),(264,1029),(348,1050),(475,1067),dining(43)],3.1,'walk')
    for i in [1,2]:
        add([(444+i*11.6,650-i*57),(601+i*14,684-i*57)],3.3,'walk')
    for pts,w in [([(360,672),(368,660),(374,653),(394,655)],2.41),
            ([(378,632),(372,638),(374,653)],2.08),
            ([(435,547),(436,539),(454,532),(469,532)],2.12),
            ([(352,690),(346,700),(331,710)],2.31),
            ([(363,684),(374,689),(388,690)],2.24),
            ([(347,678),(336,673),(328,684),(321,701),(318,713)],1.65)]:
        add(pts,w,'garden',2)
    for kind,flare in mouths():groups[kind].append(flare)
    # Stop garden paths at the first step, outside the covered walk.
    gallery=Polygon([world(*offset((418,639.5),.18,x,z)) for x,z in
                     [(-26.22,-3.15),(-3.15,-3.15),(-3.15,-58.53),(3.15,-58.53),(3.15,3.15),(-26.22,3.15)]])
    campus=Polygon(outline).buffer(-.42).difference(gallery)
    drive=merge(groups['drive'],1.95).intersection(campus)
    walk=merge(groups['walk'],.85)
    garden=merge(groups['garden'],.56)
    paving=merge([drive,walk,garden],.69).intersection(campus)
    rim=sh.union_all([drive.buffer(.49),walk.buffer(.26),garden.buffer(.15)])
    outer=merge([rim,paving],.85).intersection(campus)
    outer=outer.union(paving)
    # Partition one polygon at the walkway mouths. No duplicate triangles below crossings.
    drive=paving.difference(sh.union_all([walk,garden]).buffer(.85).difference(drive))
    apron=outer.difference(paving)
    foot=paving.difference(drive)
    park=foot.intersection(garden.buffer(.73))
    surfaces=[drive,foot.difference(park),park,apron]
    assert all(s.is_valid for s in surfaces)
    assert abs(sum(s.area for s in surfaces)-outer.area)<.001
    assert drive.covers(axis.buffer(2.76,cap_style='flat'))
    for x,z,w,d in courts+[half]:
        assert court_pad.contains(Polygon([world(*court(x+dx,z+dz)) for dx,dz in
                                            [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]]))
    assert drive.geom_type=='Polygon' and outer.distance(court_pad)>1.
    assert outer.distance(stadium.difference(at(gate).buffer(9)))>1.
    assert drive.covers(LineString([world(*q) for q in (sw,gate)]))
    assert drive.covers(LineString([world(*admin(z)) for z in (-33,-9)]))
    print('Court clearance incl. kerb %.3f m; track to court %.3f m'%(outer.distance(court_pad),stadium.distance(court_pad)))
    surfaces=[s.difference(plaza) for s in surfaces]
    outer=outer.difference(plaza)
    assert abs(sum(s.area for s in surfaces)-outer.area)<.001
    return surfaces,outer
