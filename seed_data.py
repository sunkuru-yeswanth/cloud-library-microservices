"""
Seed script for Cloud Library Microservices
Populates the database with sample books, documents, JSON data, and files.
Run: python seed_data.py
Requires: All services running on ports 8000-8003
"""
import httpx

BASE_URL = "http://localhost:8000/api"


def login():
    r = httpx.post(f"{BASE_URL}/auth/login", json={
        "email": "admin@library.com",
        "password": "password123"
    })
    r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def seed_books(h):
    print("\n📚 Seeding Books...")
    books = [
        {"title": "Clean Code", "author": "Robert Martin", "isbn": "9780132350884", "published_year": 2008, "category": "Programming"},
        {"title": "The Pragmatic Programmer", "author": "Andrew Hunt", "isbn": "9780135957059", "published_year": 2019, "category": "Programming"},
        {"title": "Design Patterns", "author": "Gang of Four", "isbn": "9780201633610", "published_year": 1994, "category": "Software Engineering"},
        {"title": "Introduction to Algorithms", "author": "Thomas Cormen", "isbn": "9780262033848", "published_year": 2009, "category": "Computer Science"},
        {"title": "Python Crash Course", "author": "Eric Matthes", "isbn": "9781593279288", "published_year": 2019, "category": "Programming"},
        {"title": "The Art of Computer Programming", "author": "Donald Knuth", "isbn": "9780201896831", "published_year": 1997, "category": "Computer Science"},
        {"title": "Refactoring", "author": "Martin Fowler", "isbn": "9780134757599", "published_year": 2018, "category": "Software Engineering"},
        {"title": "Head First Design Patterns", "author": "Eric Freeman", "isbn": "9780596007126", "published_year": 2004, "category": "Programming"},
        {"title": "Structure and Interpretation", "author": "Harold Abelson", "isbn": "9780262510875", "published_year": 1996, "category": "Computer Science"},
        {"title": "Code Complete", "author": "Steve McConnell", "isbn": "9780735619678", "published_year": 2004, "category": "Software Engineering"},
        {"title": "You Dont Know JS", "author": "Kyle Simpson", "isbn": "9781491950296", "published_year": 2015, "category": "Programming"},
        {"title": "Eloquent JavaScript", "author": "Marijn Haverbeke", "isbn": "9781593279509", "published_year": 2018, "category": "Programming"},
        {"title": "Cracking the Coding Interview", "author": "Gayle McDowell", "isbn": "9780984782857", "published_year": 2015, "category": "Interview Prep"},
        {"title": "Operating System Concepts", "author": "Abraham Silberschatz", "isbn": "9781118063330", "published_year": 2012, "category": "Computer Science"},
        {"title": "Computer Networking", "author": "James Kurose", "isbn": "9780133594140", "published_year": 2016, "category": "Networking"},
    ]
    ok = 0
    for book in books:
        r = httpx.post(f"{BASE_URL}/data/books/", json=book, headers=h)
        if r.status_code in [200, 201]:
            ok += 1
            print(f"  + {book['title']}")
        else:
            print(f"  ~ {book['title']} (already exists or error)")
    print(f"  Added {ok}/{len(books)} books")


def seed_documents(h):
    print("\n📄 Seeding Documents...")
    documents = [
        {"document_key": "policies/general-2026", "data": {"title": "Library Policies 2026", "rules": ["Return books within 14 days", "Late fee: $0.50/day", "Max 5 books per member", "Digital resources unlimited"], "effective_date": "2026-01-01"}, "description": "General library policies", "category": "policy"},
        {"document_key": "newsletters/may-2026", "data": {"title": "New Acquisitions - May 2026", "new_books": 14, "highlights": ["The Pragmatic Programmer", "Design Patterns", "Python Crash Course"], "month": "May 2026"}, "description": "Monthly newsletter", "category": "newsletter"},
        {"document_key": "meetings/staff-may-2026", "data": {"title": "Staff Meeting Notes", "date": "2026-05-28", "attendees": 8, "agenda": ["Summer reading program", "Budget for new books", "Self-checkout kiosks", "Extended hours"], "decisions": ["Launch June 1", "50 new books approved", "Kiosks arriving July"]}, "description": "Staff meeting minutes", "category": "internal"},
        {"document_key": "guides/python-path", "data": {"title": "Python Programming Guide", "difficulty": "beginner-to-advanced", "path": [{"step": 1, "book": "Python Crash Course", "weeks": 4}, {"step": 2, "book": "Eloquent JavaScript", "weeks": 3}, {"step": 3, "book": "Design Patterns", "weeks": 6}]}, "description": "Recommended reading path", "category": "guide"},
        {"document_key": "reports/annual-2025", "data": {"title": "Annual Report 2025", "total_members": 1250, "books_borrowed": 15430, "popular_category": "Programming", "growth": "22%", "digital_usage_increase": "45%"}, "description": "Yearly summary statistics", "category": "report"},
        {"document_key": "catalog/featured-june", "data": {"title": "Featured Books - June 2026", "books": ["Clean Code", "The Pragmatic Programmer", "Refactoring"], "theme": "Code Quality Month", "display_location": "Main Entrance"}, "description": "Featured book display", "category": "catalog"},
    ]
    ok = 0
    for doc in documents:
        r = httpx.post(f"{BASE_URL}/data/documents/", json=doc, headers=h)
        if r.status_code in [200, 201]:
            ok += 1
            print(f"  + {doc['document_key']}")
        else:
            print(f"  ~ {doc['document_key']} (already exists or error)")
    print(f"  Added {ok}/{len(documents)} documents")


def seed_json_storage(h):
    print("\n🗃️  Seeding JSON Storage...")
    json_entries = [
        {"key": "config/library-settings", "data": {"library_name": "Cloud City Library", "max_borrow_days": 14, "max_books_per_user": 5, "late_fee_per_day": 0.50, "opening_hours": "9:00 AM - 9:00 PM", "contact_email": "info@cloudlibrary.com"}},
        {"key": "reports/inventory-2026", "data": {"total_books": 15, "categories": {"Programming": 6, "Computer Science": 4, "Software Engineering": 3, "Networking": 1, "Interview Prep": 1}, "last_updated": "2026-05-31", "status": "current"}},
        {"key": "reports/monthly-may-2026", "data": {"month": "May", "year": 2026, "new_members": 23, "books_borrowed": 156, "most_popular": "Clean Code"}},
        {"key": "users/reading-lists/admin", "data": {"user": "admin@library.com", "want_to_read": ["Design Patterns", "Refactoring"], "currently_reading": ["Clean Code"], "finished": ["Python Crash Course", "Eloquent JavaScript"]}},
        {"key": "events/summer-reading-2026", "data": {"event_name": "Summer Reading Challenge", "start_date": "2026-06-01", "end_date": "2026-08-31", "goal_books": 10, "participants": 0, "prizes": ["Gift Card", "Free Membership", "Book Bundle"]}},
        {"key": "analytics/popular-categories", "data": {"month": "May 2026", "top_categories": [{"name": "Programming", "borrows": 45}, {"name": "Computer Science", "borrows": 32}, {"name": "Software Engineering", "borrows": 28}], "total_borrows": 105}},
    ]
    ok = 0
    for entry in json_entries:
        r = httpx.post(f"{BASE_URL}/storage/json/store", json=entry, headers=h)
        if r.status_code in [200, 201]:
            ok += 1
            print(f"  + {entry['key']}")
        else:
            print(f"  ~ {entry['key']} (already exists or error)")
    print(f"  Stored {ok}/{len(json_entries)} JSON entries")


def seed_files(h):
    print("\n☁️  Seeding File Storage...")
    files_to_upload = [
        ("library-catalog.csv", "Title,Author,ISBN,Year,Category\nClean Code,Robert Martin,9780132350884,2008,Programming\nThe Pragmatic Programmer,Andrew Hunt,9780135957059,2019,Programming\nDesign Patterns,Gang of Four,9780201633610,1994,Software Engineering\nIntroduction to Algorithms,Thomas Cormen,9780262033848,2009,Computer Science\nPython Crash Course,Eric Matthes,9781593279288,2019,Programming\n"),
        ("member-welcome.txt", "Welcome to Cloud City Library!\n\nYour membership gives you access to:\n- 15+ programming and CS books\n- Digital document storage\n- Reading list tracking\n- Event participation\n\nHappy Reading!\n"),
        ("reading-challenge-rules.md", "# Summer Reading Challenge 2026\n\n## Rules\n1. Read at least 10 books between June 1 - August 31\n2. Log each book in the system\n3. Write a brief review\n\n## Prizes\n- Gold (10+ books): $50 Gift Card\n- Silver (7-9 books): Free 1-Year Membership\n- Bronze (5-6 books): Book Bundle\n\nGood luck!\n"),
        ("api-reference.json", '{"version":"1.0","base_url":"http://localhost:8000/api","endpoints":{"auth":"/auth/login","books":"/data/books/","documents":"/data/documents/","files":"/storage/files","json":"/storage/json"},"auth_type":"Bearer JWT"}'),
    ]
    ok = 0
    for filename, content in files_to_upload:
        files = {"file": (filename, content.encode(), "application/octet-stream")}
        r = httpx.post(f"{BASE_URL}/storage/files/upload", files=files, headers=h)
        if r.status_code in [200, 201]:
            ok += 1
            print(f"  + {filename}")
        else:
            print(f"  ~ {filename} (already exists or error)")
    print(f"  Uploaded {ok}/{len(files_to_upload)} files")


if __name__ == "__main__":
    print("=" * 50)
    print("  Cloud Library - Data Seeder")
    print("=" * 50)
    headers = login()
    print("  Logged in as admin@library.com")
    seed_books(headers)
    seed_documents(headers)
    seed_json_storage(headers)
    seed_files(headers)
    print("\n" + "=" * 50)
    print("  Seeding complete!")
    print("=" * 50)
