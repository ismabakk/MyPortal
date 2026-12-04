# MyPortal

ICS 370 Software Design Models - Fall 2026

MyPortal is a gym membership website. Members can create an account, log in, search for gyms, join a gym, view their account and cancel a membership.

Built with Python Flask, MySQL and HTML/CSS.

## Features

- Create an account and log in
- Home page with your memberships
- Gym search with 20 gyms: search by name, city, ZIP code or amenity, filter by city, price, amenities and 24/7, and sort by name, price or rating
- Join a gym
- Cancel a membership
- My account page

## How to run

1. Install Python and MySQL.
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. In MySQL Workbench, run these files from the `database` folder in this order:
   - `schema.sql`
   - `gyms-seed.sql`
   - `gym-search-20.sql`
4. Set your MySQL password and start the app (PowerShell):
   ```
   $env:MYSQL_PASSWORD="your password"
   py backend\app.py
   ```
5. Open http://127.0.0.1:5000 in your browser, create an account and log in.

## Project structure

```
backend/
  app.py              login, register, home, join gym, account
  routes/
    cancellation.py   cancel membership
    gym_search.py     gym search
database/
  schema.sql          tables
  gyms-seed.sql       first 5 gyms
  gym-search-20.sql   20 gyms with details and amenities
templates/            HTML pages
static/               CSS
```
