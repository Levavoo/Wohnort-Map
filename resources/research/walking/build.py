"""Build the offline pilot from an OSM /api/0.6/map XML extract (bbox in XML)."""
import heapq
import json
import math
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ALLOWED = set("footway pedestrian path steps living_street residential unclassified service tertiary secondary primary track".split())
SCHOOLS = {"298829141": "Ludwig-Uhland-Schule", "968529207": "Wilhelm-Leuschner-Schule"}
CAMPUSES = {"484924791", "515358420", "32646895"}
BLOCKED = {"private", "no", "customers", "permit", "destination"}
root = ET.parse(sys.argv[1]).getroot()
bounds = root.find("bounds").attrib
south, west, north, east = [float(bounds[k]) for k in ("minlat", "minlon", "maxlat", "maxlon")]
scale = 111320 * math.cos(math.radians((south + north) / 2))
coords, tags, ways = {}, {}, {}
for el in root:
    key = el.get("id")
    if el.tag == "node":
        lat, lon = float(el.get("lat")), float(el.get("lon"))
        if south <= lat <= north and west <= lon <= east:
            coords[key] = (round((lon-west)*scale,1), round((north-lat)*111320,1))
            tags[key] = {t.get("k"):t.get("v") for t in el.findall("tag")}
    elif el.tag == "way":
        ways[key] = ([n.get("ref") for n in el.findall("nd")], {t.get("k"):t.get("v") for t in el.findall("tag")})

def accessible(t):
    return t.get("foot", t.get("access")) not in BLOCKED and t.get("barrier") not in {"wall","fence","block"}

graph = defaultdict(dict)
for nodes, t in ways.values():
    if t.get("highway") not in ALLOWED or not accessible(t) or t.get("area") == "yes" or t.get("sidewalk") == "separate":
        continue
    for a,b in zip(nodes,nodes[1:]):
        if a in coords and b in coords and accessible(tags[a]) and accessible(tags[b]):
            graph[a][b] = graph[b][a] = math.dist(coords[a], coords[b])
ids = list(graph)
index = {n:i for i,n in enumerate(ids)}
targets = defaultdict(list)
for key,(nodes,t) in ways.items():
    if key in SCHOOLS or key in CAMPUSES:
        for n in set(nodes).intersection(graph):
            targets["school" if key in SCHOOLS else "campus"].append((n,t["name"],0))
# Public pedestrian paths that enter a mapped primary-school site.
    if key in SCHOOLS and all(n in coords for n in nodes):
        polygon = [coords[n] for n in nodes]
        def inside(point):
            x,y = point
            return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
                       for a,b in zip(polygon,polygon[1:])) % 2
        for line,road in ways.values():
            if road.get("highway") not in {"footway","pedestrian","path","steps"}:
                continue
            for a,b in zip(line,line[1:]):
                if a in graph and b in graph[a] and inside(coords[a]) != inside(coords[b]):
                    targets["school"].append((a if inside(coords[a]) else b,t["name"],0))
for n,t in tags.items():
    if t.get("highway") == "bus_stop" and t.get("name"):
        near = n if n in graph else min(ids,key=lambda i:math.dist(coords[n],coords[i]))
        gap = math.dist(coords[n],coords[near])
        if gap <= 15:
            targets["stop"].append((near,t["name"],gap))
labels = sorted({name for group in targets.values() for _,name,_ in group})
def routes(kind):
    queue = [(gap,n,name,-1) for n,name,gap in targets[kind]]
    heapq.heapify(queue)
    result = {}
    while queue:
        distance,n,name,parent = heapq.heappop(queue)
        if n in result:
            continue
        result[n] = [round(distance),labels.index(name),parent]
        for other,length in graph[n].items():
            if other not in result:
                heapq.heappush(queue,(distance+length,other,name,index[n]))
    return [result.get(n) for n in ids]
data = dict(size=[round((east-west)*scale),round((north-south)*111320)],names=labels,
            nodes=[coords[n] for n in ids],edges=[[index[n],index[m]] for n in ids for m in graph[n] if index[n]<index[m]],
            routes={k:routes(k) for k in ("school","stop","campus")})
print({k:len(v) for k,v in targets.items()},labels)
Path(sys.argv[2]).write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n")
