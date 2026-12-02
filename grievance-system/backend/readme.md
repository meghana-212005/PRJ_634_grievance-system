Grievance Management System — Backend

Backend API for the Blockchain-Based Public Service Delivery and Citizen Grievance Management System (PRJ_634).

Tech Stack
1. FastAPI (Python)
2. MongoDB (via PyMongo)
3. JWT Authentication (python-jose, passlib + bcrypt)
4. NLP Classification: Transformer-based zero-shot classification (facebook/bart-large-mnli)
 Setup Instructions

1. Navigate to the backend folder:
   cd backend

2. Create a virtual environment:
   python -m venv venv

3. Activate the virtual environment:
   - Windows: venv\Scripts\activate
   - Mac/Linux: source venv/bin/activate

4. Install dependencies:
   pip install -r requirements.txt

5. Create a `.env` file in the backend folder with:
   MONGO_URI=your_mongodb_connection_string
   JWT_SECRET=your_secret_key

6. Run the server:
   uvicorn app.main:app --reload

7. Access the API docs at:
   http://127.0.0.1:8000/docs

API Endpoints
Authentication
1. POST /login/register/citizen — Register a new citizen
2. POST /login/register/admin — Register a new admin
3. POST /login/citizen — Citizen login (returns JWT)
4. POST /login/admin — Admin login (returns JWT)

Grievances
1. POST /submit-grievance — Submit a new grievance
2. GET /my-grievances?citizen_id={id} — Get grievances submitted by a citizen
3. GET /all-grievances — Get all grievances (admin)
4. PATCH /grievance/{grievance_id}/status — Update grievance status

Current Status
1. Authentication and grievance CRUD: implemented and functional
2. NLP classification service: implemented standalone, not yet wired into submission flow
3. Async queue (Celery + Redis): planned, not yet implemented
4. Blockchain logging: planned, not yet implemented

Project Structure
backend/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── schemas.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── citizens.py
│   │   ├── admins.py
│   │   ├── grievances.py
│   │   └── grievance_api.py
│   └── services/
│       └── nlp_service.py
├── requirements.txt
├── .env
└── README.md