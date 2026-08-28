export interface ShiftInfo {
  shift_code: string;
  shift_name: string;
  start_time?: string | null;
  end_time?: string | null;
  bg_color: string;
  text_color: string;
}

export interface DayShift {
  day: number;
  date: string;
  weekday: string;
  is_weekend: 'sat' | 'sun' | null;
  shift_code: string;
  is_override: boolean;
  reason?: string | null;
}

export interface TeamMonthSchedule {
  team_id: number;
  team_name: string;
  shifts: string[];
  details: DayShift[];
}

export interface MonthScheduleResponse {
  year: number;
  month: number;
  days_in_month: number;
  teams: TeamMonthSchedule[];
}

export interface YearScheduleResponse {
  year: number;
  months: MonthScheduleResponse[];
  shift_types: Record<string, ShiftInfo>;
}

export interface TeamStats {
  team_id: number;
  team_name: string;
  total_days: number;
  shift_a_days: number;
  shift_b_days: number;
  shift_c_days: number;
  off_days: number;
  total_work_days: number;
  total_work_hours: number;
  override_count: number;
}

export interface YearStatsResponse {
  year: number;
  stats: TeamStats[];
}

export interface OverrideItem {
  override_id: number;
  work_date: string;
  team_id: number;
  shift_code: string;
  reason?: string | null;
}
