# Information Security Policy

## Data Classification
- **Public**: Marketing materials, blog posts, open-source code
- **Internal**: Meeting notes, project plans, internal tools docs
- **Confidential**: Customer data, financial reports, API keys
- **Restricted**: SSN, payment info, medical records

## Access Control
All access follows the principle of least privilege:
- Engineers: Read/write to their team's repos and services
- Managers: Read access to cross-team dashboards
- Admins: Full access with audit logging enabled

## Incident Response
1. Detect: Automated monitoring alerts within 5 minutes
2. Contain: Isolate affected systems within 30 minutes
3. Eradicate: Remove threat and patch vulnerability
4. Recover: Restore from backups, verify integrity
5. Review: Post-incident report within 48 hours

## Compliance
We maintain SOC 2 Type II certification. Annual audits conducted by Deloitte.
PCI DSS compliance required for all payment processing components.
