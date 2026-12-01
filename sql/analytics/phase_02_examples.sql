-- 01 | Six historical observations per UCI client
SELECT count(*) AS clients, min(month_rows) AS minimum, max(month_rows) AS maximum
FROM (SELECT client_id, count(*) AS month_rows FROM core.uci_monthly_history GROUP BY client_id) AS coverage;

-- 02 | Compare one-to-one outcome and one-to-many history counts
SELECT (SELECT count(*) FROM core.uci_clients) AS clients,
       (SELECT count(*) FROM core.uci_outcomes) AS labeled_clients,
       (SELECT count(*) FROM core.uci_monthly_history) AS monthly_rows;

-- 03 | Check for UCI month rows with no client
SELECT count(*) AS orphan_months FROM core.uci_monthly_history h
LEFT JOIN core.uci_clients c USING (client_id) WHERE c.client_id IS NULL;

-- 04 | Descriptive historical label frequency only
SELECT o.default_payment_next_month, count(*) AS clients, avg(c.credit_limit_ntd) AS average_limit_ntd
FROM core.uci_outcomes o INNER JOIN core.uci_clients c USING (client_id)
GROUP BY o.default_payment_next_month ORDER BY 1;

-- 05 | Inspect the six documented statement periods without extrapolation
SELECT * FROM analytics.uci_monthly_summary ORDER BY month;

-- 06 | Clients with a positive repayment code in multiple observed months
WITH repeated AS (
  SELECT client_id FROM core.uci_monthly_history
  WHERE repayment_status_code > 0 GROUP BY client_id HAVING count(*) > 1
)
SELECT count(*) AS client_count FROM repeated;

-- 07 | Conserve signed balances in source units
SELECT count(*) FILTER (WHERE bill_ntd < 0) AS negative_bills,
       count(*) FILTER (WHERE bill_ntd = 0) AS zero_bills,
       count(*) FILTER (WHERE bill_ntd > 0) AS positive_bills
FROM core.uci_monthly_history;

-- 08 | Compare each observed statement with its previous observed period
WITH steps AS (
  SELECT bill_ntd, lag(bill_ntd) OVER (PARTITION BY client_id ORDER BY month) AS prior_bill
  FROM core.uci_monthly_history
)
SELECT count(prior_bill) AS comparable_rows,
       count(*) FILTER (WHERE bill_ntd > prior_bill) AS larger_statement_rows FROM steps;

-- 09 | Synthetic payment status by schedule grain
SELECT payment_status, count(*) AS schedule_rows FROM analytics.synthetic_schedule_status
GROUP BY payment_status ORDER BY payment_status;

-- 10 | Check that schedule joins preserve schedule row counts
SELECT (SELECT count(*) FROM core.synthetic_schedules) AS schedules,
       (SELECT count(*) FROM analytics.synthetic_schedule_status) AS joined_schedules;

-- 11 | Reconcile synthetic principal with total scheduled demo cents
WITH total_due AS (
  SELECT loan_id, sum(due_cents) AS due FROM core.synthetic_schedules GROUP BY loan_id
)
SELECT count(*) AS loans, sum(l.principal_cents) AS principal_cents, sum(d.due) AS due_cents
FROM core.synthetic_loans l LEFT JOIN total_due d USING (loan_id);

-- 12 | Find synthetic loans with a schedule lacking a recorded payment
SELECT count(*) AS loans FROM core.synthetic_loans l
WHERE EXISTS (
  SELECT 1 FROM analytics.synthetic_schedule_status s
  WHERE s.loan_id = l.loan_id AND s.payment_status = 'no_payment_record'
);

-- 13 | Count synthetic payments by signed delay bucket
SELECT CASE WHEN p.paid_on < s.due THEN 'early'
            WHEN p.paid_on = s.due THEN 'on_due' ELSE 'late' END AS timing,
       count(*) AS payments
FROM core.synthetic_payments p JOIN core.synthetic_schedules s USING (loan_id, number)
GROUP BY 1 ORDER BY 1;

-- 14 | Validate synthetic schedule sequence and lengths
SELECT count(*) AS inconsistent_loans FROM (
  SELECT l.loan_id FROM core.synthetic_loans l LEFT JOIN core.synthetic_schedules s USING (loan_id)
  GROUP BY l.loan_id HAVING count(s.number) <> l.installments
      OR min(s.number) <> 1 OR max(s.number) <> l.installments
) exceptions;

-- 15 | Compare stored checksums and row counts across completed runs
SELECT manifest_sha256, count(*) AS committed_runs,
       count(DISTINCT loaded_counts) AS distinct_loaded_counts
FROM audit.etl_runs WHERE status = 'committed' GROUP BY manifest_sha256;

-- 16 | Confirm labels are excluded from the reusable feature view
SELECT count(*) AS label_columns FROM information_schema.columns
WHERE table_schema = 'analytics' AND table_name = 'uci_client_features'
  AND column_name = 'default_payment_next_month';
