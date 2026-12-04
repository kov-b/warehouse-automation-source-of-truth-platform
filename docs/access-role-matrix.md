# WASP Access Role Matrix (Milestone 3)

| Role | Raw | Bronze | Silver | Gold | Metrics | Notes |
|---|---|---|---|---|---|---|
| Data Platform Admin | Read/Write | Read/Write | Read/Write | Read/Write | Read/Write | Pipeline ownership and incident response |
| Data Engineer | Read | Read/Write | Read/Write | Read/Write | Read/Write | Transformation development and backfills |
| BI Engineer | No access | Read | Read | Read | Read | Uses curated tables and quality status |
| Data Scientist | No access | No access | Read | Read | Read | Consumes curated model features/KPIs |
| Operations Analyst | No access | No access | Limited Read | Read | Read | Dashboard and KPI consumption only |

## Access principles

1. Least privilege by default.
2. Raw and bronze are restricted to platform engineering roles.
3. Silver/gold prioritize masked or aggregate fields for downstream use.
4. Quality/security metrics are broadly visible for operational transparency.
