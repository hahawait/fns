import logging
import ssl
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any, Literal, Mapping, Self

from aiohttp import ClientSession, TCPConnector
from orjson import loads

from infra.clients.base.schemas import APIResponse


@dataclass
class APIClient:
    base_url: str
    _session: ClientSession | None = field(kw_only=True, default=None)

    def __post_init__(self) -> None:
        self.log = logging.getLogger(f"API Client {self.__class__.__name__}")

    async def _get_session(self) -> ClientSession:
        """Get aiohttp session with cache."""
        if self._session is None:
            ssl_context = ssl.SSLContext()
            connector = TCPConnector(ssl_context=ssl_context)
            self._session = ClientSession(
                base_url=self.base_url,
                connector=connector,
            )

        return self._session

    async def __aenter__(self) -> Self:
        self._session = await self._get_session()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self._session.close()
        self._session = None

    async def _make_request(
        self,
        method: Literal["GET", "POST"],
        url: str,
        json: dict[str, Any] | None = None,
        params: Mapping[str, Any] | None = None,
    ) -> APIResponse | int:
        """
        :param method: Method for request GET or POST
        :param params: Query params for request
        :param json: JSON body for POST request
        :param url: would be added to base url string
        """
        if self._session is None:
            raise ValueError("Session is not initialized")

        async with self._session.request(
            method, url, params=params, json=json
        ) as response:
            status = response.status
            if status == 204:
                return status
            try:
                result = await response.json(loads=loads)
            except Exception as e:
                self.log.exception(e)
                self.log.error(f"{await response.text()}")
                raise e

        return APIResponse(status=status, result=result)
