from simple_salesforce import Salesforce
import snowflake.connector
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime
import os
import json

load_dotenv()

# ── CONNECTIONS ──────────────────────────────────────
print("=" * 55)
print("  SALESFORCEFLOW -- Extract & Load Pipeline")
print("=" * 55)

print("\nConnecting to Salesforce...")
sf = Salesforce(
    username       = os.getenv('SF_USERNAME'),
    password       = os.getenv('SF_PASSWORD'),
    security_token = os.getenv('SF_SECURITY_TOKEN'),
    domain         = os.getenv('SF_DOMAIN', 'login')
)
print("  Salesforce connected!")

print("Connecting to Snowflake...")
conn = snowflake.connector.connect(
    account   = os.getenv('SNOWFLAKE_ACCOUNT'),
    user      = os.getenv('SNOWFLAKE_USER'),
    password  = os.getenv('SNOWFLAKE_PASSWORD'),
    database  = os.getenv('SNOWFLAKE_DATABASE'),
    warehouse = os.getenv('SNOWFLAKE_WAREHOUSE'),
    role      = os.getenv('SNOWFLAKE_ROLE'),
    schema    = 'RAW'
)
cursor = conn.cursor()
print("  Snowflake connected!")

# ── CREATE RAW TABLES ─────────────────────────────────
print("\nCreating RAW tables...")

cursor.execute("""
CREATE OR REPLACE TABLE RAW.SF_ACCOUNTS (
    SF_ID               VARCHAR(18),
    NAME                VARCHAR(255),
    INDUSTRY            VARCHAR(100),
    ANNUAL_REVENUE      NUMBER(18,2),
    PHONE               VARCHAR(50),
    BILLING_CITY        VARCHAR(100),
    BILLING_STATE       VARCHAR(100),
    BILLING_COUNTRY     VARCHAR(100),
    WEBSITE             VARCHAR(255),
    TYPE                VARCHAR(100),
    NUMBER_OF_EMPLOYEES NUMBER(10),
    DESCRIPTION         VARCHAR(1000),
    CREATED_DATE        TIMESTAMP_NTZ,
    LAST_MODIFIED_DATE  TIMESTAMP_NTZ,
    IS_DELETED          BOOLEAN,
    LOADED_AT           TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
""")

cursor.execute("""
CREATE OR REPLACE TABLE RAW.SF_CONTACTS (
    SF_ID               VARCHAR(18),
    ACCOUNT_ID          VARCHAR(18),
    FIRST_NAME          VARCHAR(100),
    LAST_NAME           VARCHAR(100),
    EMAIL               VARCHAR(255),
    PHONE               VARCHAR(50),
    TITLE               VARCHAR(100),
    DEPARTMENT          VARCHAR(100),
    MAILING_CITY        VARCHAR(100),
    MAILING_STATE       VARCHAR(100),
    MAILING_COUNTRY     VARCHAR(100),
    CREATED_DATE        TIMESTAMP_NTZ,
    LAST_MODIFIED_DATE  TIMESTAMP_NTZ,
    IS_DELETED          BOOLEAN,
    LOADED_AT           TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
""")

cursor.execute("""
CREATE OR REPLACE TABLE RAW.SF_OPPORTUNITIES (
    SF_ID               VARCHAR(18),
    ACCOUNT_ID          VARCHAR(18),
    NAME                VARCHAR(255),
    STAGE_NAME          VARCHAR(100),
    AMOUNT              NUMBER(18,2),
    CLOSE_DATE          DATE,
    PROBABILITY         NUMBER(5,2),
    LEAD_SOURCE         VARCHAR(100),
    TYPE                VARCHAR(100),
    IS_WON              BOOLEAN,
    IS_CLOSED           BOOLEAN,
    DESCRIPTION         VARCHAR(1000),
    CREATED_DATE        TIMESTAMP_NTZ,
    LAST_MODIFIED_DATE  TIMESTAMP_NTZ,
    IS_DELETED          BOOLEAN,
    DEAL_SEGMENT        VARCHAR(100),
    LOADED_AT           TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
""")

cursor.execute("""
CREATE OR REPLACE TABLE RAW.SF_CASES (
    SF_ID               VARCHAR(18),
    ACCOUNT_ID          VARCHAR(18),
    CONTACT_ID          VARCHAR(18),
    CASE_NUMBER         VARCHAR(20),
    SUBJECT             VARCHAR(255),
    STATUS              VARCHAR(100),
    PRIORITY            VARCHAR(50),
    ORIGIN              VARCHAR(100),
    TYPE                VARCHAR(100),
    DESCRIPTION         VARCHAR(2000),
    IS_CLOSED           BOOLEAN,
    IS_ESCALATED        BOOLEAN,
    CREATED_DATE        TIMESTAMP_NTZ,
    LAST_MODIFIED_DATE  TIMESTAMP_NTZ,
    CLOSED_DATE         TIMESTAMP_NTZ,
    IS_DELETED          BOOLEAN,
    LOADED_AT           TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
""")

cursor.execute("""
CREATE OR REPLACE TABLE RAW.SF_LEADS (
    SF_ID               VARCHAR(18),
    FIRST_NAME          VARCHAR(100),
    LAST_NAME           VARCHAR(100),
    EMAIL               VARCHAR(255),
    PHONE               VARCHAR(50),
    COMPANY             VARCHAR(255),
    TITLE               VARCHAR(100),
    LEAD_SOURCE         VARCHAR(100),
    STATUS              VARCHAR(100),
    INDUSTRY            VARCHAR(100),
    ANNUAL_REVENUE      NUMBER(18,2),
    NUMBER_OF_EMPLOYEES NUMBER(10),
    CITY                VARCHAR(100),
    STATE               VARCHAR(100),
    COUNTRY             VARCHAR(100),
    IS_CONVERTED        BOOLEAN,
    CONVERTED_DATE      DATE,
    CREATED_DATE        TIMESTAMP_NTZ,
    LAST_MODIFIED_DATE  TIMESTAMP_NTZ,
    IS_DELETED          BOOLEAN,
    LOADED_AT           TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
)
""")

print("  All RAW tables created!")

# ── HELPER FUNCTIONS ──────────────────────────────────
def safe_val(val):
    if val is None:
        return None
    if isinstance(val, str):
        return val[:2000] if len(val) > 2000 else val
    return val

def parse_dt(val):
    if not val:
        return None
    try:
        return datetime.strptime(val[:19], '%Y-%m-%dT%H:%M:%S')
    except:
        return None

def parse_date(val):
    if not val:
        return None
    try:
        return datetime.strptime(val, '%Y-%m-%d').date()
    except:
        return None

def load_to_snowflake(cursor, table, rows, cols):
    if not rows:
        return 0
    cursor.execute(f"TRUNCATE TABLE RAW.{table}")
    placeholders = ', '.join(['%s'] * len(cols))
    col_str = ', '.join(cols)
    sql = f"INSERT INTO RAW.{table} ({col_str}) VALUES ({placeholders})"
    cursor.executemany(sql, rows)
    cursor.execute(f"SELECT COUNT(*) FROM RAW.{table}")
    count = cursor.fetchone()[0]
    return count

# ── EXTRACT & LOAD ACCOUNTS ───────────────────────────
print("\nExtracting Accounts...")
soql = """
    SELECT Id, Name, Industry, AnnualRevenue,
           Phone, BillingCity, BillingState,
           BillingCountry, Website, Type,
           NumberOfEmployees, Description,
           CreatedDate, LastModifiedDate, IsDeleted
    FROM Account
    ORDER BY LastModifiedDate DESC
"""
result = sf.query_all(soql)
records = result['records']

rows = []
for r in records:
    rows.append((
        safe_val(r.get('Id')),
        safe_val(r.get('Name')),
        safe_val(r.get('Industry')),
        r.get('AnnualRevenue'),
        safe_val(r.get('Phone')),
        safe_val(r.get('BillingCity')),
        safe_val(r.get('BillingState')),
        safe_val(r.get('BillingCountry')),
        safe_val(r.get('Website')),
        safe_val(r.get('Type')),
        r.get('NumberOfEmployees'),
        safe_val(r.get('Description')),
        parse_dt(r.get('CreatedDate')),
        parse_dt(r.get('LastModifiedDate')),
        r.get('IsDeleted', False)
    ))

cols = ['SF_ID','NAME','INDUSTRY','ANNUAL_REVENUE',
        'PHONE','BILLING_CITY','BILLING_STATE',
        'BILLING_COUNTRY','WEBSITE','TYPE',
        'NUMBER_OF_EMPLOYEES','DESCRIPTION',
        'CREATED_DATE','LAST_MODIFIED_DATE','IS_DELETED']

count = load_to_snowflake(cursor, 'SF_ACCOUNTS', rows, cols)
print(f"  Accounts loaded: {count:,} rows")

# ── EXTRACT & LOAD CONTACTS ───────────────────────────
print("\nExtracting Contacts...")
soql = """
    SELECT Id, AccountId, FirstName, LastName,
           Email, Phone, Title, Department,
           MailingCity, MailingState, MailingCountry,
           CreatedDate, LastModifiedDate, IsDeleted
    FROM Contact
    ORDER BY LastModifiedDate DESC
"""
result = sf.query_all(soql)
records = result['records']

rows = []
for r in records:
    rows.append((
        safe_val(r.get('Id')),
        safe_val(r.get('AccountId')),
        safe_val(r.get('FirstName')),
        safe_val(r.get('LastName')),
        safe_val(r.get('Email')),
        safe_val(r.get('Phone')),
        safe_val(r.get('Title')),
        safe_val(r.get('Department')),
        safe_val(r.get('MailingCity')),
        safe_val(r.get('MailingState')),
        safe_val(r.get('MailingCountry')),
        parse_dt(r.get('CreatedDate')),
        parse_dt(r.get('LastModifiedDate')),
        r.get('IsDeleted', False)
    ))

cols = ['SF_ID','ACCOUNT_ID','FIRST_NAME','LAST_NAME',
        'EMAIL','PHONE','TITLE','DEPARTMENT',
        'MAILING_CITY','MAILING_STATE','MAILING_COUNTRY',
        'CREATED_DATE','LAST_MODIFIED_DATE','IS_DELETED']

count = load_to_snowflake(cursor, 'SF_CONTACTS', rows, cols)
print(f"  Contacts loaded: {count:,} rows")

# ── EXTRACT & LOAD OPPORTUNITIES ──────────────────────
print("\nExtracting Opportunities...")
soql = """
    SELECT Id, AccountId, Name, StageName,
           Amount, CloseDate, Probability,
           LeadSource, Type, IsWon, IsClosed,
           Description, CreatedDate,
           LastModifiedDate, IsDeleted
    FROM Opportunity
    ORDER BY LastModifiedDate DESC
"""
result = sf.query_all(soql)
records = result['records']

rows = []
for r in records:
    rows.append((
        safe_val(r.get('Id')),
        safe_val(r.get('AccountId')),
        safe_val(r.get('Name')),
        safe_val(r.get('StageName')),
        r.get('Amount'),
        parse_date(r.get('CloseDate')),
        r.get('Probability'),
        safe_val(r.get('LeadSource')),
        safe_val(r.get('Type')),
        r.get('IsWon', False),
        r.get('IsClosed', False),
        safe_val(r.get('Description')),
        parse_dt(r.get('CreatedDate')),
        parse_dt(r.get('LastModifiedDate')),
        r.get('IsDeleted', False)
    ))

cols = ['SF_ID','ACCOUNT_ID','NAME','STAGE_NAME',
        'AMOUNT','CLOSE_DATE','PROBABILITY',
        'LEAD_SOURCE','TYPE','IS_WON','IS_CLOSED',
        'DESCRIPTION','CREATED_DATE',
        'LAST_MODIFIED_DATE','IS_DELETED']

count = load_to_snowflake(cursor, 'SF_OPPORTUNITIES', rows, cols)
print(f"  Opportunities loaded: {count:,} rows")

# ── EXTRACT & LOAD CASES ──────────────────────────────
print("\nExtracting Cases...")
soql = """
    SELECT Id, AccountId, ContactId, CaseNumber,
           Subject, Status, Priority, Origin,
           Type, Description, IsClosed,
           IsEscalated, CreatedDate,
           LastModifiedDate, ClosedDate, IsDeleted
    FROM Case
    ORDER BY LastModifiedDate DESC
"""
result = sf.query_all(soql)
records = result['records']

rows = []
for r in records:
    rows.append((
        safe_val(r.get('Id')),
        safe_val(r.get('AccountId')),
        safe_val(r.get('ContactId')),
        safe_val(r.get('CaseNumber')),
        safe_val(r.get('Subject')),
        safe_val(r.get('Status')),
        safe_val(r.get('Priority')),
        safe_val(r.get('Origin')),
        safe_val(r.get('Type')),
        safe_val(r.get('Description')),
        r.get('IsClosed', False),
        r.get('IsEscalated', False),
        parse_dt(r.get('CreatedDate')),
        parse_dt(r.get('LastModifiedDate')),
        parse_dt(r.get('ClosedDate')),
        r.get('IsDeleted', False)
    ))

cols = ['SF_ID','ACCOUNT_ID','CONTACT_ID',
        'CASE_NUMBER','SUBJECT','STATUS',
        'PRIORITY','ORIGIN','TYPE','DESCRIPTION',
        'IS_CLOSED','IS_ESCALATED','CREATED_DATE',
        'LAST_MODIFIED_DATE','CLOSED_DATE','IS_DELETED']

count = load_to_snowflake(cursor, 'SF_CASES', rows, cols)
print(f"  Cases loaded: {count:,} rows")

# ── EXTRACT & LOAD LEADS ──────────────────────────────
print("\nExtracting Leads...")
soql = """
    SELECT Id, FirstName, LastName, Email,
           Phone, Company, Title, LeadSource,
           Status, Industry, AnnualRevenue,
           NumberOfEmployees, City, State,
           Country, IsConverted, ConvertedDate,
           CreatedDate, LastModifiedDate, IsDeleted
    FROM Lead
    ORDER BY LastModifiedDate DESC
"""
result = sf.query_all(soql)
records = result['records']

rows = []
for r in records:
    rows.append((
        safe_val(r.get('Id')),
        safe_val(r.get('FirstName')),
        safe_val(r.get('LastName')),
        safe_val(r.get('Email')),
        safe_val(r.get('Phone')),
        safe_val(r.get('Company')),
        safe_val(r.get('Title')),
        safe_val(r.get('LeadSource')),
        safe_val(r.get('Status')),
        safe_val(r.get('Industry')),
        r.get('AnnualRevenue'),
        r.get('NumberOfEmployees'),
        safe_val(r.get('City')),
        safe_val(r.get('State')),
        safe_val(r.get('Country')),
        r.get('IsConverted', False),
        parse_date(r.get('ConvertedDate')),
        parse_dt(r.get('CreatedDate')),
        parse_dt(r.get('LastModifiedDate')),
        r.get('IsDeleted', False)
    ))

cols = ['SF_ID','FIRST_NAME','LAST_NAME','EMAIL',
        'PHONE','COMPANY','TITLE','LEAD_SOURCE',
        'STATUS','INDUSTRY','ANNUAL_REVENUE',
        'NUMBER_OF_EMPLOYEES','CITY','STATE',
        'COUNTRY','IS_CONVERTED','CONVERTED_DATE',
        'CREATED_DATE','LAST_MODIFIED_DATE','IS_DELETED']

count = load_to_snowflake(cursor, 'SF_LEADS', rows, cols)
print(f"  Leads loaded: {count:,} rows")

# ── SUMMARY ───────────────────────────────────────────
print("\n" + "=" * 55)
print("  EXTRACTION COMPLETE!")
print("=" * 55)

cursor.execute("""
    SELECT 'SF_ACCOUNTS'      AS tbl, COUNT(*) AS cnt FROM RAW.SF_ACCOUNTS
    UNION ALL
    SELECT 'SF_CONTACTS',      COUNT(*) FROM RAW.SF_CONTACTS
    UNION ALL
    SELECT 'SF_OPPORTUNITIES', COUNT(*) FROM RAW.SF_OPPORTUNITIES
    UNION ALL
    SELECT 'SF_CASES',         COUNT(*) FROM RAW.SF_CASES
    UNION ALL
    SELECT 'SF_LEADS',         COUNT(*) FROM RAW.SF_LEADS
""")

total = 0
for row in cursor.fetchall():
    print(f"  {row[0]:<20} {row[1]:>6,} rows")
    total += row[1]

print(f"\n  Total records loaded: {total:,}")
print("=" * 55)

cursor.close()
conn.close()
print("\nPipeline complete! RAW layer ready for dbt.")