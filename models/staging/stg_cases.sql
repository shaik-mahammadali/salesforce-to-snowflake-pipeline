WITH source AS (
    SELECT * FROM {{ source('raw', 'SF_CASES') }}
),

cleaned AS (
    SELECT
        SF_ID                           AS case_id,
        ACCOUNT_ID                      AS account_id,
        CONTACT_ID                      AS contact_id,
        CASE_NUMBER                     AS case_number,
        TRIM(SUBJECT)                   AS subject,
        STATUS                          AS status,
        PRIORITY                        AS priority,
        ORIGIN                          AS origin,
        TYPE                            AS case_type,
        IS_CLOSED                       AS is_closed,
        IS_ESCALATED                    AS is_escalated,
        CREATED_DATE                    AS created_date,
        LAST_MODIFIED_DATE              AS last_modified_date,
        CLOSED_DATE                     AS closed_date,
        IS_DELETED                      AS is_deleted,

        -- Derived columns
        CASE
            WHEN PRIORITY = 'High'   THEN 1
            WHEN PRIORITY = 'Medium' THEN 2
            WHEN PRIORITY = 'Low'    THEN 3
            ELSE 4
        END                             AS priority_rank,

        DATEDIFF('hour',
            CREATED_DATE,
            COALESCE(CLOSED_DATE,
                     CURRENT_TIMESTAMP())
        )                               AS hours_to_resolve,

        LOADED_AT

    FROM source
    WHERE SF_ID IS NOT NULL
      AND IS_DELETED = FALSE
)

SELECT * FROM cleaned