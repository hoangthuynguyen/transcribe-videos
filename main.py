import os
import asyncio
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import logging

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import whisper
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Video Transcription Service", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "outputs")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "500")) * 1024 * 1024  # Convert MB to bytes
ALLOWED_EXTENSIONS = os.getenv("ALLOWED_EXTENSIONS", "mp4,mov,avi,mkv,wmv,flv,webm").split(",")
CLEANUP_INTERVAL = int(os.getenv("CLEANUP_INTERVAL", "3600"))

# Create directories if they don't exist
Path(UPLOAD_DIR).mkdir(exist_ok=True)
Path(OUTPUT_DIR).mkdir(exist_ok=True)

# Global variables for tracking processing
processing_tasks: Dict[str, Dict[str, Any]] = {}
whisper_model = None

# Pydantic models
class TranscriptionStatus(BaseModel):
    task_id: str
    status: str  # "processing", "completed", "error"
    progress: int  # 0-100
    message: str
    result_files: List[str] = []

class TranscriptionRequest(BaseModel):
    model_size: str = "base"  # tiny, base, small, medium, large

# Load Whisper model
def load_whisper_model(model_size: str = "base"):
    global whisper_model
    try:
        logger.info(f"Loading Whisper model: {model_size}")
        whisper_model = whisper.load_model(model_size)
        logger.info("Whisper model loaded successfully")
    except Exception as e:
        logger.error(f"Error loading Whisper model: {e}")
        raise HTTPException(status_code=500, detail="Failed to load Whisper model")

# Initialize model on startup
@app.on_event("startup")
async def startup_event():
    load_whisper_model()

# Cleanup function
async def cleanup_old_files():
    """Clean up old files from upload and output directories"""
    current_time = datetime.now().timestamp()
    
    for directory in [UPLOAD_DIR, OUTPUT_DIR]:
        for file_path in Path(directory).glob("*"):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > CLEANUP_INTERVAL:
                    try:
                        file_path.unlink()
                        logger.info(f"Cleaned up old file: {file_path}")
                    except Exception as e:
                        logger.error(f"Error cleaning up file {file_path}: {e}")

# Transcription function
async def transcribe_video(task_id: str, file_path: str, model_size: str = "base"):
    """Transcribe a video file using Whisper"""
    try:
        processing_tasks[task_id]["status"] = "processing"
        processing_tasks[task_id]["progress"] = 10
        processing_tasks[task_id]["message"] = "Starting transcription..."
        
        # Load model if not already loaded or if different size
        global whisper_model
        if whisper_model is None or whisper_model.name != model_size:
            load_whisper_model(model_size)
        
        processing_tasks[task_id]["progress"] = 30
        processing_tasks[task_id]["message"] = "Transcribing audio..."
        
        # Transcribe the video
        result = whisper_model.transcribe(file_path)
        
        processing_tasks[task_id]["progress"] = 80
        processing_tasks[task_id]["message"] = "Saving transcription..."
        
        # Save transcription to file
        output_filename = Path(file_path).stem + "_transcription.txt"
        output_path = Path(OUTPUT_DIR) / output_filename
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result["text"])
        
        processing_tasks[task_id]["progress"] = 100
        processing_tasks[task_id]["status"] = "completed"
        processing_tasks[task_id]["message"] = "Transcription completed successfully"
        processing_tasks[task_id]["result_files"] = [output_filename]
        
        logger.info(f"Transcription completed for task {task_id}")
        
    except Exception as e:
        logger.error(f"Error transcribing video for task {task_id}: {e}")
        processing_tasks[task_id]["status"] = "error"
        processing_tasks[task_id]["message"] = f"Transcription failed: {str(e)}"
        processing_tasks[task_id]["progress"] = 0

# API Routes
@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/upload")
async def upload_videos(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    model_size: str = "base"
):
    """Upload and start transcribing videos"""
    
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    # Validate files
    for file in files:
        if not file.filename:
            raise HTTPException(status_code=400, detail="File must have a filename")
        
        file_extension = Path(file.filename).suffix.lower().lstrip('.')
        if file_extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"File type .{file_extension} not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            )
    
    # Process each file
    task_ids = []
    for file in files:
        task_id = str(uuid.uuid4())
        
        # Save uploaded file
        file_path = Path(UPLOAD_DIR) / f"{task_id}_{file.filename}"
        
        try:
            with open(file_path, "wb") as buffer:
                content = await file.read()
                if len(content) > MAX_FILE_SIZE:
                    raise HTTPException(status_code=413, detail="File too large")
                buffer.write(content)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")
        
        # Initialize task tracking
        processing_tasks[task_id] = {
            "status": "queued",
            "progress": 0,
            "message": "File uploaded, waiting to process...",
            "filename": file.filename,
            "result_files": []
        }
        
        # Start background transcription
        background_tasks.add_task(transcribe_video, task_id, str(file_path), model_size)
        task_ids.append(task_id)
    
    return {"message": "Files uploaded successfully", "task_ids": task_ids}

@app.get("/status/{task_id}")
async def get_transcription_status(task_id: str):
    """Get the status of a transcription task"""
    if task_id not in processing_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TranscriptionStatus(**processing_tasks[task_id])

@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download a transcription file"""
    file_path = Path(OUTPUT_DIR) / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="text/plain"
    )

@app.get("/tasks")
async def get_all_tasks():
    """Get all transcription tasks"""
    return processing_tasks

@app.delete("/cleanup")
async def cleanup_files():
    """Manually trigger cleanup of old files"""
    await cleanup_old_files()
    return {"message": "Cleanup completed"}

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
