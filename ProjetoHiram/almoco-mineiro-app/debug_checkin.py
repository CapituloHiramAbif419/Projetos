from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, SessionLocal
import models
import time

def test_db():
    print("Testing DB connection...")
    try:
        db = SessionLocal()
        print("Session created.")
        
        start_time = time.time()
        print("Fetching convidados...")
        convidados = db.query(models.DBConvidado).limit(10).all()
        end_time = time.time()
        
        print(f"Fetched {len(convidados)} convidados in {end_time - start_time:.4f}s")
        for c in convidados:
            print(f" - {c.nome} ({c.num_convite})")
            
        db.close()
        print("Session closed.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_db()
