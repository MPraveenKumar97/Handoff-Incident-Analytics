"""Regression checks for the bundled dataset after running build.py."""
import pandas as pd
from pathlib import Path
out=Path(__file__).resolve().parent/'output'
d=pd.read_csv(out/'incidents.csv')
a=pd.read_csv(out/'rule_audit.csv')
assert len(d)==24918 and d.number.is_unique
assert d.updates.sum()==141712
assert d.resolution_min.isna().sum()==1556
assert d.resolution_min.median()==1326
assert (d.resolution_min>1440).sum()==11290
assert d.groupby('band').closure_min.median().is_monotonic_increasing
assert len(a)==2450 and a.number.is_unique
assert set(d.loc[d.flagged==1,'number'])==set(a.number)
age=pd.to_datetime(a.observed_at)-pd.to_datetime(a.number.map(d.set_index('number').opened_at))
assert age.dt.total_seconds().between(0,86399).all()
assert a.outcome.value_counts().to_dict()=={'Over 24h':1823,'Within 24h':622,'Unscored':5}
print('All regression checks passed.')

# Compare the regenerated snapshot to the actual Power Query import.
import base64, gzip, io, re, json
model_path = out.parent/'powerbi/Handoff.SemanticModel/model.bim'
model = json.loads(model_path.read_text(encoding='utf8'))['model']
fact = next(t for t in model['tables'] if t['name']=='Incidents')
query = '\n'.join(fact['partitions'][0]['source']['expression'])
chunks = re.findall(r'"([A-Za-z0-9+/=]+)"', query.split('Bytes =')[0])
payload = gzip.decompress(base64.b64decode(''.join(chunks)))
pd.testing.assert_frame_equal(pd.read_csv(io.BytesIO(payload)), pd.read_csv(out/'IncidentSnapshot.csv'))
print('Power BI embedded incident data matches rebuilt CSV.')
