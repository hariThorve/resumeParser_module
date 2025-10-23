from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from DocumentParser import ResumeParser

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_RESUME = "resumes"
os.makedirs(UPLOAD_RESUME, exist_ok=True)

resume_parser = ResumeParser()


@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...), user_id: str = Form(...)):
    if not file.filename.endswith(('.pdf', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF, DOCX are allowed.")
    
    user_folder = os.path.join(UPLOAD_RESUME, user_id)
    os.makedirs(user_folder, exist_ok=True)
    
    file_location = os.path.join(user_folder, file.filename)
    
    with open(file_location, "wb") as f:
        f.write(await file.read())
    
    return JSONResponse(content={"message": "Resume uploaded successfully", "file_path": file_location})

@app.get("/details_from_resume")
async def details_from_resume(file_path: str):
    try:
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
            
        parsed_content = resume_parser.parse_resume(file_path)
        jsonParsedContent = ResumeParser.parse_llm_json(parsed_content)

        return jsonParsedContent
        # return JSONResponse(content={"extracted_details": jsonParsedContent})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)