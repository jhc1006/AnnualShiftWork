from urllib.parse import quote
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.export_service import generate_excel_schedule, generate_pdf_schedule

router = APIRouter()

@router.get("/excel/{year}")
def export_excel(year: int, db: Session = Depends(get_db)):
    """
    특정 연도의 4조 3교대 연간 근무표를 서식화된 Excel 파일(.xlsx)로 다운로드합니다.
    """
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="유효한 연도를 입력하세요.")

    excel_buffer = generate_excel_schedule(year, db)
    filename = f"shift_schedule_{year}.xlsx"
    encoded_filename = quote(filename)

    return StreamingResponse(
        excel_buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
    )

@router.get("/pdf/{year}")
def export_pdf(year: int, db: Session = Depends(get_db)):
    """
    특정 연도의 4조 3교대 근무표를 PDF 문서로 다운로드합니다.
    """
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="유효한 연도를 입력하세요.")

    pdf_buffer = generate_pdf_schedule(year, db)
    filename = f"shift_schedule_{year}.pdf"
    encoded_filename = quote(filename)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
    )
