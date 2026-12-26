import pandas as pd
from pathlib import Path
src=Path(__file__).resolve().parent/"output"
d=pd.read_csv(src/'incidents.csv')
audit=pd.read_csv(src/'rule_audit.csv')
d=d.merge(audit[['number','observed_at','priority','category','outcome']].rename(columns={'priority':'Review priority','category':'Review category'}),how='left',on='number',validate='one_to_one')
d['Month']=d.opened_at.str[:7]
d['Opened']=d.opened_at.str[:10]
d['Review date']=d.observed_at.str[:10]
d['resolution_min']=d.resolution_min.astype('Int64')
d['Review status']=d.flagged.map({1:'Flagged',0:'Not flagged'})
d['Reopen status']=d.reopens.gt(0).map({True:'Reopened',False:'Never reopened'})
d=d.rename(columns={'number':'Ticket','category':'Category','contact_type':'Channel','priority':'Priority','moves':'Reassignments','band':'Handoffs','updates':'Event count','resolution_min':'Resolution min','closure_min':'Closure min','outcome':'Review outcome'})
d=d[['Ticket','Opened','Month','Category','Priority','Channel','Reassignments','Handoffs','Event count','Resolution min','Closure min','Reopen status','Review status','Review date','Review category','Review priority','Review outcome']]
d['Review outcome']=d['Review outcome'].fillna('Not flagged')
d.to_csv(src/"IncidentSnapshot.csv",index=False,lineterminator="\n")
