import psycopg2
from decouple import config

def inspect_db():
    dbname = config('DB_NAME', default='pmis_db')
    user = config('DB_USER', default='postgres')
    password = config('DB_PASSWORD', default='sahil123')
    host = config('DB_HOST', default='localhost')
    port = config('DB_PORT', default='5432')

    print(f"Connecting to {dbname} as {user}...")
    try:
        conn = psycopg2.connect(dbname=dbname, user=user, password=password, host=host, port=port)
        cur = conn.cursor()
        
        # Get all tables
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cur.fetchall()
        
        # Check specific new tables
        key_tables = ['finance_bill', 'finance_budgetentry', 'risks_risk', 'projects_project', 'users_user']
        print(f"\nFound {len(tables)} tables total.")
        print("\nVerifying Key Tables:")
        table_names = [t[0] for t in tables]
        for kt in key_tables:
            status = "✅ Found" if kt in table_names else "❌ MISSING"
            print(f"- {kt:<25} {status}")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error connecting to database: {e}")

if __name__ == "__main__":
    inspect_db()
