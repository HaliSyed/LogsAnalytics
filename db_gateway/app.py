import uvicorn
from fastapi import FastAPI, HTTPException

from db_gateway import manager
from db_gateway.models import (
    ProfileCreate,
    MappingSQL,
    MappingMongo,
    MappingCassandra,
    LogsRequest,
)

app = FastAPI(title="DB Gateway", version="0.1.0")


@app.post("/profiles/test")
def test_profile(body: ProfileCreate):
    result = manager.test_connection(body.dict())
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    return {"ok": True}


@app.post("/profiles")
def create_profile(body: ProfileCreate):
    pid = manager.create_profile(body.dict())
    return {"profile_id": pid}


@app.get("/profiles")
def list_profiles():
    return manager.list_profiles()


@app.get("/profiles/{profile_id}")
def get_profile(profile_id: str):
    data = manager.get_profile(profile_id)
    if not data:
        raise HTTPException(status_code=404, detail="Profile not found")
    # do not expose password
    data.pop("password", None)
    return data


@app.get("/profiles/{profile_id}/tables")
def get_tables(profile_id: str):
    try:
        return manager.list_tables(profile_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/profiles/{profile_id}/schema")
def get_schema(profile_id: str, table: str):
    try:
        return manager.get_schema(profile_id, table)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/profiles/{profile_id}/mapping")
def save_mapping(profile_id: str, mapping: dict):
    manager.save_mapping(profile_id, mapping)
    return {"ok": True}


@app.get("/profiles/{profile_id}/mapping")
def get_mapping(profile_id: str):
    return manager.get_mapping(profile_id)


@app.post("/profiles/{profile_id}/logs")
def fetch_logs(profile_id: str, req: LogsRequest):
    try:
        logs = manager.fetch_logs(profile_id, req.dict())
        return {"logs": logs}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


if __name__ == "__main__":
    uvicorn.run("db_gateway.app:app", host="0.0.0.0", port=9000, reload=True)
