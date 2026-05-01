import psycopg2
import json
import csv

DB_NAME = "phonebook"
DB_USER = "postgres"
DB_PASSWORD = "1234"
DB_HOST = "localhost"
DB_PORT = "5432"

import psycopg2
import json
import csv

conn = psycopg2.connect(
    host="localhost",
    dbname="phonebook",
    user="postgres",
    password="1234",
    port="5432"
)

cur = conn.cursor()

def add_contact():
    name = input("Name: ")
    email = input("Email: ")
    birthday = input("Birthday YYYY-MM-DD: ")
    group = input("Group: ")
    phone = input("Phone: ")
    phone_type = input("Phone type home/work/mobile: ")

    cur.execute("INSERT INTO groups(name) VALUES(%s) ON CONFLICT(name) DO NOTHING", (group,))
    cur.execute("SELECT id FROM groups WHERE name=%s", (group,))
    group_id = cur.fetchone()[0]

    cur.execute("""
        INSERT INTO contacts(name, email, birthday, group_id)
        VALUES(%s, %s, %s, %s)
        ON CONFLICT(name) DO UPDATE SET
        email=EXCLUDED.email,
        birthday=EXCLUDED.birthday,
        group_id=EXCLUDED.group_id
        RETURNING id
    """, (name, email, birthday, group_id))

    contact_id = cur.fetchone()[0]

    cur.execute("""
        INSERT INTO phones(contact_id, phone, type)
        VALUES(%s, %s, %s)
    """, (contact_id, phone, phone_type))

    conn.commit()
    print("Contact saved")


def add_phone():
    name = input("Contact name: ")
    phone = input("New phone: ")
    phone_type = input("Type home/work/mobile: ")
    cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, phone_type))
    conn.commit()
    print("Phone added")


def move_group():
    name = input("Contact name: ")
    group = input("New group: ")
    cur.execute("CALL move_to_group(%s, %s)", (name, group))
    conn.commit()
    print("Group changed")


def search():
    q = input("Search: ")
    cur.execute("SELECT * FROM search_contacts(%s)", (q,))
    rows = cur.fetchall()

    for r in rows:
        print(r)


def filter_by_group():
    group = input("Group: ")
    cur.execute("""
        SELECT c.name, c.email, c.birthday, g.name, p.phone, p.type
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON c.id = p.contact_id
        WHERE g.name = %s
    """, (group,))

    for r in cur.fetchall():
        print(r)


def sort_contacts():
    sort_by = input("Sort by name/birthday/created_at: ")

    if sort_by not in ["name", "birthday", "created_at"]:
        print("Wrong sort field")
        return

    cur.execute(f"""
        SELECT c.name, c.email, c.birthday, g.name
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        ORDER BY c.{sort_by}
    """)

    for r in cur.fetchall():
        print(r)


def pagination():
    page = 0
    limit = 5

    while True:
        offset = page * limit

        cur.execute("""
            SELECT c.name, c.email, c.birthday, g.name
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            ORDER BY c.name
            LIMIT %s OFFSET %s
        """, (limit, offset))

        rows = cur.fetchall()

        print("\nPAGE", page + 1)
        for r in rows:
            print(r)

        cmd = input("next / prev / quit: ")

        if cmd == "next":
            page += 1
        elif cmd == "prev" and page > 0:
            page -= 1
        elif cmd == "quit":
            break


def export_json():
    cur.execute("""
        SELECT c.id, c.name, c.email, c.birthday, g.name
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
    """)

    contacts = []

    for c in cur.fetchall():
        contact_id, name, email, birthday, group = c

        cur.execute("SELECT phone, type FROM phones WHERE contact_id=%s", (contact_id,))
        phones = [{"phone": p[0], "type": p[1]} for p in cur.fetchall()]

        contacts.append({
            "name": name,
            "email": email,
            "birthday": str(birthday),
            "group": group,
            "phones": phones
        })

    with open("contacts.json", "w", encoding="utf-8") as f:
        json.dump(contacts, f, indent=4)

    print("Exported to contacts.json")


def import_json():
    filename = input("JSON file: ")

    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        name = item["name"]

        cur.execute("SELECT id FROM contacts WHERE name=%s", (name,))
        exists = cur.fetchone()

        if exists:
            choice = input(f"{name} exists. overwrite/skip: ")
            if choice == "skip":
                continue

        group = item.get("group", "Other")
        cur.execute("INSERT INTO groups(name) VALUES(%s) ON CONFLICT(name) DO NOTHING", (group,))
        cur.execute("SELECT id FROM groups WHERE name=%s", (group,))
        group_id = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO contacts(name, email, birthday, group_id)
            VALUES(%s, %s, %s, %s)
            ON CONFLICT(name) DO UPDATE SET
            email=EXCLUDED.email,
            birthday=EXCLUDED.birthday,
            group_id=EXCLUDED.group_id
            RETURNING id
        """, (name, item.get("email"), item.get("birthday"), group_id))

        contact_id = cur.fetchone()[0]

        cur.execute("DELETE FROM phones WHERE contact_id=%s", (contact_id,))

        for p in item.get("phones", []):
            cur.execute("""
                INSERT INTO phones(contact_id, phone, type)
                VALUES(%s, %s, %s)
            """, (contact_id, p["phone"], p["type"]))

    conn.commit()
    print("Imported from JSON")


def import_csv():
    filename = input("CSV file: ")

    with open(filename, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            group = row.get("group", "Other")

            cur.execute("INSERT INTO groups(name) VALUES(%s) ON CONFLICT(name) DO NOTHING", (group,))
            cur.execute("SELECT id FROM groups WHERE name=%s", (group,))
            group_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO contacts(name, email, birthday, group_id)
                VALUES(%s, %s, %s, %s)
                ON CONFLICT(name) DO UPDATE SET
                email=EXCLUDED.email,
                birthday=EXCLUDED.birthday,
                group_id=EXCLUDED.group_id
                RETURNING id
            """, (row["name"], row["email"], row["birthday"], group_id))

            contact_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO phones(contact_id, phone, type)
                VALUES(%s, %s, %s)
            """, (contact_id, row["phone"], row["type"]))

    conn.commit()
    print("Imported from CSV")


while True:
    print("""
1. Add contact
2. Add phone
3. Move to group
4. Search
5. Filter by group
6. Sort contacts
7. Pagination
8. Export JSON
9. Import JSON
10. Import CSV
0. Exit
""")

    choice = input("Choose: ")

    if choice == "1":
        add_contact()
    elif choice == "2":
        add_phone()
    elif choice == "3":
        move_group()
    elif choice == "4":
        search()
    elif choice == "5":
        filter_by_group()
    elif choice == "6":
        sort_contacts()
    elif choice == "7":
        pagination()
    elif choice == "8":
        export_json()
    elif choice == "9":
        import_json()
    elif choice == "10":
        import_csv()
    elif choice == "0":
        break
    else:
        print("Wrong choice")

cur.close()
conn.close()