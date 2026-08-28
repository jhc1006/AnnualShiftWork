import io
import calendar
from datetime import date
from sqlalchemy.orm import Session
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from app.services.schedule_service import get_year_schedule, get_year_stats

# Colors
FILL_COLORS = {
    'A': PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),  # 주간
    'B': PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid"),  # 야간
    'C': PatternFill(start_color="EDE9FE", end_color="EDE9FE", fill_type="solid"),  # 새벽
    '휴': PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid"), # 휴무
    'HEADER': PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid"),
    'TEAM_HEADER': PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid"),
    'SAT': PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid"),
    'SUN': PatternFill(start_color="FEF2F2", end_color="FEF2F2", fill_type="solid"),
}

FONT_COLORS = {
    'A': Font(name="Malgun Gothic", size=10, bold=True, color="92400E"),
    'B': Font(name="Malgun Gothic", size=10, bold=True, color="0369A1"),
    'C': Font(name="Malgun Gothic", size=10, bold=True, color="6D28D9"),
    '휴': Font(name="Malgun Gothic", size=10, bold=False, color="64748B"),
    'TITLE': Font(name="Malgun Gothic", size=14, bold=True, color="0F172A"),
    'HEADER': Font(name="Malgun Gothic", size=9, bold=True, color="334155"),
    'SAT': Font(name="Malgun Gothic", size=9, bold=True, color="2563EB"),
    'SUN': Font(name="Malgun Gothic", size=9, bold=True, color="DC2626"),
}

THIN_BORDER = Border(
    left=Side(style='thin', color='CBD5E1'),
    right=Side(style='thin', color='CBD5E1'),
    top=Side(style='thin', color='CBD5E1'),
    bottom=Side(style='thin', color='CBD5E1')
)

CENTER_ALIGN = Alignment(horizontal='center', vertical='center')

def generate_excel_schedule(year: int, db: Session) -> io.BytesIO:
    wb = openpyxl.Workbook()
    ws_main = wb.active
    ws_main.title = f"{year}년 연간 근무표"
    ws_main.views.sheetView[0].showGridLines = True

    year_data = get_year_schedule(year, db)
    stats_data = get_year_stats(year, db)

    # 1. Main Sheet: 1월 ~ 12월 2단 헤더 테이블 순차 생성
    current_row = 2

    # Title
    ws_main.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=33)
    title_cell = ws_main.cell(row=current_row, column=2, value=f"{year}년 4조 3교대 (6근 2휴) 연간 근무표")
    title_cell.font = Font(name="Malgun Gothic", size=16, bold=True, color="1E293B")
    title_cell.alignment = Alignment(horizontal='left', vertical='center')
    current_row += 2

    for month_data in year_data.months:
        month = month_data.month
        days_in_month = month_data.days_in_month

        # Month Title
        ws_main.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=33)
        m_title = ws_main.cell(row=current_row, column=2, value=f"▶ {month}월 ({days_in_month}일)")
        m_title.font = FONT_COLORS['TITLE']
        current_row += 1

        # Header 1: Days
        ws_main.cell(row=current_row, column=2, value="구분").alignment = CENTER_ALIGN
        ws_main.cell(row=current_row, column=2).font = FONT_COLORS['HEADER']
        ws_main.cell(row=current_row, column=2).fill = FILL_COLORS['TEAM_HEADER']
        ws_main.cell(row=current_row, column=2).border = THIN_BORDER

        for d in range(1, 32):
            col = d + 2
            cell = ws_main.cell(row=current_row, column=col)
            cell.border = THIN_BORDER
            cell.alignment = CENTER_ALIGN

            if d <= days_in_month:
                cell.value = f"{d}일"
                dt = date(year, month, d)
                w = dt.weekday()
                if w == 5:
                    cell.font = FONT_COLORS['SAT']
                    cell.fill = FILL_COLORS['SAT']
                elif w == 6:
                    cell.font = FONT_COLORS['SUN']
                    cell.fill = FILL_COLORS['SUN']
                else:
                    cell.font = FONT_COLORS['HEADER']
                    cell.fill = FILL_COLORS['HEADER']
            else:
                cell.value = "-"
                cell.font = Font(name="Malgun Gothic", size=9, color="CBD5E1")
                cell.fill = PatternFill(start_color="F8FAFC", fill_type="solid")

        current_row += 1

        # Header 2: Weekdays
        ws_main.cell(row=current_row, column=2, value="요일").alignment = CENTER_ALIGN
        ws_main.cell(row=current_row, column=2).font = FONT_COLORS['HEADER']
        ws_main.cell(row=current_row, column=2).fill = FILL_COLORS['TEAM_HEADER']
        ws_main.cell(row=current_row, column=2).border = THIN_BORDER

        for d in range(1, 32):
            col = d + 2
            cell = ws_main.cell(row=current_row, column=col)
            cell.border = THIN_BORDER
            cell.alignment = CENTER_ALIGN

            if d <= days_in_month:
                dt = date(year, month, d)
                w = dt.weekday()
                cell.value = ['월', '화', '수', '목', '금', '토', '일'][w]
                if w == 5:
                    cell.font = FONT_COLORS['SAT']
                    cell.fill = FILL_COLORS['SAT']
                elif w == 6:
                    cell.font = FONT_COLORS['SUN']
                    cell.fill = FILL_COLORS['SUN']
                else:
                    cell.font = FONT_COLORS['HEADER']
                    cell.fill = FILL_COLORS['HEADER']
            else:
                cell.value = "-"
                cell.font = Font(name="Malgun Gothic", size=9, color="CBD5E1")
                cell.fill = PatternFill(start_color="F8FAFC", fill_type="solid")

        current_row += 1

        # Teams Rows
        for team in month_data.teams:
            team_cell = ws_main.cell(row=current_row, column=2, value=team.team_name)
            team_cell.font = Font(name="Malgun Gothic", size=10, bold=True, color="334155")
            team_cell.fill = FILL_COLORS['TEAM_HEADER']
            team_cell.border = THIN_BORDER
            team_cell.alignment = CENTER_ALIGN

            for d in range(1, 32):
                col = d + 2
                cell = ws_main.cell(row=current_row, column=col)
                cell.border = THIN_BORDER
                cell.alignment = CENTER_ALIGN

                if d <= days_in_month:
                    shift_code = team.shifts[d - 1]
                    cell.value = shift_code
                    cell.font = FONT_COLORS.get(shift_code, Font(name="Malgun Gothic", size=10))
                    cell.fill = FILL_COLORS.get(shift_code, PatternFill(fill_type=None))
                else:
                    cell.value = ""
                    cell.fill = PatternFill(start_color="F8FAFC", fill_type="solid")

            current_row += 1

        current_row += 2  # Spacing between months

    # Adjust Column Widths
    ws_main.column_dimensions['B'].width = 10
    for col_idx in range(3, 34):
        col_letter = get_column_letter(col_idx)
        ws_main.column_dimensions[col_letter].width = 4.2

    # 2. Stats Sheet
    ws_stats = wb.create_sheet(title=f"{year}년 연간 통계")
    ws_stats.views.sheetView[0].showGridLines = True

    ws_stats.merge_cells("B2:I2")
    st_title = ws_stats.cell(row=2, column=2, value=f"{year}년 조별 연간 근무 통계 요약")
    st_title.font = Font(name="Malgun Gothic", size=15, bold=True, color="1E293B")

    headers = ["조 구분", "총 일수", "주간(A) 일수", "야간(B) 일수", "새벽(C) 일수", "휴무(휴) 일수", "총 근무일수", "총 근무시간(h)"]
    for i, h in enumerate(headers, start=2):
        cell = ws_stats.cell(row=4, column=i, value=h)
        cell.font = Font(name="Malgun Gothic", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
        cell.alignment = CENTER_ALIGN
        cell.border = THIN_BORDER

    for idx, stat in enumerate(stats_data.stats, start=5):
        row_vals = [
            stat.team_name, stat.total_days, stat.shift_a_days, stat.shift_b_days,
            stat.shift_c_days, stat.off_days, stat.total_work_days, stat.total_work_hours
        ]
        for col_idx, val in enumerate(row_vals, start=2):
            c = ws_stats.cell(row=idx, column=col_idx, value=val)
            c.font = Font(name="Malgun Gothic", size=10)
            c.alignment = CENTER_ALIGN
            c.border = THIN_BORDER
            if col_idx == 2:
                c.font = Font(name="Malgun Gothic", size=10, bold=True)
                c.fill = FILL_COLORS['TEAM_HEADER']

    for col_idx in range(2, 10):
        col_letter = get_column_letter(col_idx)
        ws_stats.column_dimensions[col_letter].width = 16

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer

def generate_pdf_schedule(year: int, db: Session) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=20,
        rightMargin=20,
        topMargin=20,
        bottomMargin=20
    )

    year_data = get_year_schedule(year, db)
    stats_data = get_year_stats(year, db)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name='TitleStyle',
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E293B'),
        alignment=1
    )

    sub_style = ParagraphStyle(
        name='SubStyle',
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748B'),
        alignment=1
    )

    elements = []
    elements.append(Paragraph(f"{year} 4-Team 3-Shift Annual Schedule", title_style))
    elements.append(Paragraph("Cycle: 6 Days Work (A*6, B*6, C*6) - 2 Days Off / Total 24 Days Period", sub_style))
    elements.append(Spacer(1, 15))

    # Stats Table
    stat_headers = ["Team", "Total Days", "Day (A)", "Swing (B)", "Night (C)", "Off", "Total Work Days", "Total Work Hours"]
    stat_rows = [stat_headers]
    for s in stats_data.stats:
        stat_rows.append([
            f"Team {s.team_id}",
            str(s.total_days),
            str(s.shift_a_days),
            str(s.shift_b_days),
            str(s.shift_c_days),
            str(s.off_days),
            str(s.total_work_days),
            f"{s.total_work_hours:.0f}h"
        ])

    stat_table = Table(stat_rows, colWidths=[90]*8)
    stat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
    ]))
    elements.append(stat_table)
    elements.append(Spacer(1, 20))

    # Sample Month Tables (e.g. Q1 preview in PDF)
    month_header_style = ParagraphStyle(
        name='MonthTitle',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0F172A')
    )

    for month_data in year_data.months[:3]: # First 3 months in PDF preview
        elements.append(Paragraph(f"Month {month_data.month} ({month_data.days_in_month} Days)", month_header_style))
        elements.append(Spacer(1, 6))

        headers_day = ["Team"] + [str(d) for d in range(1, month_data.days_in_month + 1)]
        grid_rows = [headers_day]
        for t in month_data.teams:
            grid_rows.append([f"Team {t.team_id}"] + t.shifts[:month_data.days_in_month])

        col_w = [48] + [22] * month_data.days_in_month
        m_table = Table(grid_rows, colWidths=col_w)
        m_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F1F5F9')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ]))
        elements.append(m_table)
        elements.append(Spacer(1, 12))

    doc.build(elements)
    buffer.seek(0)
    return buffer
