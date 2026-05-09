-- Sales pipeline analysis by stage
-- Answers: What is our total pipeline value? 
-- Which deals are close to closing?

WITH opportunities AS (
    SELECT * FROM {{ ref('stg_opportunities') }}
),

accounts AS (
    SELECT * FROM {{ ref('stg_accounts') }}
),

pipeline AS (
    SELECT
        o.opportunity_id,
        o.opportunity_name,
        a.account_name,
        a.industry,
        o.stage_name,
        o.deal_status,
        o.amount,
        o.probability_pct,
        o.close_date,
        o.lead_source,
        o.opportunity_type,
        o.days_in_pipeline,
        o.created_date,

        -- Weighted pipeline value
        ROUND(o.amount * o.probability_pct / 100, 2)
                                        AS weighted_value,

        -- Days until close
        DATEDIFF('day',
            CURRENT_DATE(),
            o.close_date
        )                               AS days_to_close,

        -- Deal size segment
        CASE
            WHEN o.amount >= 1000000 THEN 'Enterprise'
            WHEN o.amount >= 500000  THEN 'Mid-Market'
            WHEN o.amount >= 100000  THEN 'SMB'
            ELSE 'Small'
        END                             AS deal_segment,

        -- Urgency flag
        CASE
            WHEN DATEDIFF('day', CURRENT_DATE(), o.close_date) < 30
             AND o.deal_status = 'Open'
            THEN TRUE
            ELSE FALSE
        END                             AS closing_this_month

    FROM opportunities o
    LEFT JOIN accounts a
        ON o.account_id = a.account_id
    WHERE o.deal_status != 'Lost'
)

SELECT * FROM pipeline
ORDER BY weighted_value DESC