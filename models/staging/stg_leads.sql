WITH source AS (
    SELECT * FROM {{ source('raw', 'SF_LEADS') }}
),

cleaned AS (
    SELECT
        SF_ID                                           AS lead_id,
        TRIM(FIRST_NAME)                                AS first_name,
        TRIM(LAST_NAME)                                 AS last_name,
        TRIM(FIRST_NAME) || ' ' || TRIM(LAST_NAME)     AS full_name,
        LOWER(TRIM(EMAIL))                              AS email,
        PHONE                                           AS phone,
        TRIM(COMPANY)                                   AS company,
        TRIM(TITLE)                                     AS title,
        LEAD_SOURCE                                     AS lead_source,
        STATUS                                          AS status,
        INITCAP(INDUSTRY)                               AS industry,
        ANNUAL_REVENUE                                  AS annual_revenue,
        NUMBER_OF_EMPLOYEES                             AS employee_count,
        INITCAP(CITY)                                   AS city,
        STATE                                           AS state,
        COUNTRY                                         AS country,
        IS_CONVERTED                                    AS is_converted,
        CONVERTED_DATE                                  AS converted_date,
        CREATED_DATE                                    AS created_date,
        LAST_MODIFIED_DATE                              AS last_modified_date,
        IS_DELETED                                      AS is_deleted,

        -- Derived columns
        CASE
            WHEN IS_CONVERTED = TRUE        THEN 'Converted'
            WHEN STATUS ILIKE '%closed%'    THEN 'Closed'
            ELSE 'Active'
        END                                             AS lead_category,

        LOADED_AT

    FROM source
    WHERE SF_ID IS NOT NULL
      AND IS_DELETED = FALSE
)

SELECT * FROM cleaned