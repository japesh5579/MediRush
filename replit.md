# Overview

This is MediRush, a Flask-based rapid medicine delivery application that promises 10-15 minute delivery. The system provides a complete e-commerce solution with user authentication, shopping cart functionality, order management, UPI payment integration, and a comprehensive admin panel for inventory and order management.

The application serves both customers who can browse and order medicines for rapid delivery, and administrators who can manage the medicine inventory, track and update order statuses, view customer details, and handle the overall store operations with real-time order management.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Web Framework
- **Flask**: Chosen as the lightweight web framework for Python, providing flexibility and simplicity for a medicine store application
- **Jinja2 templating**: Used for server-side rendering of HTML templates with dynamic content
- **Flask-SQLAlchemy**: ORM layer for database operations, providing an abstraction over raw SQL queries

## Database Design
- **SQLAlchemy with PostgreSQL**: Migrated to PostgreSQL for production-ready database with enhanced security and performance
- **Four main entities**:
  - **User**: Handles customer accounts and admin users with role-based access
  - **Medicine**: Product catalog with inventory tracking, pricing, and categorization
  - **Order**: Customer order records with status tracking
  - **OrderItem**: Individual items within orders for detailed order management

## Frontend Architecture
- **Bootstrap 5**: Responsive UI framework with dark theme support
- **Vanilla JavaScript**: Client-side interactivity for shopping cart, search, and dynamic content
- **Font Awesome**: Icon library for consistent UI elements
- **Local Storage**: Browser-based cart persistence without requiring user authentication

## Authentication & Authorization
- **Session-based authentication**: Uses Flask sessions for user state management
- **Werkzeug password hashing**: Secure password storage with built-in hashing utilities
- **Role-based access control**: Separate admin and customer user roles with different permissions
- **Guest checkout**: Allows purchases without account creation for better user experience

## Key Features
- **Product Management**: Admin panel for adding, editing, and managing medicine inventory
- **Order Management**: Complete order tracking system with status updates (Pending → Confirmed → Out for Delivery → Delivered)
- **Customer Information**: Admin can view detailed customer info including name, phone, address for each order
- **Search & Filtering**: Real-time search with category-based filtering for product discovery
- **Shopping Cart**: User-specific cart storage with quantity management, stock validation, and cart persistence across login sessions
- **Payment Options**: UPI payment with QR code generation and traditional Cash on Delivery
- **Rapid Delivery**: 10-15 minute delivery promise prominently displayed
- **Order Processing**: Complete checkout flow with customer information collection
- **Inventory Tracking**: Real-time stock management with low-stock indicators

## Security Considerations
- **ProxyFix middleware**: Handles reverse proxy headers for secure HTTPS URL generation
- **Environment-based configuration**: Sensitive data stored in environment variables
- **Input validation**: Form validation on both client and server sides
- **SQL injection prevention**: SQLAlchemy ORM provides built-in protection

# Recent Changes

## Migration to Replit (August 18, 2025)
- Migrated from Replit Agent to native Replit environment
- Configured PostgreSQL database with proper environment variables
- Set up secure session management with SESSION_SECRET
- Updated Flask configuration for optimal Replit compatibility
- Verified all features working: user authentication, shopping cart, admin panel, order management

# External Dependencies

## Frontend Libraries
- **Bootstrap 5**: CSS framework from CDN for responsive design and components
- **Font Awesome 6**: Icon library from CDN for consistent iconography
- **Replit Bootstrap Theme**: Custom dark theme optimized for the Replit environment

## Python Packages
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: Database ORM integration
- **Werkzeug**: WSGI utilities and security helpers for password hashing
- **SQLAlchemy**: Database toolkit and ORM

## Database
- **PostgreSQL**: Primary production database configured via DATABASE_URL environment variable with connection pooling and health checks

## Deployment & Infrastructure
- **Replit hosting**: Designed to run on Replit's cloud environment
- **Environment variables**: Configuration management for database URLs and session secrets
- **WSGI deployment**: Compatible with standard WSGI servers for production deployment