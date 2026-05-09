-- Case resolution SLA tracking
-- Answers: Are we meeting SLA targets?
-- Which cases need escalation?

WITH cases AS (
    SELECT * FROM {{ ref('stg_cases') }}
),

accounts AS (
    SELECT * FROM {{ ref('stg_accounts') }}
),

case_analysis AS (
    SELECT
        c.case_id,
        c.case_number,
        c.subject,
        c.status,
        c.priority,
        c.priority_rank,
        c.origin,
        c.case_type,
        c.is_closed,
        c.is_escalated,
        c.hours_to_resolve,
        c.created_date,
        c.closed_date,
        a.account_name,
        a.industry,
        a.account_tier,

        -- SLA target hours by priority
        CASE c.priority
            WHEN 'High'   THEN 4
            WHEN 'Medium' THEN 24
            WHEN 'Low'    THEN 72
            ELSE 168
        END                             AS sla_target_hours,

        -- SLA status
        CASE
            WHEN c.is_closed = FALSE
             AND c.hours_to_resolve >
                 CASE c.priority
                     WHEN 'High'   THEN 4
                     WHEN 'Medium' THEN 24
                     WHEN 'Low'    THEN 72
                     ELSE 168
                 END
            THEN 'SLA Breached'
            WHEN c.is_closed = FALSE
            THEN 'In Progress'
            WHEN c.hours_to_resolve <=
                 CASE c.priority
                     WHEN 'High'   THEN 4
                     WHEN 'Medium' THEN 24
                     WHEN 'Low'    THEN 72
                     ELSE 168
                 END
            THEN 'Resolved Within SLA'
            ELSE 'Resolved Outside SLA'
        END                             AS sla_status

    FROM cases c
    LEFT JOIN {{ ref('mart_account_health') }} a
        ON c.account_id = a.account_id
)

SELECT * FROM case_analysis
ORDER BY priority_rank ASC, created_date DESC