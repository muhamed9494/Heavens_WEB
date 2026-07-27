# Heaven Candles

Heaven Candles is a premium e-commerce platform for luxury handcrafted candles. It provides a modern, responsive shopping experience with dynamic cart interactions, product filtering, and an admin dashboard for managing inventory.

![Django](https://img.shields.io/badge/Django-4.2-green)
![MySQL](https://img.shields.io/badge/MySQL-8.0-blue)
![HTMX](https://img.shields.io/badge/HTMX-1.9-orange)
![TailwindCSS](https://img.shields.io/badge/Tailwind-CDN-38bdf8)
![Alpine.js](https://img.shields.io/badge/Alpine.js-3.x-80bcd8)

## Features

### Storefront
- **Hero Section** — Full-viewport video/cinemagraph background with overlay and scroll indicator
- **Product Catalog** — Grid display with pagination, hover effects, and quick-add-to-cart
- **Dedicated Shop Page** — `/shop/` with search, scent/color filters, and pagination
- **Product Detail** — Image gallery, quantity selector, stock status, and related products
- **Shopping Cart (Slide-out Modal)** — Add, update quantity, remove items; live item count badge with animation
- **Clear Cart** — Instant cart emptying with confirmation
- **Toast Notifications** — Transient feedback when items are added to cart
- **User Authentication** — Registration, login, logout with Django auth
- **Responsive Design** — Mobile-first layout with adaptive navbar and cart

### Admin Dashboard
- Product, category, and inventory management
- Inline stock updates and active/featured toggles
- HTMX-powered dynamic updates without page reloads

### Technical Highlights
- **HTMX** for partial page updates and cart reactivity
- **Alpine.js** for UI state (cart modal, mobile menu)
- **Tailwind CSS** for utility-first responsive styling
- **MySQL** backend with session-based anonymous carts
- Cache-busted media assets via `updated_at` timestamps

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 4.2 |
| Database | MySQL 8.0 |
| Environment | `django-environ` |
| Image Handling | Pillow |
| Frontend Interactions | HTMX 1.9, Alpine.js |
| Styling | Tailwind CSS (CDN) |
| Fonts | Google Fonts (Inter, Playfair Display) |

## Prerequisites

- Python 3.9+
- MySQL 8.0+
- pip
- Virtualenv (recommended)

## Project Structure

```
EnHeveans/
├── heaven_candles/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── store/
│   ├── migrations/
│   ├── templates/
│   │   ├── base.html
│   │   ├── store/
│   │   │   ├── home.html
│   │   │   ├── shop.html
│   │   │   ├── cart.html
│   │   │   ├── product_detail.html
│   │   │   └── partials/
│   │   └── dashboard/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── videos/
├── media/
│   └── products/
├── templates/
├── manage.py
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/<your-username>/EnHeveans.git
cd EnHeveans
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root:
```bash
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=heaven_candles
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306
```

5. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

6. Create a superuser for admin access:
```bash
python manage.py createsuperuser
```

7. Collect static files (for production):
```bash
python manage.py collectstatic
```

8. Run the development server:
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to view the storefront.  
Visit `http://127.0.0.1:8000/admin/` to access the admin dashboard.

## Usage

### Storefront
- Browse products on the home page or dedicated `/shop/` page
- Use search and scent/color filters to narrow results
- Add items to cart with the "Add to Cart" button
- Open the cart modal to review, update quantities, or clear the cart

### Admin Dashboard
- Log in at `/admin/`
- Manage products, categories, and stock levels
- Upload product images and toggle featured/active status

## Configuration

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key for cryptographic signing |
| `DEBUG` | Enable/disable debug mode |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts |
| `DB_NAME` | MySQL database name |
| `DB_USER` | MySQL username |
| `DB_PASSWORD` | MySQL password |
| `DB_HOST` | MySQL host |
| `DB_PORT` | MySQL port |

## Deployment Notes

- Set `DEBUG=False` and configure a strong `SECRET_KEY`
- Update `ALLOWED_HOSTS` with your domain
- Use `python manage.py collectstatic` to gather static files into `STATIC_ROOT`
- Configure a production-ready web server (Nginx/Apache) with WSGI
- Use HTTPS in production
- Consider a CDN for media and video assets

## Contributing

Contributions are welcome. Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -am 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.
