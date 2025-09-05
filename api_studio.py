# api_studio.py
import sqlite3
import json

DB_NAME = "mock_api.db"

def connect():
    return sqlite3.connect(DB_NAME)

def add_api(name, base_url):
    conn = connect()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO apis (name, base_url) VALUES (?, ?)", (name, base_url))
    conn.commit()
    conn.close()
    print(f"✅ API '{name}' added.")

def list_apis():
    conn = connect()
    c = conn.cursor()
    c.execute("SELECT id, name, base_url FROM apis")
    for row in c.fetchall():
        print(f"[{row[0]}] {row[1]} → {row[2]}")
    conn.close()

def add_endpoint(api_id, method, path, status, response_dict):
    conn = connect()
    c = conn.cursor()
    c.execute("""
    INSERT INTO endpoints (api_id, method, path, status, response)
    VALUES (?, ?, ?, ?, ?)
    """, (api_id, method.upper(), path, status, json.dumps(response_dict)))
    conn.commit()
    conn.close()
    print(f"✅ Endpoint {method.upper()} {path} added for API {api_id}.")

def list_endpoints(api_id=None):
    conn = connect()
    c = conn.cursor()
    if api_id:
        c.execute("SELECT id, method, path, status, response FROM endpoints WHERE api_id=?", (api_id,))
    else:
        c.execute("SELECT id, method, path, status, response FROM endpoints")
    for row in c.fetchall():
        print(f"[{row[0]}] {row[1]} {row[2]} → {row[3]} | {row[4]}")
    conn.close()

def main():
    while True:
        print("\n=== API Studio CLI ===")
        print("1. Add API")
        print("2. List APIs")
        print("3. Add Endpoint")
        print("4. List Endpoints")
        print("5. Exit")

        choice = input("Select: ").strip()

        if choice == "1":
            name = input("API Name: ").strip()
            base_url = input("Base URL: ").strip()
            add_api(name, base_url)

        elif choice == "2":
            list_apis()

        elif choice == "3":
            list_apis()
            api_id = int(input("API ID: ").strip())
            method = input("Method (GET/POST/PUT/DELETE): ").strip()
            path = input("Path (e.g. /users/{user_id}): ").strip()
            status = int(input("HTTP Status: ").strip())
            response_raw = input("Response JSON: ").strip()
            try:
                response_dict = json.loads(response_raw)
            except json.JSONDecodeError:
                print("⚠️ Invalid JSON, saving as string")
                response_dict = {"message": response_raw}
            add_endpoint(api_id, method, path, status, response_dict)

        elif choice == "4":
            list_apis()
            api_id = input("API ID (or press Enter for all): ").strip()
            if api_id:
                list_endpoints(int(api_id))
            else:
                list_endpoints()

        elif choice == "5":
            print("👋 Exiting API Studio")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
