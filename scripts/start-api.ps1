# Run FastAPI from project root
Set-Location $PSScriptRoot\..
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
