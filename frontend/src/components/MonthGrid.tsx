import React from 'react';
import { MonthScheduleResponse, ShiftInfo } from '../types/schedule';

interface MonthGridProps {
  monthData: MonthScheduleResponse;
  shiftTypes: Record<string, ShiftInfo>;
  onCellClick?: (dateStr: string, teamId: number, teamName: string, currentShift: string, isOverride: boolean, reason?: string | null) => void;
}

interface DayHeader {
  day: number;
  weekday: string;
  isWeekend: 'sat' | 'sun' | null;
  dateStr: string;
}

const SHIFT_CLASSES: Record<string, string> = {
  A: 'bg-amber-100/90 text-amber-900 font-semibold border-amber-200/50 hover:bg-amber-200/90',
  B: 'bg-sky-100/90 text-sky-900 font-semibold border-sky-200/50 hover:bg-sky-200/90',
  C: 'bg-purple-100/90 text-purple-900 font-semibold border-purple-200/50 hover:bg-purple-200/90',
  휴: 'bg-slate-100/80 text-slate-400 border-slate-200/50 hover:bg-slate-200/80',
};

export const MonthGrid: React.FC<MonthGridProps> = ({ monthData, onCellClick }) => {
  const { year, month, days_in_month: daysInMonth, teams } = monthData;
  const weekdaysKr = ['일', '월', '화', '수', '목', '금', '토'];

  const headerDays: DayHeader[] = Array.from({ length: 31 }, (_, i) => {
    const day = i + 1;
    if (day <= daysInMonth) {
      const dt = new Date(year, month - 1, day);
      const w = dt.getDay();
      const mStr = String(month).padStart(2, '0');
      const dStr = String(day).padStart(2, '0');
      return {
        day,
        weekday: weekdaysKr[w],
        isWeekend: w === 6 ? 'sat' : w === 0 ? 'sun' : null,
        dateStr: `${year}-${mStr}-${dStr}`,
      };
    }
    return { day, weekday: '-', isWeekend: null, dateStr: '' };
  });

  return (
    <div id={`month-${month}`} className="bg-white rounded-xl shadow-sm border border-slate-200/90 p-4 mb-6 transition-all hover:shadow-md">
      <div className="flex items-center justify-between mb-3 border-b border-slate-100 pb-2">
        <div className="text-base font-bold text-slate-800 flex items-center gap-2">
          <span className="w-1.5 h-4 bg-blue-600 rounded-full"></span>
          <span>{month}월</span>
          <span className="text-xs font-medium text-slate-400">({daysInMonth}일)</span>
        </div>
        <div className="text-xs text-slate-400">
          * 셀을 클릭하면 예외/대체 근무를 등록하거나 변경할 수 있습니다.
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-center text-xs min-w-[960px]">
          <thead>
            {/* Header 1행: 일자 */}
            <tr className="bg-slate-100/90 text-slate-700">
              <th rowSpan={2} className="border border-slate-300 w-20 bg-slate-200/70 font-bold text-xs">
                구분
              </th>
              {headerDays.map(({ day, isWeekend }) => (
                <th
                  key={`day-${day}`}
                  className={`border border-slate-300 py-1 px-1 font-semibold text-[11px] ${
                    isWeekend === 'sat'
                      ? 'text-blue-600 bg-blue-50/80'
                      : isWeekend === 'sun'
                      ? 'text-red-600 bg-red-50/80'
                      : day > daysInMonth
                      ? 'text-slate-300 bg-slate-50/40'
                      : 'text-slate-700'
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
                  className={`border border-slate-300 py-0.5 px-1 ${
                    isWeekend === 'sat'
                      ? 'text-blue-600 bg-blue-50/80 font-bold'
                      : isWeekend === 'sun'
                      ? 'text-red-600 bg-red-50/80 font-bold'
                      : day > daysInMonth
                      ? 'text-slate-300 bg-slate-50/40'
                      : ''
                  }`}
                >
                  {weekday}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {teams.map((team) => (
              <tr key={team.team_id} className="transition-colors hover:bg-slate-50/70">
                <td className="border border-slate-300 py-2 font-bold text-slate-800 bg-slate-50/90 whitespace-nowrap px-2">
                  {team.team_name}
                </td>
                {headerDays.map(({ day, dateStr }) => {
                  if (day <= daysInMonth) {
                    const detail = team.details[day - 1];
                    const shift = detail ? detail.shift_code : team.shifts[day - 1];
                    const isOverride = detail ? detail.is_override : false;
                    const reason = detail ? detail.reason : null;

                    return (
                      <td
                        key={`cell-${team.team_id}-${day}`}
                        onClick={() =>
                          onCellClick &&
                          onCellClick(dateStr, team.team_id, team.team_name, shift, isOverride, reason)
                        }
                        title={
                          isOverride
                            ? `[오버라이드] ${team.team_name} (${dateStr}): ${shift}근무 (사유: ${reason || '미입력'})`
                            : `${team.team_name} (${dateStr}): ${shift}근무 (클릭하여 변경)`
                        }
                        className={`relative border border-slate-300 py-2 cursor-pointer transition-all ${
                          SHIFT_CLASSES[shift] || 'bg-white'
                        }`}
                      >
                        <span className="inline-block">{shift}</span>
                        {isOverride && (
                          <span className="absolute top-0.5 right-0.5 w-2 h-2 rounded-full bg-rose-500 shadow-xs" />
                        )}
                      </td>
                    );
                  }
                  return (
                    <td
                      key={`cell-empty-${team.team_id}-${day}`}
                      className="border border-slate-200 bg-slate-50/60"
                    />
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
