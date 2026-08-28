import React, { useState, useEffect, useCallback } from 'react';
import {
  Calendar as CalendarIcon,
  FileSpreadsheet,
  FileText,
  RotateCw,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';

import { YearScheduleResponse, YearStatsResponse } from './types/schedule';
import { Legend } from './components/Legend';
import { MonthGrid } from './components/MonthGrid';
import { YearView } from './components/YearView';
import { StatsSummary } from './components/StatsSummary';
import { OverrideModal } from './components/OverrideModal';

const API_BASE = import.meta.env.VITE_API_BASE || '/api/v1';

export const App: React.FC = () => {
  const [selectedYear, setSelectedYear] = useState<number>(2026);
  const [viewMode, setViewMode] = useState<'year' | 'single-month'>('year');
  const [activeMonth, setActiveMonth] = useState<number>(1);

  const [scheduleData, setScheduleData] = useState<YearScheduleResponse | null>(null);
  const [statsData, setStatsData] = useState<YearStatsResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Modal State
  const [modalOpen, setModalOpen] = useState<boolean>(false);
  const [modalParams, setModalParams] = useState<{
    dateStr: string;
    teamId: number;
    teamName: string;
    currentShift: string;
    isOverride: boolean;
    reason?: string | null;
  }>({
    dateStr: '',
    teamId: 1,
    teamName: '1조',
    currentShift: 'A',
    isOverride: false,
    reason: null,
  });

  const fetchData = useCallback(async (year: number) => {
    setLoading(true);
    setError(null);
    try {
      const [schedRes, statsRes] = await Promise.all([
        fetch(`${API_BASE}/schedule/year/${year}`),
        fetch(`${API_BASE}/stats/year/${year}`),
      ]);

      if (!schedRes.ok || !statsRes.ok) {
        throw new Error('근무표 데이터를 불러오는 중 오류가 발생했습니다.');
      }

      const schedJson: YearScheduleResponse = await schedRes.json();
      const statsJson: YearStatsResponse = await statsRes.json();

      setScheduleData(schedJson);
      setStatsData(statsJson);
    } catch (err: any) {
      console.error(err);
      setError(err.message || '서버 통신 오류');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData(selectedYear);
  }, [selectedYear, fetchData]);

  const handleCellClick = (
    dateStr: string,
    teamId: number,
    teamName: string,
    currentShift: string,
    isOverride: boolean,
    reason?: string | null
  ) => {
    setModalParams({
      dateStr,
      teamId,
      teamName,
      currentShift,
      isOverride,
      reason,
    });
    setModalOpen(true);
  };

  const handleSaveOverride = async (
    dateStr: string,
    teamId: number,
    shiftCode: string,
    reason: string
  ) => {
    const res = await fetch(`${API_BASE}/override/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        work_date: dateStr,
        team_id: teamId,
        shift_code: shiftCode,
        reason: reason || null,
      }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || '오버라이드 저장 실패');
    }
    // 데이터 새로고침
    await fetchData(selectedYear);
  };

  const handleDeleteOverride = async (dateStr: string, teamId: number) => {
    const res = await fetch(`${API_BASE}/override/by-date/${dateStr}/${teamId}`, {
      method: 'DELETE',
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || '오버라이드 삭제 실패');
    }
    await fetchData(selectedYear);
  };

  const handleExportExcel = () => {
    window.location.href = `${API_BASE}/export/excel/${selectedYear}`;
  };

  const handleExportPdf = () => {
    window.location.href = `${API_BASE}/export/pdf/${selectedYear}`;
  };

  return (
    <div className="min-h-screen bg-slate-100/60 pb-16 font-sans text-slate-800">
      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-30 bg-white/90 backdrop-blur-md border-b border-slate-200/80 shadow-xs">
        <div className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-md shadow-blue-500/20">
              <CalendarIcon className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="font-extrabold text-base sm:text-lg text-slate-900 tracking-tight">
                  4조 3교대 연간 근무표 시스템
                </h1>
                <span className="bg-blue-50 text-blue-700 text-[11px] font-bold px-2 py-0.5 rounded-full border border-blue-200 hidden sm:inline-block">
                  6근 2휴 · 24일 주기
                </span>
              </div>
              <p className="text-xs text-slate-500 hidden md:block">
                기준일: 2026-01-01 (1조 A / 2조 B / 3조 C / 4조 휴)
              </p>
            </div>
          </div>

          {/* Controls: Year Selector & Export Buttons */}
          <div className="flex items-center gap-2 sm:gap-3">
            {/* Year Selector */}
            <div className="flex items-center bg-slate-100 rounded-xl p-1 border border-slate-200">
              <button
                onClick={() => setSelectedYear((y) => y - 1)}
                className="p-1 text-slate-600 hover:text-blue-600 hover:bg-white rounded-lg transition-all"
                title="이전 연도"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="px-2.5 font-bold text-xs sm:text-sm text-slate-800">
                {selectedYear}년
              </span>
              <button
                onClick={() => setSelectedYear((y) => y + 1)}
                className="p-1 text-slate-600 hover:text-blue-600 hover:bg-white rounded-lg transition-all"
                title="다음 연도"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>

            {/* View Mode Toggle */}
            <div className="hidden lg:flex items-center bg-slate-100 rounded-xl p-1 border border-slate-200 text-xs font-semibold">
              <button
                onClick={() => setViewMode('year')}
                className={`px-3 py-1.5 rounded-lg transition-all ${
                  viewMode === 'year'
                    ? 'bg-white text-blue-600 shadow-xs'
                    : 'text-slate-500 hover:text-slate-700'
                }`}
              >
                전체 연간 뷰 (1~12월)
              </button>
              <button
                onClick={() => setViewMode('single-month')}
                className={`px-3 py-1.5 rounded-lg transition-all ${
                  viewMode === 'single-month'
                    ? 'bg-white text-blue-600 shadow-xs'
                    : 'text-slate-500 hover:text-slate-700'
                }`}
              >
                월별 집중 뷰
              </button>
            </div>

            {/* Export Buttons */}
            <div className="flex items-center gap-1.5">
              <button
                onClick={handleExportExcel}
                className="flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-1.5 rounded-xl font-bold text-xs shadow-xs hover:shadow-sm transition-all"
                title="Excel 파일(.xlsx) 다운로드"
              >
                <FileSpreadsheet className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">엑셀 다운로드</span>
              </button>
              <button
                onClick={handleExportPdf}
                className="flex items-center gap-1.5 bg-slate-700 hover:bg-slate-800 text-white px-3 py-1.5 rounded-xl font-bold text-xs shadow-xs hover:shadow-sm transition-all"
                title="PDF 문서 다운로드"
              >
                <FileText className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">PDF</span>
              </button>
              <button
                onClick={() => fetchData(selectedYear)}
                className="p-1.5 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-xl border border-slate-200 transition-all"
                title="데이터 새로고침"
              >
                <RotateCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Container */}
      <main className="max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 pt-6">
        {/* Legend */}
        {scheduleData && <Legend shiftTypes={scheduleData.shift_types} />}

        {/* Stats Summary */}
        <StatsSummary statsData={statsData} year={selectedYear} />

        {/* Loading State */}
        {loading && (
          <div className="flex items-center justify-center p-12 bg-white rounded-xl border border-slate-200 shadow-xs mb-6">
            <div className="flex flex-col items-center gap-3">
              <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
              <span className="text-xs text-slate-500 font-medium">{selectedYear}년 근무 일정을 연산하는 중입니다...</span>
            </div>
          </div>
        )}

        {/* Error Banner */}
        {error && (
          <div className="p-4 mb-6 bg-red-50 border border-red-200 rounded-xl text-red-700 text-xs flex items-center justify-between">
            <span>{error}</span>
            <button
              onClick={() => fetchData(selectedYear)}
              className="underline font-bold hover:text-red-900"
            >
              다시 시도
            </button>
          </div>
        )}

        {/* Main Content Area */}
        {!loading && scheduleData && (
          <>
            {viewMode === 'single-month' ? (
              <div>
                {/* Month Selector Tabs */}
                <div className="flex items-center gap-1.5 overflow-x-auto pb-3 mb-4">
                  {scheduleData.months.map((m) => (
                    <button
                      key={m.month}
                      onClick={() => setActiveMonth(m.month)}
                      className={`px-4 py-2 rounded-xl text-xs font-bold transition-all shrink-0 ${
                        activeMonth === m.month
                          ? 'bg-blue-600 text-white shadow-sm'
                          : 'bg-white text-slate-600 hover:bg-slate-50 border border-slate-200'
                      }`}
                    >
                      {m.month}월
                    </button>
                  ))}
                </div>

                {/* Selected Month Grid */}
                {scheduleData.months
                  .filter((m) => m.month === activeMonth)
                  .map((m) => (
                    <MonthGrid
                      key={m.month}
                      monthData={m}
                      shiftTypes={scheduleData.shift_types}
                      onCellClick={handleCellClick}
                    />
                  ))}
              </div>
            ) : (
              /* Year View (1~12 Months) */
              <YearView
                yearData={scheduleData}
                shiftTypes={scheduleData.shift_types}
                onCellClick={handleCellClick}
              />
            )}
          </>
        )}
      </main>

      {/* Override Modal */}
      <OverrideModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        dateStr={modalParams.dateStr}
        teamId={modalParams.teamId}
        teamName={modalParams.teamName}
        currentShift={modalParams.currentShift}
        isOverride={modalParams.isOverride}
        initialReason={modalParams.reason}
        shiftTypes={scheduleData?.shift_types || {}}
        onSave={handleSaveOverride}
        onDelete={handleDeleteOverride}
      />
    </div>
  );
};

export default App;
