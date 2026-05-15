from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone
from app.core.database import get_db
from app.core.security import SecurityUtils, get_current_user
from app.schemas.user import (
    UserRegisterSchema,
    UserLoginSchema,
    UserResponseSchema,
    TokenResponseSchema
)
from app.services.auth_service import AuthService
from app.core.logging import logger
from app.repositories.audit_repository import AuditRepository

router = APIRouter(prefix="/auth", tags=["auth"])

LOGIN_WINDOW_SECONDS = 5 * 60
LOGIN_MAX_ATTEMPTS = 10
_login_attempts: dict[str, list[float]] = {}


def _get_client_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


def _enforce_login_rate_limit(request: Request):
    ip = _get_client_ip(request) or "unknown"
    now = datetime.now(timezone.utc).timestamp()
    attempts = _login_attempts.get(ip, [])
    attempts = [ts for ts in attempts if (now - ts) <= LOGIN_WINDOW_SECONDS]
    if len(attempts) >= LOGIN_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please try again later.",
            headers={"Retry-After": str(LOGIN_WINDOW_SECONDS)},
        )
    _login_attempts[ip] = attempts
    return ip, now


@router.post("/register")
async def register(
    user_data: UserRegisterSchema,
    db: Session = Depends(get_db),
):
    """Public self-registration is disabled. Use director/admin provisioning flow."""
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Public registration is disabled. Contact an administrator or director to create an account.",
    )


@router.post("/login", response_model=TokenResponseSchema)
async def login(
    login_data: UserLoginSchema,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Login user.

    Rate limiting here is in-memory and per-process only. It is a best-effort
    safeguard for a single application instance, not a substitute for a shared
    or edge-enforced production rate limiter.
    """
    ip = _get_client_ip(request) or "unknown"
    now = datetime.now(timezone.utc).timestamp()
    try:
        ip, now = _enforce_login_rate_limit(request)
        user = AuthService.authenticate(
            db=db,
            email=login_data.email,
            password=login_data.password
        )
        
        # Create token with both roles and user_role
        roles = [role.name for role in user.roles]
        access_token = SecurityUtils.create_access_token(
            data={"sub": str(user.id), "roles": roles, "user_role": user.role.value}
        )
        _login_attempts.pop(ip, None)
        
        logger.info("User logged in user_id=%s role=%s", user.id, user.role.value)
        try:
            AuditRepository.create_audit(
                db=db,
                user_id=user.id,
                action="user_login",
                entity_type="user",
                entity_id=user.id,
                ip=_get_client_ip(request),
            )
        except Exception:
            logger.exception("Failed to write audit log for user_login")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserResponseSchema.model_validate(user)
        }
    except Exception as e:
        if isinstance(e, SQLAlchemyError):
            logger.error("Authentication backend unavailable ip=%s", ip)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication service temporarily unavailable",
            ) from e
        if isinstance(e, HTTPException) and e.status_code == status.HTTP_401_UNAUTHORIZED:
            attempts = _login_attempts.get(ip, [])
            attempts.append(now)
            _login_attempts[ip] = attempts
            logger.warning("Login rejected ip=%s status=%s", ip, e.status_code)
        elif isinstance(e, HTTPException) and e.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            logger.warning("Login rate limited ip=%s", ip)
        else:
            logger.exception("Unexpected login failure ip=%s error_type=%s", ip, type(e).__name__)
        raise


@router.get("/me", response_model=UserResponseSchema)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user info"""
    try:
        user = AuthService.get_user(db, current_user["user_id"])
        return UserResponseSchema.model_validate(user)
    except SQLAlchemyError as e:
        logger.error("Auth user lookup unavailable user_id=%s", current_user["user_id"])
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service temporarily unavailable",
        ) from e


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout user (client-side logout)"""
    logger.info(f"User logged out: {current_user['user_id']}")
    return {"message": "Logged out successfully"}
