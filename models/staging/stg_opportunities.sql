WITH source AS (
    SELECT * FROM {{ source('raw', 'SF_OPPORTUNITIES') }}
),

cleaned AS (
    SELECT
        SF_ID                           AS opportunity_id,
        ACCOUNT_ID                      AS account_id,
        TRIM(NAME)                      AS opportunity_name,
        STAGE_NAME                      AS stage_name,
        AMOUNT                          AS amount,
        CLOSE_DATE                      AS close_date,
        PROBABILITY                     AS probability_pct,
        LEAD_SOURCE                     AS lead_source,
        TYPE                            AS opportunity_type,
        IS_WON                          AS is_won,
        IS_CLOSED                       AS is_closed,
        CREATED_DATE                    AS created_date,
        LAST_MODIFIED_DATE              AS last_modified_date,
        IS_DELETED                      AS is_deleted,

        -- Derived columns
        CASE
            WHEN IS_WON = TRUE  THEN 'Won'
            WHEN IS_CLOSED = TRUE
             AND IS_WON = FALSE THEN 'Lost'
            ELSE 'Open'
        END                             AS deal_status,

        DATEDIFF('day',
            CREATED_DATE,
            COALESCE(CLOSE_DATE::TIMESTAMP_NTZ,
                     CURRENT_TIMESTAMP())
        )                               AS days_in_pipeline,

        LOADED_AT

    FROM source
    WHERE SF_ID IS NOT NULL
      AND IS_DELETED = FALSE
)

SELECT * FROM cleaned