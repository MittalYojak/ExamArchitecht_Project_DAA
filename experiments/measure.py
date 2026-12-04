"""Run as python -m experiments.measure. Rebuild audited, reproducible measurements."""
import csv,json,platform,statistics,time,tracemalloc
from pathlib import Path
from backend.samples import sample,SIZES
from backend.graph import build,coloring
from backend.scheduling import generate
from backend.audit import audit

OUT=Path(__file__).resolve().parent
def measure(full=True):
    rows=[]
    for size in SIZES:
        s=sample(size);g=build(s)
        density=sum(len(v) for v in g.values())/max(1,len(g)*(len(g)-1))
        for mode in ['greedy','welsh_powell','dsatur']+(['calendar-greedy','calendar-dsatur','hybrid'] if full and size in ('micro','small') else []):
            elapsed=[];peaks=[];scores=[];outcomes=[]
            for _ in range(3):
                tracemalloc.start();start=time.perf_counter()
                if mode in ('hybrid','calendar-greedy','calendar-dsatur'):
                    r=generate(s,1,method=mode.removeprefix('calendar-'))
                    sol=r['solution'];status=r['status'];nodes=r['nodes']
                    slots=len(set(sol['slots'].values())) if sol else None
                    violations=len(audit(s,sol)) if sol else None
                    if sol:scores.append(r['metrics']['score'])
                else:
                    c=coloring(g,mode);slots=len(set(c.values()));status='COLORED';nodes=None
                    violations=sum(c[e]==c[f] for e in g for f in g[e])//2
                elapsed.append((time.perf_counter()-start)*1000);peaks.append(tracemalloc.get_traced_memory()[1]/1024);tracemalloc.stop()
                assert violations in (None,0)
                outcomes.append(status)
            rows.append(dict(size=size,method=mode,students=len(s.students),exams=len(g),density=round(density,5),status=status,
                    slots=slots,median_ms=round(statistics.median(elapsed),3),range_ms=round(max(elapsed)-min(elapsed),3),
                    peak_kib=round(max(peaks),1),score=round(statistics.median(scores),5) if scores else None,
                    nodes=nodes,violations=violations,repeats=3,outcomes=outcomes))
    return rows
def charts(rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(10,6),constrained_layout=True)
    for m in ['greedy','welsh_powell','dsatur']:
        data=[r for r in rows if r['method']==m]
        for ax,key in [(axes[0,0],'median_ms'),(axes[0,1],'slots')]:
            ax.plot([r['exams'] for r in data],[r[key] for r in data],marker='o',label=m)
    axes[0,0].set(yscale='log',xscale='log',title='Colouring runtime',xlabel='Subjects',ylabel='Median milliseconds')
    axes[0,1].set(title='Colour count',xlabel='Subjects',ylabel='Slots');axes[0,1].legend(fontsize=8)
    base=[r for r in rows if r['method']=='greedy']
    axes[1,0].plot([r['exams'] for r in base],[r['density'] for r in base],marker='o',color='#3b7966')
    axes[1,0].set(title='Conflict density',xlabel='Subjects',ylabel='Fraction of possible edges')
    solved=[r for r in rows if r['score'] is not None]
    ax=axes[1,1];ax.barh([r['size']+' / '+r['method'] for r in solved],[r['score'] for r in solved],color='#3b7966')
    ax.set(title='Audited constrained schedules',xlabel='Median normalized penalty')
    fig.savefig(OUT/'measurements.png',dpi=115);plt.close(fig)
if __name__=='__main__':
    rows=measure();(OUT/'results.json').write_text(json.dumps(rows,indent=2))
    with (OUT/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    (OUT/'environment.txt').write_text(f'{platform.platform()}\nPython {platform.python_version()}\nSeed 42; repeated 3 times; tracemalloc enabled.\n')
    charts(rows);print(len(rows),'benchmark comparisons')
