# Security Specification

## Overview

Professional security practices for a production web application handling user data and government opportunity information.

## Authentication

### Password Security
- Bcrypt hashing with work factor 12
- Minimum password length: 8 characters
- No maximum password length (prevent DoS with bcrypt)
- Passwords never logged or stored in plaintext

### JWT Tokens
- Algorithm: HS256
- Expiry: 30 minutes (access token)
- Refresh tokens for extended sessions
- Token stored in httpOnly cookie (preferred) or Authorization header
- Secret key from environment variable

### Session Management
- Single session per user (optional for MVP)
- Token revocation on password change
- Logout clears token

## Authorization

### Role-Based Access Control
| Role | Permissions |
|------|-------------|
| Anonymous | Read public data, check eligibility with profile |
| User | All anonymous + save profile, save opportunities, get recommendations |
| Admin | All user + CRUD opportunities, manage rules, manage sources |

### Endpoint Protection
```python
# Public endpoints: no auth required
# User endpoints: require valid JWT
# Admin endpoints: require valid JWT + is_admin=true
```

## Input Validation

### Backend (Pydantic)
- All inputs validated against Pydantic schemas
- Type coercion enforced
- String length limits
- Email format validation
- Date format validation
- Enum values enforced

### Frontend
- Form validation before submission
- Client-side type checking
- Sanitize HTML output (prevent XSS)

## SQL Injection

- SQLAlchemy ORM parameterizes all queries
- Never use raw SQL with string interpolation
- Use `text()` for raw SQL with bound parameters
- Validate filter values against allowed lists

## XSS Prevention

### Content Security
- Set `Content-Security-Policy` header
- Sanitize any user-generated content
- Escape HTML in dynamic content
- Use `textContent` not `innerHTML` for user data

### HTTP Headers
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
```

## CORS Configuration

```python
# Development
origins = ["http://localhost:3000", "http://localhost:8080"]

# Production
origins = ["https://yourdomain.com"]
```

- Allow only specific origins (never `*` in production)
- Limit allowed methods
- Limit allowed headers
- Allow credentials when needed

## Rate Limiting

```python
# Per IP for anonymous
# Per user for authenticated
# Stricter for admin

limits = {
    "anonymous": "60/minute",
    "authenticated": "120/minute",
    "admin": "300/minute"
}
```

## Environment Secrets

### Never Expose
- Database credentials
- JWT secret key
- API keys
- Internal URLs

### .env.example
```env
SECRET_KEY=change-me
DATABASE_URL=postgresql://...
```

### Production
- Use environment variables or secret management
- Never commit `.env` files
- Rotate secrets periodically

## CSRF Protection

- SameSite cookie attribute
- CSRF token for state-changing operations
- Origin/Referer header validation

## Admin Security

- Admin flag in database (not just JWT claim)
- Admin endpoints verify `is_admin` in database
- Audit logging for all admin actions
- Admin actions logged with IP address

## Audit Logging

All significant actions logged:
- User registration
- Profile updates
- Opportunity CRUD
- Rule changes
- Source updates
- Admin actions

```json
{
  "user_id": "uuid",
  "action": "update",
  "entity_type": "opportunity",
  "entity_id": "uuid",
  "old_values": { ... },
  "new_values": { ... },
  "ip_address": "192.168.1.1",
  "created_at": "2026-01-01T00:00:00Z"
}
```

## Data Protection

### User Data
- Email stored as-is (needed for auth)
- Profile data encrypted at rest (PostgreSQL encryption)
- User can delete their account and data
- No data sold to third parties

### Government Data
- Official URLs stored as-is
- Verification dates tracked
- Demo data clearly marked
- No fabricated information

## Deployment Security

### HTTPS
- Enforce HTTPS in production
- Redirect HTTP to HTTPS
- HSTS header

### Nginx
- Disable server version disclosure
- Limit request body size
- Timeouts configured
- Rate limiting at reverse proxy

### Database
- Strong password
- Limited network access
- Regular backups
- Encrypted connections
