# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| `v0.1.x` | Yes |
| `< v0.1.0` | No |

## Reporting a vulnerability

Please do **not** open a public issue for security-sensitive reports.

Preferred reporting path:

1. Open a private GitHub security advisory for this repository, or
2. Contact the repository maintainer through GitHub with a concise description of:
   - affected component/path
   - reproduction steps
   - potential impact
   - suggested remediation (if known)

## Response expectations

- Initial acknowledgement target: within 3 business days
- Status update target: within 7 business days after acknowledgement
- Confirmed vulnerabilities are tracked privately until a fix and disclosure plan are ready

## Security practices in this project

- Contract validation gates malformed source records
- Curated silver outputs use masked identifier fields (`operator_id_masked`, `sku_id_masked`)
- Access expectations are documented in `docs/access-role-matrix.md`
- PII handling guidance is documented in `docs/pii-policy.md`

These controls are local/demo-oriented and should be extended for production cloud environments.
