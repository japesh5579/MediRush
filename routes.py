from flask import render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory
from app import app, db
from models import User, Medicine, Order, OrderItem
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
import json
import os
import uuid

@app.route('/')
def splash():
    """Splash screen - shows logo and redirects to login"""
    return render_template('splash.html')

@app.route('/home')
def index():
    """Homepage showing all medicines"""
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = Medicine.query
    
    if search:
        query = query.filter(Medicine.name.contains(search))
    
    if category:
        query = query.filter(Medicine.category == category)
    
    medicines = query.all()
    
    # Get all categories for filter dropdown
    categories = db.session.query(Medicine.category).distinct().all()
    categories = [cat[0] for cat in categories]
    
    return render_template('index.html', medicines=medicines, categories=categories, search=search, selected_category=category)

@app.route('/admin/login')
def admin_login():
    """Redirect to regular login for admin access"""
    flash('Please use the regular login page with admin credentials', 'info')
    return redirect(url_for('login'))

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash('Successfully logged out', 'success')
    return redirect(url_for('index'))

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard - manage medicines and orders"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    medicines = Medicine.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template('admin_dashboard.html', medicines=medicines, orders=orders)

@app.route('/admin/medicine/add', methods=['POST'])
def add_medicine():
    """Add new medicine"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    name = request.form['name']
    description = request.form['description']
    price = float(request.form['price'])
    stock = int(request.form['stock'])
    image_url = request.form['image_url']
    category = request.form['category']
    
    medicine = Medicine()
    medicine.name = name
    medicine.description = description
    medicine.price = price
    medicine.stock = stock
    medicine.image_url = image_url
    medicine.category = category
    
    db.session.add(medicine)
    db.session.commit()
    
    flash('Medicine added successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/medicine/update/<int:id>', methods=['POST'])
def update_medicine(id):
    """Update existing medicine"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    medicine = Medicine.query.get_or_404(id)
    
    medicine.name = request.form['name']
    medicine.description = request.form['description']
    medicine.price = float(request.form['price'])
    medicine.stock = int(request.form['stock'])
    medicine.image_url = request.form['image_url']
    medicine.category = request.form['category']
    
    db.session.commit()
    
    flash('Medicine updated successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/medicine/delete/<int:id>')
def delete_medicine(id):
    """Delete medicine"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        flash('Access denied. Admin privileges required.', 'danger')
        return redirect(url_for('admin_login'))
    
    medicine = Medicine.query.get_or_404(id)
    db.session.delete(medicine)
    db.session.commit()
    
    flash('Medicine deleted successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/cart')
def cart():
    """Shopping cart page"""
    return render_template('cart.html')

@app.route('/checkout')
def checkout():
    """Checkout page"""
    return render_template('checkout.html')

@app.route('/place_order', methods=['POST'])
def place_order():
    """Process order placement"""
    # Get form data
    customer_name = request.form['customer_name']
    customer_email = request.form.get('customer_email', '')
    customer_phone = request.form['customer_phone']
    customer_address = request.form['customer_address']
    cart_items = request.form['cart_items']
    
    # Parse cart items from JSON
    try:
        cart_data = json.loads(cart_items)
    except json.JSONDecodeError:
        flash('Invalid cart data', 'danger')
        return redirect(url_for('checkout'))
    
    if not cart_data:
        flash('Cart is empty', 'danger')
        return redirect(url_for('cart'))
    
    total_amount = 0
    order_items_data = []
    
    # Validate cart items and calculate total
    for item in cart_data:
        medicine = Medicine.query.get(item['id'])
        if not medicine:
            flash(f'Medicine with ID {item["id"]} not found', 'danger')
            return redirect(url_for('cart'))
        
        quantity = int(item['quantity'])
        if quantity > medicine.stock:
            flash(f'Insufficient stock for {medicine.name}. Available: {medicine.stock}', 'danger')
            return redirect(url_for('cart'))
        
        item_total = medicine.price * quantity
        total_amount += item_total
        
        order_items_data.append({
            'medicine': medicine,
            'quantity': quantity,
            'price': medicine.price
        })
    
    # Create order
    user_id = session.get('user_id')
    
    order = Order()
    order.user_id = user_id
    order.customer_name = customer_name
    order.customer_email = customer_email
    order.customer_phone = customer_phone
    order.customer_address = customer_address
    order.total_amount = total_amount
    
    db.session.add(order)
    db.session.flush()  # Get the order ID
    
    # Create order items and update stock
    for item_data in order_items_data:
        order_item = OrderItem()
        order_item.order_id = order.id
        order_item.medicine_id = item_data['medicine'].id
        order_item.quantity = item_data['quantity']
        order_item.price = item_data['price']
        db.session.add(order_item)
        
        # Update stock
        item_data['medicine'].stock -= item_data['quantity']
    
    db.session.commit()
    
    # Store order ID in session for confirmation page
    session['last_order_id'] = order.id
    
    flash('Order placed successfully!', 'success')
    return redirect(url_for('order_confirmation'))

@app.route('/order_confirmation')
def order_confirmation():
    """Order confirmation page"""
    order_id = session.get('last_order_id')
    if not order_id:
        flash('No recent order found', 'warning')
        return redirect(url_for('index'))
    
    order = Order.query.get_or_404(order_id)
    return render_template('order_confirmation.html', order=order)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration with phone verification"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        phone_number = request.form['phone_number']
        password = request.form['password']
        otp_code = request.form.get('otp_code')
        
        # Check if user already exists
        existing_user = User.query.filter(
            (User.username == username) | 
            (User.email == email) | 
            (User.phone_number == phone_number)
        ).first()
        
        if existing_user:
            flash('Username, email, or phone number already exists', 'danger')
            return render_template('register.html')
        
        # If OTP code is provided, verify it
        if otp_code:
            temp_user_data = session.get('temp_user_data')
            if not temp_user_data:
                flash('Registration session expired. Please try again.', 'danger')
                return redirect(url_for('register'))
            
            # Verify OTP
            if temp_user_data.get('otp_code') == otp_code:
                from datetime import datetime
                if datetime.utcnow() < datetime.fromisoformat(temp_user_data.get('otp_expiry')):
                    # OTP is valid, create user
                    user = User()
                    user.username = temp_user_data['username']
                    user.email = temp_user_data['email']
                    user.phone_number = temp_user_data['phone_number']
                    user.password_hash = generate_password_hash(temp_user_data['password'])
                    user.phone_verified = True
                    
                    db.session.add(user)
                    db.session.commit()
                    
                    # Clear temp data
                    session.pop('temp_user_data', None)
                    
                    flash('Registration successful! Please log in.', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('OTP has expired. Please try again.', 'danger')
            else:
                flash('Invalid OTP code. Please try again.', 'danger')
        else:
            # First step: Send OTP
            from send_sms import generate_otp, send_otp_sms
            from datetime import datetime, timedelta
            
            otp = generate_otp()
            otp_expiry = datetime.utcnow() + timedelta(minutes=10)
            
            # Store user data temporarily in session
            session['temp_user_data'] = {
                'username': username,
                'email': email,
                'phone_number': phone_number,
                'password': password,
                'otp_code': otp,
                'otp_expiry': otp_expiry.isoformat()
            }
            
            # Send OTP
            sms_sent = send_otp_sms(phone_number, otp)
            if sms_sent:
                flash('OTP sent to your phone number. Please verify.', 'info')
            else:
                # For development/testing, show OTP in flash message
                flash(f'SMS service unavailable. Your OTP code is: {otp} (valid for 10 minutes)', 'warning')
            
            return render_template('register.html', show_otp=True, 
                                 phone_number=phone_number, username=username, email=email)
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login - handles both customer and admin login"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            
            # Check if this is admin user
            if username == 'admin' and user.is_admin:
                session['admin_id'] = user.id
                session['admin_username'] = user.username
                flash('Successfully logged in as admin', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Successfully logged in', 'success')
                return redirect(url_for('index'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout - handles both customer and admin logout"""
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    flash('Successfully logged out', 'success')
    return redirect(url_for('splash'))

@app.route('/order_history')
def order_history():
    """User order history"""
    user_id = session.get('user_id')
    if not user_id:
        flash('Please log in to view order history', 'warning')
        return redirect(url_for('login'))
    
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    return render_template('order_history.html', orders=orders)

@app.route('/api/medicine/<int:id>')
def get_medicine(id):
    """API endpoint to get medicine details"""
    medicine = Medicine.query.get_or_404(id)
    return jsonify({
        'id': medicine.id,
        'name': medicine.name,
        'description': medicine.description,
        'price': medicine.price,
        'stock': medicine.stock,
        'image_url': medicine.image_url,
        'category': medicine.category
    })

@app.route('/api/order/<int:id>')
def get_order(id):
    """API endpoint to get order details"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        return jsonify({'error': 'Access denied'}), 403
    
    order = Order.query.get_or_404(id)
    return jsonify({
        'id': order.id,
        'customer_name': order.customer_name,
        'customer_email': order.customer_email,
        'customer_phone': order.customer_phone,
        'customer_address': order.customer_address,
        'total_amount': order.total_amount,
        'status': order.status,
        'created_at': order.created_at.strftime('%B %d, %Y at %I:%M %p'),
        'items': [{
            'medicine_name': item.medicine.name,
            'quantity': item.quantity,
            'price': item.price,
            'total': item.price * item.quantity
        } for item in order.order_items]
    })

@app.route('/api/order/<int:id>/status', methods=['POST'])
def update_order_status(id):
    """Update order status"""
    if 'admin_id' not in session or session.get('admin_username') != 'admin':
        return jsonify({'error': 'Access denied'}), 403
    
    order = Order.query.get_or_404(id)
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    new_status = data.get('status')
    
    if new_status in ['pending', 'confirmed', 'shipped', 'delivered']:
        order.status = new_status
        db.session.commit()
        return jsonify({'success': True, 'status': new_status})
    
    return jsonify({'error': 'Invalid status'}), 400

def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload-prescription', methods=['POST'])
def upload_prescription():
    """Handle prescription upload"""
    if 'username' not in session:
        flash('Please login to upload prescription', 'warning')
        return redirect(url_for('login'))
    
    if 'prescription_file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['prescription_file']
    customer_name = request.form.get('customer_name', '').strip()
    customer_phone = request.form.get('customer_phone', '').strip()
    customer_address = request.form.get('customer_address', '').strip()
    
    if not all([customer_name, customer_phone, customer_address]):
        flash('Please fill in all required fields', 'error')
        return redirect(url_for('index'))
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        # Generate unique filename
        filename = secure_filename(file.filename or 'prescription.jpg')
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        # Ensure upload directory exists
        upload_folder = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        # Save file
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        
        # Create prescription order entry
        order = Order()
        order.user_id = session.get('user_id')
        order.customer_name = customer_name
        order.customer_phone = customer_phone
        order.customer_address = customer_address
        order.total_amount = 0.0  # To be updated after pharmacist review
        order.status = 'prescription_review'  # New status for prescription orders
        order.prescription_filename = unique_filename
        
        db.session.add(order)
        db.session.commit()
        
        flash('Prescription uploaded successfully! Our pharmacist will review it and contact you within 15 minutes.', 'success')
        return redirect(url_for('prescription_orders'))
    else:
        flash('Invalid file type. Please upload JPG, PNG, or WEBP files only.', 'error')
        return redirect(url_for('index'))

@app.route('/prescription-orders')
def prescription_orders():
    """Show user's prescription orders"""
    if 'username' not in session:
        flash('Please login to view prescription orders', 'warning')
        return redirect(url_for('login'))
    
    user_id = session.get('user_id')
    prescription_orders = Order.query.filter_by(
        user_id=user_id
    ).filter(
        Order.prescription_filename.isnot(None)
    ).order_by(Order.created_at.desc()).all()
    
    return render_template('prescription_orders.html', orders=prescription_orders)

@app.route('/prescription/<filename>')
def prescription_file(filename):
    """Serve prescription files - admin only"""
    if 'admin_id' not in session:
        flash('Access denied', 'danger')
        return redirect(url_for('login'))
    
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
