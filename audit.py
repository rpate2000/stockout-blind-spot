"""Deterministic store-SKU-day generator and offline benchmark (NumPy)."""
import json, csv, argparse
from pathlib import Path
import numpy as np
SEED=16126
S,K,D=240,160,168
REGIONS=['North','Coastal','Central','Metro']
FAMILIES=['Staples','Personal care','Household','Drinks']
METHODS=['Mean','Weekday']
SEVERITY=['Light (75%+ served)','Medium (40–75%)','Heavy (<40%)']
def run(out):
    rng=np.random.default_rng(SEED)
    stores=rng.uniform(.65,1.5,(S,1,1))
    sku=rng.integers(4,39,(1,K,1))
    days=np.arange(D)[None,None,:]
    peak=(days % 7 >=5)*.36+1
    trend=1+days*.0009
    promo=rng.random((S,K,D),dtype=np.float32)<.08
    latent=rng.poisson(stores*sku*peak*trend*(1+promo*.39)).astype(np.int16)
    disruption=rng.random(latent.shape,dtype=np.float32)
    supply=rng.poisson(stores*sku*2.2,size=latent.shape).astype(np.int16)
    supply=np.where(disruption<.19,np.floor(supply*(.13+disruption*3.9)),supply).astype(np.int16)
    sales=np.minimum(latent,supply)
    assert latent.size==6_451_200 and np.all(sales<=supply) and np.all(sales<=latent)
    known=sales[:,:,:42]
    # A liquidity cap exactly met is ambiguous and therefore excluded from training.
    clean=known<supply[:,:,:42]
    pool=np.ma.array(known,mask=~clean)
    mean=np.rint(pool.mean(axis=2).filled(0)).astype(np.int16)
    sd=np.maximum(2,pool.std(axis=2,ddof=1).filled(2))
    weekday=np.stack([np.rint(pool[:,:,i::7].mean(axis=2).filled(mean)).astype(np.int16) for i in range(7)],axis=2)
    ltd=latent[:,:,42:]; seen=sales[:,:,42:]; avail=supply[:,:,42:]
    capped=(seen==avail)&(avail>=0)
    model=np.stack([np.broadcast_to(mean[:,:,None],seen.shape),weekday[:,:,np.arange(42,D)%7]])
    pred=np.maximum(seen[None,...],model)
    # Estimate lost units for at-cap rows; ground truth is available only in simulation.
    assert np.any(capped & (seen==ltd)), 'Exact sell-through must be represented'
    bands=np.where(seen>=.75*np.maximum(1,model[0]),0,np.where(seen>=.4*np.maximum(1,model[0]),1,2))
    grid=[]
    for r in range(4):
      for c in range(4):
        sl=(slice(r*60,(r+1)*60),slice(c*40,(c+1)*40))
        for t in range(D-42):
          ix=(*sl,t)
          for b in range(3):
            m=capped[ix]&(bands[ix]==b)
            ob=seen[ix][m]; truth=ltd[ix][m]; spread=sd[sl][m]
            vals=[]
            for j in range(2):
              est=pred[j][ix][m]; err=est-truth
              vals.append([int(est.sum()),int(abs(err).sum()),int(err.sum()),*[int(((truth>=np.maximum(ob,np.floor(est-z*spread)))&(truth<=np.ceil(est+z*spread))).sum()) for z in (1.28,1.96)],*[int(np.maximum(ob,np.floor(est-z*spread)).sum()) for z in (1.28,1.96)],*[int(np.ceil(est+z*spread).sum()) for z in (1.28,1.96)]])
            grid.append([r,c,t+43,b,int(m.sum()),int(ob.sum()),int(truth.sum()),int(((truth-ob)==0).sum()),vals])
    x={'facts':latent.size,'seed':SEED,'regions':REGIONS,'families':FAMILIES,'severity':SEVERITY,'methods':METHODS,'rows':grid}
    assert len(grid)==6048
    assert sum(x[4] for x in grid)==int(capped.sum())
    assert sum(x[5] for x in grid)==int(seen[capped].sum())
    true=int(ltd[capped].sum()); actual=int((ltd[capped]-seen[capped]).sum())
    assert sum(x[6] for x in grid)==true
    for j in range(2):
      assert sum(x[8][j][1] for x in grid)==int(abs(pred[j][capped]-ltd[capped]).sum())
      assert all(x[8][j][3]<=x[8][j][4]<=x[4] and x[8][j][5]<=x[8][j][0]<=x[8][j][8] for x in grid)
    out.write_text('const DATA='+json.dumps(x,separators=(',',':'))+';\n')
    print(f'{latent.size:,} unique store-SKU-days; {int(capped.sum()):,} held-out at-cap facts; {actual:,} simulated missed units; signed checks and two model MAEs verified')
    for j,name in enumerate(METHODS):
      n=int(capped.sum()); print(name, 'MAE',sum(x[8][j][1] for x in grid)/n,'coverage',*[sum(x[8][j][k] for x in grid)/n for k in (3,4)])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=Path('data.js'));run(ap.parse_args().out)
