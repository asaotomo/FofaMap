"""FastAPI surface for FofaMap."""

from __future__ import annotations

import asyncio
import datetime as dt
import os
from contextlib import aclosing, asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from config import settings
from core.advisories import advisory_only_request, requests_vulnerability_assets
from core.agent import FofaAgent
from core.client import FofaClient
from core.exporter import export_pages
from core.fields import STATS_FIELDS, field_catalog
from core.models import ExportRequest, FofaError, FofaErrorCode, SearchPage, SearchRequest
from core.public_data import public_account, public_agent_run
from core.scanner import NucleiScanner
from core.scans import ScanApproval, ScanPlanRequest
from core.version import VERSION
from providers.base import ProviderError
from providers.registry import ProviderRegistry, ProviderRouter
from service.auth import require_service_auth
from service.local_api import router as local_router
from service.paths import database_url, export_filename, output_root
from service.store import JobStore

store = JobStore(database_url())


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    store.purge_expired(output_root())
    yield


app = FastAPI(
    title="FofaMap API",
    version=VERSION,
    description=(
        "本地复核接口只处理请求中的数据，不访问 FOFA 或模型。启用鉴权时，请在 Authorize 输入服务令牌或 JWT。\n\n"
        "Local checks process submitted data in memory. Use Authorize to enter a service token or JWT when authentication is enabled."
    ),
    openapi_tags=[
        {"name": "Local checks", "description": "本地检查与台账复核 · No external calls"},
        {"name": "Catalog", "description": "账号与目录 · Account and reference data"},
        {"name": "Queries", "description": "查询与统计 · Queries and statistics"},
        {"name": "Jobs", "description": "任务与交付 · Exports, jobs and downloads"},
        {"name": "Agent", "description": "智能任务 · Synchronous runs"},
        {"name": "Approval", "description": "审批与执行 · Approval and execution"},
    ],
    swagger_ui_parameters={"displayRequestDuration": True, "defaultModelsExpandDepth": -1, "filter": True},
    lifespan=_lifespan,
)
app.include_router(local_router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_request, exc: RequestValidationError):
    # Even loc can contain an arbitrary user-supplied key when extra fields are forbidden.
    details = []
    for error in exc.errors()[:20]:
        loc = error.get("loc", ())
        if error["type"] == "extra_forbidden":
            loc = loc[:-1]
        msg = {
            "missing": "Required parameter missing",
            "extra_forbidden": "Unexpected parameter",
            "json_invalid": "Malformed JSON",
            "string_too_short": "Value is too short",
            "string_too_long": "Value is too long",
            "greater_than_equal": "Value is below the minimum",
            "less_than_equal": "Value is above the maximum",
        }.get(error["type"], "Invalid request parameter")
        details.append({"loc": loc, "type": error["type"], "msg": msg})
    return JSONResponse(status_code=422, content={"detail": details})


_UPSTREAM_STATUS = {
    FofaErrorCode.PERMISSION_DENIED: 403,
    FofaErrorCode.INVALID_QUERY: 400,
    FofaErrorCode.CURSOR_EXPIRED: 410,
    FofaErrorCode.RATE_LIMITED: 429,
    FofaErrorCode.QUOTA_EXHAUSTED: 429,
    FofaErrorCode.TRANSPORT_ERROR: 503,
}


def _upstream_error(exc: FofaError) -> dict:
    # The upstream body can echo credentials and query text.
    return {**exc.as_dict(), "message": f"FOFA request failed ({exc.code.value})", "alternatives": []}


@app.exception_handler(FofaError)
async def fofa_error_handler(_request, exc: FofaError):
    return JSONResponse(status_code=_UPSTREAM_STATUS.get(exc.code, 502), content={"error": _upstream_error(exc)})


@app.get("/v1/health", tags=["Local checks"], dependencies=[Depends(require_service_auth)])
async def health():
    """Service liveness only. Never contacts FOFA, a model or a target."""
    return {"status": "ok", "version": VERSION}


@app.get("/v1/account", tags=["Catalog"], dependencies=[Depends(require_service_auth)])
async def account():
    async with FofaClient() as client:
        return public_account(await client.account())


@app.get("/v1/fields", tags=["Catalog"], dependencies=[Depends(require_service_auth)])
async def fields():
    return field_catalog()


@app.post("/v1/search", response_model=SearchPage, tags=["Queries"], dependencies=[Depends(require_service_auth)])
async def search(request: SearchRequest):
    async with FofaClient() as client:
        return await client.search_page(request.model_copy(update={"cursor": None, "continuous": False}))


@app.post("/v1/search/next", response_model=SearchPage, tags=["Queries"], dependencies=[Depends(require_service_auth)])
async def search_next(request: SearchRequest):
    if not request.cursor or not request.cursor.strip():
        raise HTTPException(status_code=422, detail="cursor is required")
    async with FofaClient() as client:
        return await client.search_page(request.model_copy(update={"continuous": True}))


@app.get("/v1/hosts/{host}", tags=["Queries"], dependencies=[Depends(require_service_auth)])
async def host_profile(host: str, detail: bool = True):
    async with FofaClient() as client:
        return await client.host_profile(host, detail=detail)


class StatsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    query: str = Field(min_length=1, max_length=4096)
    fields: list[str] = Field(min_length=1, max_length=len(STATS_FIELDS))
    size: int = Field(default=5, ge=1, le=1000)

    @field_validator("fields")
    @classmethod
    def valid_dimensions(cls, fields: list[str]) -> list[str]:
        if set(fields) - STATS_FIELDS:
            raise ValueError("unsupported statistics dimension")
        return list(dict.fromkeys(fields))


@app.post("/v1/stats", tags=["Queries"], dependencies=[Depends(require_service_auth)])
async def stats(request: StatsRequest):
    async with FofaClient() as client:
        return await client.stats(request.query, request.fields, size=request.size)


@app.get("/v1/syntax", tags=["Catalog"], dependencies=[Depends(require_service_auth)])
async def syntax():
    from core.syntax import syntax_catalog

    return syntax_catalog()


@app.get("/v1/rules", tags=["Catalog"], dependencies=[Depends(require_service_auth)])
async def rules(keyword: str = ""):
    from core.rules import rules_catalog

    return rules_catalog(keyword)


async def _run_export(job_id: str, request: ExportRequest) -> None:
    store.update(job_id, status="running")
    try:
        root = output_root()
        root.mkdir(parents=True, exist_ok=True)
        destination = root / f"{job_id}.{request.format}"
        # The public filename is download metadata only. Publish the file after a complete write.
        with TemporaryDirectory(dir=root) as tmp:
            async with FofaClient() as client:
                path, count = await export_pages(client.iter_search(request.search), Path(tmp) / destination.name, request.format)
            path.replace(destination)
        store.update(job_id, status="completed", result={"records": count}, artifact_path=str(destination.resolve()))
    except asyncio.CancelledError:
        store.update(job_id, status="cancelled")
        raise
    except FofaError as exc:
        store.update(job_id, status="failed", error=_upstream_error(exc))
    except Exception:
        store.update(job_id, status="failed", error={"code": "export_error", "message": "Export failed"})


def _download_name(name: str) -> str:
    try:
        return export_filename(name)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="filename must be a plain file name") from exc


@app.post("/v1/exports", tags=["Jobs"], dependencies=[Depends(require_service_auth)])
async def create_export(request: ExportRequest, background: BackgroundTasks):
    """Return a queued job. Use its id to read status and download a completed, unexpired file."""
    if request.filename is not None:
        _download_name(request.filename)
    expires = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=settings.system.artifact_retention_days)
    job = store.create("export", request.model_dump(mode="json"), expires_at=expires.isoformat())
    background.add_task(_run_export, job["id"], request)
    return job


@app.get("/v1/jobs/{job_id}", tags=["Jobs"], dependencies=[Depends(require_service_auth)])
def job_status(job_id: str):
    try:
        job = store.get(job_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="job not found") from exc
    if job.get("expires_at"):
        expires = dt.datetime.fromisoformat(job["expires_at"])
        if expires <= dt.datetime.now(dt.timezone.utc):
            raise HTTPException(status_code=410, detail="job expired")
    return job


@app.get(
    "/v1/artifacts/{job_id}",
    tags=["Jobs"],
    dependencies=[Depends(require_service_auth)],
    response_class=FileResponse,
    responses={
        200: {"content": {"application/octet-stream": {"schema": {"type": "string", "format": "binary"}}}},
        404: {"description": "No completed file"},
        410: {"description": "Expired job"},
    },
)
def artifact(job_id: str):
    job = job_status(job_id)
    if job["status"] != "completed" or not job.get("artifact_path"):
        raise HTTPException(status_code=404, detail="artifact not found")
    path = Path(job["artifact_path"])
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(output_root().resolve())
    except (OSError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=404, detail="artifact not found") from exc
    if path.is_symlink() or not resolved.is_file():
        raise HTTPException(status_code=404, detail="artifact not found")
    filename = resolved.name
    if job["kind"] == "export" and job["payload"].get("filename"):
        filename = _download_name(job["payload"]["filename"])
    return FileResponse(resolved, filename=filename, headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


class AgentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    intent: str = Field(min_length=1, max_length=4000)
    max_records: int = Field(default=1000, ge=1, le=1_000_000)
    max_pages: int = Field(default=10, ge=1, le=10_000)
    size: int = Field(default=100, ge=1, le=10_000)
    ai_fields: bool = False
    web_search: bool | None = None


@app.post("/v1/agent/runs", tags=["Agent"], dependencies=[Depends(require_service_auth)])
async def agent_run(request: AgentRequest):
    """Run synchronously. Check run.error even on HTTP 200. An upstream exception returns job_id and error."""
    job = store.create("agent", request.model_dump(mode="json"))
    store.update(job["id"], status="running")
    try:
        async with aclosing(ProviderRegistry(settings, execution_mode="service")) as registry, FofaClient() as client:
            if (request.ai_fields or requests_vulnerability_assets(request.intent)) and not advisory_only_request(request.intent):
                await client.account()
            result = await FofaAgent(client, ProviderRouter(registry)).run(**request.model_dump())
    except asyncio.CancelledError:
        store.update(job["id"], status="cancelled")
        raise
    except FofaError as exc:
        error = _upstream_error(exc)
        store.update(job["id"], status="failed", error=error)
        return JSONResponse(status_code=_UPSTREAM_STATUS.get(exc.code, 502), content={"job_id": job["id"], "error": error})
    except Exception as exc:
        error = {"code": exc.code if isinstance(exc, ProviderError) else "agent_error", "message": "Agent failed"}
        store.update(job["id"], status="failed", error=error)
        return JSONResponse(status_code=502 if isinstance(exc, ProviderError) else 500, content={"job_id": job["id"], "error": error})
    result = public_agent_run(result)
    status = "completed" if result.error is None else "failed"
    store.update(job["id"], status=status, result=result.model_dump(mode="json"), error=result.error)
    return {"job_id": job["id"], "run": result}


@app.post("/v1/scans/plans", tags=["Approval"], dependencies=[Depends(require_service_auth)])
async def scan_plan(request: ScanPlanRequest):
    if os.getenv("FOFAMAP_ENABLE_SCANNING", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="active scanning is disabled")
    approval = ScanApproval(store, allow_private=settings.system.allow_private_network)
    try:
        job, token = approval.create(request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"plan": job, "approval_token": token}


class ScanExecuteRequest(BaseModel):
    approval_token: str
    install_if_missing: bool = False


@app.post("/v1/scans/{plan_id}/execute", tags=["Approval"], dependencies=[Depends(require_service_auth)])
async def scan_execute(plan_id: str, request: ScanExecuteRequest):
    if os.getenv("FOFAMAP_ENABLE_SCANNING", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="active scanning is disabled")
    approval = ScanApproval(store, allow_private=settings.system.allow_private_network)
    try:
        approval.verify(plan_id, request.approval_token)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    from core.nuclei_install import ensure_installed, needs_setup

    if needs_setup(NucleiScanner().executable):
        if not request.install_if_missing:
            raise HTTPException(status_code=409, detail="Nuclei needs installation. Ask the user for consent first; "
                                "retry with install_if_missing=true only after consent, or install it manually.")
        await ensure_installed(consent=True)
    job = approval.consume(plan_id, request.approval_token)
    store.update(plan_id, status="running")
    try:
        scan = await NucleiScanner().run_plan(
            ScanPlanRequest.model_validate(job["payload"]),
            output_root() / f"scan-{plan_id}",
        )
        return store.update(
            plan_id,
            status="completed",
            artifact_path=str(scan.artifact.resolve()),
            result=scan.to_job_payload(),
        )
    except asyncio.CancelledError:
        store.update(plan_id, status="cancelled")
        raise
    except Exception as exc:
        store.update(plan_id, status="failed", error={"code": "scan_error", "message": "Scan failed"})
        raise HTTPException(status_code=500, detail="Scan failed") from exc


def main() -> None:
    import uvicorn

    uvicorn.run("service.api:app", host=os.getenv("FOFAMAP_BIND_HOST", "127.0.0.1"), port=int(os.getenv("FOFAMAP_PORT", "8000")))


if __name__ == "__main__":
    main()
