import requests
import time

BASE_URL = "http://localhost:8001/api"

def get_token(username, password):
    res = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if res.status_code == 200:
        return res.json()['access']
    return None

def debug_workflow_4():
    print("\n--- Testing Workflow 4: Variation Orders ---")
    
    # 1. Login
    contractor = get_token("epc_contractor", "password123")
    ae = get_token("assistant_engineer", "password123")
    spv = get_token("spv_admin", "password123")

    # 2. Get Project and Initial Budget
    h_spv = {"Authorization": f"Bearer {spv}"}
    projects = requests.get(f"{BASE_URL}/projects/", headers=h_spv).json()
    if not projects: return
    project = projects[0]
    pid = project['id']
    initial_budget = float(project['budget'])
    print(f"Project Code: {project['code']}")
    print(f"Initial Budget: {initial_budget}")

    # 3. Create Variation (Contractor)
    print("Contractor requesting Variation (+50,000)...")
    h_con = {"Authorization": f"Bearer {contractor}"}
    var_data = {
        "project": pid,
        "description": "Additional Piling Works",
        "reason": "Soil condition change",
        "amount": 50000.00
    }
    res = requests.post(f"{BASE_URL}/projects/variations/", json=var_data, headers=h_con)
    if res.status_code == 201:
        vid = res.json()['id']
        print(f"Variation Created: {vid}, Status: {res.json()['status']}")
    else:
        print(f"Variation Failed: {res.status_code} {res.text}")
        return

    # 4. Verify (AE)
    print("AE Verifying...")
    h_ae = {"Authorization": f"Bearer {ae}"}
    res = requests.post(f"{BASE_URL}/projects/variations/{vid}/verify/", headers=h_ae)
    if res.status_code == 200:
        print("Variation VERIFIED.")
    else:
        print(f"Verification Failed: {res.status_code} {res.text}")

    # 5. Approve (Admin)
    print("Admin Approving & Updating Budget...")
    res = requests.post(f"{BASE_URL}/projects/variations/{vid}/approve/", headers=h_spv)
    if res.status_code == 200:
        print("Variation APPROVED.")
        print(f"New Budget in Response: {res.json()['new_budget']}")
    else:
        print(f"Approval Failed: {res.status_code} {res.text}")

    # 6. Verify Final Budget from Project API
    final_proj = requests.get(f"{BASE_URL}/projects/{pid}/", headers=h_spv).json()
    final_budget = float(final_proj['budget'])
    print(f"Final Project Budget: {final_budget}")
    
    if final_budget == initial_budget + 50000.0:
        print("SUCCESS: Budget updated correctly.")
    else:
        print("FAILURE: Budget mismatch.")

if __name__ == "__main__":
    debug_workflow_4()
