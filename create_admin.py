
import sqlite3
import database


def create_admin():

    print("\n================================")
    print("     ADD NEW ADMIN ACCOUNT")
    print("================================\n")

    try:

        full_name = input("Enter admin name: ").strip()
        email = input("Enter admin email: ").strip()
        password = input("Enter admin password: ")

        if not full_name or not email or not password:
            print("\nAll fields are required.")
            return

        if len(password) < 8:
            print("\nPassword must contain at least 8 characters.")
            return

        database.create_user(
            full_name,
            email,
            password,
            role="admin"
        )

        print("\nAdmin account created successfully!")
        print("Name:", full_name)
        print("Email:", email)
        print("Role: Admin")

    except sqlite3.IntegrityError:
        print("\nThis email is already registered.")

    except Exception as error:
        print("\nError:", error)


if __name__ == "__main__":
    create_admin()
