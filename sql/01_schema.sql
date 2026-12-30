CREATE TABLE dim_category (
  category_id    NUMBER PRIMARY KEY,
  category_name  VARCHAR2(30) NOT NULL UNIQUE,
  monthly_budget NUMBER(10,2) NOT NULL CHECK (monthly_budget > 0)
);

CREATE TABLE fact_expense (
  txn_id       VARCHAR2(10) PRIMARY KEY,
  txn_date     DATE NOT NULL,
  category_id  NUMBER NOT NULL REFERENCES dim_category,
  merchant     VARCHAR2(50) NOT NULL,
  amount       NUMBER(10,2) NOT NULL,
  payment_mode VARCHAR2(20) NOT NULL,
  entry_type   VARCHAR2(10) NOT NULL CHECK (entry_type IN ('EXPENSE','REFUND'))
);

CREATE TABLE budget_alert (
  month_start   DATE,
  category_name VARCHAR2(30),
  spent         NUMBER(10,2),
  budget        NUMBER(10,2),
  PRIMARY KEY (month_start, category_name)
);
