# Antigravity Task: 4조 3교대 (6근 2휴) 연간 근무표 시스템 구현

이 문서는 **4조 3교대 (6근 2휴)** 교대근무 캘린더/그리드 시스템을 Antigravity(AI 에이전트 환경)에서 엔드투엔드로 구현하기 위한 상세 사양서 및 구현 가이드입니다.

---

## 1. 프로젝트 개요

* **목적**: 4개 조(1조~4조)가 3교대(주간 A, 야간 B, 심야/새벽 C, 비번/휴무 휴)로 24일 주기를 순환하는 연간 근무표 엔진 및 대시보드 구현
* **핵심 순환 규칙 (6근 2휴)**:
  * 1개 조 기준: `A 6일 -> 휴 2일 -> B 6일 -> 휴 2일 -> C 6일 -> 휴 2일` (총 24일 1주기)
  * 조별 기준 위상(2026-01-01 기준):
    * **1조**: Day 0 (A근무 1일차 시작)
    * **2조**: Day 8 (B근무 1일차 시작)
    * **3조**: Day 16 (C근무 1일차 시작)
    * **4조**: Day 22 (휴무 2일 후 A근무 진입)
* **주요 기능**:
  1. 24일 주기 동적 계산 엔진 (기준일 기반 `MOD 24` 연산)
  2. 월별 2단 헤더(1행: 일자, 2행: 요일) 가로형 그리드 UI
  3. 연간 통계 요약(조별 A/B/C/휴무 일수 집계)
  4. 예외/대체 근무(대근, 연차 등) 오버라이드 기능
  5. Excel/PDF 내보내기 API

---

## 2. 시스템 아키텍처 & 디렉토리 구조

```text
shift-schedule-app/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── schedule.py      # 월별/연간 근무표 조회
│   │   │       │   ├── stats.py         # 조별 통계 조회
│   │   │       │   └── override.py      # 예외 근무 등록/수정
│   │   │       └── router.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── database.py
│   │   ├── models/
│   │   │   ├── team.py
│   │   │   ├── shift.py
│   │   │   └── override.py
│   │   ├── services/
│   │   │   └── schedule_service.py      # MOD 24 순환 알고리즘 핵심 로직
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── MonthGrid.tsx            # 2단 헤더 월별 테이블
│   │   │   ├── YearView.tsx             # 1~12월 전체 그리드 뷰
│   │   │   ├── StatsSummary.tsx         # 근무 통계 테이블
│   │   │   └── Legend.tsx               # 근무 색상 뱃지 범례
│   │   ├── types/
│   │   │   └── schedule.ts
│   │   ├── App.tsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.ts
├── db/
│   └── init.sql                         # 스키마 및 초기 마스터 데이터
└── docker-compose.yml
```

---

## 3. 데이터베이스 스키마 (`db/init.sql`)

```sql
CREATE TABLE IF NOT EXISTS teams (
    team_id INT PRIMARY KEY,
    team_name VARCHAR(20) NOT NULL,
    pattern_offset INT NOT NULL COMMENT '기준일 기준 24일 주기 오프셋'
);

CREATE TABLE IF NOT EXISTS shifts (
    shift_code VARCHAR(10) PRIMARY KEY,
    shift_name VARCHAR(30) NOT NULL,
    start_time TIME NULL,
    end_time TIME NULL,
    bg_color VARCHAR(10) NOT NULL,
    text_color VARCHAR(10) NOT NULL
);

CREATE TABLE IF NOT EXISTS shift_patterns (
    day_seq INT PRIMARY KEY COMMENT '0 ~ 23',
    shift_code VARCHAR(10) NOT NULL,
    FOREIGN KEY (shift_code) REFERENCES shifts(shift_code)
);

CREATE TABLE IF NOT EXISTS shift_overrides (
    override_id INT AUTO_INCREMENT PRIMARY KEY,
    work_date DATE NOT NULL,
    team_id INT NOT NULL,
    shift_code VARCHAR(10) NOT NULL,
    reason VARCHAR(100) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_date_team (work_date, team_id),
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (shift_code) REFERENCES shifts(shift_code)
);

-- 초기 시드 데이터
INSERT INTO teams (team_id, team_name, pattern_offset) VALUES
(1, '1조', 0),
(2, '2조', 8),
(3, '3조', 16),
(4, '4조', 22)
ON DUPLICATE KEY UPDATE team_name=VALUES(team_name);

INSERT INTO shifts (shift_code, shift_name, start_time, end_time, bg_color, text_color) VALUES
('A', '주간 (Day)', '07:00:00', '15:00:00', '#FEF3C7', '#92400E'),
('B', '야간 (Swing)', '15:00:00', '23:00:00', '#E0F2FE', '#0369A1'),
('C', '새벽 (Night)', '23:00:00', '07:00:00', '#EDE9FE', '#6D28D9'),
('휴', '휴무 (Off)', NULL, NULL, '#F1F5F9', '#64748B')
ON DUPLICATE KEY UPDATE shift_name=VALUES(shift_name);

INSERT INTO shift_patterns (day_seq, shift_code) VALUES
(0,'A'), (1,'A'), (2,'A'), (3,'A'), (4,'A'), (5,'A'),
(6,'휴'), (7,'휴'),
(8,'B'), (9,'B'), (10,'B'), (11,'B'), (12,'B'), (13,'B'),
(14,'휴'), (15,'휴'),
(16,'C'), (17,'C'), (18,'C'), (19,'C'), (20,'C'), (21,'C'),
(22,'휴'), (23,'휴')
ON DUPLICATE KEY UPDATE shift_code=VALUES(shift_code);
```

---

## 4. 백엔드 핵심 알고리즘 (`schedule_service.py`)

```python
from datetime import date, timedelta
from typing import List, Dict, Any

ANCHOR_DATE = date(2026, 1, 1)

CYCLE_PATTERN = (
    ['A'] * 6 + ['휴'] * 2 +
    ['B'] * 6 + ['휴'] * 2 +
    ['C'] * 6 + ['휴'] * 2
)  # Length: 24

TEAM_OFFSETS = {
    1: 0,
    2: 8,
    3: 16,
    4: 22
}

def calculate_shift(target_date: date, team_id: int, overrides: Dict[str, str] = None) -> str:
    """
    주어진 날짜와 조 ID에 대해 근무 코드를 반환합니다.
    오버라이드 데이터가 있을 경우 우선 적용합니다.
    """
    date_str = target_date.isoformat()
    if overrides and (date_str, team_id) in overrides:
        return overrides[(date_str, team_id)]

    delta_days = (target_date - ANCHOR_DATE).days
    offset = TEAM_OFFSETS.get(team_id, 0)
    cycle_idx = (delta_days + offset) % 24
    if cycle_idx < 0:
        cycle_idx += 24
    return CYCLE_PATTERN[cycle_idx]
```

---

## 5. 프론트엔드 React 컴포넌트 (`MonthGrid.tsx`)

```tsx
import React from 'react';

interface DayHeader {
  day: number;
  weekday: string;
  isWeekend: 'sat' | 'sun' | null;
}

interface MonthGridProps {
  year: number;
  month: number;
  data: {
    teamId: number;
    teamName: string;
    shifts: string[]; // 1일 ~ 말일 근무코드 배열 (인덱스 0 = 1일)
  }[];
}

const SHIFT_CLASSES: Record<string, string> = {
  A: 'bg-amber-100 text-amber-800 font-semibold',
  B: 'bg-sky-100 text-sky-800 font-semibold',
  C: 'bg-purple-100 text-purple-800 font-semibold',
  휴: 'bg-slate-100 text-slate-400',
};

export const MonthGrid: React.FC<MonthGridProps> = ({ year, month, data }) => {
  const daysInMonth = new Date(year, month, 0).getDate();
  const weekdaysKr = ['일', '월', '화', '수', '목', '금', '토'];

  const headerDays: DayHeader[] = Array.from({ length: 31 }, (_, i) => {
    const day = i + 1;
    if (day <= daysInMonth) {
      const dt = new Date(year, month - 1, day);
      const w = dt.getDay();
      return {
        day,
        weekday: weekdaysKr[w],
        isWeekend: w === 6 ? 'sat' : w === 0 ? 'sun' : null,
      };
    }
    return { day, weekday: '-', isWeekend: null };
  });

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-6 overflow-x-auto">
      <div className="text-base font-bold text-slate-800 mb-3 flex items-center gap-2">
        <span className="w-1.5 h-4 bg-blue-600 rounded"></span>
        {month}월 ({daysInMonth}일)
      </div>
      <table className="w-full border-collapse text-center text-xs min-w-[920px]">
        <thead>
          {/* Header 1행: 일자 */}
          <tr className="bg-slate-100 text-slate-700">
            <th rowSpan={2} className="border border-slate-300 w-16 bg-slate-200 font-bold">
              구분
            </th>
            {headerDays.map(({ day, isWeekend }) => (
              <th
                key={`day-${day}`}
                className={`border border-slate-300 py-1 ${
                  isWeekend === 'sat'
                    ? 'text-blue-600 bg-blue-50'
                    : isWeekend === 'sun'
                    ? 'text-red-600 bg-red-50'
                    : day > daysInMonth
                    ? 'text-slate-300 bg-slate-50'
                    : ''
                }`}
              >
                {day <= daysInMonth ? `${day}일` : '-'}
              </th>
            ))}
          </tr>
          {/* Header 2행: 요일 */}
          <tr className="bg-slate-50 text-slate-500 text-[11px]">
            {headerDays.map(({ day, weekday, isWeekend }) => (
              <th
                key={`week-${day}`}
                className={`border border-slate-300 py-0.5 ${
                  isWeekend === 'sat'
                    ? 'text-blue-600 bg-blue-50 font-semibold'
                    : isWeekend === 'sun'
                    ? 'text-red-600 bg-red-50 font-semibold'
                    : day > daysInMonth
                    ? 'text-slate-300 bg-slate-50'
                    : ''
                }`}
              >
                {weekday}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((team) => (
            <tr key={team.teamId} className="hover:bg-slate-50/50">
              <td className="border border-slate-300 py-1.5 font-bold text-slate-700 bg-slate-50">
                {team.teamName}
              </td>
              {headerDays.map(({ day }) => {
                if (day <= daysInMonth) {
                  const shift = team.shifts[day - 1];
                  return (
                    <td
                      key={`cell-${team.teamId}-${day}`}
                      className={`border border-slate-300 py-1.5 ${
                        SHIFT_CLASSES[shift] || 'bg-white'
                      }`}
                    >
                      {shift}
                    </td>
                  );
                }
                return (
                  <td
                    key={`cell-empty-${team.teamId}-${day}`}
                    className="border border-slate-200 bg-slate-50/60"
                  />
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
```

---

## 6. Antigravity 실행 가이드 (Implementation Steps)

Antigravity 에이전트에게 아래 순서로 지시하여 빌드 및 배포를 수행합니다.

1. **Step 1 - DB 초기화**: `db/init.sql` 스크립트를 데이터베이스에 적용합니다.
2. **Step 2 - 백엔드 API 구동**: FastAPI 또는 Express.js로 `/api/v1/schedule/year/{year}` 엔드포인트를 구현하여 12개 월의 그리드 데이터를 반환합니다.
3. **Step 3 - 프론트엔드 연동**: React/Vite 환경에서 `MonthGrid` 컴포넌트를 호출하여 1월부터 12월까지의 12개 그리드를 렌더링합니다.
4. **Step 4 - 엑셀 및 PDF 다운로드 기능 통합**: Python `openpyxl` 및 `weasyprint` 모듈을 통한 파일 다운로드 엔드포인트를 연결합니다.
