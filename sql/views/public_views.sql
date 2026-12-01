CREATE VIEW analytics.uci_client_features AS
SELECT client_id, credit_limit_ntd, sex_code, education_code, marriage_code, age_years
FROM core.uci_clients;

CREATE VIEW analytics.uci_monthly_summary AS
SELECT month, count(*) AS client_rows, sum(bill_ntd) AS statement_total_ntd,
       sum(paid_ntd) AS recorded_paid_ntd,
       count(*) FILTER (WHERE repayment_status_code > 0) AS positive_status_rows
FROM core.uci_monthly_history
GROUP BY month;

CREATE VIEW analytics.synthetic_schedule_status AS
SELECT s.loan_id, s.number, s.due, s.due_cents, p.paid_on, p.paid_cents,
       CASE WHEN p.loan_id IS NULL THEN 'no_payment_record'
            WHEN p.paid_on > s.due THEN 'paid_after_due'
            ELSE 'paid_by_due' END AS payment_status
FROM core.synthetic_schedules AS s
LEFT JOIN core.synthetic_payments AS p USING (loan_id, number);
