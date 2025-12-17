import requests

def debug_500():
    try:
        auth = requests.post('http://localhost:8001/api/auth/login/', json={'username':'pmnc_manager','password':'password123'})
        if auth.status_code != 200:
            print(f"Auth failed: {auth.text}")
            return
        token = auth.json()['access']
        print("Auth success. Hit endpoint...")
        
        res = requests.get('http://localhost:8001/api/users/?role=EPC_Contractor', headers={'Authorization': f'Bearer {token}'})
        
        with open('error_log.txt', 'w', encoding='utf-8') as f:
            f.write(f"Status: {res.status_code}\n")
            f.write(res.text)
        print("Log written.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_500()
