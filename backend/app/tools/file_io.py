import json
import os
from typing import Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool


class FileReadInput(BaseModel):
    file_path: str = Field(description="Path to the file to read")


class FileWriteInput(BaseModel):
    file_path: str = Field(description="Path to the file to write")
    content: str = Field(description="Content to write to the file")


class FileReadTool(BaseTool):
    name: str = "file_read"
    description: str = "Read the contents of a file from the local filesystem."
    args_schema: Type[BaseModel] = FileReadInput

    def _run(self, file_path: str) -> str:
        try:
            safe_path = os.path.normpath(file_path)
            if not os.path.exists(safe_path):
                return json.dumps({"error": f"File not found: {file_path}"})
            if not os.path.isfile(safe_path):
                return json.dumps({"error": f"Path is not a file: {file_path}"})
            with open(safe_path, "r", encoding="utf-8") as f:
                content = f.read()
            return json.dumps({"file_path": file_path, "content": content, "size_bytes": len(content)}, indent=2)
        except Exception as e:
            return json.dumps({"error": f"Error reading file: {str(e)}", "file_path": file_path})


class FileWriteTool(BaseTool):
    name: str = "file_write"
    description: str = "Write content to a file on the local filesystem."
    args_schema: Type[BaseModel] = FileWriteInput

    def _run(self, file_path: str, content: str) -> str:
        try:
            safe_path = os.path.normpath(file_path)
            safe_dir = os.path.dirname(safe_path)
            if safe_dir and not os.path.exists(safe_dir):
                os.makedirs(safe_dir, exist_ok=True)
            with open(safe_path, "w", encoding="utf-8") as f:
                f.write(content)
            return json.dumps({"file_path": file_path, "status": "written", "size_bytes": len(content)}, indent=2)
        except Exception as e:
            return json.dumps({"error": f"Error writing file: {str(e)}", "file_path": file_path})
