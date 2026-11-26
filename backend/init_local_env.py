"""Create a random JWT secret in the ignored local .env without displaying it."""
from pathlib import Path
import secrets
from dotenv import dotenv_values

path = Path(__file__).parent / ".env"
if not dotenv_values(path).get("JWT_SECRET"):
    with path.open("a", encoding="utf-8") as stream:
        stream.write("\nJWT_SECRET=" + secrets.token_urlsafe(48) + "\n")
    print("Local JWT secret created.")
else:
    print("Existing local JWT secret preserved.")
if not dotenv_values(path).get("DEMO_PASSWORD"):
    with path.open("a", encoding="utf-8") as stream:
        stream.write("\nDEMO_PASSWORD=" + secrets.token_urlsafe(24) + "\n")
    print("Demo password created in local .env.")
