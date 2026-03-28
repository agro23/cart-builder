# REST API Reference v3.2

## Authentication
All endpoints require Bearer token authentication.
Tokens expire after 24 hours. Refresh via POST /auth/refresh.

## Endpoints

### GET /users/{id}
Returns user profile. Requires 'users:read' scope.

### POST /orders
Create a new order. Requires 'orders:write' scope.
Body: {"items": [{"sku": "ABC123", "qty": 2}], "shipping": "express"}

### GET /analytics/dashboard
Returns aggregated metrics for the past 30 days.
Query params: ?start=2026-01-01&end=2026-03-31&granularity=daily

### POST /search
Full-text search across all indexed documents.
Body: {"query": "quarterly revenue", "filters": {"department": "finance"}, "limit": 20}
Response includes relevance scores and highlighted snippets.

## Rate Limits
- Free tier: 100 requests/minute
- Pro tier: 1,000 requests/minute
- Enterprise: Custom, minimum 10,000 requests/minute

## Error Codes
- 400: Bad Request (invalid parameters)
- 401: Unauthorized (missing or expired token)
- 429: Rate Limited (retry after X seconds)
- 500: Internal Server Error (contact support)
