from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "status": "ok",
                "service": "Personal Finance Assistant API",
                "version": "0.1.0",
            }
        },
    )

    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "status": "ready",
                "service": "Personal Finance Assistant API",
                "dependencies": {"postgresql": "available"},
            }
        },
    )

    status: str
    service: str
    dependencies: dict[str, str]


class InfoResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "name": "Personal Finance Assistant API",
                "version": "0.1.0",
                "environment": "development",
                "api_prefix": "/api/v1",
            }
        },
    )

    name: str
    version: str
    environment: str
    api_prefix: str
