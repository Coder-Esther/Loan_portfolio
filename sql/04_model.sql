-- Split clean_rows into four tables, each with one clear grain.
-- PRIMARY KEY stops duplicate rows. REFERENCES stops links to missing rows.
-- If the data broke either rule, this file would fail with an error.

-- Drop in this order, because later tables point to earlier ones
DROP TABLE IF EXISTS repayments;
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS customers;


-- One row per customer
CREATE TABLE customers (
    customer_id      VARCHAR PRIMARY KEY,
    first_applied_at TIMESTAMP NOT NULL,
    first_issued_at  TIMESTAMP              -- empty if never given a loan
);

INSERT INTO customers
SELECT
    customer_id,
    MIN(applied_at),
    MIN(issued_at)
FROM clean_rows
GROUP BY customer_id;


-- One row per application: every rejected row, plus one row per loan.
-- The source has no reliable application key, so we number them by date.
CREATE TABLE applications (
    application_id   INTEGER PRIMARY KEY,
    customer_id      VARCHAR NOT NULL REFERENCES customers (customer_id),
    applied_at       TIMESTAMP NOT NULL,
    product_id       VARCHAR NOT NULL,
    product_category VARCHAR NOT NULL,
    requested_value  DOUBLE NOT NULL,
    is_accepted      BOOLEAN NOT NULL,
    loan_id          VARCHAR UNIQUE         -- empty if rejected
);

INSERT INTO applications
WITH one_row_each AS (
    -- An accepted loan has one row per repayment, so keep only its first row.
    -- Every rejected row is its own application, so all of them are kept.
    SELECT *
    FROM clean_rows
    QUALIFY NOT is_accepted
         OR ROW_NUMBER() OVER (PARTITION BY loan_id ORDER BY row_id) = 1
)
SELECT
    ROW_NUMBER() OVER (ORDER BY applied_at, row_id),
    customer_id,
    applied_at,
    product_id,
    product_category,
    requested_value,
    is_accepted,
    loan_id
FROM one_row_each;


-- One row per loan
CREATE TABLE loans (
    loan_id              VARCHAR PRIMARY KEY,
    application_id       INTEGER NOT NULL UNIQUE REFERENCES applications (application_id),
    customer_id          VARCHAR NOT NULL REFERENCES customers (customer_id),
    product_id           VARCHAR NOT NULL,
    product_category     VARCHAR NOT NULL,
    investor_id          VARCHAR NOT NULL,
    loan_value           DOUBLE NOT NULL,
    issued_at            TIMESTAMP NOT NULL,
    due_at               TIMESTAMP NOT NULL,
    due_date_was_filled  BOOLEAN NOT NULL,
    source_default_flag  BOOLEAN NOT NULL,
    customer_loan_number INTEGER NOT NULL   -- 1 = the customer's first loan in this data
);

INSERT INTO loans
WITH loan_facts AS (
    -- DISTINCT collapses the repeated rows only if every column agrees.
    -- If a loan had two different values, the PRIMARY KEY would reject it.
    SELECT DISTINCT
        loan_id, customer_id, product_id, product_category, investor_id,
        requested_value, issued_at, due_at, due_date_was_filled, source_default_flag
    FROM clean_rows
    WHERE is_accepted
)
SELECT
    f.loan_id,
    a.application_id,
    f.customer_id,
    f.product_id,
    f.product_category,
    f.investor_id,
    f.requested_value,
    f.issued_at,
    f.due_at,
    f.due_date_was_filled,
    f.source_default_flag,
    ROW_NUMBER() OVER (PARTITION BY f.customer_id ORDER BY f.issued_at, f.loan_id)
FROM loan_facts AS f
JOIN applications AS a ON a.loan_id = f.loan_id;


-- One row per repayment
CREATE TABLE repayments (
    repayment_id     VARCHAR PRIMARY KEY,
    loan_id          VARCHAR NOT NULL REFERENCES loans (loan_id),
    paid_at          TIMESTAMP NOT NULL,
    repaid_amount    DOUBLE NOT NULL,
    is_final_payment BOOLEAN NOT NULL,
    is_confirmed     BOOLEAN NOT NULL
);

INSERT INTO repayments
SELECT
    repayment_id,
    loan_id,
    paid_at,
    repaid_amount,
    is_final_payment,
    is_confirmed
FROM clean_rows
WHERE is_accepted;
