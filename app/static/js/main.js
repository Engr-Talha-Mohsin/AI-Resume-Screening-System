// app/static/js/main.js
/**
 * Main JavaScript - Handles common functionality across the application
 */

document.addEventListener('DOMContentLoaded', function () {
  // Initialize tooltips
  initializeTooltips()

  // Navbar scroll effect
  handleNavbarScroll()

  // Auto-hide flash messages
  autoHideAlerts()

  // Initialize search functionality
  initializeSearch()

  // Initialize filter chips
  initializeFilters()
})

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
  tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl)
  })
}

/**
 * Handle navbar scroll effect
 */
function handleNavbarScroll() {
  const navbar = document.getElementById('mainNav')
  if (navbar) {
    window.addEventListener('scroll', function () {
      if (window.scrollY > 50) {
        navbar.classList.add('navbar-scrolled')
      } else {
        navbar.classList.remove('navbar-scrolled')
      }
    })
  }
}

/**
 * Auto-hide flash messages after 5 seconds
 */
function autoHideAlerts() {
  const alerts = document.querySelectorAll('.alert')
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = new bootstrap.Alert(alert)
      bsAlert.close()
    }, 5000)
  })
}

/**
 * Initialize search functionality
 */
function initializeSearch() {
  const searchInput = document.getElementById('searchInput')
  if (searchInput) {
    searchInput.addEventListener('input', function (e) {
      const searchTerm = e.target.value.toLowerCase()
      const rows = document.querySelectorAll('tbody tr')

      rows.forEach(function (row) {
        const text = row.textContent.toLowerCase()
        row.style.display = text.includes(searchTerm) ? '' : 'none'
      })
    })
  }
}

/**
 * Initialize filter chips
 */
function initializeFilters() {
  const filterChips = document.querySelectorAll('.filter-chip')
  filterChips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      this.classList.toggle('active')
      applyFilters()
    })
  })
}

/**
 * Apply active filters to table rows
 */
function applyFilters() {
  const activeFilters = Array.from(document.querySelectorAll('.filter-chip.active')).map(
    (chip) => chip.dataset.filter,
  )

  const rows = document.querySelectorAll('tbody tr')

  rows.forEach(function (row) {
    if (activeFilters.length === 0) {
      row.style.display = ''
    } else {
      const rowText = row.textContent.toLowerCase()
      const match = activeFilters.some((filter) => rowText.includes(filter.toLowerCase()))
      row.style.display = match ? '' : 'none'
    }
  })
}

/**
 * Format number as percentage
 */
function formatPercentage(value) {
  return value.toFixed(1) + '%'
}

/**
 * Get badge class based on match percentage
 */
function getMatchBadgeClass(percentage) {
  if (percentage >= 80) return 'bg-success'
  if (percentage >= 65) return 'bg-primary'
  if (percentage >= 50) return 'bg-warning'
  return 'bg-danger'
}

/**
 * Confirm action with dialog
 */
function confirmAction(message) {
  return confirm(message || 'Are you sure you want to perform this action?')
}

/**
 * Format date string
 */
function formatDate(dateString) {
  const options = { year: 'numeric', month: 'short', day: 'numeric' }
  return new Date(dateString).toLocaleDateString('en-US', options)
}
