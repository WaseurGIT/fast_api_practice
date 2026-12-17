from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Create the SQLAlchemy engine
#                           db driver + dbapi: // username:pass@localhost:port/database
SQLALCHEMY_DATABASE_URL = 'postgresql+psycopg2://postgres:wase1234@localhost:5432/prisma_bar'

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        print("Error in database session:", e)
    finally:
        db.close()