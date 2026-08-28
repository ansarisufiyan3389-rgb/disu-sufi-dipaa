"""
Smart Canteen – Budget Based Food Recommendation System
Main Flask Application File
"""

import sys
import random
import string
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import get_db_connection, init_db
from recommendation import get_recommendations

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart-canteen-budget-recommendation-secret-key-2026'

# Initialize database on startup
init_db()

def generate_order_token():
    """Generates a unique kitchen order token like CAN-8492."""
    digits = ''.join(random.choices(string.digits, k=4))
    return f"CAN-{digits}"

# ----------------- WEB PAGE ROUTES -----------------

@app.route('/')
def index():
    """Customer Portal & Recommendation Engine Homepage."""
    return render_template('index.html')

@app.route('/menu')
def menu_page():
    """Full Canteen Menu Catalog."""
    return render_template('menu.html')

@app.route('/checkout')
def checkout_page():
    """Order Review & Simulated Payment Page."""
    return render_template('checkout.html')

@app.route('/track')
def track_page():
    """Live Order Token Tracker Page."""
    return render_template('track.html')

@app.route('/admin')
def admin_page():
    """Canteen Manager & Kitchen Admin Dashboard."""
    return render_template('admin.html')

@app.route('/docs')
def docs_page():
    """College Viva Documentation & Project Architecture."""
    return render_template('docs.html')


# ----------------- API ROUTES -----------------

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """
    Recommendation API endpoint.
    Expects JSON: { budget: 50, preference: 'all', persons: 1 }
    """
    data = request.get_json() or {}
    try:
        budget = float(data.get('budget', 50))
    except (ValueError, TypeError):
        budget = 50.0

    preference = str(data.get('preference', 'all')).strip()
    try:
        persons = int(data.get('persons', 1))
        if persons < 1:
            persons = 1
    except (ValueError, TypeError):
        persons = 1

    conn = get_db_connection()
    # Fetch only active, in-stock items
    items_rows = conn.execute("""
        SELECT * FROM items WHERE is_available = 1 AND stock > 0
    """).fetchall()
    conn.close()

    items = [dict(row) for row in items_rows]
    recommendation_result = get_recommendations(items, budget, preference, persons)
    
    return jsonify(recommendation_result)


@app.route('/api/items', methods=['GET', 'POST'])
def api_items():
    """Get all menu items or create a new item (Admin)."""
    conn = get_db_connection()
    if request.method == 'GET':
        items = conn.execute("SELECT * FROM items ORDER BY category, price").fetchall()
        conn.close()
        return jsonify([dict(it) for it in items])
    
    # POST: Add new item
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    price = float(data.get('price', 0))
    category = data.get('category', 'Snacks').strip()
    preference = data.get('preference', 'Filling').strip()
    calories = int(data.get('calories', 150))
    stock = int(data.get('stock', 50))
    emoji = data.get('image_emoji', '🍽️').strip() or '🍽️'
    description = data.get('description', '').strip()

    if not name or price <= 0:
        conn.close()
        return jsonify({'error': 'Item name and valid price are required.'}), 400

    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO items (name, price, category, preference, calories, stock, is_available, image_emoji, description)
        VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
    """, (name, price, category, preference, calories, stock, emoji, description))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({'success': True, 'id': new_id, 'message': f'Item "{name}" added successfully!'})


@app.route('/api/items/<int:item_id>', methods=['PUT', 'DELETE'])
def api_item_detail(item_id):
    """Update or delete a menu item."""
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'DELETE':
        cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Item removed from canteen menu.'})

    # PUT: Update item
    data = request.get_json() or {}
    name = data.get('name')
    price = data.get('price')
    category = data.get('category')
    preference = data.get('preference')
    calories = data.get('calories')
    stock = data.get('stock')
    emoji = data.get('image_emoji')
    description = data.get('description')

    cursor.execute("""
        UPDATE items SET
            name = COALESCE(?, name),
            price = COALESCE(?, price),
            category = COALESCE(?, category),
            preference = COALESCE(?, preference),
            calories = COALESCE(?, calories),
            stock = COALESCE(?, stock),
            image_emoji = COALESCE(?, image_emoji),
            description = COALESCE(?, description)
        WHERE id = ?
    """, (name, price, category, preference, calories, stock, emoji, description, item_id))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': 'Item updated successfully.'})


@app.route('/api/items/<int:item_id>/toggle-stock', methods=['POST'])
def api_toggle_stock(item_id):
    """Toggle item availability between in-stock and out-of-stock."""
    conn = get_db_connection()
    cursor = conn.cursor()
    item = cursor.execute("SELECT is_available FROM items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        return jsonify({'error': 'Item not found.'}), 404

    new_status = 0 if item['is_available'] == 1 else 1
    cursor.execute("UPDATE items SET is_available = ? WHERE id = ?", (new_status, item_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'is_available': new_status})


@app.route('/api/orders', methods=['GET', 'POST'])
def api_orders():
    """List all orders (Admin) or place a new order (Customer)."""
    conn = get_db_connection()

    if request.method == 'GET':
        orders_rows = conn.execute("""
            SELECT * FROM orders ORDER BY id DESC LIMIT 50
        """).fetchall()
        orders = []
        for o in orders_rows:
            order_dict = dict(o)
            # Fetch item breakdown
            items = conn.execute("""
                SELECT item_name, quantity, unit_price FROM order_items WHERE order_id = ?
            """, (order_dict['id'],)).fetchall()
            order_dict['items'] = [dict(i) for i in items]
            orders.append(order_dict)
        conn.close()
        return jsonify(orders)

    # POST: Place new order
    data = request.get_json() or {}
    items = data.get('items', [])
    customer_name = data.get('customer_name', 'Student').strip() or 'Student'
    customer_phone = data.get('customer_phone', '').strip()
    payment_method = data.get('payment_method', 'UPI QR').strip()
    budget_entered = float(data.get('budget_entered', 0))

    if not items:
        conn.close()
        return jsonify({'error': 'Cart is empty. Please select food items.'}), 400

    total_amount = sum(float(it.get('price', 0)) * int(it.get('quantity', 1)) for it in items)
    token = generate_order_token()

    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders (order_token, customer_name, customer_phone, budget_entered, total_amount, payment_method, payment_status, order_status)
        VALUES (?, ?, ?, ?, ?, ?, 'Paid', 'Received')
    """, (token, customer_name, customer_phone, budget_entered, total_amount, payment_method))
    
    order_id = cursor.lastrowid

    # Insert items and decrement stock
    for it in items:
        item_id = it.get('id')
        name = it.get('name')
        qty = int(it.get('quantity', 1))
        unit_price = float(it.get('price', 0))

        cursor.execute("""
            INSERT INTO order_items (order_id, item_id, item_name, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
        """, (order_id, item_id, name, qty, unit_price))

        if item_id:
            cursor.execute("""
                UPDATE items SET stock = MAX(0, stock - ?) WHERE id = ?
            """, (qty, item_id))

    conn.commit()
    conn.close()

    return jsonify({
        'success': True,
        'order_token': token,
        'order_id': order_id,
        'total_amount': total_amount,
        'customer_name': customer_name,
        'payment_method': payment_method,
        'status': 'Received',
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })


@app.route('/api/orders/<token>', methods=['GET'])
def api_order_by_token(token):
    """Retrieve order details and live kitchen status by Token."""
    conn = get_db_connection()
    order_row = conn.execute("SELECT * FROM orders WHERE order_token = ?", (token,)).fetchone()
    if not order_row:
        conn.close()
        return jsonify({'error': f'Order token "{token}" not found.'}), 404

    order = dict(order_row)
    items = conn.execute("SELECT item_name, quantity, unit_price FROM order_items WHERE order_id = ?", (order['id'],)).fetchall()
    order['items'] = [dict(i) for i in items]
    conn.close()

    return jsonify(order)


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def api_update_order_status(order_id):
    """Update order status (Received -> Preparing -> Ready -> Completed)."""
    data = request.get_json() or {}
    new_status = data.get('status', 'Preparing')
    
    valid_statuses = ['Received', 'Preparing', 'Ready', 'Completed', 'Cancelled']
    if new_status not in valid_statuses:
        return jsonify({'error': f'Invalid status. Allowed: {valid_statuses}'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET order_status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'order_id': order_id, 'new_status': new_status})


@app.route('/api/analytics', methods=['GET'])
def api_analytics():
    """Get canteen business analytics for admin dashboard."""
    conn = get_db_connection()
    
    total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_revenue = conn.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders WHERE payment_status = 'Paid'").fetchone()[0]
    
    # Active orders count (Received or Preparing)
    active_orders = conn.execute("SELECT COUNT(*) FROM orders WHERE order_status IN ('Received', 'Preparing')").fetchone()[0]
    
    # Low stock items count (stock < 10)
    low_stock = conn.execute("SELECT COUNT(*) FROM items WHERE stock < 10 AND is_available = 1").fetchone()[0]

    # Top 5 most ordered items
    top_items = conn.execute("""
        SELECT item_name, SUM(quantity) as total_qty, SUM(quantity * unit_price) as total_sales
        FROM order_items
        GROUP BY item_name
        ORDER BY total_qty DESC
        LIMIT 5
    """).fetchall()

    conn.close()

    return jsonify({
        'total_orders': total_orders,
        'total_revenue': round(total_revenue, 2),
        'active_orders': active_orders,
        'low_stock_count': low_stock,
        'top_items': [dict(r) for r in top_items]
    })


if __name__ == '__main__':
    import webbrowser
    import threading
    import socket

    def get_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    local_ip = get_ip()

    def open_browser():
        webbrowser.open('http://127.0.0.1:5000')

    print("===============================================================")
    print(" 🍔 SMART CANTEEN - BUDGET FOOD RECOMMENDATION SYSTEM 🍜 ")
    print("===============================================================")
    print("  💻 Laptop / PC Link  : http://127.0.0.1:5000")
    print(f"  📱 Mobile Phone Link : http://{local_ip}:5000")
    print("===============================================================")
    print("  (Phone me chalane ke liye laptop aur phone same Wi-Fi")
    print("   ya mobile hotspot se connect hone chahiye)")
    print("===============================================================")

    # Open browser automatically on PC
    threading.Timer(1.2, open_browser).start()
    app.run(debug=False, host='0.0.0.0', port=5000)


