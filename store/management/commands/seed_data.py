"""
Management command to seed the database with sample candle data.
"""
import os
import random
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.conf import settings
from store.models import Category, Product


class Command(BaseCommand):
    help = 'Seed the database with sample candle products'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            Product.objects.all().delete()
            Category.objects.all().delete()

        # Create scent categories
        scents = [
            ('Vanilla', 'scent'),
            ('Lavender', 'scent'),
            ('Sandalwood', 'scent'),
            ('Jasmine', 'scent'),
            ('Cedarwood', 'scent'),
            ('Rose', 'scent'),
            ('Eucalyptus', 'scent'),
            ('Citrus', 'scent'),
        ]

        # Create color categories
        colors = [
            ('White', 'color'),
            ('Cream', 'color'),
            ('Blush Pink', 'color'),
            ('Sage Green', 'color'),
            ('Terracotta', 'color'),
            ('Charcoal', 'color'),
            ('Gold', 'color'),
            ('Purple', 'color'),  # Changed from Lavender to avoid unique constraint conflict
        ]

        self.stdout.write('Creating categories...')
        scent_objects = []
        for name, type_ in scents:
            cat, created = Category.objects.get_or_create(
                name=name,
                type=type_,
                defaults={'is_active': True}
            )
            scent_objects.append(cat)
            if created:
                self.stdout.write(f'  Created scent: {name}')

        color_objects = []
        for name, type_ in colors:
            cat, created = Category.objects.get_or_create(
                name=name,
                type=type_,
                defaults={'is_active': True}
            )
            color_objects.append(cat)
            if created:
                self.stdout.write(f'  Created color: {name}')

        # Sample candle products
        products_data = [
            {
                'name': 'Midnight Vanilla',
                'description': 'A warm and comforting vanilla scent with notes of caramel and tonka bean. Perfect for cozy evenings.',        
                'price': 28.00,
                'stock': 45,
                'scent': 'Vanilla',
                'color': 'Cream',
                'is_featured': True,
            },
            {
                'name': 'Lavender Dreams',
                'description': 'Pure French lavender essential oil creates a calming atmosphere. Ideal for bedrooms and meditation spaces.',  
                'price': 32.00,
                'stock': 38,
                'scent': 'Lavender',
                'color': 'Purple',  # Changed from Lavender to Purple
                'is_featured': True,
            },
            {
                'name': 'Sacred Sandalwood',
                'description': 'Rich, woody sandalwood with hints of amber and musk. A grounding scent for mindful moments.',
                'price': 35.00,
                'stock': 22,
                'scent': 'Sandalwood',
                'color': 'Charcoal',
                'is_featured': False,
            },
            {
                'name': 'Jasmine Moonlight',
                'description': 'Exotic jasmine blossoms blended with white tea. Romantic and uplifting fragrance for special occasions.',     
                'price': 30.00,
                'stock': 30,
                'scent': 'Jasmine',
                'color': 'White',
                'is_featured': True,
            },
            {
                'name': 'Cedar Forest',
                'description': 'Fresh cedarwood with pine and bergamot notes. Brings the essence of an ancient forest into your home.',       
                'price': 27.00,
                'stock': 50,
                'scent': 'Cedarwood',
                'color': 'Sage Green',
                'is_featured': False,
            },
            {
                'name': 'Rose Garden',
                'description': 'Delicate rose petals with a touch of geranium and violet. Elegant and timeless floral fragrance.',
                'price': 33.00,
                'stock': 18,
                'scent': 'Rose',
                'color': 'Blush Pink',
                'is_featured': True,
            },
            {
                'name': 'Eucalyptus Breeze',
                'description': 'Invigorating eucalyptus with mint and lemon. Clears the mind and refreshes any space.',
                'price': 26.00,
                'stock': 42,
                'scent': 'Eucalyptus',
                'color': 'White',
                'is_featured': False,
            },
            {
                'name': 'Citrus Sunrise',
                'description': 'Bright blend of orange, grapefruit, and bergamot. Energizing scent to start your day right.',
                'price': 25.00,
                'stock': 55,
                'scent': 'Citrus',
                'color': 'Gold',
                'is_featured': False,
            },
        ]

        self.stdout.write('Creating products...')
        for i, data in enumerate(products_data):
            scent = next((s for s in scent_objects if s.name == data['scent']), None)
            color = next((c for c in color_objects if c.name == data['color']), None)

            product, created = Product.objects.get_or_create(
                name=data['name'],
                defaults={
                    'description': data['description'],
                    'price': data['price'],
                    'stock': data['stock'],
                    'scent': scent,
                    'color': color,
                    'is_active': True,
                    'is_featured': data['is_featured'],
                }
            )

            if created:
                self.stdout.write(f'  Created product: {data["name"]}')
            else:
                self.stdout.write(f'  Product already exists: {data["name"]}')

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully seeded database!'
                f'\n  Categories: {Category.objects.count()}'
                f'\n  Products: {Product.objects.count()}'
            )
        )


# Alternative: Create placeholder SVG images for products
def create_placeholder_svg(name, color_hex='#f59e0b'):
    """Generate a simple SVG placeholder for a candle."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">
    <rect width="200" height="200" fill="#fef3c7"/>
    <ellipse cx="100" cy="30" rx="40" ry="8" fill="#fde68a"/>
    <path d="M60 30 L55 170 L145 170 L140 30 Z" fill="{color_hex}" opacity="0.8"/>
    <ellipse cx="100" cy="170" rx="45" ry="8" fill="{color_hex}" opacity="0.6"/>
    <text x="100" y="110" font-family="Georgia, serif" font-size="14" fill="#92400e" text-anchor="middle" dominant-baseline="middle">{name}</text>
    <text x="100" y="130" font-family="Georgia, serif" font-size="10" fill="#b45309" text-anchor="middle" dominant-baseline="middle">Heaven Candles</text>
</svg>'''