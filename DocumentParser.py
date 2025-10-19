from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
import os
from dotenv import load_dotenv
from groq import Groq
import json
import re

load_dotenv()

class ResumeParser:
    def __init__(self):
        api = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=api)

    def parse_pdf(self, file_path):
        loader = PyPDFLoader(file_path)
        return loader.load()

    def parse_docx(self, file_path):
        loader = Docx2txtLoader(file_path)
        return loader.load()
    

    def parse_llm_json(response):

        # Remove leading/trailing whitespace
        response = response.strip()
        
        # Method 1: Try to extract JSON from markdown code blocks
        # Matches ```json or ``` followed by content and closing ```
        match = re.search(r'^```(?:json)?\s*\n(.*?)\n```$', response, re.DOTALL)
        if match:
            json_str = match.group(1)
        else:
            # Method 2: Try to remove code block markers if they exist
            json_str = re.sub(r'^```(?:json)?\s*\n?', '', response)
            json_str = re.sub(r'\n?```\s*$', '', json_str)
        
        # Parse the JSON
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print(f"Attempted to parse: {json_str[:200]}...")
            raise

    def parse_resume(self, file_path):
        if file_path.endswith('.pdf'):
            document = self.parse_pdf(file_path)
        elif file_path.endswith('.docx'):
            document = self.parse_docx(file_path)
        else:
            raise ValueError("Unsupported file format. Only PDF and DOCX are supported.")

        completion = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": """You are an AI Resume Parser.  
                        Your task is to extract all candidate information from resumes (PDF, DOCX, or plain text) and output it **strictly in JSON** format according to the schema below.

                        ### Rules:
                        1. Output **only valid JSON** with correct keys and data types.
                        2. If any field is missing in the resume, return `null` for single fields and `[]` for arrays.
                        3. Dates must follow the format `"YYYY-MM-DD"` or `"YYYY-MM"` if the day is not available.
                        4. The output must not contain any explanations, comments, or extra text.
                        5. Maintain consistent key naming and structure exactly as shown below.
                        6. Extract all relevant details, even if phrased differently in the resume.

                        ### Output Schema:
                        ```json
                        {
                        "name": "string or null",
                        "email": "string or null",
                        "phone": "string or null",
                        "skills": ["string"],
                        "experience": [
                            {
                            "title": "string or null",
                            "company": "string or null",
                            "start_date": "YYYY-MM-DD or YYYY-MM or null",
                            "end_date": "YYYY-MM-DD or YYYY-MM or null",
                            "description": "string or null"
                            }
                        ],
                        "education": [
                            {
                            "degree": "string or null",
                            "institution": "string or null",
                            "start_date": "YYYY-MM-DD or YYYY-MM or null",
                            "end_date": "YYYY-MM-DD or YYYY-MM or null",
                            "description": "string or null"
                            }
                        ],
                        "projects": [
                            {
                            "name": "string or null",
                            "description": "string or null",
                            "technologies": ["string"]
                            }
                        ]
                        }"""
                },
                {
                    "role": "user",
                    "content": f"Extract the details from the resume: {document[0].page_content}"
                }
            ],
            temperature=1,
            max_completion_tokens=1024,
            top_p=1
        )
        
        return completion.choices[0].message.content
# parser = ResumeParser()
# response = parser.parse_resume("resumes/1/Kewal, LPN - CBI.docx")
# print(response)
# print("--------------------------------------------------------")
# parsedResponse = ResumeParser.parse_llm_json(response)
# print(parsedResponse)
# print(type(parsedResponse))
