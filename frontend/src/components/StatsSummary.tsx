import React from 'react';
import { YearStatsResponse } from '../types/schedule';
import { BarChart3, Clock, ShieldAlert } from 'lucide-react';

interface StatsSummaryProps {
  statsData: YearStatsResponse | null;
  year: number;
}

export const StatsSummary: React.FC<StatsSummaryProps> = ({ statsData, year }) => {
  if (!statsData || !statsData.stats) return null;

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200/90 p-5 mb-8">
      <div className="flex items-center justify-between mb-4 border-b border-slate-100 pb-3">
        <div className="flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-blue-600" />
          <h2 className="text-lg font-bold text-slate-800">
            {year}년 조별 연간 근무 통계 요약
          </h2>
        </div>
        <span className="text-xs text-slate-500">
          기준: 법정 근로시간 1일 8시간 산정
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {statsData.stats.map((team) => {
          const workPercent = Math.round((team.total_work_days / team.total_days) * 100);
          return (
            <div
              key={team.team_id}
              className="bg-slate-50/80 rounded-xl p-4 border border-slate-200 hover:border-blue-300 transition-all hover:shadow-xs"
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-bold text-slate-800 text-base flex items-center gap-1.5">
                  <span className="w-2 h-2 rounded-full bg-blue-600"></span>
                  {team.team_name}
                </span>
                <span className="text-xs font-semibold text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full border border-blue-100">
                  근무율 {workPercent}%
                </span>
              </div>

              <div className="space-y-1.5 text-xs text-slate-600">
                <div className="flex justify-between">
                  <span>총 근무일수 / 총 일수:</span>
                  <span className="font-semibold text-slate-800">
                    {team.total_work_days}일 / {team.total_days}일
                  </span>
                </div>
                <div className="flex justify-between">
                  <span>총 근무시간:</span>
                  <span className="font-semibold text-slate-800 flex items-center gap-1">
                    <Clock className="w-3 h-3 text-slate-400" />
                    {team.total_work_hours.toLocaleString()}시간
                  </span>
                </div>
                <div className="flex justify-between">
                  <span>예외(오버라이드) 적용:</span>
                  <span className={`font-semibold ${team.override_count > 0 ? 'text-amber-600' : 'text-slate-500'}`}>
                    {team.override_count}건
                  </span>
                </div>
              </div>

              {/* Progress Bar of Shift Distribution */}
              <div className="mt-3">
                <div className="h-2 w-full bg-slate-200 rounded-full overflow-hidden flex">
                  <div
                    title={`주간(A): ${team.shift_a_days}일`}
                    style={{ width: `${(team.shift_a_days / team.total_days) * 100}%` }}
                    className="bg-amber-400"
                  />
                  <div
                    title={`야간(B): ${team.shift_b_days}일`}
                    style={{ width: `${(team.shift_b_days / team.total_days) * 100}%` }}
                    className="bg-sky-400"
                  />
                  <div
                    title={`새벽(C): ${team.shift_c_days}일`}
                    style={{ width: `${(team.shift_c_days / team.total_days) * 100}%` }}
                    className="bg-purple-400"
                  />
                  <div
                    title={`휴무(휴): ${team.off_days}일`}
                    style={{ width: `${(team.off_days / team.total_days) * 100}%` }}
                    className="bg-slate-300"
                  />
                </div>
                <div className="flex justify-between text-[10px] text-slate-400 mt-1">
                  <span>A: {team.shift_a_days}일</span>
                  <span>B: {team.shift_b_days}일</span>
                  <span>C: {team.shift_c_days}일</span>
                  <span>휴: {team.off_days}일</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Detail Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-xs text-center border-collapse">
          <thead>
            <tr className="bg-slate-100 text-slate-700 font-semibold">
              <th className="border border-slate-300 py-2 px-3">조 구분</th>
              <th className="border border-slate-300 py-2 px-3">총 일수</th>
              <th className="border border-slate-300 py-2 px-3 bg-amber-50 text-amber-900">주간(A)</th>
              <th className="border border-slate-300 py-2 px-3 bg-sky-50 text-sky-900">야간(B)</th>
              <th className="border border-slate-300 py-2 px-3 bg-purple-50 text-purple-900">새벽(C)</th>
              <th className="border border-slate-300 py-2 px-3 bg-slate-50 text-slate-600">휴무(휴)</th>
              <th className="border border-slate-300 py-2 px-3 font-bold text-blue-700 bg-blue-50/50">총 근무일수</th>
              <th className="border border-slate-300 py-2 px-3">총 근무시간</th>
              <th className="border border-slate-300 py-2 px-3">오버라이드</th>
            </tr>
          </thead>
          <tbody>
            {statsData.stats.map((s) => (
              <tr key={s.team_id} className="hover:bg-slate-50/80 transition-colors">
                <td className="border border-slate-300 py-2 font-bold text-slate-800 bg-slate-50">{s.team_name}</td>
                <td className="border border-slate-300 py-2">{s.total_days}일</td>
                <td className="border border-slate-300 py-2 font-medium text-amber-900 bg-amber-50/30">{s.shift_a_days}일</td>
                <td className="border border-slate-300 py-2 font-medium text-sky-900 bg-sky-50/30">{s.shift_b_days}일</td>
                <td className="border border-slate-300 py-2 font-medium text-purple-900 bg-purple-50/30">{s.shift_c_days}일</td>
                <td className="border border-slate-300 py-2 font-medium text-slate-600 bg-slate-50/30">{s.off_days}일</td>
                <td className="border border-slate-300 py-2 font-bold text-blue-700 bg-blue-50/30">{s.total_work_days}일</td>
                <td className="border border-slate-300 py-2">{s.total_work_hours.toLocaleString()}시간</td>
                <td className="border border-slate-300 py-2 text-slate-700">
                  {s.override_count > 0 ? (
                    <span className="inline-flex items-center gap-1 font-semibold text-rose-600">
                      <ShieldAlert className="w-3 h-3" />
                      {s.override_count}건
                    </span>
                  ) : (
                    '-'
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
