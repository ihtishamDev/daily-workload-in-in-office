import os
import sys
import mysql.connector
import certifi


def get_connection():
    # Validate essential environment variables early and provide
    # a clear error message if missing so server logs show it.
    missing = [k for k in ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME") if not os.getenv(k)]
    if missing:
        msg = f"Missing DB env vars: {', '.join(missing)}"
        sys.stderr.write("[db-config-error] %s\n" % msg)
        raise RuntimeError(msg)

    try:
        # Allow toggling SSL cert verification via env var for environments
        # where the DB uses a self-signed certificate.
        ssl_verify_env = os.getenv("DB_SSL_VERIFY", "true").lower()
        ssl_verify = ssl_verify_env not in ("0", "false", "no")

        if ssl_verify:
            return mysql.connector.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME"),
                port=int(os.getenv("DB_PORT", "3306")),
                ssl_ca=certifi.where(),     # ✅ CA path provide
                ssl_verify_cert=True
            )
        else:
            # Connect without verifying server certificate (use only if you
            # control the network or during quick testing). Prefer setting
            # proper CA bundle in production.
            sys.stderr.write("[db-info] DB_SSL_VERIFY disabled; connecting without certificate verification\n")
            return mysql.connector.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME"),
                port=int(os.getenv("DB_PORT", "3306")),
                ssl_verify_cert=False
            )
    except mysql.connector.Error as e:
        # Surface DB connection errors to logs
        sys.stderr.write("[db-conn-error] %s\n" % str(e))
        raise