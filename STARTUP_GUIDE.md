# Starting the AWS Decision Referee Application

The application requires **both the backend and frontend servers** to be running simultaneously for full functionality.

## Quick Start (Recommended)

### Option 1: Using Python Script (Cross-Platform)
```bash
python run_all_services.py
```

This will start both servers automatically in one command:
- **Frontend**: http://localhost:8000
- **Backend API**: http://localhost:5000/api

### Option 2: Using Batch File (Windows Only)
```bash
start_all.bat
```

This will open both servers in separate command windows.

## Manual Start (If Needed)

If you need to start the servers separately:

### Terminal 1: Start Backend Server
```bash
cd backend
python app.py
```
Backend runs on: http://localhost:5000/api

### Terminal 2: Start Frontend Server
```bash
cd frontend
python -m http.server 8000
```
Frontend runs on: http://localhost:8000

---

## Important Notes

⚠️ **Both servers must be running** for the application to work properly. When you click "Analyze Options" on the frontend, it communicates with the backend API at `http://localhost:5000/api/analyze`.

### Common Issues

1. **"Analyze Options" button shows no output**
   - Check if both servers are running
   - Verify the browser console for any error messages
   - Ensure port 5000 and 8000 are not in use by other applications

2. **Port already in use**
   - If port 5000 is in use: Modify the backend startup command
   - If port 8000 is in use: Change to a different port, e.g., `python -m http.server 8001`

3. **CORS errors**
   - The backend has CORS enabled, so cross-origin requests should work
   - If you still see CORS errors, check the backend logs

---

## Architecture

- **Frontend**: Static HTML/CSS/JavaScript served on port 8000
- **Backend**: Flask REST API on port 5000
- **Communication**: Frontend makes AJAX calls to backend API

The frontend sends analysis requests to `http://localhost:5000/api/analyze` and displays the results returned by the backend.
