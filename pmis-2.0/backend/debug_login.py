import requests
import json

BASE_URL = "http://127.0.0.1:8001/api"

def test_login(username, password):
    print(f"Testing login for {username}...")
    url = f"{BASE_URL}/auth/login/"
    try:
        response = requests.post(url, json={"username": username, "password": password})
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Login Success!")
            data = response.json()
            access_token = data.get('access')
            print(f"Token received: {access_token[:10]}...")
            return access_token
        else:
            print(f"Login Failed: {response.text}")
            return None
    except Exception as e:
        print(f"Connection Error: {e}")
        return None

def test_user_me(token):
    print("\nTesting /users/me/...")
    url = f"{BASE_URL}/users/me/"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print(f"User Data: {response.json().get('username')}")
        else:
            print(f"Failed to fetch user: {response.text}")
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    token = test_login("admin", "admin")
    if token:
        test_user_me(token)
    
    print("\n------------------\n")
    test_login("spv_admin", "password123")
