from flask import redirect, render_template, request, session, url_for
from markupsafe import Markup, escape


SORT_OPTIONS = {
    "name": ("Name (A-Z)", "g.gym_name"),
    "price_low": ("Price: low to high", "d.monthly_price IS NULL, d.monthly_price, g.gym_name"),
    "price_high": ("Price: high to low", "d.monthly_price IS NULL, d.monthly_price DESC, g.gym_name"),
    "rating": ("Highest rated", "d.rating IS NULL, d.rating DESC, g.gym_name"),
}


def highlight(text, word):
    # Wraps the searched word in <mark> so it stands out in the results.
    text = "" if text is None else str(text)
    if not word:
        return escape(text)
    lower_text, lower_word = text.lower(), word.lower()
    result, start = Markup(""), 0
    while True:
        found = lower_text.find(lower_word, start)
        if found == -1:
            break
        result += escape(text[start:found])
        result += Markup("<mark>") + escape(text[found:found + len(word)]) + Markup("</mark>")
        start = found + len(word)
    return result + escape(text[start:])


def setup_gym_search(app, get_db_connection, find_active_membership, csrf_token):
    app.jinja_env.filters["highlight"] = highlight

    def details_ready(cursor):
        # The filters need the tables from database/gym-search-20.sql.
        cursor.execute(
            "SELECT COUNT(*) AS found FROM information_schema.tables "
            "WHERE table_schema = DATABASE() "
            "AND table_name IN ('gym_details', 'amenities', 'gym_amenities')"
        )
        return cursor.fetchone()["found"] == 3

    def gym_search():
        if "user_id" not in session:
            return redirect(url_for("home"))

        # Read the search box and filters from the URL
        q = (request.args.get("q") or "").strip()
        city = (request.args.get("city") or "").strip()
        max_price = (request.args.get("max_price") or "").strip()
        picked_amenities = [a for a in request.args.getlist("amenity") if a]
        open_24_7 = request.args.get("open247") == "1"
        sort = request.args.get("sort") or "name"
        if sort not in SORT_OPTIONS:
            sort = "name"
        try:
            price_limit = float(max_price) if max_price else None
        except ValueError:
            price_limit, max_price = None, ""

        with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM gyms")
            total_gyms = cursor.fetchone()["total"]
            cursor.execute("SELECT DISTINCT city FROM gyms WHERE city IS NOT NULL ORDER BY city")
            cities = [row["city"] for row in cursor.fetchall()]

            has_details = details_ready(cursor)
            amenities = []
            if has_details:
                cursor.execute("SELECT name FROM amenities ORDER BY name")
                amenities = [row["name"] for row in cursor.fetchall()]

                query = (
                    "SELECT g.id, g.gym_name, g.address, g.city, g.zip_code, "
                    "d.monthly_price, d.open_hours, d.open_24_7, d.rating, d.phone, d.description, "
                    "(SELECT GROUP_CONCAT(a.name ORDER BY a.name SEPARATOR ', ') "
                    " FROM gym_amenities ga JOIN amenities a ON a.id = ga.amenity_id "
                    " WHERE ga.gym_id = g.id) AS amenity_list "
                    "FROM gyms g LEFT JOIN gym_details d ON d.gym_id = g.id WHERE 1 = 1 "
                )
                params = []
                if q:
                    like = f"%{q}%"
                    query += (
                        "AND (g.gym_name LIKE %s OR g.city LIKE %s OR g.zip_code LIKE %s "
                        "OR g.address LIKE %s OR EXISTS (SELECT 1 FROM gym_amenities ga "
                        "JOIN amenities a ON a.id = ga.amenity_id "
                        "WHERE ga.gym_id = g.id AND a.name LIKE %s)) "
                    )
                    params += [like, like, like, like, like]
                if city:
                    query += "AND g.city = %s "
                    params.append(city)
                if price_limit is not None:
                    query += "AND d.monthly_price <= %s "
                    params.append(price_limit)
                if open_24_7:
                    query += "AND d.open_24_7 = TRUE "
                for amenity in picked_amenities:
                    query += (
                        "AND EXISTS (SELECT 1 FROM gym_amenities ga JOIN amenities a "
                        "ON a.id = ga.amenity_id WHERE ga.gym_id = g.id AND a.name = %s) "
                    )
                    params.append(amenity)
                query += "ORDER BY " + SORT_OPTIONS[sort][1]
                cursor.execute(query, params)
            else:
                # Basic search (same as before) if the new tables are not set up yet
                if q:
                    like = f"%{q}%"
                    cursor.execute(
                        "SELECT id, gym_name, address, city, zip_code FROM gyms "
                        "WHERE gym_name LIKE %s OR city LIKE %s OR zip_code LIKE %s "
                        "ORDER BY gym_name", (like, like, like)
                    )
                else:
                    cursor.execute("SELECT id, gym_name, address, city, zip_code FROM gyms ORDER BY gym_name")
            gyms = cursor.fetchall()
            active = find_active_membership(cursor, session["user_id"])

        filters_used = bool(q or city or max_price or picked_amenities or open_24_7)
        return render_template(
            "gym_search.html", gyms=gyms, q=q, city=city, max_price=max_price,
            picked_amenities=picked_amenities, open_24_7=open_24_7, sort=sort,
            sort_options=SORT_OPTIONS, cities=cities, amenities=amenities,
            has_details=has_details, total_gyms=total_gyms, filters_used=filters_used,
            active=active, user_email=session.get("user_email"), csrf_token=csrf_token(),
        )

    app.add_url_rule("/gym-search", "gym_search", gym_search)
