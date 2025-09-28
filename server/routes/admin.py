"""
Admin routes for Fashion & Clothes Shop project.
Includes user management and advanced analytics (users, products, orders, revenue).
"""

from datetime import datetime, timedelta
from flask import Blueprint, request
from marshmallow import ValidationError
from sqlalchemy import func, desc

from server.extensions import db
from server.models.database import User, Product, Order, Category, UserRole, OrderItem
from server.models.database import OrderStatus, PaymentStatus
from server.schemas import AdminUserCreateSchema, PaginationSchema, UserSchema
from server.utils import success_response, error_response
from server.utils import admin_required
from server.utils import paginate_query

# Blueprint
admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

# -------------------------------------------------------------------
# User Management
# -------------------------------------------------------------------


@admin_bp.route("/users", methods=["GET"])
@admin_required
def get_all_users():
    """Get all users (Admin only, with filters + pagination)."""
    try:
        schema = PaginationSchema()
        pagination_data = schema.load(request.args)

        # Filters
        role = request.args.get("role")
        is_active = request.args.get("is_active")
        search = request.args.get("search")

        query = User.query.order_by(User.created_at.desc())

        if role:
            try:
                role_enum = UserRole(role)
                query = query.filter_by(role=role_enum)
            except ValueError:
                return error_response("Invalid role value", 400)

        if is_active is not None:
            active_filter = is_active.lower() == "true"
            query = query.filter_by(is_active=active_filter)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                db.or_(
                    User.first_name.ilike(search_pattern),
                    User.last_name.ilike(search_pattern),
                    User.email.ilike(search_pattern),
                )
            )

        result = paginate_query(
            query,
            pagination_data.get("page", 1),
            pagination_data.get("per_page", 20),
        )

        return success_response(
            "Users retrieved successfully",
            {
                "users": UserSchema(many=True).dump(result["items"]),
                "pagination": result["pagination"],
            },
        )
    except ValidationError as e:
        return error_response("Validation failed", 400, e.messages)
    except Exception as e:
        return error_response(f"Failed to get users: {str(e)}", 500)


@admin_bp.route("/users", methods=["POST"])
@admin_required
def create_user():
    """Create a new user with role (Admin only)."""
    try:
        schema = AdminUserCreateSchema()
        data = schema.load(request.json)

        # Check if user already exists
        if User.query.filter_by(email=data["email"]).first():
            return error_response("User with this email already exists", 409)

        user = User(
            email=data["email"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data.get("phone"),
            role=UserRole(data.get("role", "customer")),
        )
        user.set_password(data["password"])

        db.session.add(user)
        db.session.commit()

        return success_response("User created successfully", UserSchema().dump(user), 201)
    except ValidationError as e:
        return error_response("Validation failed", 400, e.messages)
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to create user: {str(e)}", 500)


@admin_bp.route("/users/<int:user_id>", methods=["PUT"])
@admin_required
def update_user(user_id):
    """Update user details (Admin only)."""
    try:
        user = User.query.get(user_id)
        if not user:
            return error_response("User not found", 404)

        data = request.json
        allowed_fields = ["first_name", "last_name", "phone", "is_active", "role"]

        for field in allowed_fields:
            if field in data:
                if field == "role":
                    try:
                        user.role = UserRole(data[field])
                    except ValueError:
                        return error_response("Invalid role value", 400)
                else:
                    setattr(user, field, data[field])

        db.session.commit()
        return success_response("User updated successfully", UserSchema().dump(user))
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to update user: {str(e)}", 500)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["PUT"])
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status (Admin only)."""
    try:
        user = User.query.get(user_id)
        if not user:
            return error_response("User not found", 404)

        user.is_active = not user.is_active
        db.session.commit()

        status = "activated" if user.is_active else "deactivated"
        return success_response(f"User {status} successfully", UserSchema().dump(user))
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to toggle user status: {str(e)}", 500)


# -------------------------------------------------------------------
# Analytics Endpoints
# -------------------------------------------------------------------


@admin_bp.route("/analytics/dashboard", methods=["GET"])
@admin_required
def get_dashboard_analytics():
    """Get high-level dashboard analytics (Admin only)."""
    try:
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        seven_days_ago = now - timedelta(days=7)
        yesterday = now - timedelta(days=1)

        # Users
        analytics = {
            "users": {
                "total": User.query.count(),
                "active": User.query.filter_by(is_active=True).count(),
                "new_30d": User.query.filter(User.created_at >= thirty_days_ago).count(),
                "new_7d": User.query.filter(User.created_at >= seven_days_ago).count(),
            },
            "products": {
                "total": Product.query.count(),
                "active": Product.query.filter_by(is_active=True).count(),
                "featured": Product.query.filter_by(is_featured=True, is_active=True).count(),
                "out_of_stock": Product.query.filter(
                    Product.is_active == True, Product.stock_quantity == 0
                ).count(),
            },
            "orders": {
                "total": Order.query.count(),
                "orders_30d": Order.query.filter(Order.created_at >= thirty_days_ago).count(),
                "orders_7d": Order.query.filter(Order.created_at >= seven_days_ago).count(),
                "orders_today": Order.query.filter(Order.created_at >= yesterday).count(),
                "pending": Order.query.filter_by(status=OrderStatus.PENDING).count(),
                "processing": Order.query.filter_by(status=OrderStatus.PROCESSING).count(),
                "shipped": Order.query.filter_by(status=OrderStatus.SHIPPED).count(),
            },
            "revenue": {
                "total": float(
                    db.session.query(func.sum(Order.total_amount))
                    .filter(Order.payment_status == PaymentStatus.COMPLETED)
                    .scalar()
                    or 0
                ),
                "revenue_30d": float(
                    db.session.query(func.sum(Order.total_amount))
                    .filter(
                        Order.created_at >= thirty_days_ago,
                        Order.payment_status == PaymentStatus.COMPLETED,
                    )
                    .scalar()
                    or 0
                ),
                "revenue_7d": float(
                    db.session.query(func.sum(Order.total_amount))
                    .filter(
                        Order.created_at >= seven_days_ago,
                        Order.payment_status == PaymentStatus.COMPLETED,
                    )
                    .scalar()
                    or 0
                ),
                "pending": float(
                    db.session.query(func.sum(Order.total_amount))
                    .filter(Order.payment_status == PaymentStatus.PENDING)
                    .scalar()
                    or 0
                ),
            },
            "categories": {
                "total": Category.query.count(),
                "active": Category.query.filter_by(is_active=True).count(),
            },
        }

        return success_response("Dashboard analytics retrieved successfully", analytics)
    except Exception as e:
        return error_response(f"Failed to get dashboard analytics: {str(e)}", 500)
