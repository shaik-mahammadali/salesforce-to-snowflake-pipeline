WITH source AS (
    SELECT * FROM {{ source('raw', 'SF_CONTACTS') }}
),

cleaned AS (
    SELECT
        SF_ID                                           AS contact_id,
        ACCOUNT_ID                                      AS account_id,
        TRIM(FIRST_NAME)                                AS first_name,
        TRIM(LAST_NAME)                                 AS last_name,
        TRIM(FIRST_NAME) || ' ' || TRIM(LAST_NAME)     AS full_name,
        LOWER(TRIM(EMAIL))                              AS email,
        PHONE                                           AS phone,
        TRIM(TITLE)                                     AS title,
        TRIM(DEPARTMENT)                                AS department,
        INITCAP(MAILING_CITY)                           AS mailing_city,
        MAILING_STATE                                   AS mailing_state,
        MAILING_COUNTRY                                 AS mailing_country,
        CREATED_DATE                                    AS created_date,
        LAST_MODIFIED_DATE                              AS last_modified_date,
        IS_DELETED                                      AS is_deleted,
        LOADED_AT

    FROM source
    WHERE SF_ID IS NOT NULL
      AND IS_DELETED = FALSE
)

SELECT * FROM cleaned