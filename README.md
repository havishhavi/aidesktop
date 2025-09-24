# AI Desktop Login App

A complete replica of the Login Sample App, designed to run locally without Docker.

## Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- Git (optional)

## Quick Start

### Option 1: Automated Setup (Windows)
```bash
# Double-click or run from command prompt
start.bat
```

### Option 2: Manual Setup

#### 1. Database Setup
```sql
-- Create database
CREATE DATABASE aidesktop_db;
CREATE USER aidesktop_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE aidesktop_db TO aidesktop_user;
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example and modify)
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
echo "VITE_API_URL=http://localhost:8000" >> .env

# Start development server
npm run dev
```

## Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/aidesktop_db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
SSO_REDIRECT_URL=http://localhost:8000/api/auth/callback/google
FRONTEND_URL=http://localhost:5173
ENVIRONMENT=development
```

### Frontend (.env)
```
VITE_API_BASE_URL=http://localhost:8000
VITE_API_URL=http://localhost:8000
```

## Features

- User Registration & Login
- JWT Token Authentication
- Password Hashing with bcrypt
- User Profile Management
- Google SSO Integration (optional)
- Protected Routes
- Responsive Design with Tailwind CSS
- Database Migrations with Alembic

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/login/google` - Initiate Google SSO
- `GET /api/auth/callback/google` - Google SSO callback

### User Management  
- `GET /api/users/me` - Get current user profile
- `PUT /api/users/me` - Update current user profile
- `DELETE /api/users/me` - Deactivate user account

### Health Check
- `GET /` - Root endpoint
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation

## Development

### Database Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Downgrade migration
alembic downgrade -1
```

### Testing
```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests  
cd frontend
npm test
```

## Production Deployment

1. Update environment variables for production
2. Set up SSL certificates
3. Configure reverse proxy (nginx/Apache)
4. Set up process manager (PM2/systemd)
5. Configure database backups

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check database credentials in .env
   - Verify database exists

2. **Port Already in Use**
   - Backend: Change port in uvicorn command
   - Frontend: Set port in vite.config.js

3. **Module Import Errors**
   - Ensure virtual environment is activated
   - Install dependencies: `pip install -r requirements.txt`

4. **CORS Issues**
   - Update ALLOWED_ORIGINS in backend .env
   - Check frontend API URL configuration

## Support

For issues and questions, check the logs:
- Backend: Console output from uvicorn
- Frontend: Browser console and network tab
- Database: PostgreSQL logs

## License

This project is licensed under the MIT License.