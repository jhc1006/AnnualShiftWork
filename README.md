# 4조 3교대 (6근 2휴) 연간 근무표 시스템

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20Vite%20%2B%20TS-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![TailwindCSS](https://img.shields.io/badge/Styling-TailwindCSS-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Docker](https://img.shields.io/badge/Container-Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)

**4조 3교대 (6근 2휴)** 교대근무 캘린더/그리드 시스템입니다. 24일 주기를 기반으로 연간 근무표를 동적 계산하며, 2단 헤더 그리드 UI, 조별 연간 통계 요약, 대근 및 연차 오버라이드 관리, 서식화된 Excel 및 PDF 내보내기를 제공합니다.

---

## 📌 1. 핵심 순환 규칙 & 알고리즘

### 1.1 순환 주기 (24일 1주기)
- **1개 조 기준**: `주간(A) 6일 -> 휴무 2일 -> 야간(B) 6일 -> 휴무 2일 -> 새벽(C) 6일 -> 휴무 2일`
- **근무 종류**:
  - `A`: 주간 (Day) `07:00 ~ 15:00`
  - `B`: 야간 (Swing) `15:00 ~ 23:00`
  - `C`: 새벽 (Night) `23:00 ~ 07:00`
  - `휴`: 휴무 (Off)

### 1.2 기준일 (2026-01-01) 조별 위상 (Offset)
- **1조**: Day 0 (A근무 1일차 시작)
- **2조**: Day 8 (B근무 1일차 시작)
- **3조**: Day 16 (C근무 1일차 시작)
- **4조**: Day 22 (휴무 2일 후 A근무 진입)

### 1.3 근무 판별 공식
$$\text{delta\_days} = (\text{target\_date} - \text{2026-01-01}).\text{days}$$
$$\text{cycle\_idx} = (\text{delta\_days} + \text{team\_offset}) \pmod{24}$$

---

## ✨ 2. 주요 기능

1. **가로형 2단 헤더 그리드 UI**:
   - 1행: 일자(1일~31일), 2행: 요일(월~일)
   - 토요일(파란색) / 일요일(빨간색) 하이라이트 및 월말 공백 처리
2. **연간 뷰(1~12월) & 월별 집중 뷰**:
   - 1년 12개월 근무표를 한눈에 조회하거나 특정 월만 확대 조회
   - 상단 월별 퀵 점프 네비게이션 제공
3. **실시간 예외/대체 근무(오버라이드) 관리**:
   - 그리드의 특정 날짜/조 셀을 클릭하여 대근, 연차, 조간 맞교환 즉시 등록
   - 오버라이드된 셀은 시각적 인디케이터(빨간 점)로 표시 및 툴팁 제공
   - 언제든지 기본 순환 패턴으로 1클릭 원복 가능
4. **조별 연간 통계 요약**:
   - 총 근무일수, A/B/C/휴무 일수, 총 근로시간(8시간 기준), 오버라이드 건수 실시간 산출
   - 조별 근무 형태 비율 프로그레스 바 제공
5. **서식화된 Excel / PDF 내보내기**:
   - 엑셀 다운로드: 12개 월 2단 헤더와 근무 색상이 지정된 시트 + 조별 연간 통계 시트 동시 생성
   - PDF 다운로드: A4 가로(Landscape) 양식의 보고서 즉시 생성

---

## 🛠️ 3. 디렉토리 구조

```text
.
├── backend/                  # FastAPI 백엔드
│   ├── app/
│   │   ├── api/v1/           # 스케줄, 통계, 오버라이드, 엑셀/PDF 엔드포인트
│   │   ├── core/             # DB 세션 및 환경설정
│   │   ├── models/           # SQLAlchemy ORM 모델
│   │   ├── schemas/          # Pydantic 데이터 검증 스키마
│   │   ├── services/         # MOD 24 계산 엔진 및 내보내기 서비스
│   │   └── main.py
│   ├── tests/                # 알고리즘 검증 테스트
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # React + Vite + TypeScript 프론트엔드
│   ├── src/
│   │   ├── components/       # MonthGrid, YearView, StatsSummary, Legend, OverrideModal
│   │   ├── types/            # TypeScript 타입 정의
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── Dockerfile
├── db/
│   └── init.sql              # 스키마 및 마스터 시드 데이터
├── docker-compose.yml        # Docker 통합 실행 구성
└── README.md
```

---

## 🚀 4. 로컬 실행 방법

### 사전 요구사항
- Python 3.10+
- Node.js 18+

### 4.1 백엔드 실행
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 서버 시작 (기본 SQLite DB 자동 초기화)
uvicorn app.main:app --reload --port 8080
```
- Swagger API 문서: `http://localhost:8080/docs`

### 4.2 프론트엔드 실행
```bash
cd frontend
npm install
npm run dev
```
- 대시보드 접속: `http://localhost:5173`

---

## 🐳 5. Docker Compose로 원클릭 실행

```bash
docker-compose up --build
```
- 웹 대시보드: `http://localhost:3000`
- 백엔드 API: `http://localhost:8080`

---

## 🧪 6. 테스트 실행

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. pytest tests/
```
- 2026-01-01 조별 첫 근무 위상 일치 여부 확인 (1조: A, 2조: B, 3조: C, 4조: 휴)
- 24일 주기 복귀 검증
- 엑셀 생성 및 통계 집계 정합성 검증

---

## 📄 라이선스
MIT License
