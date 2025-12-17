import requests
import time

BASE_URL = "http://localhost:8001/api"

def get_token(username, password):
    res = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if res.status_code == 200:
        return res.json()['access']
    print(f"Login failed for {username}: {res.text}")
    return None

def debug_workflow_3():
    print("\n--- Testing Workflow 3: Bill Lifecycle ---")
    
    # Needs: Project ID, Contractor Token, AE Token, Admin Token
    
    # 1. Login
    contractor_token = get_token("epc_contractor", "password123")
    ae_token = get_token("assistant_engineer", "password123") # Assuming we have one or using generic
    admin_token = get_token("spv_admin", "password123")
    
    # If no AE, try to find one or fail gracefully
    if not ae_token:
        # Try to find one via admin
        print("Could not login as 'assistant_engineer', creating/finding one...")
        # (Skipping dynamic user creation for brevity, assuming 'assistant_engineer' exists or user ensures it)
        # Note: In previous step (W2), we listed AEs. 
        pass

    if not contractor_token or not admin_token:
        print("Missing credentials for Contractor or Admin.")
        return

    # 2. Get a Project
    headers_c = {"Authorization": f"Bearer {contractor_token}"}
    projects = requests.get(f"{BASE_URL}/projects/", headers=headers_c).json()
    if not projects:
        print("Contractor sees no projects. Creator logic might handle visibility.")
        # Try admin to get a project ID
        headers_a = {"Authorization": f"Bearer {admin_token}"}
        projects = requests.get(f"{BASE_URL}/projects/", headers=headers_a).json()
        if not projects:
            print("No projects exist. Run W1 test first.")
            return
    pid = projects[0]['id']
    print(f"Using Project ID: {pid}")

    # 3. Step 1: Submit Bill (Contractor)
    print("Step 1: Contractor Submitting RA Bill...")
    bill_data = {
        "project": pid,
        "bill_number": f"RA-{int(time.time())}",
        "bill_date": "2025-12-16",
        "bill_type": "RA",
        "gross_amount": 100000.00,
        "gst_amount": 18000.00,
        "description": "First RA Bill"
    }
    res = requests.post(f"{BASE_URL}/finance/bills/", json=bill_data, headers=headers_c)
    if res.status_code == 201:
        bill = res.json()
        bid = bill['id']
        print(f"Bill Created! ID: {bid}, Status: {bill['status']}, Net: {bill['net_payable_amount']}")
        if bill['status'] == 'SUBMITTED':
            print("SUCCESS: Bill is SUBMITTED.")
        else:
            print(f"FAILURE: Status is {bill['status']}")
    else:
        print(f"Bill Submission Failed: {res.status_code} {res.text}")
        return

    # 4. Negative Test: Contractor tries to Verify
    print("Negative Test: Contractor trying to Verify...")
    res = requests.post(f"{BASE_URL}/finance/bills/{bid}/verify/", headers=headers_c)
    if res.status_code == 403:
        print("SUCCESS: Contractor cannot verify (403).")
    else:
        print(f"FAILURE: Contractor got {res.status_code}")

    # 5. Step 2: Verify Bill (AE)
    # We need AE token. If we failed earlier, use PMNC as backup verifier (allowed in views)
    verifier_token = ae_token
    verifier_name = "Assistant Engineer"
    if not verifier_token:
        verifier_token = get_token("pmnc_manager", "password123")
        verifier_name = "PMNC Manager"
    
    if verifier_token:
        print(f"Step 2: {verifier_name} Verifying Bill...")
        headers_v = {"Authorization": f"Bearer {verifier_token}"}
        res = requests.post(f"{BASE_URL}/finance/bills/{bid}/verify/", headers=headers_v)
        if res.status_code == 200:
            print(f"SUCCESS: Bill Verified. Status: {res.json()['new_status']}")
        else:
            print(f"Verification Failed: {res.status_code} {res.text}")
    else:
        print("No Verifier available.")

    # 6. Step 3: Approve Bill (Admin)
    print("Step 3: Admin Approving Bill...")
    headers_a = {"Authorization": f"Bearer {admin_token}"}
    res = requests.post(f"{BASE_URL}/finance/bills/{bid}/approve/", headers=headers_a)
    if res.status_code == 200:
        print(f"SUCCESS: Bill Approved. Status: {res.json()['new_status']}")
    else:
        print(f"Approval Failed: {res.status_code} {res.text}")

if __name__ == "__main__":
    debug_workflow_3()
