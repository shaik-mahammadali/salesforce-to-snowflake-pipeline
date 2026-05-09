-- Lead conversion funnel analysis
-- Answers: Which lead sources convert best?
-- What is our conversion rate?

WITH leads AS (
    SELECT * FROM {{ ref('stg_leads') }}
),

conversion_summary AS (
    SELECT
        lead_source,
        industry,
        country,
        COUNT(*)                            AS total_leads,
        COUNT(CASE WHEN is_converted THEN 1 END)
                                            AS converted_leads,
        COUNT(CASE WHEN lead_category = 'Active' THEN 1 END)
                                            AS active_leads,
        COUNT(CASE WHEN lead_category = 'Closed' THEN 1 END)
                                            AS closed_leads,

        -- Conversion rate
        ROUND(
            COUNT(CASE WHEN is_converted THEN 1 END) * 100.0 /
            NULLIF(COUNT(*), 0)
        , 2)                                AS conversion_rate_pct,

        -- Average revenue of converted leads
        ROUND(AVG(
            CASE WHEN is_converted
            THEN annual_revenue END
        ), 0)                               AS avg_converted_revenue,

        -- Total pipeline potential
        SUM(CASE WHEN NOT is_converted
            THEN annual_revenue ELSE 0 END) AS unconverted_revenue_potential

    FROM leads
    GROUP BY lead_source, industry, country
),

ranked AS (
    SELECT *,
        RANK() OVER (
            ORDER BY conversion_rate_pct DESC
        )                                   AS conversion_rank
    FROM conversion_summary
    WHERE total_leads >= 5
)

SELECT * FROM ranked
ORDER BY conversion_rate_pct DESC