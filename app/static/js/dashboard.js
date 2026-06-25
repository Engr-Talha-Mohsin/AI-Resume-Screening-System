// app/static/js/dashboard.js
/**
 * Dashboard JavaScript - Handles dashboard-specific functionality
 */

document.addEventListener('DOMContentLoaded', function () {
  // Animate statistics on load
  animateStatistics()

  // Initialize progress bars
  initializeProgressBars()

  // Handle smooth scrolling
  handleSmoothScroll()
})

/**
 * Animate statistics numbers
 */
function animateStatistics() {
  const statValues = document.querySelectorAll('.stat-info h3')

  statValues.forEach(function (stat) {
    const target = parseFloat(stat.textContent)
    if (isNaN(target)) return

    const duration = 1500
    const start = 0
    const startTime = performance.now()

    function update(currentTime) {
      const elapsed = currentTime - startTime
      const progress = Math.min(elapsed / duration, 1)

      // Easing function
      const easeOutQuart = 1 - Math.pow(1 - progress, 4)
      const current = start + (target - start) * easeOutQuart

      stat.textContent = target % 1 === 0 ? Math.floor(current) : current.toFixed(2)

      if (progress < 1) {
        requestAnimationFrame(update)
      }
    }

    requestAnimationFrame(update)
  })
}

/**
 * Initialize progress bars with animation
 */
function initializeProgressBars() {
  const progressBars = document.querySelectorAll('.progress-bar')

  progressBars.forEach(function (bar) {
    const targetWidth = bar.style.width
    bar.style.width = '0%'

    setTimeout(function () {
      bar.style.width = targetWidth
    }, 300)
  })
}

/**
 * Handle smooth scrolling for anchor links
 */
function handleSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', function (e) {
      e.preventDefault()

      const target = document.querySelector(this.getAttribute('href'))
      if (target) {
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start',
        })
      }
    })
  })
}

/**
 * Refresh dashboard data
 */
function refreshDashboard() {
  // Show loading state
  const refreshBtn = document.getElementById('refreshBtn')
  if (refreshBtn) {
    refreshBtn.disabled = true
    refreshBtn.innerHTML = '<i class="bi bi-arrow-clockwise spinning"></i> Refreshing...'
  }

  // Reload page
  setTimeout(function () {
    location.reload()
  }, 1000)
}

/**
 * Export table data to CSV
 */
function exportToCSV(tableId, filename) {
  const table = document.getElementById(tableId)
  if (!table) return

  let csv = []
  const rows = table.querySelectorAll('tr')

  rows.forEach(function (row) {
    const cols = row.querySelectorAll('td, th')
    const rowData = Array.from(cols).map((col) => col.textContent.trim())
    csv.push(rowData.join(','))
  })

  const csvString = csv.join('\n')
  const blob = new Blob([csvString], { type: 'text/csv' })
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename || 'export.csv'
  a.click()
  window.URL.revokeObjectURL(url)
}
