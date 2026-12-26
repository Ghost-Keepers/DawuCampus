"""Shared survey controls for the riverside frontage. All output coordinates are model metres."""
from math import cos,sin,pi,hypot
from shapely import Polygon,LineString,Point,union_all
from network9 import world,offset,smooth
def door(x,z):return world(*offset((295.22,808.28),pi/2+.18,x,z))
def wing(ctrl):
    result=[]
    for i in range(41):
        t=i/40;k=1-t
        result.append(door(*(sum(p[j]*coef for p,coef in zip(ctrl,[k**3,3*k*k*t,3*k*t*t,t**3])) for j in (0,1))))
    return result
north=wing([(-15,0),(-30,0),(-41.8,6.5),(-43,31.5)])
south=wing([(15,0),(42,0),(53,27),(47,61)])
N,S=north[-1],south[-1]
# The riverside road shares its inner edge with the ironwork and the forecourt mouth.
A=smooth([world(*p) for p in [(104,1103),(105,1075),(112,1047),(116,1019),(130,939),(152,917)]]+[S],10)
B=smooth([N]+[world(*p) for p in [(334,625),(442,498),(590,321)]],14)
inner=LineString(A+B)
roadwidth=9.6
outer=inner.offset_curve(-roadwidth,join_style='mitre')
strip=Polygon(list(inner.coords)+list(outer.coords)[::-1])
opening=LineString([N,S])
fore=Polygon(north[::-1]+south)
# Interior paving is keyed to the red sculpture and central parterre axis.
# Local coordinates are across the gate and inward from it. Each approach
# meets a straight section of the plaza boundary, clear of both corner arcs.
ledge=34.5
left,right=-39.35,38.6
def local(x,d):return door(x,-d)
def shoulder(sign,neck,side):
    radius=3.65
    points=[(neck,0)]
    for k in range(17):
        t=k*pi/32
        points.append((neck+radius*(1-cos(t)),ledge-radius+radius*sin(t)))
    for k in range(11):
        t=k*pi/20
        points.append((side-.95+.95*sin(t),ledge+.95*(1-cos(t))))
    return [local(sign*x,d) for x,d in points+[(side,121.4)]]
rear=Polygon([local(-15,0)]+shoulder(-1,23.5,-left)+shoulder(1,24,right)[::-1]+[local(15,0)])
# Each tuple maps distance from the lip and transverse displacement to world space.
entries=[
 (lambda u,v: local(left-u,40.0+v),4.6,'drive'),
 (lambda u,v: local(right+u,40.0+v),3.5,'drive'),
 (lambda u,v: local(-32.8+v,ledge-u),3.7,'walk'),
 (lambda u,v: local(33.25+v,ledge-u),4.4,'drive')]
def mouths():
    for station,width,kind in entries:
        r=1.45 if kind=='drive' else 1.25
        # A quarter circle flares each kerb out to meet the granite tangentially.
        half=[(r+.65,width/2-.035)]
        for i in range(19):
            t=i*pi/36
            half.append((r*(1-sin(t)),width/2+r*(1-cos(t))))
        half.append((-.9,width/2+r))
        yield kind,Polygon([station(u,v) for u,v in half]+[station(u,-v) for u,v in half[::-1]])
# Include a narrow plinth behind the masonry so grass never pokes through the base.
plaza=union_all([fore,rear,LineString(north[::-1]+south).buffer(.64,cap_style='flat')]).difference(strip)
# Ensure that near-coincident coordinates at the two ends are shared exactly.
def parcel(bounds):
    rest=[world(*q) for q in bounds[1:bounds.index((104,1103))]]
    perimeter=B+rest+A
    land=Polygon(perimeter)
    site=Polygon([B[-1]]+rest+[A[0]]+list(outer.coords))
    assert land.is_valid and site.is_valid and strip.is_valid
    iron=LineString(perimeter)
    fence=LineString(perimeter+south[::-1][1:]+[door(9,0)])
    fence=LineString([door(-9,0)]+north+list(fence.coords)[1:])
    assert fence.is_simple
    assert iron.intersection(opening).length<.001
    assert abs(site.area-strip.area-land.area)<.01
    assert fore.intersection(strip).area<1e-6
    return site,land,iron

