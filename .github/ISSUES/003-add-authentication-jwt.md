Title: Add authentication (JWT) and protect endpoints

Description:
Add user authentication using JWT. Optionally add Google OAuth later.

Tasks:
- Add user model and authentication endpoints (`/auth/login`, `/auth/refresh`).
- Integrate JWT issuance and verification (dependency injection into routes).
- Protect signup/unregister and any admin endpoints.
- Add simple role support (admin vs student) for future authorization rules.

Labels: enhancement, security
