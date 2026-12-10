"""Independent saved-artifact audit and compact tables for Jimmy r19."""
import argparse
import csv
import hashlib
import json
from decimal import Decimal, localcontext
from pathlib import Path
import numpy as np
import pandas as pd
from src.agent2.data import digest


def read(p):return json.loads(p.read_text(encoding='utf-8'))


def audit(root):
    checks={}; tables=[]; effects=[]; gates=[]
    states=read(root/'training/end_states.json')
    for stage in ('training','validation','test'):
        folder=root/stage
        inventory=read(folder/'integrity.json')
        assert all(digest(folder/k)==v for k,v in inventory.items())
        audit_states={}
        for item in read(root/'training/fit_history.json'):
            fitted={k:v for k,v in item.items() if k not in ('source','model')}
            key=hashlib.sha256(json.dumps(fitted,sort_keys=True).encode()).hexdigest()
            audit_states[key]=fitted
        for fitted in states.values():
            key=hashlib.sha256(json.dumps(fitted,sort_keys=True).encode()).hexdigest()
            audit_states[key]=fitted
        with (folder/'predictions_native_eligibility.csv').open(newline='') as handle:
            rows=list(csv.DictReader(handle))
        errors={}
        with localcontext() as ctx:
            ctx.prec=50
            D=Decimal
            for r in rows:
                fitted=audit_states[r['state_sha256']]
                if stage!='training':assert fitted==states[r['source']+'/'+r['model']]
                assert pd.Timestamp(fitted['latest_label'])<=pd.Timestamp(r['origin'])
                s=fitted['state']; x=json.loads(r['x'])
                ret=D(str(s['intercept']))+sum((D(str(v))-D(str(m)))/D(str(z))*D(str(c)) for v,m,z,c in zip(x,s['mean'],s['scale'],s['coefficients']))
                shrink=D('.5') if r['model'].endswith('shrink50') else D(1)
                price=D(r['base'])*(1+shrink*ret)
                assert abs(price-D(r['predicted']))<D('0.00000001')
                err=100*abs(D(r['predicted'])-D(r['actual']))/D(r['actual'])
                errors.setdefault((r['source'],r['model']),[]).append(err)
        result=read(folder/'results.json')
        for (source,model),values in errors.items():
            assert abs(float(sum(values)/len(values))-result['native_eligibility_metrics'][source+'/'+model]['mape'])<1e-10
        df=pd.read_csv(folder/'predictions_matched.csv')
        assert all(g.origin.nunique()==result['matched_origins'] for _,g in df.groupby(['source','model']))
        for model in df.model.unique():
            m=result['metrics_native_targets']['minute_session_last/'+model]
            o=result['metrics_native_targets']['yahoo_matched/'+model]
            sensitivity=result['metrics_native_targets']['minute_preclose/'+model]
            common=result['metrics_common_yahoo_target']['minute_session_last/'+model]
            tables.append(dict(stage=stage,model=model,n=m['n'],minute_mape=m['mape'],yahoo_mape=o['mape'],
                minute_max=m['worst_ape'],yahoo_max=o['worst_ape'],minute_rmse=m['rmse'],yahoo_rmse=o['rmse'],
                minute_p95=m['p95_ape'],minute_tail=m['worst_decile'],minute_marks=m['mean_capped_marks'],
                common_yahoo_target_mape=common['mape'],preclose_mape=sensitivity['mape']))
            a=df[(df.source=='minute_session_last')&(df.model==model)].set_index('origin')
            b=df[(df.source=='yahoo_matched')&(df.model==model)].set_index('origin')
            assert a.index.equals(b.index)
            effects.append(dict(stage=stage,model=model,input_effect_mape_pp=common['mape']-o['mape'],
                target_effect_mape_pp=m['mape']-common['mape'],mean_abs_forecast_difference_points=float(abs(a.predicted-b.predicted).mean())))
            base=result['metrics_native_targets']['minute_session_last/no_change']
            gates.append(dict(stage=stage,model=model,lower_mape=m['mape']<base['mape'],no_worse_max=m['worst_ape']<=base['worst_ape']))
        aliases={}
        for source in df.source.unique():
            pivot=df[df.source==source].pivot(index='origin',columns='model',values='predicted')
            for a,b in [('ridge','ridge_rolling156'),('ridge','ridge_uniform2y'),('ols','ols_rolling156')]:
                assert np.allclose(pivot[a],pivot[b],rtol=0,atol=1e-8)
                aliases[source+'/'+b]=a
        checks[stage]=dict(independent_decimal_forecasts=len(rows),mape_recomputed=True,inventory_verified=True,
            unchanged_training_states=stage!='training',aliases=aliases,failures=result['failures'])
    for filename,values in [('comparison.csv',tables),('source_effects.csv',effects),('descriptive_gates.csv',gates)]:
        pd.DataFrame(values).to_csv(root/filename,index=False,mode='x')
    with (root/'independent_audit.json').open('x') as f:json.dump(checks,f,indent=2)
    print(pd.DataFrame(tables).to_string(index=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);audit(p.parse_args().root)
