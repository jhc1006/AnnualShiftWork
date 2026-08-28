import React, { useState, useEffect } from 'react';
import { X, Check, Trash2, Calendar, AlertCircle } from 'lucide-react';
import { ShiftInfo } from '../types/schedule';

interface OverrideModalProps {
  isOpen: boolean;
  onClose: () => void;
  dateStr: string;
  teamId: number;
  teamName: string;
  currentShift: string;
  isOverride: boolean;
  initialReason?: string | null;
  shiftTypes: Record<string, ShiftInfo>;
  onSave: (dateStr: string, teamId: number, shiftCode: string, reason: string) => Promise<void>;
  onDelete: (dateStr: string, teamId: number) => Promise<void>;
}

export const OverrideModal: React.FC<OverrideModalProps> = ({
  isOpen,
  onClose,
  dateStr,
  teamId,
  teamName,
  currentShift,
  isOverride,
  initialReason,
  shiftTypes,
  onSave,
  onDelete,
}) => {
  const [selectedShift, setSelectedShift] = useState<string>(currentShift);
  const [reason, setReason] = useState<string>(initialReason || '');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setSelectedShift(currentShift);
    setReason(initialReason || '');
    setError(null);
  }, [dateStr, teamId, currentShift, initialReason, isOpen]);

  if (!isOpen) return null;

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await onSave(dateStr, teamId, selectedShift, reason);
      onClose();
    } catch (err: any) {
      setError(err.message || '저장 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm('이 날짜의 오버라이드 설정을 삭제하고 기본 순환 근무로 원복하시겠습니까?')) return;
    setLoading(true);
    setError(null);
    try {
      await onDelete(dateStr, teamId);
      onClose();
    } catch (err: any) {
      setError(err.message || '삭제 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const shiftsList = ['A', 'B', 'C', '휴'];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-xs animate-in fade-in duration-200">
      <div className="bg-white rounded-2xl shadow-xl border border-slate-200 w-full max-w-md overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100 bg-slate-50">
          <div className="flex items-center gap-2">
            <Calendar className="w-5 h-5 text-blue-600" />
            <h3 className="font-bold text-slate-800 text-base">근무 일정 예외 변경</h3>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 rounded-lg p-1 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <form onSubmit={handleSave} className="p-5 space-y-4">
          {error && (
            <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3 bg-slate-50 p-3 rounded-xl border border-slate-200/80 text-xs">
            <div>
              <span className="text-slate-500 block mb-0.5">대상 일자</span>
              <span className="font-semibold text-slate-800 text-sm">{dateStr}</span>
            </div>
            <div>
              <span className="text-slate-500 block mb-0.5">대상 조</span>
              <span className="font-semibold text-slate-800 text-sm">{teamName}</span>
            </div>
            <div className="col-span-2 pt-1 border-t border-slate-200/60 flex items-center justify-between">
              <span className="text-slate-500">현재 적용 상태:</span>
              <span className={`font-semibold ${isOverride ? 'text-amber-600' : 'text-slate-600'}`}>
                {isOverride ? `오버라이드 적용 중 (${currentShift})` : `기본 순환 패턴 (${currentShift})`}
              </span>
            </div>
          </div>

          {/* Shift Selection */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2">
              변경할 근무 유형 선택:
            </label>
            <div className="grid grid-cols-4 gap-2">
              {shiftsList.map((code) => {
                const info = shiftTypes[code];
                const isSelected = selectedShift === code;
                return (
                  <button
                    key={code}
                    type="button"
                    onClick={() => setSelectedShift(code)}
                    className={`py-2.5 px-2 rounded-xl text-center border font-bold text-sm transition-all flex flex-col items-center justify-center gap-1 ${
                      isSelected
                        ? 'border-blue-600 ring-2 ring-blue-500/30 shadow-xs'
                        : 'border-slate-200 hover:border-slate-300 bg-white'
                    }`}
                    style={
                      isSelected
                        ? { backgroundColor: info?.bg_color || '#eff6ff', color: info?.text_color || '#1e3a8a' }
                        : {}
                    }
                  >
                    <span>{code}</span>
                    <span className="text-[10px] font-normal opacity-80">
                      {code === 'A' ? '주간' : code === 'B' ? '야간' : code === 'C' ? '새벽' : '휴무'}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Reason Input */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              변경 사유 (선택 입력):
            </label>
            <input
              type="text"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="예: 대근 지원, 연차 사용, 조간 교환 등"
              className="w-full text-xs px-3 py-2 border border-slate-300 rounded-lg focus:outline-hidden focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-colors"
            />
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-2">
            {isOverride ? (
              <button
                type="button"
                onClick={handleDelete}
                disabled={loading}
                className="flex items-center gap-1.5 text-xs text-rose-600 hover:text-rose-700 px-3 py-2 rounded-lg hover:bg-rose-50 border border-transparent hover:border-rose-200 transition-all"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>원복(기본패턴)</span>
              </button>
            ) : <div />}

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={onClose}
                disabled={loading}
                className="px-3.5 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
              >
                취소
              </button>
              <button
                type="submit"
                disabled={loading}
                className="flex items-center gap-1.5 px-4 py-2 text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 rounded-lg shadow-sm transition-all"
              >
                <Check className="w-3.5 h-3.5" />
                <span>{loading ? '저장 중...' : '적용하기'}</span>
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};
