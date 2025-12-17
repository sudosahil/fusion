import requests
import time

BASE_URL = "http://localhost:8001/api"

def get_token(username, password):
    res = requests.post(f"{BASE_URL}/auth/login/", json={"username": username, "password": password})
    if res.status_code == 200:
        return res.json()['access']
    print(f"Login failed for {username}: {res.text}")
    return None

def debug_workflow_2():
    print("\n--- Testing Workflow 2: Package Creation ---")
    
    # 1. Login as PMNC (Maker)
    pmnc_token = get_token("pmnc_manager", "password123")
    if not pmnc_token: return

    # 2. Get Project ID (Assuming one exists from W1 test, or list valid projects)
    headers = {"Authorization": f"Bearer {pmnc_token}"}
    projects = requests.get(f"{BASE_URL}/projects/", headers=headers).json()
    if not projects:
        print("No projects found to attach package to.")
        return
    project_id = projects[0]['id']
    print(f"Using Project ID: {project_id}")
    
    # 3. Get AE User ID
    # In real app, PMNC selects from dropdown. Here we hardcode or find 'assistant_engineer' (if exists in seed).
    # Assuming 'assistant_engineer' username exists or we can find user with role 'Assistant_Engineer'
    # Actually, seed in create_users.py didn't explicitly show 'assistant_engineer' username, 
    # but 'users/serializers.py' logic implies it.
    # Let's list users to find an AE.
    users = requests.get(f"{BASE_URL}/users/?role=Assistant_Engineer", headers=headers)
    ae_id = None
    if users.status_code == 200 and len(users.json()) > 0:
        ae_id = users.json()[0]['id']
        print(f"Found AE with ID: {ae_id}")
    else:
        print("No AE found. Using None.")
        # Create one if missing for test? Or assume manual creation later.
        # Let's try to proceed, maybe NULL is allowed?
    
    users = requests.get(f"{BASE_URL}/users/?role=Assistant_Engineer", headers=headers)

    # 4. Create Package as PMNC
    print("Creating package as PMNC...")
    pkg_data = {
        "name": f"Foundation Package {int(time.time())}",
        "description": "Concrete works",
        "project": project_id,
        "managed_by": ae_id
    }
    res = requests.post(f"{BASE_URL}/packages/", json=pkg_data, headers=headers)
    if res.status_code == 201:
        pkg = res.json()
        pkg_id = pkg['id']
        print(f"Package Created! ID: {pkg_id}, Managed By: {pkg['managed_by']}")
    else:
        print(f"Package Creation Failed: {res.status_code} {res.text}")
        return

    # 5. Login as AE (Assignee)
    # We need credentials. If we found an AE, we assume password 'password123'. 
    # If no AE found, we skip this part.
    if ae_id:
        ae_username = users.json()[0]['username']
        print(f"Logging in as AE ({ae_username})...")
        ae_token = get_token(ae_username, "password123")
        
        if ae_token:
            ae_headers = {"Authorization": f"Bearer {ae_token}"}
            
            # 6. Verify AE sees the package
            print("Listing packages as AE...")
            res = requests.get(f"{BASE_URL}/packages/", headers=ae_headers)
            packages = res.json()
            found = any(p['id'] == pkg_id for p in packages)
            if found:
                print("SUCCESS: AE sees the assigned package.")
            else:
                print("FAILURE: AE cannot see the package.")
                
            # 7. AE updates progress
            print("AE updating progress...")
            patch_data = {"status": "In Progress", "completion_percentage": 25.0}
            res = requests.patch(f"{BASE_URL}/packages/{pkg_id}/", json=patch_data, headers=ae_headers)
            if res.status_code == 200:
                print(f"SUCCESS: AE updated package status to {res.json()['status']}.")
            else:
                print(f"FAILURE: AE update failed: {res.status_code}")

if __name__ == "__main__":
    debug_workflow_2()
