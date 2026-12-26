"""Optional. Place the original UCI ZIP in the data folder before running."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
fields='number incident_state reassignment_count reopen_count sys_mod_count opened_at sys_updated_at contact_type category priority resolved_at closed_at'.split()
events=pd.read_csv(root/'data/source.zip', na_values='?',usecols=fields)
assert events.shape==(141712,12)
events.to_csv(root/'data/events.csv.gz',index=False)
