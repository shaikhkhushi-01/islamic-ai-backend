import logging

from fastapi import HTTPException

logger = logging.getLogger(__name__)


def server_error(error):
    # Keep diagnostic details in server logs, never in a client-facing response.
    logger.error(
        "Unhandled application error",
        exc_info=(type(error), error, error.__traceback__),
    )
    raise HTTPException(
        status_code=500,
        detail="An unexpected server error occurred. Please try again later.",
    )
