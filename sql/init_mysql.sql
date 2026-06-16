-- KaoyanAgent MVP MySQL init (auto-run on first docker compose up mysql)
-- 文件编码：UTF-8

CREATE TABLE IF NOT EXISTS t_score_line (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  university_code VARCHAR(16) NOT NULL,
  university_name VARCHAR(128) NOT NULL,
  major_code VARCHAR(16) NOT NULL,
  major_name VARCHAR(128) NOT NULL,
  exam_year SMALLINT NOT NULL,
  degree_type ENUM('学硕','专硕') NOT NULL,
  total_score INT NOT NULL,
  source_doc VARCHAR(256),
  UNIQUE KEY uk_score (university_code, major_code, exam_year, degree_type)
);

CREATE TABLE IF NOT EXISTS t_exam_calendar (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  exam_year SMALLINT NOT NULL,
  node_code VARCHAR(64) NOT NULL,
  node_name VARCHAR(128) NOT NULL,
  start_date DATE,
  end_date DATE,
  description VARCHAR(512),
  UNIQUE KEY uk_node (exam_year, node_code)
);

CREATE TABLE IF NOT EXISTS user_profile (
  user_id VARCHAR(64) PRIMARY KEY,
  persona VARCHAR(32) DEFAULT 'fresh',
  target_year SMALLINT,
  weak_subjects JSON,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS t_audit_trace (
  trace_id VARCHAR(64) PRIMARY KEY,
  user_id VARCHAR(64),
  session_id VARCHAR(64),
  query TEXT,
  answer TEXT,
  memory_hit VARCHAR(16),
  agent_ids JSON,
  delegate_path JSON,
  chunk_ids JSON,
  model VARCHAR(32),
  guardrail_result VARCHAR(16),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS t_faq_hot (
  faq_id VARCHAR(64) PRIMARY KEY,
  canonical_q VARCHAR(512) NOT NULL,
  canonical_a TEXT NOT NULL,
  status ENUM('draft','published') DEFAULT 'published',
  effective_date DATE,
  reviewer VARCHAR(64),
  source_url VARCHAR(512)
);

INSERT INTO t_faq_hot (faq_id, canonical_q, canonical_a, reviewer, source_url) VALUES
('faq_001', '研招网官方入口是什么', '中国研究生招生信息网：https://yz.chsi.com.cn （请以官网最新通知为准）', '教研组', 'https://yz.chsi.com.cn'),
('faq_002', '网上确认照片底色要求', '一般为蓝底或白底，具体以报考点及省级招办当年通知为准。', '教研组', 'https://yz.chsi.com.cn'),
('faq_003', '预报名和正式报名区别', '预报名主要用于熟悉流程；正式报名才具有效力。两阶段均需关注研招网通知。', '教研组', 'https://yz.chsi.com.cn')
ON DUPLICATE KEY UPDATE canonical_a=VALUES(canonical_a);

INSERT INTO t_exam_calendar (exam_year, node_code, node_name, start_date, end_date, description) VALUES
(2025, 'confirm', '网上确认', '2025-10-28', '2025-11-11', '2025考研网上确认（示例日期，以官方为准）')
ON DUPLICATE KEY UPDATE description=VALUES(description);

INSERT INTO t_score_line (university_code, university_name, major_code, major_name, exam_year, degree_type, total_score, source_doc) VALUES
('10284', '南京大学', '081200', '计算机科学与技术', 2024, '学硕', 365, '南大研招网公示'),
('10003', '清华大学', '081200', '计算机科学与技术', 2024, '学硕', 380, '清华研招网公示')
ON DUPLICATE KEY UPDATE total_score=VALUES(total_score);
