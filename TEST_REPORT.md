# MyPortal Test Report

**Project:** MyPortal Gym WebApp (ICS 370 Software Design Models, Fall 2026, Group 5)
**Team:** Joseph Moua, Abdurahman Jigre, Ismail Bakkaoui
**Test date:** December 16, 2026
**Result:** 35 of 35 tests passed (0 failed)

## 1. Summary

We tested every use case in our use case diagram against the real MySQL database, plus security checks and the two GoF design patterns in `backend/secruity.py`. All tests are automated with **pytest** and Flask's test client, so they can be run again at any time.

| Area | Use cases | Tests | Passed |
|---|---|---|---|
| Create account and plan | UC-01, IUC-01 | 4 | 4 |
| Sign in, dashboard, sign out | UC-02, UC-03, UC-09 | 6 | 6 |
| Gym search, filters and sorting | UC-04, UC-04-E1 | 12 | 12 |
| Join a gym | UC-05 | 3 | 3 |
| Change plan and password | UC-06, UC-07 | 3 | 3 |
| Cancel membership | UC-08, IUC-02, IUC-03 | 5 | 5 |
| Design patterns (Strategy, Singleton) | Design model | 2 | 2 |
| **Total** | | **35** | **35** |

TC-07 runs 3 times (once per protected page), so there are 33 test functions and 35 test runs.

Files:
- `tests/test_myportal.py`: the test code
- `tests/test_results.txt`: full output of the test run
- `tests/test_results.xml`: the same results in JUnit XML format

## 2. Test environment

| Item | Version |
|---|---|
| Python | 3.13 |
| Flask | 3.1 |
| Database | MySQL-compatible server (MariaDB 10.11), database `gym_portal_db` |
| Test tool | pytest 9.1 |
| Test data | `schema.sql`, `gyms-seed.sql`, `gym-search-20.sql` (20 gyms, 12 amenities) |

The tests create their own accounts with `@myportal.test` emails and delete them when they finish, so the database is left as it was.

## 3. How to run the tests

1. Load the database: in MySQL Workbench run `schema.sql`, `gyms-seed.sql` and `gym-search-20.sql` from the `database` folder.
2. Open a terminal in the project folder and run:
   ```
   pip install -r requirements.txt pytest
   $env:MYSQL_PASSWORD="your MySQL password"
   py -m pytest tests -v
   ```

## 4. Test cases and results

### Create account (UC-01, IUC-01)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-01 | Open the login page | Login form and Register link are shown | Pass |
| TC-02 | Register with the Premium plan | "Account created!" is shown; user is saved with plan Premium and a hashed password (not plain text) | Pass |
| TC-03 | Register twice with the same email | "already exists" message; only one account is saved | Pass |
| TC-04 | Register with a 5-character password | "at least 8 characters" message; no account is saved | Pass |

### Sign in, dashboard, sign out (UC-02, UC-03, UC-09)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-05 | Log in with the wrong password | "Wrong email or password" message; member stays logged out | Pass |
| TC-06 | Log in with the right password | Home page shows "Welcome back", the member's email and Find a gym | Pass |
| TC-07 | Open /homepage, /gym-search and /account while logged out | Each page redirects to the login page | Pass (3 of 3) |
| TC-08 | Log out | Session ends; the home page redirects to login | Pass |

### Gym search, filters and sorting (UC-04, UC-04-E1)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-09 | Open Find a gym | All 20 gyms are listed | Pass |
| TC-10 | Search "Minneapolis" | Only Minneapolis gyms are shown (count matches the database) | Pass |
| TC-11 | Search a ZIP code | The gym with that ZIP is shown | Pass |
| TC-12 | Search "pool" | Every gym with a pool is shown (count matches the database) | Pass |
| TC-13 | Filter Pool + Sauna | Only gyms with both amenities are shown | Pass |
| TC-14 | Max price $40 | Only gyms at $40/month or less are shown | Pass |
| TC-15 | Open 24/7 filter | Only 24/7 gyms are shown | Pass |
| TC-16 | Sort by lowest price | The cheapest gym is first | Pass |
| TC-17 | Sort by highest rated | The highest-rated gym is first | Pass |
| TC-18 | Search a word that matches nothing | 0 results and "No gyms match your search" | Pass |
| TC-19 | Type SQL (`' OR 1=1; DROP TABLE gyms; --`) into the search box | Treated as plain text: 0 results, no error, all 20 gyms still in the database | Pass |
| TC-20 | Send an invalid price and sort value | Page still loads and shows all 20 gyms | Pass |

### Join a gym (UC-05)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-21 | Join Northloop Strength Co. with the Premium plan | "You joined …" message; ACTIVE membership saved with plan Premium | Pass |
| TC-22 | Try to join a second gym | "Cancel it before joining another gym"; still only one membership | Pass |
| TC-23 | Send Join without the security (CSRF) token | Request is refused (HTTP 400) | Pass |

### Change plan and password (UC-06, UC-07)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-24 | Change plan from Basic to Premium | "Your plan is now Premium"; account and active membership both updated | Pass |
| TC-25 | Send a plan that doesn't exist ("Gold") | Request is refused (HTTP 400) | Pass |
| TC-26 | Change password with a wrong current password, mismatched new passwords, a short password, then a valid change | First three show the right error; the valid change works; old password no longer logs in, new one does | Pass |

### Cancel membership (UC-08, IUC-02, IUC-03)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-27 | Open the cancel page | Shows the 5 reasons: Too expensive, Moving away, Not using it, Found another gym, Other | Pass |
| TC-28 | Cancel without a reason | Request is refused; membership stays ACTIVE | Pass |
| TC-29 | Cancel with "Moving away" | "Membership cancelled" page shows the reason; status CANCELLED with date and reason saved | Pass |
| TC-30 | Another member tries to open someone else's cancel page | "Not found" (HTTP 404); the membership is not changed | Pass |
| TC-31 | Cancel, then join a different gym | New gym is joined; history shows CANCELLED then ACTIVE | Pass |

### Design patterns (backend/secruity.py)

| ID | Test | Expected result | Result |
|---|---|---|---|
| TC-32 | Strategy: hash and verify with the SHA-256, SHA-512 and Bcrypt strategies through AuthService | Each strategy hashes the password, accepts the right password and rejects a wrong one | Pass |
| TC-33 | Singleton: create MySQLConnection twice | Both are the same object and it connects to the database | Pass |

## 5. Coverage of the use case diagram

| Use case | Tests |
|---|---|
| UC-01 Create Account | TC-02, TC-03, TC-04 |
| IUC-01 Select Membership Plan | TC-02 |
| UC-02 Sign In | TC-05, TC-06 |
| UC-03 View Member Dashboard | TC-06 |
| UC-04 Search Gyms | TC-09 to TC-12, TC-18 to TC-20 |
| UC-04-E1 Filter and Sort Results | TC-13 to TC-17 |
| UC-05 Join a Gym | TC-21, TC-22, TC-31 |
| UC-06 Change Plan | TC-24, TC-25 |
| UC-07 Change Password | TC-26 |
| UC-08 Cancel Membership | TC-27 to TC-31 |
| IUC-02 Provide Cancellation Reason | TC-27, TC-28 |
| IUC-03 View Cancellation Confirmation | TC-29 |
| UC-09 Sign Out | TC-08 |

Every use case in the diagram has at least one passing test.

## 6. Defects found

No defects were found in this test run.
