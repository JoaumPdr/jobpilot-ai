"""Limita os bytes recebidos antes de entregar um upload ao parser multipart."""

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send
from structlog.contextvars import get_contextvars

from app.services.job_import import MAX_CSV_BYTES

# O arquivo tem limite próprio. A margem acomoda cabeçalhos e campos do formulário.
MAX_MULTIPART_BYTES = MAX_CSV_BYTES + 64 * 1024


class CsvUploadLimit:
    """Conta também corpos sem Content-Length nas duas rotas de importação."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"].removeprefix(scope.get("root_path", ""))
            not in ("/jobs/import", "/pipeline/runs")
        ):
            await self.app(scope, receive, send)
            return

        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > MAX_MULTIPART_BYTES:
                response = JSONResponse(
                    status_code=422,
                    content={
                        "error": "invalid_data",
                        "message": "Formulário CSV excede o limite de upload.",
                        "details": [
                            {"field": "file", "message": "Reduza o formulário."}
                        ],
                        "request_id": get_contextvars()["request_id"],
                    },
                )
                await response(scope, receive, send)
                return
            body.extend(chunk)
            if not message.get("more_body", False):
                break

        # O parser só pode criar arquivos temporários após a conferência do total.
        buffered: Message | None = {"type": "http.request", "body": bytes(body)}
        del body

        async def receive_buffered() -> Message:
            nonlocal buffered
            if buffered is None:
                return await receive()
            message, buffered = buffered, None
            return message

        await self.app(scope, receive_buffered, send)
