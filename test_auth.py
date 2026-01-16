import auth
import os

print("Testing Auth Module...")

# Ensure clean state or handle existing
if not os.path.exists("users.db"):
    print("No DB found, init_db will create it.")

try:
    auth.init_db()
    print("DB Initialized/Connected.")
except Exception as e:
    print(f"DB Init Failed: {e}")
    exit(1)

# Test Create
user = "test_verifier"
pwd = "testpassword"

# Try to create (might fail if exists from previous run)
if auth.create_user(user, pwd):
    print("User Created Successfully.")
else:
    print("User Creation returned False (User might already exist).")

# Test Verify
if auth.verify_user(user, pwd):
    print("User Logged In Successfully.")
else:
    print("User Verification Failed.")
    exit(1)

# Test Wrong Password
if not auth.verify_user(user, "wrongpass"):
    print("Wrong password check passed (returned False as expected).")
else:
    print("Wrong password check FAILED (returned True).")
    exit(1)

print("Auth Module Verification Complete.")
