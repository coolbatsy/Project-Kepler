-- ============================================================
-- Project KEPLER — MySQL 8.0+ Database Schema
-- Compatible with TiDB Cloud Serverless, Aiven, Railway, & MySQL 8
-- ============================================================

CREATE DATABASE IF NOT EXISTS kepler_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kepler_db;

-- 1. Core Users Table
CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  username VARCHAR(32) NOT NULL,
  username_lower VARCHAR(32) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  avatar VARCHAR(64) NOT NULL DEFAULT 'avatar-01.jpg',
  bio VARCHAR(160) NULL DEFAULT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  last_login_at TIMESTAMP NULL DEFAULT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_username_lower (username_lower)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Future-ready Saved Skill Pathways Table
CREATE TABLE IF NOT EXISTS saved_pathways (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id BIGINT UNSIGNED NOT NULL,
  topic VARCHAR(120) NOT NULL,
  pathway_json JSON NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_saved_pathways_user_id (user_id),
  CONSTRAINT fk_saved_pathways_user
    FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
