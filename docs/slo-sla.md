# WASP SLA and SLO Targets (Milestone 6)

## SLA (consumer-facing)

- **Data availability SLA:** Gold and KPI outputs available by 06:00 UTC each scheduled day.
- **Data correctness SLA:** Critical quality checks must pass before consumer publish.
- **Incident communication SLA:** Initial incident update within 30 minutes of confirmed production impact.

## SLOs (engineering targets)

1. Pipeline success rate (rolling 30 days): **>= 99.5%**
2. Quality gate pass rate (rolling 30 days): **>= 99.0%**
3. No-change rerun latency (optimized mode): **<= 0.20 sec** in local benchmark profile.
4. Masking coverage in silver curated output: **100%** for masked fields.

## Error budget framing

- Monthly failure budget for SLO #1 at 99.5% is approximately 0.5% failed scheduled runs.
- Breaching the budget should pause feature work and prioritize reliability remediation.
