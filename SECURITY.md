# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.x     | ✅ Active  |
| 1.x     | ❌ End-of-life |

## Reporting a Vulnerability

**Please do NOT open a public GitHub issue for security vulnerabilities.**

If you discover a security issue in FaceTrack, disclose it responsibly:

1. E-mail **hassansaleem.aptly@gmail.com** with the subject line `[SECURITY] FaceTrack`.
2. Include:
   - A description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if you have one)
3. You will receive an acknowledgement within **72 hours**.
4. A fix will be targeted within **14 days** for critical issues.

We appreciate responsible disclosure and will credit you in the release notes (unless you prefer anonymity).

## Security Best Practices for Deployers

- Always set a strong, random `SECRET_KEY` in `.env` (never use the default).
- Use HTTPS in production (put FastAPI behind nginx or a cloud load balancer).
- Set `RECOGNITION_THRESHOLD` to `0.40` or lower in high-security environments.
- Rotate your SMTP App Password regularly.
- Keep Python dependencies up to date (`pip list --outdated`).
- Do not commit `.env`, `*.db`, or `training_images/` to version control.
