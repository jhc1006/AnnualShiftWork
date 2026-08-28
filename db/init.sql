-- 4조 3교대 (6근 2휴) 데이터베이스 스키마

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

-- 초기 시드 데이터 (조 정의)
INSERT INTO teams (team_id, team_name, pattern_offset) VALUES
(1, '1조', 0),
(2, '2조', 8),
(3, '3조', 16),
(4, '4조', 22)
ON DUPLICATE KEY UPDATE team_name=VALUES(team_name), pattern_offset=VALUES(pattern_offset);

-- 근무 유형 정의
INSERT INTO shifts (shift_code, shift_name, start_time, end_time, bg_color, text_color) VALUES
('A', '주간 (Day)', '07:00:00', '15:00:00', '#FEF3C7', '#92400E'),
('B', '야간 (Swing)', '15:00:00', '23:00:00', '#E0F2FE', '#0369A1'),
('C', '새벽 (Night)', '23:00:00', '07:00:00', '#EDE9FE', '#6D28D9'),
('휴', '휴무 (Off)', NULL, NULL, '#F1F5F9', '#64748B')
ON DUPLICATE KEY UPDATE shift_name=VALUES(shift_name);

-- 24일 순환 패턴 매핑
INSERT INTO shift_patterns (day_seq, shift_code) VALUES
(0,'A'), (1,'A'), (2,'A'), (3,'A'), (4,'A'), (5,'A'),
(6,'휴'), (7,'휴'),
(8,'B'), (9,'B'), (10,'B'), (11,'B'), (12,'B'), (13,'B'),
(14,'휴'), (15,'휴'),
(16,'C'), (17,'C'), (18,'C'), (19,'C'), (20,'C'), (21,'C'),
(22,'휴'), (23,'휴')
ON DUPLICATE KEY UPDATE shift_code=VALUES(shift_code);
