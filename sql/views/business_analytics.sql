CREATE VIEW analytics.uci_month_observations AS
WITH history AS (
    SELECT h.*, lag(month) OVER client_month AS previous_month,
           lag(bill_ntd) OVER client_month AS previous_bill_ntd,
           lag(repayment_status_code) OVER client_month AS previous_status
    FROM core.uci_monthly_history h
    WINDOW client_month AS (PARTITION BY client_id ORDER BY month)
)
SELECT h.client_id, h.month, h.bill_ntd, h.paid_ntd, h.repayment_status_code,
       h.bill_ntd::double precision / NULLIF(c.credit_limit_ntd, 0) AS utilization_proxy,
       CASE WHEN h.previous_month = (h.month - INTERVAL '1 month')::date
                  AND h.previous_bill_ntd > 0
            THEN h.paid_ntd::double precision / h.previous_bill_ntd END AS paid_to_prior_bill_proxy,
       CASE WHEN h.previous_month = (h.month - INTERVAL '1 month')::date
            THEN h.previous_status END AS prior_contiguous_status
FROM history h JOIN core.uci_clients c USING (client_id);

CREATE VIEW analytics.uci_client_history AS
WITH summary AS (
    SELECT client_id, count(*) AS history_months,
           count(repayment_status_code) AS status_months,
           count(*) FILTER (WHERE repayment_status_code > 0) AS positive_months,
           count(utilization_proxy) AS utilization_months,
           avg(utilization_proxy) AS mean_utilization_proxy,
           count(paid_to_prior_bill_proxy) AS eligible_paid_bill_months,
           avg(paid_to_prior_bill_proxy) AS mean_paid_to_prior_bill_proxy
    FROM analytics.uci_month_observations GROUP BY client_id
)
SELECT c.client_id, c.credit_limit_ntd,
       coalesce(s.history_months, 0) AS history_months,
       coalesce(s.status_months, 0) AS status_months,
       coalesce(s.positive_months, 0) AS positive_months,
       coalesce(s.utilization_months, 0) AS utilization_months,
       s.mean_utilization_proxy,
       coalesce(s.eligible_paid_bill_months, 0) AS eligible_paid_bill_months,
       s.mean_paid_to_prior_bill_proxy
FROM core.uci_clients c LEFT JOIN summary s USING (client_id);
