"""
Address routes for Fashion & Clothes Shop project.
Handles CRUD operations for user addresses (shipping, billing).
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from server.extensions import db
from server.models.database import Address
from server.schemas import AddressSchema
from server.utils import success_response, error_response

# Blueprint
addresses_bp = Blueprint("addresses", __name__, url_prefix="/api/addresses")


@addresses_bp.route("", methods=["GET"])
@jwt_required()
def get_addresses():
    """Get all addresses for current user (optionally filtered by type)."""
    try:
        current_user_id = get_jwt_identity()
        address_type = request.args.get("type")  # shipping, billing

        query = Address.query.filter_by(user_id=current_user_id)
        if address_type:
            query = query.filter_by(type=address_type)

        addresses = query.order_by(
            Address.is_default.desc(), Address.created_at.desc()
        ).all()

        return success_response(
            "Addresses retrieved successfully",
            AddressSchema(many=True).dump(addresses),
        )
    except Exception as e:
        return error_response(f"Failed to get addresses: {str(e)}", 500)


@addresses_bp.route("/<int:address_id>", methods=["GET"])
@jwt_required()
def get_address(address_id):
    """Get a single address by ID."""
    try:
        current_user_id = get_jwt_identity()
        address = Address.query.filter_by(
            id=address_id, user_id=current_user_id
        ).first()

        if not address:
            return error_response("Address not found", 404)

        return success_response(
            "Address retrieved successfully", AddressSchema().dump(address)
        )
    except Exception as e:
        return error_response(f"Failed to get address: {str(e)}", 500)


@addresses_bp.route("", methods=["POST"])
@jwt_required()
def create_address():
    """Create a new address for the current user."""
    try:
        current_user_id = get_jwt_identity()
        schema = AddressSchema()
        data = schema.load(request.json)

        # If new address is default, unset other defaults of same type
        if data.get("is_default", False):
            Address.query.filter_by(
                user_id=current_user_id, type=data["type"]
            ).update({"is_default": False})

        address = Address(user_id=current_user_id, **data)
        db.session.add(address)
        db.session.commit()

        return success_response(
            "Address created successfully", schema.dump(address), 201
        )
    except ValidationError as e:
        return error_response("Validation failed", 400, e.messages)
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to create address: {str(e)}", 500)


@addresses_bp.route("/<int:address_id>", methods=["PUT"])
@jwt_required()
def update_address(address_id):
    """Update an existing address."""
    try:
        current_user_id = get_jwt_identity()
        address = Address.query.filter_by(
            id=address_id, user_id=current_user_id
        ).first()

        if not address:
            return error_response("Address not found", 404)

        schema = AddressSchema(partial=True)  # allow partial updates
        data = schema.load(request.json)

        # If updated address is set as default
        if data.get("is_default", False) and not address.is_default:
            Address.query.filter_by(
                user_id=current_user_id, type=data.get("type", address.type)
            ).update({"is_default": False})

        for field, value in data.items():
            setattr(address, field, value)

        db.session.commit()
        return success_response(
            "Address updated successfully", schema.dump(address)
        )
    except ValidationError as e:
        return error_response("Validation failed", 400, e.messages)
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to update address: {str(e)}", 500)


@addresses_bp.route("/<int:address_id>", methods=["DELETE"])
@jwt_required()
def delete_address(address_id):
    """Delete an address by ID."""
    try:
        current_user_id = get_jwt_identity()
        address = Address.query.filter_by(
            id=address_id, user_id=current_user_id
        ).first()

        if not address:
            return error_response("Address not found", 404)

        db.session.delete(address)
        db.session.commit()
        return success_response("Address deleted successfully")
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to delete address: {str(e)}", 500)


@addresses_bp.route("/<int:address_id>/set-default", methods=["PUT"])
@jwt_required()
def set_default_address(address_id):
    """Set an address as the default for its type."""
    try:
        current_user_id = get_jwt_identity()
        address = Address.query.filter_by(
            id=address_id, user_id=current_user_id
        ).first()

        if not address:
            return error_response("Address not found", 404)

        # Unset default for other addresses of same type
        Address.query.filter_by(
            user_id=current_user_id, type=address.type
        ).update({"is_default": False})

        address.is_default = True
        db.session.commit()

        return success_response(
            "Default address set successfully", AddressSchema().dump(address)
        )
    except Exception as e:
        db.session.rollback()
        return error_response(f"Failed to set default address: {str(e)}", 500)
