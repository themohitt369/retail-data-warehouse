from sqlalchemy import create_engine,text
from src.config import DATABASE_URL

# CREATE DATABASE ENGINE
engine=create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"connect_timeout":5}
)

def test_connection():
    "Test Postgre SQL database connectivity."

    try:
        with engine.connect() as connection:

            result=connection.execute(
                text(""" SELECT current_database(),current_user,version()""")
            )
            database,user,version=result.fetchone()

            print("\nDATABASE CONNECTION SUCCESSFUL")
            print("----------------------")
            print(f"Database:{database}")
            print(f"User:{user}")
            print(f"Version:{version}")

    except Exception as error:
        print("\nDATABASE CONNECTION FAILED")
        print("-----------------------")
        print(f"error:{error}")
        raise SystemExit from error

    finally:
        engine.dispose()


if __name__=="__main__":
    test_connection()