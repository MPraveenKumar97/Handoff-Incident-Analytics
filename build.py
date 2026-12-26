"""Run with Python 3.10+ and pandas 2.2+. All inputs are local."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'

def build():
    OUT.mkdir(exist_ok=True)
    events=pd.read_csv(ROOT/'data/events.csv.gz')
    for field in ['opened_at','sys_updated_at','resolved_at','closed_at']:
        events[field]=pd.to_datetime(events[field],format='%d/%m/%Y %H:%M',errors='raise').dt.strftime('%Y-%m-%d %H:%M:%S')
    assert events.number.notna().all()
    with sqlite3.connect(ROOT/'analysis.sqlite3') as db:
        db.executescript('DROP VIEW IF EXISTS review_queue; DROP VIEW IF EXISTS handoffs; DROP TABLE IF EXISTS incidents;')
        events.to_sql('events',db,index=False,if_exists='replace',chunksize=5000)
        db.executescript((ROOT/'analysis.sql').read_text(encoding='utf8'))
        tickets=pd.read_sql('SELECT * FROM incidents ORDER BY number',db)
        flags=pd.read_sql('SELECT * FROM review_queue ORDER BY observed_at,number',db)
        report=pd.read_sql('SELECT * FROM handoffs',db)
    assert tickets.number.is_unique and len(tickets)==events.number.nunique()
    assert tickets.updates.sum()==len(events) and tickets.incident_state.eq('Closed').all()
    complete=tickets.dropna(subset=['resolution_min'])
    assert complete.resolution_min.between(0,complete.closure_min).all()
    assert tickets.closure_min.ge(0).all()
    assert flags.number.is_unique and flags.reassignment_count.ge(2).all()
    medians=tickets.groupby('band')[['resolution_min','closure_min']].median().div(60).round(2)
    report=report.join(medians.rename(columns={'resolution_min':'median_resolution_hours','closure_min':'median_closure_hours'}),on='band')
    tickets['flagged']=tickets.number.isin(flags.number).astype(int)
    audit=flags.merge(tickets[['number','resolved_at','resolution_min']],on='number',validate='one_to_one')
    audit['outcome']='Within 24h'
    audit.loc[audit.resolution_min>1440,'outcome']='Over 24h'
    audit.loc[audit.resolved_at.isna() | (audit.observed_at>=audit.resolved_at),'outcome']='Unscored'
    print('Rule audit',audit.outcome.value_counts())
    for name,frame in [('incidents',tickets),('review_queue',flags),('rule_audit',audit),('handoffs',report)]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    # Embed only the analysis fields. Minute counts are precise and missing values remain null.
    fields=['number','priority','category','moves','resolution_min','closure_min','reopens','flagged']
    payload=tickets[fields].to_json(orient='values').replace('<','\\u003c')
    page=(ROOT/'dashboard.template.html').read_text(encoding='utf8').replace('/*DATA*/[]',payload)
    (ROOT/'docs/index.html').write_text(page,encoding='utf8')
    print(report.to_string(index=False))
    print('Events',len(events),'Tickets',len(tickets),'Valid times',len(complete),'Review flags',len(flags))
    print('Median resolution hours',complete.resolution_min.median()/60,'Over 24h',sum(complete.resolution_min>1440))
    print('Reopened',sum(tickets.reopens>0))
    print('Flags by observed category',flags.category.value_counts().head())
    print('Common priority median hours',tickets[tickets.priority.str.startswith('3')].groupby('band').resolution_min.median()/60)

if __name__=='__main__':
    build()
