"""
Database module for Smart Canteen Recommendation & Ordering System.
Manages SQLite database connection, tables schema, and seed menu data.
"""

import sqlite3
import os

DB_NAME = "canteen.db"

def get_db_connection():
    """Returns a sqlite3 connection with Row factory enabled."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database tables and seeds sample menu items if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Food items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        category TEXT NOT NULL,
        preference TEXT NOT NULL,
        calories INTEGER DEFAULT 0,
        stock INTEGER DEFAULT 50,
        is_available INTEGER DEFAULT 1,
        image_emoji TEXT DEFAULT '🍽️',
        description TEXT
    )
    """)

    # 2. Orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_token TEXT NOT NULL UNIQUE,
        customer_name TEXT,
        customer_phone TEXT,
        budget_entered REAL,
        total_amount REAL NOT NULL,
        payment_method TEXT NOT NULL,
        payment_status TEXT DEFAULT 'Paid',
        order_status TEXT DEFAULT 'Received',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 3. Order items breakdown table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        item_id INTEGER,
        item_name TEXT,
        quantity INTEGER,
        unit_price REAL,
        FOREIGN KEY(order_id) REFERENCES orders(id)
    )
    """)

    # Check if items exist; if not, seed default canteen menu
    cursor.execute("SELECT COUNT(*) FROM items")
    count = cursor.fetchone()[0]

    if count == 0:
        sample_items = [
            ("Samosa (Crispy)", 15.0, "Snacks", "Spicy", 150, 60, 1, "🥟", "Fresh golden crispy potato samosa served with mint & tamarind chutney."),
            ("Veg Grilled Sandwich", 40.0, "Snacks", "Filling", 260, 40, 1, "🥪", "Toasted sandwich loaded with fresh veggies, green chutney and butter."),
            ("Cheese Grilled Sandwich", 50.0, "Snacks", "Filling", 330, 30, 1, "🥪", "Loaded melted mozzarella and cheddar vegetable grilled sandwich."),
            ("Masala Maggi", 30.0, "Fast Food", "Spicy", 310, 50, 1, "🍜", "Hot 2-minute classic masala noodles cooked with herbs and veggies."),
            ("Cheese Masala Maggi", 45.0, "Fast Food", "Filling", 390, 35, 1, "🧀", "Classic masala Maggi enriched with double grated cheese."),
            ("Veg Burger", 50.0, "Fast Food", "Filling", 360, 40, 1, "🍔", "Crispy spiced herb vegetable patty with crunchy lettuce & mayo."),
            ("Veg Steamed Momos (6 pcs)", 40.0, "Fast Food", "Spicy", 220, 45, 1, "🥟", "Juicy steamed dumplings served with fiery hot red chili dip."),
            ("Crispy Fried Momos (6 pcs)", 50.0, "Fast Food", "Spicy", 300, 30, 1, "🥟", "Golden fried crunchy dumplings with spicy Schezwan sauce."),
            ("Special Masala Chai", 10.0, "Beverages", "Beverage", 60, 100, 1, "☕", "Aromatic ginger and cardamom infused hot brewed milk tea."),
            ("Filter Coffee (Hot)", 20.0, "Beverages", "Beverage", 90, 80, 1, "☕", "South Indian style rich roasted hot filter coffee."),
            ("Chilled Cold Drink (300ml)", 25.0, "Beverages", "Beverage", 140, 75, 1, "🥤", "Refreshing carbonated cold beverage can/bottle."),
            ("Creamy Cold Coffee", 35.0, "Beverages", "Sweet", 210, 40, 1, "🧋", "Frothy cold coffee blended with rich vanilla ice cream & chocolate syrup."),
            ("Paneer Tikka Kathi Roll", 60.0, "Fast Food", "Filling", 390, 25, 1, "🌯", "Marinated paneer chunks wrapped in soft paratha with onions & sauces."),
            ("Mini Canteen Thali", 80.0, "Meals", "Filling", 580, 25, 1, "🍱", "Complete meal: 3 Rotis, Dal Tadka, Paneer Sabzi, Rice & Salad."),
            ("Chole Bhature (2 pcs)", 70.0, "Meals", "Spicy", 620, 30, 1, "🍲", "Spicy Punjabi Amritsari chole with 2 fluffy hot bhaturas & pickle."),
            ("Indori Poha", 25.0, "Snacks", "Light", 180, 50, 1, "🥣", "Steamed flattened rice tempered with mustard seeds, peanuts, and sev."),
            ("Steamed Idli Sambhar (2 pcs)", 35.0, "Snacks", "Healthy", 160, 40, 1, "🍥", "Soft fermented rice cakes served with hot lentil sambhar and coconut chutney."),
            ("Fresh Fruit Salad Bowl", 45.0, "Snacks", "Healthy", 130, 25, 1, "🥗", "Seasonal fresh fruits (Apple, Papaya, Pomegranate, Banana) with chat masala."),
            ("Chocolate Truffle Pastry", 35.0, "Desserts", "Sweet", 280, 20, 1, "🍰", "Decadent dark chocolate layered sponge pastry."),
            ("Sweet Punjabi Lassi", 30.0, "Beverages", "Sweet", 230, 35, 1, "🥛", "Traditional thick churned yogurt sweet drink topped with malai."),
            ("Mumbai Pav Bhaji", 60.0, "Fast Food", "Spicy", 440, 35, 1, "🍛", "Mashed spiced vegetable curry served with 2 buttery toasted pavs."),
            ("Crispy Aloo Patty", 20.0, "Snacks", "Light", 190, 50, 1, "🥐", "Flaky puff pastry stuffed with spiced potato filling.")
        ]

        cursor.executemany("""
        INSERT INTO items (name, price, category, preference, calories, stock, is_available, image_emoji, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_items)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully with sample menu items.")
