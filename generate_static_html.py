#!/usr/bin/env python3
"""
Generate Static HTML Shift Schedule for 4-Team 3-Shift System
Usage: python3 generate_static_html.py [YEAR]
Output: shift_schedule_[YEAR].html
"""

import sys
import calendar
from datetime import date, timedelta

ANCHOR_DATE = date(2026, 1, 1)

CYCLE_PATTERN = (
    ['A'] * 6 + ['휴'] * 2 +
    ['B'] * 6 + ['휴'] * 2 +
    ['C'] * 6 + ['휴'] * 2
)

TEAM_OFFSETS = {
    1: 0,
    2: 8,
    3: 16,
    4: 22
}

WEEKDAYS_KR = ['월', '화', '수', '목', '금', '토', '일']

def get_shift_code(target_date: date, team_id: int) -> str:
    delta_days = (target_date - ANCHOR_DATE).days
    offset = TEAM_OFFSETS.get(team_id, 0)
    cycle_idx = (delta_days + offset) % 24
    if cycle_idx < 0:
        cycle_idx += 24
    return CYCLE_PATTERN[cycle_idx]

def generate_html(year: int) -> str:
    # Compute Statistics
    stats = {
        1: {"name": "1조", "A": 0, "B": 0, "C": 0, "휴": 0},
        2: {"name": "2조", "A": 0, "B": 0, "C": 0, "휴": 0},
        3: {"name": "3조", "A": 0, "B": 0, "C": 0, "휴": 0},
        4: {"name": "4조", "A": 0, "B": 0, "C": 0, "휴": 0},
    }

    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)
    curr = start_date
    while curr <= end_date:
        for t in range(1, 5):
            code = get_shift_code(curr, t)
            stats[t][code] += 1
        curr += timedelta(days=1)

    html_parts = []
    html_parts.append(f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{year}년 4조 3교대 6근 2휴 연간 근무표</title>
<style>
  * {{
    box-sizing: border-box;
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Malgun Gothic", "맑은 고딕", sans-serif;
    background-color: #f4f6f9;
    margin: 0;
    padding: 20px;
    color: #333;
  }}
  .container {{
    max-width: 1400px;
    margin: 0 auto;
  }}
  .header-area {{
    text-align: center;
    margin-bottom: 24px;
  }}
  h1 {{
    color: #1e293b;
    margin: 0 0 8px 0;
    font-size: 26px;
  }}
  .subtitle {{
    color: #64748b;
    font-size: 14px;
    margin-bottom: 16px;
  }}
  .legend {{
    display: flex;
    justify-content: center;
    gap: 15px;
    margin-bottom: 25px;
    flex-wrap: wrap;
  }}
  .legend-item {{
    display: flex;
    align-items: center;
    font-size: 13px;
    font-weight: 500;
  }}
  .legend-badge {{
    width: 28px;
    height: 24px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
    margin-right: 6px;
    font-weight: bold;
    font-size: 12px;
  }}

  /* Stats Section */
  .stats-wrapper {{
    background: #ffffff;
    border-radius: 10px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
    margin-bottom: 30px;
    padding: 16px 20px 20px 20px;
    overflow-x: auto;
  }}
  .stats-title {{
    font-size: 16px;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .stats-title::before {{
    content: "";
    display: inline-block;
    width: 4px;
    height: 16px;
    background: #2563eb;
    border-radius: 2px;
  }}
  table.stats-table {{
    width: 100%;
    border-collapse: collapse;
    text-align: center;
    font-size: 13px;
  }}
  table.stats-table th, table.stats-table td {{
    border: 1px solid #e2e8f0;
    padding: 8px 12px;
  }}
  table.stats-table th {{
    background-color: #3b82f6;
    color: #ffffff;
    font-weight: 600;
  }}
  table.stats-table td {{
    background-color: #ffffff;
  }}
  table.stats-table td.team-name {{
    font-weight: bold;
    background-color: #f8fafc;
  }}

  /* Month Grid */
  .month-grid-wrapper {{
    background: #ffffff;
    border-radius: 10px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
    margin-bottom: 30px;
    padding: 16px 20px 20px 20px;
    overflow-x: auto;
  }}
  .month-title {{
    font-size: 16px;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .month-title::before {{
    content: "";
    display: inline-block;
    width: 4px;
    height: 16px;
    background: #2563eb;
    border-radius: 2px;
  }}
  table.shift-table {{
    width: 100%;
    border-collapse: collapse;
    text-align: center;
    font-size: 12px;
    min-width: 900px;
  }}
  table.shift-table th, table.shift-table td {{
    border: 1px solid #e2e8f0;
    padding: 6px 2px;
  }}
  /* Header 1 (Days) */
  table.shift-table thead tr:first-child th {{
    background-color: #f1f5f9;
    color: #334155;
    font-weight: 600;
  }}
  /* Header 2 (Weekdays) */
  table.shift-table thead tr:nth-child(2) th {{
    background-color: #f8fafc;
    color: #64748b;
    font-weight: 500;
    font-size: 11px;
  }}
  table.shift-table th.col-team {{
    width: 60px;
    background-color: #e2e8f0 !important;
    color: #1e293b;
    font-weight: 700;
  }}
  table.shift-table td.cell-team {{
    background-color: #f8fafc;
    font-weight: 700;
    color: #334155;
  }}
  
  /* Weekday colors */
  th.sat, td.sat-col {{
    color: #2563eb;
  }}
  th.sun, td.sun-col {{
    color: #dc2626;
  }}

  /* Shift Badges / Colors */
  .shift-A {{
    background-color: #fef3c7;
    color: #b45309;
    font-weight: 600;
  }}
  .shift-B {{
    background-color: #e0f2fe;
    color: #0369a1;
    font-weight: 600;
  }}
  .shift-C {{
    background-color: #ede9fe;
    color: #6d28d9;
    font-weight: 600;
  }}
  .shift-휴 {{
    background-color: #f1f5f9;
    color: #94a3b8;
    font-weight: normal;
  }}
  .empty-cell {{
    background-color: #fafafa;
    border-color: #f1f5f9;
  }}

  @media print {{
    body {{
      background-color: #fff;
      padding: 0;
    }}
    .month-grid-wrapper, .stats-wrapper {{
      box-shadow: none;
      border: 1px solid #ccc;
      page-break-inside: avoid;
    }}
  }}
</style>
</head>
<body>

<div class="container">
  <div class="header-area">
    <h1>{year}년 4조 3교대 (6근 2휴) 연간 근무표</h1>
    <div class="subtitle">기준: 2026년 1월 1일 (1조 주간 1일차) | 24일 주기 순환 매트릭스</div>

    <div class="legend">
      <div class="legend-item"><span class="legend-badge shift-A">A</span> 주간 (Day 07:00 ~ 15:00)</div>
      <div class="legend-item"><span class="legend-badge shift-B">B</span> 야간/오후 (Swing 15:00 ~ 23:00)</div>
      <div class="legend-item"><span class="legend-badge shift-C">C</span> 새벽/심야 (Night 23:00 ~ 07:00)</div>
      <div class="legend-item"><span class="legend-badge shift-휴">휴</span> 휴무 (Off)</div>
    </div>
  </div>

  <!-- Annual Statistics -->
  <div class="stats-wrapper">
    <div class="stats-title">{year}년 조별 연간 근무 통계 요약</div>
    <table class="stats-table">
      <thead>
        <tr>
          <th>조 구분</th>
          <th>총 일수</th>
          <th>주간(A) 일수</th>
          <th>야간(B) 일수</th>
          <th>새벽(C) 일수</th>
          <th>휴무(휴) 일수</th>
          <th>총 근무일수</th>
          <th>총 근무시간(h)</th>
        </tr>
      </thead>
      <tbody>""")

    is_leap = calendar.isleap(year)
    total_year_days = 366 if is_leap else 365

    for t in range(1, 5):
        s = stats[t]
        work_days = s["A"] + s["B"] + s["C"]
        work_hours = work_days * 8
        html_parts.append(f"""
        <tr>
          <td class="team-name">{s["name"]}</td>
          <td>{total_year_days}일</td>
          <td>{s["A"]}일</td>
          <td>{s["B"]}일</td>
          <td>{s["C"]}일</td>
          <td>{s["휴"]}일</td>
          <td><strong>{work_days}일</strong></td>
          <td><strong>{work_hours}h</strong></td>
        </tr>""")

    html_parts.append("""
      </tbody>
    </table>
  </div>""")

    # Monthly Grids
    for m in range(1, 13):
        days_in_month = calendar.monthrange(year, m)[1]
        html_parts.append(f"""
  <div class="month-grid-wrapper">
    <div class="month-title">{m}월 ({days_in_month}일)</div>
    <table class="shift-table">
      <thead>
        <tr>
          <th rowspan="2" class="col-team">구분</th>""")

        for d in range(1, days_in_month + 1):
            dt = date(year, m, d)
            w = dt.weekday()
            cls = " sat" if w == 5 else (" sun" if w == 6 else "")
            html_parts.append(f'<th class="{cls}">{d}일</th>')

        html_parts.append("""
        </tr>
        <tr>""")

        for d in range(1, days_in_month + 1):
            dt = date(year, m, d)
            w = dt.weekday()
            w_str = WEEKDAYS_KR[w]
            cls = " sat" if w == 5 else (" sun" if w == 6 else "")
            html_parts.append(f'<th class="{cls}">{w_str}</th>')

        html_parts.append("""
        </tr>
      </thead>
      <tbody>""")

        for t in range(1, 5):
            team_name = f"{t}조"
            html_parts.append(f'<tr><td class="cell-team">{team_name}</td>')
            for d in range(1, days_in_month + 1):
                dt = date(year, m, d)
                code = get_shift_code(dt, t)
                html_parts.append(f'<td class="shift-{code}">{code}</td>')
            html_parts.append('</tr>')

        html_parts.append("""
      </tbody>
    </table>
  </div>""")

    html_parts.append("""
</div>
</body>
</html>
""")

    return "".join(html_parts)

if __name__ == "__main__":
    target_year = 2026
    if len(sys.argv) > 1:
        try:
            target_year = int(sys.argv[1])
        except ValueError:
            pass

    html_content = generate_html(target_year)
    filename = f"shift_schedule_{target_year}.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Successfully generated {filename}")
