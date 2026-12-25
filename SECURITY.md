# Security policy

## Reporting a vulnerability

Please report security issues privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. Do not open a public issue for a security problem.

Include what you found, how to reproduce it, and the version or commit you tested. You should get a first reply within a few working days.

## Scope notes

- The DB gateway (`db_gateway`, port 9000) listens on `0.0.0.0` by default and has no authentication of its own. Run it on a private network, or bind it to `127.0.0.1` with `DB_GATEWAY_HOST`.
- Saved database credentials are encrypted with Fernet (`cryptography`). Protect the key file it creates and never commit it.
- Collected OS, Windows and security logs contain user names, IP addresses and host names. Keep them out of the repository; `.gitignore` already excludes the usual locations.

This project is a fork of [Salesforce LogAI](https://github.com/salesforce/logai). Issues in the upstream library can also be reported to the LogAI maintainers.
