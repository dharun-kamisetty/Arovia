#!/bin/bash

# Start the backend
echo "Starting backend..."
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
cd ..

# Start the frontend
echo "Starting frontend..."
npm start &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"

# Wait for both processes to finish
wait $BACKEND_PID
wait $FRONTEND_PID
