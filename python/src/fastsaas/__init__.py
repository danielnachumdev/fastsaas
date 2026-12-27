"""fastsaas — shared FastAPI/ASGI primitives for danielnachumdev apps.

Extracted from raft / tummytime / waymark so each app stops re-implementing
the same middleware and column types with renamed constants.
"""

from .build_id import BuildIdMiddleware, EnvBuildId, FileBuildId
from .utc_datetime import UTCDateTime

__version__ = "0.0.0"

__all__ = [
    "BuildIdMiddleware",
    "EnvBuildId",
    "FileBuildId",
    "UTCDateTime",
    "__version__",
]
