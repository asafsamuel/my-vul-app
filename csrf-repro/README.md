# csrf-repro

Intentionally vulnerable Spring Boot app used to verify that the CAS SAST scanner reports a
Cross-Site Request Forgery code weakness on a pull request. **Do not deploy.**

## What the scanners should flag

| File | Weakness | Scanner |
|------|----------|---------|
| `SecurityConfig.java` | `http.csrf().disable()` on a form-login (session cookie) app | Opengrep rule `CAS_SAST_WEBCONF_JAVA_1` (CWE-16) |
| `AccountController.java` | State-changing `POST /transfer` and `POST /account/email` with no CSRF token, authenticated only by the session cookie | LLM SAST agent (CWE-352) |

## Run

```bash
mvn spring-boot:run
```

Log in at `http://localhost:8080/login` as `user`; the password is the generated one printed in the
startup log.
