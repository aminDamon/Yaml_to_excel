from pydantic import BaseModel
from typing import List, Dict, Any

class ExcelInput(BaseModel):
    data: List[Dict[str, Any]] 