"""
Fix alembic version in database
"""
from app.database import engine
from sqlalchemy import text

def fix_alembic_version():
    try:
        with engine.connect() as conn:
            # Check current version
            result = conn.execute(text("SELECT version_num FROM alembic_version")).fetchone()
            if result:
                current_version = result[0]
                print(f"Current alembic version: {current_version}")
                
                if current_version == 'c9574d3e82b4':
                    # Update to the existing migration
                    conn.execute(text("UPDATE alembic_version SET version_num = '60e5723eeabf'"))
                    conn.commit()
                    print("Fixed alembic version to 60e5723eeabf")
                else:
                    print(f"Version is already: {current_version}")
            else:
                # Insert initial version if table is empty
                conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('60e5723eeabf')"))
                conn.commit()
                print("Set initial alembic version to 60e5723eeabf")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_alembic_version()