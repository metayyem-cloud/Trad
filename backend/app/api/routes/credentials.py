from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.settings import ConnectionTestResult, CredentialIn, CredentialOut
from app.services import settings_service
from app.services.connections import test_provider

router = APIRouter(prefix="/credentials", tags=["credentials"])


def _to_out(cred) -> CredentialOut:
    return CredentialOut(
        name=cred.name,
        provider=cred.provider,
        masked_preview=cred.masked_preview,
        status=cred.status,
        last_success_at=cred.last_success_at,
        last_error=cred.last_error,
    )


@router.get("", response_model=list[CredentialOut])
async def list_credentials(db: AsyncSession = Depends(get_db)) -> list[CredentialOut]:
    # Only masked previews leave the backend. Plaintext secrets are never serialized.
    return [_to_out(c) for c in await settings_service.get_credentials(db)]


@router.put("", response_model=CredentialOut)
async def upsert_credential(body: CredentialIn, db: AsyncSession = Depends(get_db)) -> CredentialOut:
    if not body.value.strip():
        raise HTTPException(status_code=422, detail="Credential value must not be empty.")
    try:
        cred = await settings_service.upsert_credential(db, body.name, body.value.strip())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _to_out(cred)


@router.post("/test/{provider}", response_model=ConnectionTestResult)
async def test_connection(provider: str, db: AsyncSession = Depends(get_db)) -> ConnectionTestResult:
    ok, message = await test_provider(db, provider)
    return ConnectionTestResult(provider=provider, ok=ok, message=message)
