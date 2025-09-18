SCODSS Backend (FastAPI)

This adds a minimal Python backend for the SCODSS static site without a database. It serves the mirrored frontend and provides in-memory + file-backed endpoints for submissions and status tracking.

Quick start

- Create and activate a virtualenv (auto bootstrapped):

```bash
python3 -m venv /workspace/scodss/venv --without-pip
curl -sS https://bootstrap.pypa.io/get-pip.py -o /workspace/scodss/get-pip.py
/workspace/scodss/venv/bin/python /workspace/scodss/get-pip.py
/workspace/scodss/venv/bin/pip install -r /workspace/scodss/backend/requirements.txt
```

- Run server:

```bash
/workspace/scodss/backend/run.sh
```

- Open: http://localhost:8000/

API

- POST `/api/submit`: multipart/form-data
  - fields: `fullname, age, contact, sex, address, gname?, gcontact?`
  - files: `scid, govid, barangay?, medical?, birth?`
  - response: `{ id: string }`

- GET `/api/status/{id}`: returns `{ id, status, info }`

- GET `/api/admin/submissions`: list all submissions

- POST `/api/admin/submissions/{id}/status` form fields: `status`, `notes?`

Uploads are saved to `/workspace/scodss/uploads`. Data is stored in-memory only (resets on restart).
