from pathlib import Path
import csv, json, statistics as st, math, random, collections, hashlib, sys
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
rows=list(csv.DictReader((ROOT/'testing/measured/latency_readability.csv').open()))
def stats(v):
    q=st.quantiles(v,n=4,method='inclusive')
    return dict(n=len(v),mean=st.mean(v),sd=st.stdev(v),median=st.median(v),q1=q[0],q3=q[2],iqr=q[2]-q[0],min=min(v),max=max(v))
r={'n':len(rows),'unique':len(set(x['filename'] for x in rows)), 'errors':sum(bool(x['error']) for x in rows),'tiers':dict(collections.Counter(x['tier'] for x in rows))}
r['metrics']={k:stats([float(x[k]) for x in rows]) for k in ['ocr_s','clean_s','llm_s','total_s','fkgl_orig','fkgl_ai','fres_orig','fres_ai']}
r['paired']={}
for k in ['fkgl','fres']:
    d=[round(float(x[k+'_ai'])-float(x[k+'_orig']),2) for x in rows]
    ties=collections.Counter(abs(x) for x in d if x)
    n=len(d); variance=n*(n+1)*(2*n+1)/24-sum(t**3-t for t in ties.values())/48
    z=(n*(n+1)/4)/math.sqrt(variance)
    r['paired'][k]={'difference':stats(d),'positive':sum(x>0 for x in d),'negative':sum(x<0 for x in d),'zeros':d.count(0),'ties':{str(k):v for k,v in ties.items() if v>1},'W':0,'asymptotic_two_sided_no_continuity':math.erfc(z/math.sqrt(2)), 'extreme_sign_permutation_p':2/2**n}
r['saved_safety']={}
for folder in ['testing/measured/ai','testing/outputs']:
    vals=[]
    for p in sorted((ROOT/folder).glob('*.json')):
        d=json.loads(p.read_text(encoding='utf-8'));d=d.get('data',d)
        vals.append({'file':p.name,'counts':d.get('hallucination_counts'),'retry':d.get('retry_count','not recorded'),'tests':len(d.get('test_results',[]))})
    r['saved_safety'][folder]=vals
r['image_count']=len(list((ROOT/'testing/discharge_summaries').glob('*.jpg')))
selected=random.Random(42).sample(sorted(p.name for p in (ROOT/'testing/discharge_summaries').glob('*.jpg')),30)
r['seed_matches_csv']=selected==[x['filename'] for x in rows]
gt=list(csv.DictReader((ROOT/'testing/measured/status_ground_truth.csv').open()))
r['binary_status']={'n':len(gt)}
for col in ['llm_status','final_status']:
    r['binary_status'][col]=sum(('Normal' if x[col]=='Normal' else 'Abnormal')==x['expected_status'] for x in gt)
r['status_csv_json_mismatches']=[]
for row in gt:
    data=json.loads((ROOT/'testing/outputs'/f"{row['report']}_en.json").read_text(encoding='utf-8'))['data']
    matches=[t for t in data['test_results'] if t['parameter']==row['parameter']]
    if len(matches)!=1:
        r['status_csv_json_mismatches'].append([row['report'],row['parameter'],'matching count',len(matches)])
    else:
        for csv_key,json_key in [('value','value'),('llm_status','llm_status'),('final_status','status')]:
            if row[csv_key]!=str(matches[0].get(json_key)):
                r['status_csv_json_mismatches'].append([row['report'],row['parameter'],csv_key,row[csv_key],matches[0].get(json_key)])
events=list(csv.DictReader((ROOT/'testing/measured/real_fallback_events_v2.csv').open(encoding='utf-8')))
r['event_columns']=list(events[0])
r['event_count']=len(events)
r['ocr_share_percent']=sum(float(x['ocr_s']) for x in rows)/sum(float(x['total_s']) for x in rows)*100
from PIL import Image
r['sample_image_sizes']=dict(collections.Counter(str(Image.open(ROOT/'testing/discharge_summaries'/x['filename']).size) for x in rows))
r['safety_counter_keys_complete']=all(set(v['counts'] or {})=={'unsupported_numbers','invented_tests','unsupported_diagnoses'} for vals in r['saved_safety'].values() for v in vals)
r['fault_scenarios']=json.loads((ROOT/'testing/measured/fallback_injection_results.json').read_text())
r['retry_records']=json.loads((ROOT/'testing/measured/real_retry_results.json').read_text())
sys.path.insert(0,str(ROOT/'code/backend'))
from agents.safety_agent import SafetyAgent
from agents.simplification_agent import SimplificationAgent
from services.range_validator import CRITICAL_THRESHOLDS,STANDARD_RANGES
r['rule_key_counts']=[len(CRITICAL_THRESHOLDS),len(STANDARD_RANGES)]
r['grounding_recheck']=[]
for p in sorted((ROOT/'testing/measured/ai').glob('*.json')):
    d=json.loads(p.read_text(encoding='utf-8'));source=(ROOT/'testing/measured/ocr'/p.with_suffix('.txt').name).read_text(encoding='utf-8')
    SafetyAgent().check_grounding(d,SimplificationAgent().clean(source))
    r['grounding_recheck'].append({'file':p.name,'counts':d['hallucination_counts']})
(OUT/'verified_metrics.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in r.items() if k not in ['saved_safety','grounding_recheck','fault_scenarios','retry_records']},indent=2))
for folder,vals in r['saved_safety'].items():
    print(folder,len(vals),dict(sum((collections.Counter(v['counts'] or {}) for v in vals),collections.Counter())), 'flagged docs',sum(any((v['counts'] or {}).values()) for v in vals))
print('Rechecked grounding',dict(sum((collections.Counter(v['counts']) for v in r['grounding_recheck']),collections.Counter())))
