// Shopping cart functionality

// Initialize cart count on page load
document.addEventListener('DOMContentLoaded', function() {
    updateCartCount();
});

// Get user-specific cart key
function getCartKey() {
    // Get username from page meta tag if available
    const usernameMeta = document.querySelector('meta[name="username"]');
    const username = usernameMeta ? usernameMeta.getAttribute('content') : 'guest';
    return `medicine_cart_${username}`;
}

// Get cart from localStorage
function getCart() {
    const cart = localStorage.getItem(getCartKey());
    return cart ? JSON.parse(cart) : [];
}

// Save cart to localStorage
function saveCart(cart) {
    localStorage.setItem(getCartKey(), JSON.stringify(cart));
}

// Add item to cart
function addToCart(medicineId, name, price, stock) {
    let cart = getCart();
    
    // Check if item already exists in cart
    const existingItem = cart.find(item => item.id === medicineId);
    
    if (existingItem) {
        // Check if we can add one more
        if (existingItem.quantity >= stock) {
            showToast('Cannot add more items. Stock limit reached.', 'warning');
            return;
        }
        existingItem.quantity += 1;
    } else {
        // Add new item to cart
        cart.push({
            id: medicineId,
            name: name,
            price: price,
            quantity: 1,
            stock: stock
        });
    }
    
    saveCart(cart);
    updateCartCount();
    showToast('Item added to cart successfully!', 'success');
}

// Remove item from cart
function removeFromCart(medicineId) {
    let cart = getCart();
    cart = cart.filter(item => item.id !== medicineId);
    saveCart(cart);
    updateCartCount();
}

// Update cart count in navbar
function updateCartCount() {
    const cart = getCart();
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    const cartCountElement = document.getElementById('cart-count');
    if (cartCountElement) {
        cartCountElement.textContent = totalItems;
        
        // Show/hide badge based on count
        if (totalItems > 0) {
            cartCountElement.style.display = 'inline';
        } else {
            cartCountElement.style.display = 'none';
        }
    }
}

// Show toast notification
function showToast(message, type = 'success') {
    const toastElement = document.getElementById('cart-toast');
    const toastMessage = document.getElementById('cart-toast-message');
    
    if (toastElement && toastMessage) {
        toastMessage.textContent = message;
        
        // Update toast styling based on type
        const toastHeader = toastElement.querySelector('.toast-header');
        const icon = toastHeader.querySelector('i');
        
        // Reset classes
        icon.className = 'fas me-2';
        
        if (type === 'success') {
            icon.classList.add('fa-check-circle', 'text-success');
        } else if (type === 'warning') {
            icon.classList.add('fa-exclamation-triangle', 'text-warning');
        } else if (type === 'danger') {
            icon.classList.add('fa-times-circle', 'text-danger');
        } else {
            icon.classList.add('fa-info-circle', 'text-info');
        }
        
        const toast = new bootstrap.Toast(toastElement);
        toast.show();
    }
}

// Add to cart button event listeners
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('add-to-cart') || e.target.closest('.add-to-cart')) {
        const button = e.target.classList.contains('add-to-cart') ? e.target : e.target.closest('.add-to-cart');
        
        const medicineId = parseInt(button.dataset.id);
        const name = button.dataset.name;
        const price = parseFloat(button.dataset.price);
        const stock = parseInt(button.dataset.stock);
        
        addToCart(medicineId, name, price, stock);
        
        // Disable button temporarily to prevent double-clicks
        button.disabled = true;
        setTimeout(() => {
            button.disabled = false;
        }, 1000);
    }
});

// Clear cart
function clearCart() {
    localStorage.removeItem(getCartKey());
    updateCartCount();
    showToast('Cart cleared', 'info');
}

// Clear cart on user logout/switch (optional - only call if explicitly needed)
function clearUserCart() {
    localStorage.removeItem(getCartKey());
    updateCartCount();
}

// Get cart total
function getCartTotal() {
    const cart = getCart();
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
}

// Get cart item count
function getCartItemCount() {
    const cart = getCart();
    return cart.reduce((count, item) => count + item.quantity, 0);
}
