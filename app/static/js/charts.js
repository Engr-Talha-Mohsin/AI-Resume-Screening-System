// app/static/js/charts.js
/**
 * Charts JavaScript - Handles analytics charts using Chart.js
 */

/**
 * Create match score bar chart
 */
function createMatchScoreChart(labels, scores) {
  const ctx = document.getElementById('matchScoreChart')
  if (!ctx) return

  // Generate gradient colors
  const backgroundColors = scores.map((score) => {
    if (score >= 80) return 'rgba(16, 185, 129, 0.8)'
    if (score >= 65) return 'rgba(37, 99, 235, 0.8)'
    if (score >= 50) return 'rgba(245, 158, 11, 0.8)'
    return 'rgba(239, 68, 68, 0.8)'
  })

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Match Score (%)',
          data: scores,
          backgroundColor: backgroundColors,
          borderColor: backgroundColors.map((color) => color.replace('0.8', '1')),
          borderWidth: 2,
          borderRadius: 8,
          borderSkipped: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          backgroundColor: 'rgba(30, 41, 59, 0.9)',
          padding: 12,
          titleFont: {
            size: 14,
          },
          bodyFont: {
            size: 13,
          },
          callbacks: {
            label: function (context) {
              return 'Score: ' + context.parsed.y + '%'
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          ticks: {
            callback: function (value) {
              return value + '%'
            },
            font: {
              size: 12,
            },
          },
          grid: {
            color: 'rgba(0, 0, 0, 0.05)',
          },
        },
        x: {
          ticks: {
            font: {
              size: 12,
            },
            maxRotation: 45,
            minRotation: 45,
          },
          grid: {
            display: false,
          },
        },
      },
    },
  })
}

/**
 * Create recommendation distribution pie chart
 */
function createRecommendationChart(recommendations) {
  const ctx = document.getElementById('recommendationChart')
  if (!ctx) return

  const labels = Object.keys(recommendations)
  const data = Object.values(recommendations)

  const backgroundColors = [
    'rgba(16, 185, 129, 0.8)', // Excellent - Green
    'rgba(37, 99, 235, 0.8)', // Good - Blue
    'rgba(245, 158, 11, 0.8)', // Average - Orange
    'rgba(239, 68, 68, 0.8)', // Low - Red
  ]

  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [
        {
          data: data,
          backgroundColor: backgroundColors,
          borderColor: 'white',
          borderWidth: 3,
          hoverBorderWidth: 4,
          hoverBorderColor: 'white',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            padding: 20,
            usePointStyle: true,
            pointStyleWidth: 10,
            font: {
              size: 12,
            },
          },
        },
        tooltip: {
          backgroundColor: 'rgba(30, 41, 59, 0.9)',
          padding: 12,
          callbacks: {
            label: function (context) {
              const total = context.dataset.data.reduce((a, b) => a + b, 0)
              const percentage = ((context.parsed / total) * 100).toFixed(1)
              return context.label + ': ' + context.parsed + ' (' + percentage + '%)'
            },
          },
        },
      },
    },
  })
}

/**
 * Create skill distribution chart
 */
function createSkillDistributionChart(skills, frequencies) {
  const ctx = document.getElementById('skillDistributionChart')
  if (!ctx) return

  new Chart(ctx, {
    type: 'polarArea',
    data: {
      labels: skills.slice(0, 8),
      datasets: [
        {
          data: frequencies.slice(0, 8),
          backgroundColor: [
            'rgba(37, 99, 235, 0.7)',
            'rgba(56, 189, 248, 0.7)',
            'rgba(16, 185, 129, 0.7)',
            'rgba(245, 158, 11, 0.7)',
            'rgba(139, 92, 246, 0.7)',
            'rgba(236, 72, 153, 0.7)',
            'rgba(239, 68, 68, 0.7)',
            'rgba(168, 85, 247, 0.7)',
          ],
          borderColor: 'white',
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            padding: 15,
            usePointStyle: true,
            font: {
              size: 11,
            },
          },
        },
      },
      scales: {
        r: {
          ticks: {
            display: false,
          },
        },
      },
    },
  })
}

/**
 * Create match trend line chart
 */
function createMatchTrendChart(dates, avgScores) {
  const ctx = document.getElementById('matchTrendChart')
  if (!ctx) return

  new Chart(ctx, {
    type: 'line',
    data: {
      labels: dates,
      datasets: [
        {
          label: 'Average Match Score',
          data: avgScores,
          borderColor: 'rgba(37, 99, 235, 1)',
          backgroundColor: 'rgba(37, 99, 235, 0.1)',
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointBackgroundColor: 'white',
          pointBorderColor: 'rgba(37, 99, 235, 1)',
          pointBorderWidth: 2,
          pointRadius: 6,
          pointHoverRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          backgroundColor: 'rgba(30, 41, 59, 0.9)',
          padding: 12,
          callbacks: {
            label: function (context) {
              return 'Score: ' + context.parsed.y.toFixed(1) + '%'
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: false,
          min: Math.min(...avgScores) - 5,
          max: 100,
          ticks: {
            callback: function (value) {
              return value + '%'
            },
          },
          grid: {
            color: 'rgba(0, 0, 0, 0.05)',
          },
        },
        x: {
          grid: {
            display: false,
          },
        },
      },
    },
  })
}
