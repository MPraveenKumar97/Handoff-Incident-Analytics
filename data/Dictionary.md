# Data dictionary

[Source archive](source.zip) contains incident_event_log.csv with 36 fields. [events.csv.gz](events.csv.gz) contains 12 fields in the same row order. Question marks become missing values. Dates are parsed day first and stored in SQLite as ISO timestamps. All elapsed times use calendar minutes.

| Event field | Meaning |
|---|---|
| number | Incident identifier shared across updates |
| incident_state | Status at this update |
| reassignment_count | Running count of analyst or group changes |
| reopen_count | Running count of reopenings |
| sys_mod_count | Modification counter used to rank updates |
| opened_at | When the incident opened |
| sys_updated_at | Time of the current update |
| contact_type | Reporting channel |
| category | Anonymised issue category |
| priority | Priority at this update |
| resolved_at | Recorded resolution time, sometimes missing |
| closed_at | Administrative closure time |

## Derived fields

The latest update per number is selected by modification count, then update time, then input row order. The incident export uses final priority and category. Missing categories become Unknown.

| Field | Definition |
|---|---|
| updates | Number of event rows for the incident |
| moves, reopens | Final cumulative counts, never summed across updates |
| band | Final moves grouped into 0, 1, 2 or 3+ |
| resolution_min, closure_min | Minutes from opening to the respective event |
| flagged | One when at least one eligible update triggered review, otherwise zero |
| observed_at | First qualifying open or waiting update before 24 hours, in modification order |
| action | Suggested ownership check, added by the analysis |
| outcome | Over 24h if resolution exceeded 1,440 minutes, Within 24h otherwise. Missing resolution or a flag at or after resolution is Unscored. |

The review queue retains priority and category at the decision. The audit adds the later resolution. The Power BI snapshot combines both and stores date-only review and opening fields. Refer to the CSV audit for minute precision. The HTML target affects the selected duration comparison only. The early review rule remains fixed.
