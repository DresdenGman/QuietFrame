"""Contract-shaped errors without echoing tokens or request contents."""
from fastapi import HTTPException


class APIError(HTTPException):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(status, detail={"code": code, "message": message})
