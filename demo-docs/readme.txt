Acme Corp Internal Knowledge Base
==================================

This repository contains documentation for our internal tools and processes.

Getting Started:
- New employees should read the onboarding guide first
- Engineering team members need VPN access (request via IT portal)
- All code changes require at least one reviewer approval

Architecture Overview:
Our system uses a microservices architecture with the following components:
- Auth Service: Handles authentication and authorization (OAuth 2.0)
- Data Pipeline: Ingests and processes customer data (Apache Kafka + Spark)
- API Gateway: Routes and rate-limits external requests (Kong)
- Dashboard: React frontend for internal analytics
- ML Service: Recommendation engine using collaborative filtering

Contact:
- Engineering: eng-team@acme.example.com
- Security issues: security@acme.example.com
