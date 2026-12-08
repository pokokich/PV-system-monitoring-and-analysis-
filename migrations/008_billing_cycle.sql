-- Billing cycles: the reading periods of the entered invoices (meter reading to meter reading, often not
-- calendar months). The cycles after the last invoice are projected by the dashboard (web/billing.py)
-- from the usual reading day (from the invoices, else the setting billing_reading_day, else calendar months).
CREATE VIEW IF NOT EXISTS billing_cycle AS
SELECT invoice_no,
       period_from                                              AS cycle_from,
       period_to                                                AS cycle_to,
       CAST(julianday(period_to) - julianday(period_from) + 1 AS INTEGER) AS days,
       issued,
       day_kwh, night_kwh,
       total_ccy
FROM grid_invoice
ORDER BY period_from;
