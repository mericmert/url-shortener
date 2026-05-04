import csv
import json
import os
import random
import unittest

import requests


class TestApi(unittest.TestCase):
    base_url = "http://localhost:8000"
    auth_url = "http://localhost:8001"
    endpoint = "/"
    test_username = "test"
    test_password = "test"

    @classmethod
    def setUpClass(cls):
        cls.headers = cls._build_auth_headers()
        cls.headers_wrong = {"Authorization": "wrong"}

    @classmethod
    def _build_auth_headers(cls):
        create_url = f"{cls.auth_url}{cls.endpoint}users"
        login_url = f"{cls.auth_url}{cls.endpoint}users/login"

        create_response = requests.post(
            create_url,
            json={"username": cls.test_username, "password": cls.test_password},
        )
        if create_response.status_code not in (201, 409):
            raise AssertionError(
                f"Expected user creation to return 201 or 409, got {create_response.status_code}"
            )

        login_response = requests.post(
            login_url,
            json={"username": cls.test_username, "password": cls.test_password},
        )
        if login_response.status_code != 200:
            raise AssertionError(f"Expected login to return 200, got {login_response.status_code}")

        access_token = json.loads(login_response.content)["access_token"]
        return {"Authorization": f"Bearer {access_token}"}

    def populate_variables_from_csv(self):
        csv_path = os.path.join(os.path.dirname(__file__), "data", "read_from.csv")
        with open(csv_path, "r") as file:
            reader = csv.reader(file)
            next(reader, None)
            rows = [row for row in reader if len(row) >= 5]
        return random.choice(rows)

    def setUp(self):
        self.id_shortened_url_1 = ""
        self.id_shortened_url_2 = ""

        (
            self.url_to_shorten_1,
            self.url_to_shorten_2,
            self.url_after_update,
            self.not_existing_id,
            self.invalid_url,
        ) = self.populate_variables_from_csv()

        def do_post(url_to_shorten):
            url = f"{self.base_url}{self.endpoint}"
            response = requests.post(
                url,
                headers=self.headers,
                json={"value": str(url_to_shorten)},
            )
            self.assertEqual(response.status_code, 201, f"Expected status code 201, but got {response.status_code}")
            self.assertIsNotNone(response.text, "Response text should not be None.")
            return response.json()["id"]

        self.id_shortened_url_1 = do_post(self.url_to_shorten_1)
        self.id_shortened_url_2 = do_post(self.url_to_shorten_2)

    def tearDown(self):
        url = f"{self.base_url}{self.endpoint}"
        response = requests.delete(url, headers=self.headers)
        self.assertEqual(
            response.status_code,
            404,
            f"Expected status code 404 to confirm correct erase, but got {response.status_code}",
        )

    def test_get_request_with_id_expect_301(self):
        id = self.id_shortened_url_1
        expected_value = self.url_to_shorten_1

        url = f"{self.base_url}{self.endpoint}{id}"
        response = requests.get(url, headers=self.headers)

        self.assertEqual(response.status_code, 301, f"Expected status code 301, but got {response.status_code}")
        self.assertEqual(
            response.json().get("value"),
            expected_value,
            "Expected response body to be " + expected_value + " , but got " + response.json().get("value"),
        )

    def test_get_request_with_id_expect_404(self):
        id = "Unseen_id"

        url = f"{self.base_url}{self.endpoint}{id}"
        response = requests.get(url, headers=self.headers)

        self.assertEqual(response.status_code, 404, f"Expected status code 404, but got {response.status_code}")

    def test_put_id(self):
        id = self.id_shortened_url_1
        url_after_update = self.url_after_update
        not_existing_id = self.not_existing_id
        invalid_url = self.invalid_url

        url = f"{self.base_url}{self.endpoint}{id}"
        response = requests.put(url, headers=self.headers_wrong, json={"url": url_after_update})
        self.assertEqual(response.status_code, 403, f"Expected status code 403, but got {response.status_code}")

        response = requests.put(url, headers=self.headers, json={"url": url_after_update})
        self.assertEqual(response.status_code, 200, f"Expected status code 200, but got {response.status_code}")

        response = requests.get(url, headers=self.headers)
        self.assertEqual(
            response.json().get("value"),
            url_after_update,
            "Expected response body to be " + url_after_update + " , but got " + response.json().get("value"),
        )

        response = requests.put(url, headers=self.headers, json={"url": invalid_url})
        self.assertEqual(response.status_code, 400, f"Expected status code 400, but got {response.status_code}")

        url = f"{self.base_url}{self.endpoint}{not_existing_id}"
        response = requests.put(url, headers=self.headers, json={"url": not_existing_id})
        self.assertEqual(response.status_code, 404, f"Expected status code 404, but got {response.status_code}")

    def test_deletion_id(self):
        id = self.id_shortened_url_1
        url = f"{self.base_url}{self.endpoint}{id}"

        response = requests.delete(url, headers=self.headers)
        self.assertEqual(response.status_code, 204, f"Expected status code 204, but got {response.status_code}")

        response = requests.delete(url, headers=self.headers_wrong)
        self.assertEqual(response.status_code, 403, f"Expected status code 403, but got {response.status_code}")

        response = requests.delete(url, headers=self.headers)
        self.assertEqual(response.status_code, 404, f"Expected status code 404, but got {response.status_code}")

    def test_get_all(self):
        url = f"{self.base_url}{self.endpoint}"

        response = requests.get(url, headers=self.headers_wrong)
        self.assertEqual(response.status_code, 403, f"Expected status code 403, but got {response.status_code}")

        response = requests.get(url, headers=self.headers)
        self.assertEqual(response.status_code, 200, f"Expected status code 200, but got {response.status_code}")
        self.assertIsNotNone(response.text, "Response text should not be None.")

    def test_post(self):
        url_to_shorten = "https://en.wikipedia.org/wiki/Docker_(software)"
        url = f"{self.base_url}{self.endpoint}"

        response = requests.post(url, headers=self.headers_wrong, json={"value": str(url_to_shorten)})
        self.assertEqual(response.status_code, 403, f"Expected status code 403, but got {response.status_code}")

        response = requests.post(url, headers=self.headers, json={"value": str(url_to_shorten)})
        self.assertEqual(response.status_code, 201, f"Expected status code 201, but got {response.status_code}")
        self.assertIsNotNone(response.json().get("id"), "Response text should not be None.")

        temp = response.json().get("id")
        url = f"{self.base_url}{self.endpoint}{temp}"
        response = requests.get(url, headers=self.headers)
        self.assertEqual(response.status_code, 301, f"Expected status code 301, but got {response.status_code}")
        self.assertEqual(
            response.json().get("value"),
            url_to_shorten,
            "Expected response body to be " + url_to_shorten + " , but got " + response.json().get("value"),
        )

        url = f"{self.base_url}{self.endpoint}"
        response = requests.post(url, headers=self.headers, json={"value": ""})
        self.assertEqual(response.status_code, 400, f"Expected status code 400, but got {response.status_code}")

    def test_deletion_all(self):
        url = f"{self.base_url}{self.endpoint}"

        response = requests.delete(url, headers=self.headers_wrong)
        self.assertEqual(
            response.status_code,
            403,
            f"Expected status code 403 to confirm correct erase, but got {response.status_code}",
        )

        response = requests.delete(url, headers=self.headers)
        self.assertEqual(
            response.status_code,
            404,
            f"Expected status code 404 to confirm correct erase, but got {response.status_code}",
        )

        response = requests.get(url, headers=self.headers)
        self.assertIsNone(response.json().get("value"), "The value should be None since should be empty.")


if __name__ == "__main__":
    unittest.main()
