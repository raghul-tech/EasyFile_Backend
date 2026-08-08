import os
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
if ENVIRONMENT == "development":
    from .development import *
elif ENVIRONMENT == "deployment":
    from .deployment import *
else:
    raise NotImplementedError(f"Invalid environment: {ENVIRONMENT}")