// Search and filter functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize search functionality
    initializeSearch();
});

function initializeSearch() {
    const searchInput = document.getElementById('search-input');
    
    if (searchInput) {
        // Real-time search with debouncing
        let searchTimeout;
        
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            
            searchTimeout = setTimeout(() => {
                performSearch(this.value.trim());
            }, 300); // 300ms delay
        });
    }
}

function performSearch(searchTerm) {
    const medicineCards = document.querySelectorAll('.medicine-card');
    let visibleCount = 0;
    
    medicineCards.forEach(card => {
        const medicineName = card.dataset.name;
        const medicineCategory = card.dataset.category;
        
        const matchesSearch = !searchTerm || 
            medicineName.includes(searchTerm.toLowerCase()) ||
            medicineCategory.includes(searchTerm.toLowerCase());
        
        if (matchesSearch) {
            card.style.display = 'block';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });
    
    // Show/hide no results message
    updateSearchResults(visibleCount, searchTerm);
}

function updateSearchResults(visibleCount, searchTerm) {
    // Remove existing no-results message
    const existingMessage = document.getElementById('no-results-message');
    if (existingMessage) {
        existingMessage.remove();
    }
    
    if (visibleCount === 0 && searchTerm) {
        // Show no results message
        const medicineGrid = document.getElementById('medicine-grid');
        if (medicineGrid) {
            const noResultsHTML = `
                <div class="col-12 text-center py-5" id="no-results-message">
                    <i class="fas fa-search fa-3x text-muted mb-3"></i>
                    <h4>No medicines found</h4>
                    <p class="text-muted">No medicines match your search for "<strong>${escapeHtml(searchTerm)}</strong>"</p>
                    <button class="btn btn-outline-primary" onclick="clearSearch()">
                        <i class="fas fa-times me-2"></i>Clear Search
                    </button>
                </div>
            `;
            medicineGrid.insertAdjacentHTML('afterend', noResultsHTML);
        }
    }
}

function clearSearch() {
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.value = '';
        performSearch('');
    }
    
    // Also clear URL parameters
    const url = new URL(window.location);
    url.searchParams.delete('search');
    window.history.replaceState({}, '', url);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, function(m) { return map[m]; });
}

// Category filter functionality
function filterByCategory(category) {
    const medicineCards = document.querySelectorAll('.medicine-card');
    let visibleCount = 0;
    
    medicineCards.forEach(card => {
        const medicineCategory = card.dataset.category;
        
        if (!category || medicineCategory === category.toLowerCase()) {
            card.style.display = 'block';
            visibleCount++;
        } else {
            card.style.display = 'none';
        }
    });
    
    // Update URL with category filter
    const url = new URL(window.location);
    if (category) {
        url.searchParams.set('category', category);
    } else {
        url.searchParams.delete('category');
    }
    window.history.replaceState({}, '', url);
    
    return visibleCount;
}

// Advanced search functionality
function initializeAdvancedSearch() {
    const searchInput = document.getElementById('search-input');
    const categorySelect = document.querySelector('select[name="category"]');
    
    if (searchInput && categorySelect) {
        // Combine search and category filtering
        function performAdvancedSearch() {
            const searchTerm = searchInput.value.trim().toLowerCase();
            const selectedCategory = categorySelect.value.toLowerCase();
            const medicineCards = document.querySelectorAll('.medicine-card');
            let visibleCount = 0;
            
            medicineCards.forEach(card => {
                const medicineName = card.dataset.name;
                const medicineCategory = card.dataset.category;
                
                const matchesSearch = !searchTerm || medicineName.includes(searchTerm);
                const matchesCategory = !selectedCategory || medicineCategory === selectedCategory;
                
                if (matchesSearch && matchesCategory) {
                    card.style.display = 'block';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });
            
            updateSearchResults(visibleCount, searchTerm);
        }
        
        // Add event listeners for combined filtering
        searchInput.addEventListener('input', performAdvancedSearch);
        categorySelect.addEventListener('change', performAdvancedSearch);
    }
}
