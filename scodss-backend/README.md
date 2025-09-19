SCODSS Backend (FastAPI)

Run locally

1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   pip install -r requirements.txt
3. Start the server:
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Endpoints

- GET /health: Health check
- POST /api/submissions/: Create submission (multipart form; fields: full_name, contact_number, address, document_type, notes?; file optional)
- GET /api/submissions/: List submissions
- GET /api/submissions/{id}: Get one submission
- GET /api/submissions/{id}/file: Download uploaded file
- POST /api/admin/login: Returns a demo token
- PATCH /api/admin/submissions/{id}: Update fields (requires Authorization: Bearer dev-admin-token)

Notes

- No database. Data is in-memory and resets on restart; files saved under uploads/.
- CORS is open (*) for development.
