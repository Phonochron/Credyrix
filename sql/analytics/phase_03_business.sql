-- 01 | Reconcile clients, labeled clients and observed positive outcomes.
SELECT count(*) AS clients, count(o.client_id) AS labeled_clients,
       coalesce(sum(o.default_payment_next_month), 0) AS observed_defaults
FROM core.uci_clients c LEFT JOIN core.uci_outcomes o USING (client_id);

-- 02 | Cross-check limit mean, median and quartiles at client grain.
SELECT avg(credit_limit_ntd) AS mean,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY credit_limit_ntd) AS median,
       percentile_cont(0.25) WITHIN GROUP (ORDER BY credit_limit_ntd) AS p25,
       percentile_cont(0.75) WITHIN GROUP (ORDER BY credit_limit_ntd) AS p75
FROM core.uci_clients;

-- 03 | Monthly population, positive and underspecified repayment codes.
SELECT month, count(*) AS rows, count(repayment_status_code) AS known_status,
       count(*) FILTER (WHERE repayment_status_code > 0) AS positive_status_rows,
       count(*) FILTER (WHERE repayment_status_code IN (-2, 0)) AS underspecified_status_rows
FROM analytics.uci_month_observations GROUP BY month ORDER BY month;

-- 04 | Behavior population at one row per client.
SELECT CASE WHEN status_months <> 6 THEN 'unknown'
            WHEN positive_months = 0 THEN 'zero'
            WHEN positive_months = 1 THEN 'one' ELSE 'two_or_more' END AS segment,
       count(*) AS clients, count(o.client_id) AS labeled_clients,
       sum(default_payment_next_month) AS outcomes_1
FROM analytics.uci_client_history LEFT JOIN core.uci_outcomes o USING (client_id)
GROUP BY 1 ORDER BY 1;

-- 05 | Contiguous transitions between recorded monthly status codes.
SELECT prior_contiguous_status, repayment_status_code, count(*) AS pairs
FROM analytics.uci_month_observations
WHERE prior_contiguous_status IS NOT NULL AND repayment_status_code IS NOT NULL
GROUP BY 1, 2 ORDER BY 1, 2;

-- 06 | Payment-to-prior-bill proxy eligibility, by month.
SELECT month, count(paid_to_prior_bill_proxy) AS eligible_paid_bill_rows,
       count(*) - count(paid_to_prior_bill_proxy) AS excluded_rows
FROM analytics.uci_month_observations GROUP BY month ORDER BY month;

-- 07 | Signed statement, paid amount and utilization medians by month.
SELECT month,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY bill_ntd) AS bill_median_ntd,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY paid_ntd) AS paid_median_ntd,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY utilization_proxy) AS utilization_median
FROM analytics.uci_month_observations GROUP BY month ORDER BY month;

-- 08 | Synthetic schedule maturity and gross cash at the fixed cutoff.
SELECT count(*) FILTER (WHERE s.due <= DATE '2024-09-30') AS due_schedules,
       count(*) FILTER (WHERE s.due > DATE '2024-09-30') AS future_schedules,
       sum(s.due_cents) FILTER (WHERE s.due <= DATE '2024-09-30') AS due_cents,
       coalesce((SELECT sum(p.paid_cents) FROM core.synthetic_payments p
           JOIN core.synthetic_loans l USING (loan_id)
           WHERE p.paid_on <= DATE '2024-09-30' AND l.originated <= DATE '2024-09-30'), 0)
           AS gross_collected_cents
FROM core.synthetic_schedules s JOIN core.synthetic_loans l USING (loan_id)
WHERE l.originated <= DATE '2024-09-30';

-- 09 | Synthetic full on-time obligations. Aggregate allocations first.
WITH timely AS (
    SELECT p.loan_id, p.number, sum(p.paid_cents) AS cents
    FROM core.synthetic_payments p JOIN core.synthetic_schedules s USING (loan_id, number)
    WHERE p.paid_on <= s.due GROUP BY p.loan_id, p.number
)
SELECT count(*) FILTER (WHERE coalesce(t.cents, 0) >= s.due_cents) AS on_time_schedules
FROM core.synthetic_schedules s JOIN core.synthetic_loans l USING (loan_id)
LEFT JOIN timely t USING (loan_id, number)
WHERE s.due <= DATE '2024-09-30' AND l.originated <= DATE '2024-09-30';

-- 10 | Synthetic overdue schedules, uncovered amounts and maximum DPD.
WITH paid AS (
    SELECT loan_id, number, sum(paid_cents) AS cents FROM core.synthetic_payments
    WHERE paid_on <= DATE '2024-09-30' GROUP BY loan_id, number
)
SELECT count(*) AS overdue_schedules,
       coalesce(sum(s.due_cents - coalesce(p.cents, 0)), 0) AS overdue_remaining_due_cents,
       max(DATE '2024-09-30' - s.due) AS max_days_past_due
FROM core.synthetic_schedules s JOIN core.synthetic_loans l USING (loan_id)
LEFT JOIN paid p USING (loan_id, number)
WHERE s.due < DATE '2024-09-30' AND l.originated <= DATE '2024-09-30'
  AND coalesce(p.cents, 0) < s.due_cents;
