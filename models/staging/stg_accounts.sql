WITH source AS (
    SELECT * FROM {{ source('raw', 'SF_ACCOUNTS') }}
),

cleaned AS (
    SELECT
        SF_ID                           AS account_id,
        TRIM(NAME)                      AS account_name,
        INITCAP(INDUSTRY)               AS industry,
        ANNUAL_REVENUE                  AS annual_revenue,
        PHONE                           AS phone,
        INITCAP(BILLING_CITY)           AS billing_city,
        BILLING_STATE                   AS billing_state,
        BILLING_COUNTRY                 AS billing_country,
        LOWER(WEBSITE)                  AS website,
        TYPE                            AS account_type,
        NUMBER_OF_EMPLOYEES             AS employee_count,
        CREATED_DATE                    AS created_date,
        LAST_MODIFIED_DATE              AS last_modified_date,
        IS_DELETED                      AS is_deleted,
        LOADED_AT

    FROM source
    WHERE SF_ID IS NOT NULL
      AND IS_DELETED = FALSE
)

SELECT * FROM cleaned