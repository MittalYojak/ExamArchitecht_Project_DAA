from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

def build(s):
    g={e.id:Counter() for e in s.subjects}
    by=defaultdict(list)
    for r in s.registrations:by[r.student].append(r.subject)
    for exams in by.values():
        for e,f in combinations(exams,2):g[e][f]+=1;g[f][e]+=1
    return g

def coloring(g,method):
    colors={}
    degree_order=sorted(g,key=lambda e:(-len(g[e]),e))
    if method=='welsh_powell':
        c=0
        while len(colors)<len(g):
            group=set()
            for e in degree_order:
                if e not in colors and group.isdisjoint(g[e]):colors[e]=c;group.add(e)
            c+=1
    else:
        if method not in ('greedy','dsatur'):raise ValueError('Unknown coloring method.')
        remaining=set(g);used={e:set() for e in g};order=iter(g)
        while remaining:
            e=next(order) if method=='greedy' else min(remaining,key=lambda x:(-len(used[x]),-len(g[x]),x))
            c=0
            while c in used[e]:c+=1
            colors[e]=c;remaining.remove(e)
            for n in g[e]:used[n].add(c)
    return colors
def describe(g):
    edges=[(a,b,w) for a in g for b,w in g[a].items() if a<b]
    remaining=set(g);components=[]
    while remaining:
        stack=[remaining.pop()];group=[]
        while stack:
            a=stack.pop();group.append(a)
            for b in g[a]:
                if b in remaining:remaining.remove(b);stack.append(b)
        components.append(sorted(group))
    ranking=sorted(g,key=lambda x:(-len(g[x]),x))
    clique=[]
    for x in ranking:
        if all(n in g[x] for n in clique):clique.append(x)
    return dict(edges=sorted(edges,key=lambda pair:-pair[2]),vertices=list(g),density=2*len(edges)/max(1,len(g)*(len(g)-1)),components=components,ranking=ranking,clique=clique)
