from simple_salesforce import Salesforce
from dotenv import load_dotenv
import os

load_dotenv()

print("Testing Salesforce connection...")

sf = Salesforce(
    username       = os.getenv('SF_USERNAME'),
    password       = os.getenv('SF_PASSWORD'),
    security_token = os.getenv('SF_SECURITY_TOKEN'),
    domain         = os.getenv('SF_DOMAIN', 'login')
)

print("Connected successfully!")
print(f"Salesforce API version: {sf.api_version}")

# Test query
result = sf.query("SELECT COUNT() FROM Account")
print(f"Total Accounts: {result['totalSize']}")

result = sf.query("SELECT COUNT() FROM Contact")
print(f"Total Contacts: {result['totalSize']}")

result = sf.query("SELECT COUNT() FROM Lead")
print(f"Total Leads: {result['totalSize']}")

result = sf.query("SELECT COUNT() FROM Opportunity")
print(f"Total Opportunities: {result['totalSize']}")

result = sf.query("SELECT COUNT() FROM Case")
print(f"Total Cases: {result['totalSize']}")

print("\nAll objects accessible!")