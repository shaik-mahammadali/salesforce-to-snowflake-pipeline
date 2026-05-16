-- Account health scorecard
-- Answers: Which accounts need attention?
-- Who are our best customers?

WITH accounts AS (
    SELECT * FROM {{ ref('stg_accounts') }}
),

opportunities AS (
    SELECT * FROM {{ ref('stg_opportunities') }}
),

cases AS (
    SELECT * FROM {{ ref('stg_cases') }}
),

contacts AS (
    SELECT * FROM {{ ref('stg_contacts') }}
),


account_opps AS (
    SELECT
        account_id,
        COUNT(*)                        AS total_deals,
        SUM(amount)                     AS total_pipeline,
        SUM(CASE WHEN is_won THEN amount ELSE 0 END)
                                        AS won_revenue,
        COUNT(CASE WHEN is_won THEN 1 END)
                                        AS won_deals,
        COUNT(CASE WHEN deal_status = 'Open' THEN 1 END)
                                        AS open_deals
  FROM opportunities o
LEFT JOIN accounts a
    ON o.account_id = a.account_id
    GROUP BY account_id
),

account_cases AS (
    SELECT
        account_id,
        COUNT(*)                        AS total_cases,
        COUNT(CASE WHEN NOT is_closed THEN 1 END)
                                        AS open_cases,
        COUNT(CASE WHEN is_escalated THEN 1 END)
                                        AS escalated_cases,
        ROUND(AVG(hours_to_resolve), 1) AS avg_resolution_hours
    FROM cases
    GROUP BY account_id
),

account_contacts AS (
    SELECT
        account_id,
        COUNT(*)                        AS total_contacts
    FROM contacts
    GROUP BY account_id
),

final AS (
    SELECT
        a.account_id,
        a.account_name,
        a.industry,
        a.account_type,
        a.annual_revenue,
        a.employee_count,
        a.billing_city,
        a.billing_country,

        -- Opportunity metrics
        COALESCE(o.total_deals, 0)      AS total_deals,
        COALESCE(o.open_deals, 0)       AS open_deals,
        COALESCE(o.won_deals, 0)        AS won_deals,
        COALESCE(o.won_revenue, 0)      AS won_revenue,
        COALESCE(o.total_pipeline, 0)   AS total_pipeline,

        -- Case metrics
        COALESCE(c.total_cases, 0)      AS total_cases,
        COALESCE(c.open_cases, 0)       AS open_cases,
        COALESCE(c.escalated_cases, 0)  AS escalated_cases,
        COALESCE(c.avg_resolution_hours, 0) AS avg_resolution_hours,

        -- Contact metrics
        COALESCE(ct.total_contacts, 0)  AS total_contacts,

        -- Win rate
        CASE
            WHEN COALESCE(o.total_deals, 0) = 0 THEN 0
            ELSE ROUND(
                COALESCE(o.won_deals, 0) * 100.0 /
                NULLIF(o.total_deals, 0), 1)
        END                             AS win_rate_pct,

        -- Health score (0-100)
        LEAST(100,
            COALESCE(o.won_deals, 0) * 10 +
            COALESCE(o.open_deals, 0) * 5 -
            COALESCE(c.open_cases, 0) * 3 -
            COALESCE(c.escalated_cases, 0) * 10 +
            COALESCE(ct.total_contacts, 0) * 2
        )                               AS health_score,

        -- Account tier
        CASE
            WHEN COALESCE(o.won_revenue, 0) >= 500000 THEN 'Platinum'
            WHEN COALESCE(o.won_revenue, 0) >= 100000 THEN 'Gold'
            WHEN COALESCE(o.won_revenue, 0) >= 50000  THEN 'Silver'
            ELSE 'Bronze'
        END                             AS account_tier

    FROM accounts a
    LEFT JOIN account_opps o ON a.account_id = o.account_id
    LEFT JOIN account_cases c ON a.account_id = c.account_id
    LEFT JOIN account_contacts ct ON a.account_id = ct.account_id
)

SELECT * FROM final
ORDER BY won_revenue DESC