from fastapi import APIRouter, Response
from app.schemas.excel import ExcelInput
from app.utils.excel import create_excel_file

router = APIRouter()

@router.post("/to-excel", response_class=Response)
def to_excel(data: ExcelInput):
    file_bytes = create_excel_file(data)
    return Response(content=file_bytes, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet") 