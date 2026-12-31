-- =============================================
-- Finora
-- Script: 002_create_expense.sql
-- Purpose: Create the expense table
-- Dependency: 001_create_category.sql
-- =============================================

CREATE TABLE IF NOT EXISTS "EXPENSE" (
    "id" INTEGER UNIQUE,

    "title" STRING NOT NULL
        CHECK (length(trim("title")) > 0),

    "amount" DECIMAL(18, 2) NOT NULL
        CHECK (
            typeof("amount") IN ('integer', 'real')
            AND "amount" > 0
        ),

    "expense_date" DATE NOT NULL,

    "payment_method" STRING NOT NULL
        CHECK (length(trim("payment_method")) > 0),

    "notes" STRING,

    "category_id" INTEGER NOT NULL,

    "created_at" DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    "updated_at" DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY ("id" AUTOINCREMENT),

    FOREIGN KEY ("category_id")
        REFERENCES "CATEGORY" ("id")
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);