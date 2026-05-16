WITH opportunities AS (
    SELECT * FROM {{ ref('stg_opportunities') }}
),

accounts AS (
    SELECT * FROM {{ ref('stg_accounts') }}
),

opps_with_segment AS (
    SELECT
        o.*,
        a.industry,
        -- Calculate deal segment here
        CASE
            WHEN o.amount >= 1000000 THEN 'Enterprise'
            WHEN o.amount >= 500000  THEN 'Mid-Market'
            WHEN o.amount >= 100000  THEN 'SMB'
            ELSE 'Small'
        END                             AS deal_segment,

        -- Weighted value
        ROUND(o.amount * o.probability_pct / 100, 2)
                                        AS weighted_value

    FROM opportunities o
    LEFT JOIN accounts a ON o.account_id = a.account_id
),

performance AS (
    SELECT
        industry,
        lead_source,
        opportunity_type,
        deal_segment,

        -- Volume metrics
        COUNT(*)                        AS total_opportunities,
        COUNT(CASE WHEN is_won THEN 1 END)
                                        AS won_deals,
        COUNT(CASE WHEN deal_status = 'Open' THEN 1 END)
                                        AS open_deals,
        COUNT(CASE WHEN deal_status = 'Lost' THEN 1 END)
                                        AS lost_deals,

        -- Revenue metrics
        SUM(CASE WHEN is_won
            THEN amount ELSE 0 END)     AS total_won_revenue,
        SUM(CASE WHEN deal_status = 'Open'
            THEN weighted_value ELSE 0 END)
                                        AS weighted_pipeline,
        ROUND(AVG(amount), 0)           AS avg_deal_size,

        -- Performance metrics
        ROUND(
            COUNT(CASE WHEN is_won THEN 1 END) * 100.0 /
            NULLIF(COUNT(*), 0)
        , 1)                            AS win_rate_pct,

        ROUND(AVG(
            CASE WHEN is_won
            THEN days_in_pipeline END
        ), 0)                           AS avg_days_to_close

    FROM opps_with_segment
    GROUP BY
        industry,
        lead_source,
        opportunity_type,
        deal_segment
)

SELECT *,
    RANK() OVER (
        ORDER BY total_won_revenue DESC
    )                                   AS revenue_rank
FROM performance
ORDER BY total_won_revenue DESC