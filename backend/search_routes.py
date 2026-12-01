#search_routes.py

#Searching/filtering

from flask import Blueprint, request, jsonify

from database import get_connection


search_routes = Blueprint("search_routes", __name__)


@search_routes.route("/search", methods=["GET"])
def search_gunpla():

    name = request.args.get("name")
    grade = request.args.get("grade")
    category = request.args.get("category")
    status = request.args.get("status")
    p_bandai = request.args.get("p_bandai")
    variant = request.args.get("variant")
    # Pagination settings
    page = max(1, request.args.get("page", default=1, type=int))

    page_sizes = {
        "HG": 100,
        "MG": 50,
        "RG": None,
        "PG": None,
        "EG": None
    }

    per_page = page_sizes.get(category, 100)
    connection = get_connection()
    cursor = connection.cursor()

    query = """
        SELECT *
        FROM gunpla
        WHERE is_visible = TRUE
    """

    parameters = []

    if name:
        query += " AND name ILIKE %s"
        parameters.append(f"%{name}%")

    if grade:
        query += " AND grade = %s"
        parameters.append(grade)

    if category:
        query += " AND category = %s"
        parameters.append(category)

    if status:
        query += " AND status = %s"
        parameters.append(status)

    if p_bandai is not None:
        query += " AND p_bandai = %s"
        parameters.append(p_bandai.lower() == "true")

    if variant is not None:
        query += " AND variant = %s"
        parameters.append(variant.lower() == "true")

    # Count all matching kits before pagination
    count_query = query.replace(
        "SELECT *", "SELECT COUNT(*)", 1
    )

    cursor.execute(count_query, parameters)
    total = cursor.fetchone()[0]

    # Calculate pagination
    if per_page is not None:
        total_pages = max(1, (total + per_page - 1) // per_page)
        page = min(page, total_pages)
    else:
        total_pages = 1
        page = 1

    # Sort consistently, including kits with identical names
    query += " ORDER BY name ASC, id ASC"

    if per_page is not None:
        offset = (page - 1) * per_page
        query += " LIMIT %s OFFSET %s"
        parameters.extend([per_page, offset])

    query = query.replace("SELECT *", "SELECT id, name, grade, category, p_bandai, variant, status, image_url", 1)
    cursor.execute(query, parameters)
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    gunpla = []

    for kit in results:

        gunpla.append({
            "id": kit[0],
            "name": kit[1],
            "grade": kit[2],
            "category": kit[3],
            "p_bandai": kit[4],
            "variant": kit[5],
            "status": kit[6],
            "image_url": kit[7]
        })

    return jsonify({
        "kits": gunpla,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages
    })


@search_routes.route("/gunpla/<int:gunpla_id>", methods=["GET"])
def get_gunpla(gunpla_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            grade,
            category,
            p_bandai,
            variant,
            status,
            image_url
        FROM gunpla
        WHERE id = %s AND is_visible = TRUE;
    """, (gunpla_id,))

    kit = cursor.fetchone()

    if kit is None:
        cursor.close()
        connection.close()

        return jsonify({
            "error": "Gunpla not found."
        }), 404

    cursor.execute("""
        WITH latest AS (
            SELECT DISTINCT ON (ph.store_id)
                s.name, s.shipping_fee, ph.price, ph.availability,
                ph.stock, ph.product_url, ph.updated_at, ph.store_id
            FROM price_history ph
            JOIN stores s ON ph.store_id = s.id
            WHERE ph.gunpla_id = %s AND s.is_enabled = TRUE
            ORDER BY ph.store_id, ph.updated_at DESC NULLS LAST, ph.id DESC
        )
        SELECT name, shipping_fee, price, availability, stock,
               product_url, updated_at
        FROM latest
        ORDER BY CASE
            REPLACE(UPPER(TRIM(availability)), '-', ' ')
                WHEN 'IN STOCK' THEN 1
                WHEN 'PRE ORDER' THEN 2
                WHEN 'PREORDER' THEN 2
                WHEN 'OUT OF STOCK' THEN 3
                WHEN 'DISCONTINUED' THEN 4
                ELSE 5
            END,
            (price + shipping_fee) ASC NULLS LAST,
            name ASC, store_id ASC;
    """, (gunpla_id,))

    prices = cursor.fetchall()

    cursor.close()
    connection.close()

    price_list = []

    for price in prices:
        price_list.append({
            "store": price[0],
            "shipping_fee": (
                float(price[1])
                if price[1] is not None
                else None
            ),
            "price": float(price[2]),
            "availability": price[3],
            "stock": price[4],
            "product_url": price[5],
            "updated_at": price[6]
        })

    return jsonify({
        "id": kit[0],
        "name": kit[1],
        "grade": kit[2],
        "category": kit[3],
        "p_bandai": kit[4],
        "variant": kit[5],
        "status": kit[6],
        "image_url": kit[7],
        "prices": price_list
    })


@search_routes.route("/stores", methods=["GET"])
def get_stores():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            website,
            marketplace,
            reliability,
            shipping_fee
        FROM stores
        WHERE is_enabled = TRUE
        ORDER BY name ASC;
    """)

    results = cursor.fetchall()

    cursor.close()
    connection.close()

    stores = []

    for store in results:

        stores.append({
            "id": store[0],
            "name": store[1],
            "website": store[2],
            "marketplace": store[3],
            "reliability": store[4],
            "shipping_fee": (
                float(store[5])
                if store[5] is not None
                else None
            )
        })

    return jsonify(stores)