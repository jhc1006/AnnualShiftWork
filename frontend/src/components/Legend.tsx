import React from 'react';
import { ShiftInfo } from '../types/schedule';
import { Clock, Info } from 'lucide-react';

interface LegendProps {
  shiftTypes: Record<string, ShiftInfo>;
}

export const Legend: React.FC<LegendProps> = ({ shiftTypes }) => {
  const defaultShifts: Record<string, ShiftInfo> = {
    A: { shift_code: 'A', shift_name: '주간 (Day)', start_time: '07:00', end_time: '15:00', bg_color: '#FEF3C7', text_color: '#92400E' },
    B: { shift_code: 'B', shift_name: '야간 (Swing)', start_time: '15:00', end_time: '23:00', bg_color: '#E0F2FE', text_color: '#0369A1' },
    C: { shift_code: 'C', shift_name: '새벽 (Night)', start_time: '23:00', end_time: '07:00', bg_color: '#EDE9FE', text_color: '#6D28D9' },
    휴: { shift_code: '휴', shift_name: '휴무 (Off)', start_time: null, end_time: null, bg_color: '#F1F5F9', text_color: '#64748B' },
  };

  const types = Object.keys(shiftTypes).length > 0 ? shiftTypes : defaultShifts;

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200/80 p-4 mb-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-2 text-slate-700 font-semibold text-sm">
          <Info className="w-4 h-4 text-blue-600" />
          <span>근무 형태 및 순환 규칙:</span>
          <span className="text-slate-500 font-normal text-xs sm:text-sm">
            4조 3교대 (6근 2휴: A 6일 → 휴 2일 → B 6일 → 휴 2일 → C 6일 → 휴 2일 / 총 24일 1주기)
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {Object.entries(types).map(([code, info]) => (
            <div key={code} className="flex items-center gap-2 bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-200">
              <span
                className="w-7 h-6 rounded flex items-center justify-center font-bold text-xs shadow-xs"
                style={{ backgroundColor: info.bg_color, color: info.text_color }}
              >
                {code}
              </span>
              <div className="text-xs">
                <span className="font-semibold text-slate-700">{info.shift_name}</span>
                {info.start_time && info.end_time && (
                  <span className="text-slate-400 ml-1.5 flex-inline items-center gap-0.5">
                    <Clock className="w-3 h-3 inline mr-0.5" />
                    {info.start_time.slice(0, 5)}~{info.end_time.slice(0, 5)}
                  </span>
                )}
              </div>
            </div>
          ))}
          <div className="flex items-center gap-1 text-[11px] text-amber-700 bg-amber-50 px-2.5 py-1 rounded border border-amber-200">
            <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse"></span>
            <span>붉은 점 셀: 예외(오버라이드) 근무</span>
          </div>
        </div>
      </div>
    </div>
  );
};
