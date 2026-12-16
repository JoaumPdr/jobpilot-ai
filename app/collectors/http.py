"""HTTP síncrono com reserva por tentativa e mensagens próprias para o usuário."""

import json
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode

from app.core.errors import DomainError
from app.repositories.source_quotas import SourceQuotaRepository


class SourceFailure(DomainError):
    """Erro público sem corpo, URL de consulta ou exceção do fornecedor."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.error = code
        self.status_code = 429 if code == "source_quota" else 502


def _retry_at(header: str | None) -> datetime | None:
    if not header:
        return None
    header = header.strip()
    try:
        if header.isascii() and header.isdigit():
            # Mesmo valores excessivos não podem liberar antecipadamente outra chamada.
            if len(header.lstrip("0")) > 12:
                return datetime.max.replace(tzinfo=UTC)
            return datetime.now(UTC) + timedelta(seconds=int(header.lstrip("0") or "0"))
        date = parsedate_to_datetime(header)
        return date.astimezone(UTC) if date.tzinfo else None
    except OverflowError:
        return datetime.max.replace(tzinfo=UTC)
    except (ValueError, TypeError):
        return None


class SourceHttp:
    def __init__(
        self,
        quota: SourceQuotaRepository,
        *,
        source: str,
        host: str,
        per_day: int,
        per_minute: int | None,
        timeout: float,
        retries: int,
        reset_at_midnight: bool = False,
    ) -> None:
        self.quota = quota
        self.source = source
        self.host = host
        self.per_day = per_day
        self.per_minute = per_minute
        self.timeout = timeout
        self.retries = retries
        self.reset_at_midnight = reset_at_midnight

    def get_json(self, path: str, params: dict[str, str | int]) -> object:
        # Host e caminho são constantes do adaptador. http.client não segue redirects
        # nem registra a URL da pesquisa nas mensagens de INFO do cliente HTTP.
        return self._request_json("GET", path + "?" + urlencode(params))

    def post_json(self, path: str, params: dict[str, str | int]) -> object:
        return self._request_json("POST", path, json.dumps(params).encode("utf-8"))

    def _request_json(
        self, method: str, target: str, request_body: bytes | None = None
    ) -> object:
        headers = {"Accept": "application/json"}
        if request_body is not None:
            headers["Content-Type"] = "application/json"
        for attempt in range(self.retries + 1):
            if not self.quota.reserve(
                self.source,
                per_day=self.per_day,
                per_minute=self.per_minute,
                reset_at_midnight=self.reset_at_midnight,
            ):
                raise SourceFailure(
                    "source_quota",
                    "Limite da fonte atingido. Aguarde para consultar novamente.",
                )
            conn = HTTPSConnection(self.host, timeout=self.timeout)
            try:
                conn.request(method, target, body=request_body, headers=headers)
                with conn.getresponse() as response:
                    status = response.status
                    if status == 200:
                        body = response.read(4 * 1024 * 1024 + 1)
                        if len(body) > 4 * 1024 * 1024:
                            raise SourceFailure(
                                "source_response",
                                "Resposta da fonte excedeu o tamanho permitido.",
                            )
                        try:
                            return json.loads(body)
                        except (ValueError, RecursionError):
                            raise SourceFailure(
                                "source_response", "A fonte retornou JSON inválido."
                            ) from None
                    until = _retry_at(response.getheader("Retry-After"))
                    if status == 429 or (status == 503 and until is not None):
                        if until is None:
                            now = datetime.now(UTC)
                            until = (
                                (now + timedelta(days=1)).replace(
                                    hour=0, minute=0, second=0, microsecond=0
                                )
                                if self.reset_at_midnight
                                else now + timedelta(minutes=1)
                            )
                        self.quota.defer(self.source, until)
                        raise SourceFailure(
                            "source_quota", "A fonte solicitou uma pausa nas consultas."
                        )
                    if status in {401, 403}:
                        raise SourceFailure(
                            "source_access_denied",
                            "A fonte recusou o acesso. Confira a credencial, o mercado e o acesso da conta.",
                        )
                    if status == 410:
                        raise SourceFailure(
                            "source_gone", "O fornecedor retirou este recurso da API."
                        )
                    if status not in {500, 502, 503, 504}:
                        raise SourceFailure(
                            "source_response", "Resposta inesperada da fonte."
                        )
                failure = SourceFailure(
                    "source_unavailable", "Fonte temporariamente indisponível."
                )
            except TimeoutError:
                failure = SourceFailure(
                    "source_timeout", "A fonte excedeu o tempo de resposta."
                )
            except (OSError, HTTPException):
                failure = SourceFailure(
                    "source_unavailable", "Falha na conexão com a fonte."
                )
            finally:
                conn.close()
            if attempt == self.retries:
                raise failure
        raise RuntimeError("Número de tentativas inválido.")
