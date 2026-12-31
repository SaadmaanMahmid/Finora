-- =============================================
-- Finora
-- Script: 001_create_category.sql
-- Purpose: Create the expense category table
-- =============================================

CREATE TABLE IF NOT EXISTS "CATEGORY" (
    "id" INTEGER UNIQUE,
    "name" STRING NOT NULL
        CHECK (length(trim(name)) > 0 AND length("name") <= 240) UNIQUE,
    "description" STRING,

    PRIMARY KEY ("id" AUTOINCREMENT)
);