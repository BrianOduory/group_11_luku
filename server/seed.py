"""
Database seeding script for Fashion & Clothes Shop
Run this script to populate the database with sample data
"""

from decimal import Decimal
from server.app import create_app
from server.models.database import db, User, Category, Product, UserRole


def seed_database():
    """Seed the database with initial data"""
    app = create_app()

    with app.app_context():
        # Clear existing data
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()

        # Create admin user
        print("Creating admin user...")
        admin = User(
            email='admin@fashionshop.com',
            first_name='Admin',
            last_name='User',
            role=UserRole.ADMIN
        )
        admin.set_password('admin123')
        db.session.add(admin)

        # Create manager user
        manager = User(
            email='manager@fashionshop.com',
            first_name='Manager',
            last_name='User',
            role=UserRole.MANAGER
        )
        manager.set_password('manager123')
        db.session.add(manager)

        # Create sample customer
        customer = User(
            email='customer@example.com',
            first_name='Jane',
            last_name='Doe',
            phone='+1234567890',
            role=UserRole.CUSTOMER
        )
        customer.set_password('customer123')
        db.session.add(customer)

        # Create categories
        print("Creating categories...")
        categories_data = [
            {'name': 'Men', 'description': 'Trendy fashion for men',
             'image_url': 'https://example.com/images/men-category.jpg'},
            {'name': 'Women', 'description': 'Latest styles for women',
             'image_url': 'https://example.com/images/women-category.jpg'},
            {'name': 'Kids', 'description': 'Clothes and accessories for kids',
             'image_url': 'https://example.com/images/kids-category.jpg'},
            {'name': 'Shoes', 'description': 'Footwear for all occasions',
             'image_url': 'https://example.com/images/shoes-category.jpg'},
            {'name': 'Accessories', 'description': 'Bags, belts, and accessories',
             'image_url': 'https://example.com/images/accessories-category.jpg'}
        ]

        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            categories.append(category)
            db.session.add(category)

        db.session.flush()  # Assign category IDs

        # Create products
        print("Creating products...")
        products_data = [
            {
                'name': 'Classic White T-Shirt',
                'description': 'Cotton crew-neck T-shirt, slim fit',
                'price': Decimal('19.99'),
                'sale_price': Decimal('14.99'),
                'sku': 'TSHIRT-WHITE-001',
                'stock_quantity': 100,
                'material': '100% Cotton',
                'size': 'Slim',
                'gender': 'Men',
                'is_featured': True,
                'category_id': categories[0].id,
                'image_urls': [
                    'https://example.com/images/white-tshirt-1.jpg',
                    'https://example.com/images/white-tshirt-2.jpg'
                ],
                'specifications': {
                    'Sizes': 'S, M, L, XL',
                    'Color': 'White',
                    'Care': 'Machine washable'
                }
            },
            {
                'name': 'Women’s Summer Dress',
                'description': 'Floral print chiffon dress',
                'price': Decimal('49.99'),
                'sku': 'DRESS-SUMMER-002',
                'stock_quantity': 60,
                'material': 'Chiffon',
                'size': 'Regular',
                'gender': 'Women',
                'is_featured': True,
                'category_id': categories[1].id,
                'image_urls': [
                    'https://example.com/images/summer-dress-1.jpg',
                    'https://example.com/images/summer-dress-2.jpg'
                ],
                'specifications': {
                    'Sizes': 'S, M, L',
                    'Color': 'Floral print',
                    'Length': 'Knee length'
                }
            },
            {
                'name': 'Kids Hoodie',
                'description': 'Warm fleece hoodie for kids',
                'price': Decimal('29.99'),
                'sku': 'HOODIE-KIDS-003',
                'stock_quantity': 40,
                'material': 'Fleece',
                'size': 'Comfort',
                'gender': 'Kids',
                'category_id': categories[2].id,
                'image_urls': [
                    'https://example.com/images/kids-hoodie-1.jpg'
                ],
                'specifications': {
                    'Sizes': 'XS, S, M',
                    'Color': 'Blue',
                    'Care': 'Machine washable'
                }
            },
            {
                'name': 'Leather Sneakers',
                'description': 'Comfortable sneakers with leather finish',
                'price': Decimal('79.99'),
                'sku': 'SNEAKERS-LEATHER-004',
                'stock_quantity': 30,
                'material': 'Leather',
                'size': 'Standard',
                'gender': 'Unisex',
                'is_featured': True,
                'category_id': categories[3].id,
                'image_urls': [
                    'https://example.com/images/leather-sneakers-1.jpg',
                    'https://example.com/images/leather-sneakers-2.jpg'
                ],
                'specifications': {
                    'Sizes': '7, 8, 9, 10, 11',
                    'Color': 'Black',
                    'Sole': 'Rubber'
                }
            },
            {
                'name': 'Leather Handbag',
                'description': 'Elegant leather handbag with gold accents',
                'price': Decimal('149.99'),
                'sku': 'HANDBAG-LEATHER-005',
                'stock_quantity': 25,
                'material': 'Genuine Leather',
                'size': 'One Size',
                'gender': 'Women',
                'category_id': categories[4].id,
                'image_urls': [
                    'https://example.com/images/leather-handbag-1.jpg'
                ],
                'specifications': {
                    'Dimensions': '30x25x10 cm',
                    'Color': 'Brown',
                    'Lining': 'Polyester'
                }
            }
        ]

        for product_data in products_data:
            product = Product(**product_data)
            db.session.add(product)

        # Commit all changes
        print("Committing changes...")
        db.session.commit()

        print("✅ Database seeded successfully!")
        print(f"Created {len(categories)} categories")
        print(f"Created {len(products_data)} products")
        print("Created 3 users")


if __name__ == "__main__":
    seed_database()
