import React from 'react';
import { MonthGrid } from './MonthGrid';
import { YearScheduleResponse, ShiftInfo } from '../types/schedule';

interface YearViewProps {
  yearData: YearScheduleResponse;
  shiftTypes: Record<string, ShiftInfo>;
  onCellClick?: (dateStr: string, teamId: number, teamName: string, currentShift: string, isOverride: boolean, reason?: string | null) => void;
}

export const YearView: React.FC<YearViewProps> = ({ yearData, shiftTypes, onCellClick }) => {
  const scrollToMonth = (month: number) => {
    const el = document.getElementById(`month-${month}`);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <div>
      {/* Quick Jump Bar */}
      <div className="sticky top-2 z-20 bg-white/95 backdrop-blur-md rounded-xl p-2.5 shadow-sm border border-slate-200/80 mb-6 flex items-center justify-between gap-2 overflow-x-auto">
        <span className="text-xs font-bold text-slate-500 shrink-0 px-2">
          월 바로가기:
        </span>
        <div className="flex items-center gap-1.5 shrink-0">
          {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
            <button
              key={m}
              onClick={() => scrollToMonth(m)}
              className="px-2.5 py-1 text-xs font-semibold rounded-lg text-slate-600 hover:text-blue-600 hover:bg-blue-50 border border-transparent hover:border-blue-200 transition-all"
            >
              {m}월
            </button>
          ))}
        </div>
      </div>

      {/* 12 Months Grid */}
      <div className="space-y-4">
        {yearData.months.map((monthData) => (
          <MonthGrid
            key={monthData.month}
            monthData={monthData}
            shiftTypes={shiftTypes}
            onCellClick={onCellClick}
          />
        ))}
      </div>
    </div>
  );
};
