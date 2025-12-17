import requests
import time

BASE_URL = "http://localhost:8001/api"

def get_token(username, password):
    res = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if res.status_code == 200:
        return res.json()['access']
    print(f"Login failed for {username}: {res.text}")
    return None

def debug_workflow_1():
    print("\n--- Testing Workflow 1: Project Creation ---")
    
    # 1. Login as PMNC
    pmnc_token = get_token("pmnc_manager", "password123")
    if not pmnc_token: return

    # 2. Create Project as PMNC
    print("Creating project as PMNC...")
    headers = {"Authorization": f"Bearer {pmnc_token}"}
    project_data = {
        "name": f"Workflow 1 Test Project {int(time.time())}",
        "description": "Testing approval flow",
        "category": "Infrastructure",
        "budget": "500000"
    }
    # Note: We simplified creation for test, might fail if other fields needed in Serializer 
    # but based on previous interactions, minimal fields + contractor might be needed.
    # Let's try basic first.
    
    res = requests.post(f"{BASE_URL}/projects/", json=project_data, headers=headers)
    if res.status_code == 201:
        project = res.json()
        pid = project['id']
        print(f"Project Created! ID: {pid}, Status: {project['status']}")
        
        if project['status'] == 'Submitted':
            print("SUCCESS: Project is in 'Submitted' state.")
        else:
            print(f"FAILURE: Project status is {project['status']}, expected 'Submitted'.")
    else:
        print(f"Creation Failed: {res.status_code} {res.text}")
        return

    # 3. Try to Approve as PMNC (Should Fail)
    print(f"Attempting to approve project {pid} as PMNC...")
    res = requests.post(f"{BASE_URL}/projects/{pid}/approve/", headers=headers)
    if res.status_code == 403:
        print("SUCCESS: PMNC cannot approve (403 Forbidden).")
    else:
        print(f"FAILURE: PMNC got {res.status_code}: {res.text}")

    # 4. Login as Admin/SPV
    admin_token = get_token("spv_admin", "password123")
    if not admin_token: return
    
    # 5. Approve as Admin
    print(f"Attempting to approve project {pid} as Admin...")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    res = requests.post(f"{BASE_URL}/projects/{pid}/approve/", headers=admin_headers)
    
    if res.status_code == 200:
        updated_project = res.json()['project']
        print(f"Approval Success! New Status: {updated_project['status']}")
        if updated_project['status'] == 'Planning':
            print("SUCCESS: Project moved to 'Planning'.")
    else:
        print(f"Approval Failed: {res.text}")

if __name__ == "__main__":
    debug_workflow_1()
