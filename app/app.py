"""
Cream de la Crème - Ice Cream Fleet & Shop Management Application
A Python/Flask application for managing ice cream trucks, shops, products, and orders.
Designed for deployment on Red Hat OpenShift.
"""

import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)

DB_USER = os.environ.get("DB_USER", "creamuser")
DB_PASS = os.environ.get("DB_PASSWORD", "creampass")
DB_HOST = os.environ.get("DB_HOST", "cream-db-service")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "creamdb")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "super-secret-cream-key-change-me")

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class Location(db.Model):
    """An ice cream truck or ice cream shop."""
    __tablename__ = "locations"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    location_type = db.Column(db.String(10), nullable=False)  # 'truck' or 'shop'
    address = db.Column(db.String(500), nullable=True)
    description = db.Column(db.Text, nullable=True)
    tax_rate = db.Column(db.Numeric(5, 3), nullable=False, default=8.875)  # percentage
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    products = db.relationship("Product", backref="location", lazy=True, cascade="all, delete-orphan")
    orders = db.relationship("Order", backref="location", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Location {self.name} ({self.location_type})>"


class Product(db.Model):
    """A product offered at a location."""
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    availability = db.Column(db.String(10), nullable=False, default="both")  # 'truck', 'shop', 'both'
    price_small = db.Column(db.Numeric(8, 2), nullable=False, default=0.00)
    price_medium = db.Column(db.Numeric(8, 2), nullable=False, default=0.00)
    price_large = db.Column(db.Numeric(8, 2), nullable=False, default=0.00)
    is_available = db.Column(db.Boolean, default=True)
    location_id = db.Column(db.Integer, db.ForeignKey("locations.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order_items = db.relationship("OrderItem", backref="product", lazy=True)

    def __repr__(self):
        return f"<Product {self.name}>"


class Order(db.Model):
    """A customer order."""
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    location_id = db.Column(db.Integer, db.ForeignKey("locations.id"), nullable=False)
    customer_name = db.Column(db.String(200), nullable=True, default="Walk-in")
    subtotal = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    tax_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    tip_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    total = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    tax_rate_applied = db.Column(db.Numeric(5, 3), nullable=False, default=0.000)
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = db.relationship("OrderItem", backref="order", lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Order #{self.id} - ${self.total}>"


class OrderItem(db.Model):
    """An item in an order."""
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)  # snapshot at order time
    size = db.Column(db.String(10), nullable=False)  # small, medium, large
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Numeric(8, 2), nullable=False)
    line_total = db.Column(db.Numeric(10, 2), nullable=False)

    def __repr__(self):
        return f"<OrderItem {self.product_name} x{self.quantity}>"


# ---------------------------------------------------------------------------
# Database Initialization
# ---------------------------------------------------------------------------

def init_db():
    """Create tables if they don't exist."""
    with app.app_context():
        db.create_all()

# ---------------------------------------------------------------------------
# Routes - Dashboard
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Landing / dashboard page."""
    trucks = Location.query.filter_by(location_type="truck", is_active=True).count()
    shops = Location.query.filter_by(location_type="shop", is_active=True).count()
    products_count = Product.query.count()
    orders_count = Order.query.count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    return render_template(
        "index.html",
        trucks=trucks,
        shops=shops,
        products_count=products_count,
        orders_count=orders_count,
        recent_orders=recent_orders,
    )

# ---------------------------------------------------------------------------
# Routes - Locations (Trucks & Shops)
# ---------------------------------------------------------------------------

@app.route("/locations")
def locations_list():
    """List all locations."""
    filter_type = request.args.get("type", "all")
    if filter_type == "truck":
        locations = Location.query.filter_by(location_type="truck").order_by(Location.name).all()
    elif filter_type == "shop":
        locations = Location.query.filter_by(location_type="shop").order_by(Location.name).all()
    else:
        locations = Location.query.order_by(Location.name).all()
    return render_template("locations/list.html", locations=locations, filter_type=filter_type)


@app.route("/locations/create", methods=["GET", "POST"])
def location_create():
    """Create a new location."""
    if request.method == "POST":
        loc = Location(
            name=request.form["name"],
            location_type=request.form["location_type"],
            address=request.form.get("address", ""),
            description=request.form.get("description", ""),
            tax_rate=Decimal(request.form.get("tax_rate", "8.875")),
            is_active="is_active" in request.form,
        )
        db.session.add(loc)
        db.session.commit()
        flash(f"Location '{loc.name}' created successfully!", "success")
        return redirect(url_for("locations_list"))
    return render_template("locations/form.html", location=None)


@app.route("/locations/<int:loc_id>/edit", methods=["GET", "POST"])
def location_edit(loc_id):
    """Edit a location."""
    loc = Location.query.get_or_404(loc_id)
    if request.method == "POST":
        loc.name = request.form["name"]
        loc.location_type = request.form["location_type"]
        loc.address = request.form.get("address", "")
        loc.description = request.form.get("description", "")
        loc.tax_rate = Decimal(request.form.get("tax_rate", "8.875"))
        loc.is_active = "is_active" in request.form
        db.session.commit()
        flash(f"Location '{loc.name}' updated successfully!", "success")
        return redirect(url_for("locations_list"))
    return render_template("locations/form.html", location=loc)


@app.route("/locations/<int:loc_id>/delete", methods=["POST"])
def location_delete(loc_id):
    """Delete a location."""
    loc = Location.query.get_or_404(loc_id)
    name = loc.name
    db.session.delete(loc)
    db.session.commit()
    flash(f"Location '{name}' deleted.", "warning")
    return redirect(url_for("locations_list"))


@app.route("/locations/<int:loc_id>")
def location_detail(loc_id):
    """View location details with its products."""
    loc = Location.query.get_or_404(loc_id)
    products = Product.query.filter_by(location_id=loc_id).order_by(Product.name).all()
    orders = Order.query.filter_by(location_id=loc_id).order_by(Order.created_at.desc()).limit(10).all()
    return render_template("locations/detail.html", location=loc, products=products, orders=orders)


# ---------------------------------------------------------------------------
# Routes - Products
# ---------------------------------------------------------------------------

@app.route("/locations/<int:loc_id>/products/create", methods=["GET", "POST"])
def product_create(loc_id):
    """Create a new product at a location."""
    loc = Location.query.get_or_404(loc_id)
    if request.method == "POST":
        product = Product(
            name=request.form["name"],
            description=request.form.get("description", ""),
            availability=request.form["availability"],
            price_small=Decimal(request.form.get("price_small", "0")),
            price_medium=Decimal(request.form.get("price_medium", "0")),
            price_large=Decimal(request.form.get("price_large", "0")),
            is_available="is_available" in request.form,
            location_id=loc_id,
        )
        db.session.add(product)
        db.session.commit()
        flash(f"Product '{product.name}' created!", "success")
        return redirect(url_for("location_detail", loc_id=loc_id))
    return render_template("products/form.html", location=loc, product=None)


@app.route("/products/<int:prod_id>/edit", methods=["GET", "POST"])
def product_edit(prod_id):
    """Edit a product."""
    product = Product.query.get_or_404(prod_id)
    if request.method == "POST":
        product.name = request.form["name"]
        product.description = request.form.get("description", "")
        product.availability = request.form["availability"]
        product.price_small = Decimal(request.form.get("price_small", "0"))
        product.price_medium = Decimal(request.form.get("price_medium", "0"))
        product.price_large = Decimal(request.form.get("price_large", "0"))
        product.is_available = "is_available" in request.form
        db.session.commit()
        flash(f"Product '{product.name}' updated!", "success")
        return redirect(url_for("location_detail", loc_id=product.location_id))
    return render_template("products/form.html", location=product.location, product=product)


@app.route("/products/<int:prod_id>/delete", methods=["POST"])
def product_delete(prod_id):
    """Delete a product."""
    product = Product.query.get_or_404(prod_id)
    loc_id = product.location_id
    name = product.name
    db.session.delete(product)
    db.session.commit()
    flash(f"Product '{name}' deleted.", "warning")
    return redirect(url_for("location_detail", loc_id=loc_id))


# ---------------------------------------------------------------------------
# Routes - Orders
# ---------------------------------------------------------------------------

@app.route("/orders")
def orders_list():
    """List all orders."""
    status_filter = request.args.get("status", "all")
    query = Order.query.order_by(Order.created_at.desc())
    if status_filter != "all":
        query = query.filter_by(status=status_filter)
    orders = query.all()
    return render_template("orders/list.html", orders=orders, status_filter=status_filter)


@app.route("/orders/select-location")
def order_select_location():
    """Step 1: Choose a location for the order."""
    locations = Location.query.filter_by(is_active=True).order_by(Location.name).all()
    return render_template("orders/select_location.html", locations=locations)


@app.route("/orders/create/<int:loc_id>", methods=["GET", "POST"])
def order_create(loc_id):
    """Step 2: Build the order at a specific location."""
    loc = Location.query.get_or_404(loc_id)
    # Filter products based on location type
    if loc.location_type == "truck":
        products = Product.query.filter(
            Product.location_id == loc_id,
            Product.is_available == True,
            Product.availability.in_(["truck", "both"]),
        ).order_by(Product.name).all()
    else:
        products = Product.query.filter(
            Product.location_id == loc_id,
            Product.is_available == True,
            Product.availability.in_(["shop", "both"]),
        ).order_by(Product.name).all()

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "Walk-in") or "Walk-in"
        tip_amount = Decimal(request.form.get("tip_amount", "0") or "0")

        # Build order items
        order = Order(
            location_id=loc_id,
            customer_name=customer_name,
            tax_rate_applied=loc.tax_rate,
            tip_amount=tip_amount,
            status="pending",
        )
        db.session.add(order)
        db.session.flush()  # get order.id

        subtotal = Decimal("0.00")
        has_items = False

        for product in products:
            for size in ["small", "medium", "large"]:
                qty_key = f"qty_{product.id}_{size}"
                qty = int(request.form.get(qty_key, 0) or 0)
                if qty > 0:
                    has_items = True
                    unit_price = getattr(product, f"price_{size}")
                    line_total = (unit_price * qty).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    subtotal += line_total
                    item = OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        product_name=product.name,
                        size=size,
                        quantity=qty,
                        unit_price=unit_price,
                        line_total=line_total,
                    )
                    db.session.add(item)

        if not has_items:
            db.session.rollback()
            flash("Please add at least one item to the order.", "danger")
            return redirect(url_for("order_create", loc_id=loc_id))

        tax_amount = (subtotal * loc.tax_rate / Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        total = subtotal + tax_amount + tip_amount

        order.subtotal = subtotal
        order.tax_amount = tax_amount
        order.total = total
        db.session.commit()

        flash(f"Order #{order.id} placed successfully! Total: ${total}", "success")
        return redirect(url_for("order_detail", order_id=order.id))

    return render_template("orders/create.html", location=loc, products=products)


@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    """View order details."""
    order = Order.query.get_or_404(order_id)
    return render_template("orders/detail.html", order=order)


@app.route("/orders/<int:order_id>/status", methods=["POST"])
def order_update_status(order_id):
    """Update order status."""
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get("status", "pending")
    order.status = new_status
    db.session.commit()
    flash(f"Order #{order.id} status updated to '{new_status}'.", "info")
    return redirect(url_for("order_detail", order_id=order_id))


@app.route("/orders/<int:order_id>/delete", methods=["POST"])
def order_delete(order_id):
    """Delete an order."""
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    flash(f"Order #{order_id} deleted.", "warning")
    return redirect(url_for("orders_list"))


# ---------------------------------------------------------------------------
# API endpoint for live price calculation (used by frontend JS)
# ---------------------------------------------------------------------------

@app.route("/api/calculate-price", methods=["POST"])
def api_calculate_price():
    """Calculate subtotal, tax, and total from cart data."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    location_id = data.get("location_id")
    items = data.get("items", [])
    tip = Decimal(str(data.get("tip", 0)))

    loc = Location.query.get(location_id)
    if not loc:
        return jsonify({"error": "Location not found"}), 404

    subtotal = Decimal("0.00")
    for item in items:
        product = Product.query.get(item.get("product_id"))
        if product:
            size = item.get("size", "small")
            qty = int(item.get("quantity", 0))
            unit_price = getattr(product, f"price_{size}", Decimal("0"))
            subtotal += (unit_price * qty).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    tax_amount = (subtotal * loc.tax_rate / Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    total = subtotal + tax_amount + tip

    return jsonify({
        "subtotal": str(subtotal),
        "tax_rate": str(loc.tax_rate),
        "tax_amount": str(tax_amount),
        "tip": str(tip),
        "total": str(total),
    })


# ---------------------------------------------------------------------------
# Health check for OpenShift probes
# ---------------------------------------------------------------------------

@app.route("/healthz")
def healthz():
    """Liveness / readiness probe."""
    return jsonify({"status": "ok"}), 200


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
