import requests
import time

BASE_URL = "http://localhost:8001/api"

def get_token(username, password):
    res = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if res.status_code == 200:
        return res.json()['access']
    return None

def debug_workflow_5():
    print("\n--- Testing Workflow 5: Contract Management ---")
    
    # 1. Login
    admin_token = get_token("spv_admin", "password123")
    pmnc_token = get_token("pmnc_manager", "password123")
    
    if not admin_token:
        print("Admin login failed.")
        return

    # 2. Get Project ID
    h_admin = {"Authorization": f"Bearer {admin_token}"}
    projects = requests.get(f"{BASE_URL}/projects/", headers=h_admin).json()
    if not projects:
        print("No projects found.")
        return
    pid = projects[0]['id']
    print(f"Using Project ID: {pid}")

    # 3. Create Contract (Admin) - SUCCESS CASE
    print("Step 1: Admin creating Contract (Draft)...")
    contract_data = {
        "project": pid,
        "vendor_name": "MegaConstruct Inc.",
        "contract_number": f"CNT-{int(time.time())}",
        "value": 1000000.00,
        "start_date": "2025-01-01",
        "end_date": "2025-12-31",
        "status": "DRAFT"
    }
    res = requests.post(f"{BASE_URL}/contracts/", json=contract_data, headers=h_admin)
    if res.status_code == 201:
        contract = res.json()
        cid = contract['id']
        print(f"Contract Created: {cid}, Status: {contract['status']}")
    else:
        print(f"Contract Creation Failed: {res.status_code} {res.text}")
        return

    # 4. Activate Contract (Admin)
    print("Step 2: Admin activating Contract...")
    patch_data = {"status": "ACTIVE"}
    res = requests.patch(f"{BASE_URL}/contracts/{cid}/", json=patch_data, headers=h_admin)
    if res.status_code == 200:
        print(f"Contract Updated: {res.json()['status']}")
    else:
        print(f"Update Failed: {res.status_code} {res.text}")

    # 5. Negative Test: PMNC tries to Close Contract (Should Fail)
    print("Step 3: PMNC trying to Close Contract (Should be Forbidden)...")
    h_pmnc = {"Authorization": f"Bearer {pmnc_token}"}
    close_data = {"status": "CLOSED"}
    res = requests.patch(f"{BASE_URL}/contracts/{cid}/", json=close_data, headers=h_pmnc)
    if res.status_code == 403:
        print("SUCCESS: PMNC denied access (403).")
    else:
        print(f"FAILURE: PMNC got {res.status_code}")

    # 6. Close Contract (Admin)
    print("Step 4: Admin Closing Contract...")
    res = requests.patch(f"{BASE_URL}/contracts/{cid}/", json=close_data, headers=h_admin)
    if res.status_code == 200:
        print(f"Contract Closed: {res.json()['status']}")
    else:
        print(f"Close Failed: {res.status_code} {res.text}")

if __name__ == "__main__":
    debug_workflow_5()
