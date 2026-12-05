import os
import psycopg2

DB_NAME = "airport"
DB_USER = "postgres"
DB_PASS = os.getenv("DB_PASSWORD", "MyPassword")
DB_HOST = "localhost"
DB_PORT = "5432"


def print_flights(cur, title):
    print(f"\n--- {title} ---")
    for row in cur.fetchall():
        print(f"ID: {row[0]}, Рейс: {row[1]}, Звідки: {row[2]}, "
              f"Куди: {row[3]}, Виліт: {row[4]}")


def main():
    conn = None
    try:
        conn = psycopg2.connect(
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        print("Database connected successfully")
        cur = conn.cursor()

        cur.execute("DROP TABLE IF EXISTS flights;")
        cur.execute("""
            CREATE TABLE flights (
                id SERIAL PRIMARY KEY,
                flight_number VARCHAR(10) NOT NULL,
                departure_city VARCHAR(100) NOT NULL,
                destination_city VARCHAR(100) NOT NULL,
                departure_time TIMESTAMP NOT NULL
            );
        """)
        conn.commit()
        print("Table 'flights' created successfully.")

        insert_query = """
            INSERT INTO flights
            (flight_number, departure_city, destination_city, departure_time)
            VALUES (%s, %s, %s, %s);
        """
        flights = [
            ("PS101", "Kyiv", "Warsaw", "2026-12-10 08:30"),
            ("PS202", "Kyiv", "London", "2026-12-10 12:15"),
            ("FR303", "Lviv", "Berlin", "2026-12-11 06:45"),
            ("W6404", "Odesa", "Vienna", "2026-12-11 14:20"),
            ("LH505", "Kyiv", "Frankfurt", "2026-12-12 19:00"),
            ("PS606", "Lviv", "Warsaw", "2026-12-12 21:10"),
        ]
        cur.executemany(insert_query, flights)
        conn.commit()
        print(f"{cur.rowcount} records inserted successfully.")

        cur.execute(
            "UPDATE flights SET departure_time = %s WHERE flight_number = %s;",
            ("2026-12-10 09:30", "PS101")
        )
        conn.commit()
        print(f"{cur.rowcount} record(s) updated successfully.")

        cur.execute("DELETE FROM flights WHERE departure_city = %s;", ("Odesa",))
        conn.commit()
        print(f"{cur.rowcount} record(s) deleted successfully.")

        cur.execute("SELECT * FROM flights;")
        print_flights(cur, "Усі рейси")

        cur.execute(
            "SELECT * FROM flights WHERE destination_city = %s;",
            ("Warsaw",)
        )
        print_flights(cur, "Рейси до Warsaw")

        cur.execute(
            "SELECT * FROM flights WHERE departure_city = %s "
            "ORDER BY departure_time;",
            ("Kyiv",)
        )
        print_flights(cur, "Рейси з Kyiv за часом вильоту")

        cur.execute("SELECT * FROM flights ORDER BY departure_time DESC;")
        print_flights(cur, "Усі рейси від пізніших до ранніх")

        cur.close()

    except UnicodeDecodeError as error:
        print("Справжня помилка:", error.object.decode("cp1251"))

    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error while working with PostgreSQL: {error}")

    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error while working with PostgreSQL: {error}")

    finally:
        if conn is not None:
            conn.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()