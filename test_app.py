import unittest
import os
import sqlite3
from app import app, init_db
from flask import session
 
class FlaskAppTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test"
        self.client = app.test_client()
        # Temporary DB setup
        if os.path.exists("test.db"):
            os.remove("test.db")
        conn = sqlite3.connect("test.db")
        conn.execute("CREATE TABLE submissions (id INTEGER PRIMARY KEY, name TEXT, message TEXT)")
        conn.commit()
        conn.close()
        app.config["DATABASE"] = "test.db"
        
    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Submit Your Message", response.data)

    # def test_session_is_set_after_submit(self):
    #     with self.client as client:
    #         client.post("/", data={"name": "Alice", "message": "Testing"}, follow_redirects=True)
    #         # Check session variable exists
    #         self.assertEqual(session.get("username"), "Alice")

    # def test_user_saved_in_database(self):
    #     self.client.post("/", data={"name": "Bob", "message": "Hello!"}, follow_redirects=True)
    #     conn = sqlite3.connect("database.db")
    #     c = conn.cursor()
    #     c.execute("SELECT name FROM submissions WHERE name = 'Bob'")
    #     result = c.fetchone()
    #     conn.close()
    #     self.assertIsNotNone(result)
    # def tearDown(self):
    #     if os.path.exists("test.db"):
    #         os.remove("test.db")
if __name__ == "__main__":
    unittest.main()