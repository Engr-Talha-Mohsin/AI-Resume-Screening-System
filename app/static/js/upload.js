// app/static/js/upload.js
/**
 * Upload JavaScript - Handles resume upload functionality
 */

document.addEventListener('DOMContentLoaded', function () {
  const uploadArea = document.getElementById('uploadArea')
  const fileInput = document.getElementById('resume_file')
  const fileInfo = document.getElementById('fileInfo')
  const fileName = document.getElementById('fileName')
  const fileSize = document.getElementById('fileSize')
  const removeFile = document.getElementById('removeFile')
  const submitBtn = document.getElementById('submitBtn')

  if (!uploadArea || !fileInput) return

  // Click to upload
  uploadArea.addEventListener('click', function () {
    fileInput.click()
  })

  // File selected
  fileInput.addEventListener('change', function () {
    if (this.files.length > 0) {
      handleFileSelect(this.files[0])
    }
  })

  // Drag and drop
  uploadArea.addEventListener('dragover', function (e) {
    e.preventDefault()
    this.classList.add('dragover')
  })

  uploadArea.addEventListener('dragleave', function (e) {
    e.preventDefault()
    this.classList.remove('dragover')
  })

  uploadArea.addEventListener('drop', function (e) {
    e.preventDefault()
    this.classList.remove('dragover')

    const files = e.dataTransfer.files
    if (files.length > 0) {
      fileInput.files = files
      handleFileSelect(files[0])
    }
  })

  // Remove file
  if (removeFile) {
    removeFile.addEventListener('click', function () {
      fileInput.value = ''
      fileInfo.classList.add('d-none')
      submitBtn.disabled = true
    })
  }

  /**
   * Handle file selection
   */
  function handleFileSelect(file) {
    // Validate file type
    const allowedTypes = ['pdf', 'docx', 'doc', 'txt']
    const extension = file.name.split('.').pop().toLowerCase()

    if (!allowedTypes.includes(extension)) {
      alert('Invalid file type. Please upload PDF, DOCX, DOC, or TXT files.')
      fileInput.value = ''
      return
    }

    // Validate file size (16MB)
    if (file.size > 16 * 1024 * 1024) {
      alert('File size exceeds 16MB limit.')
      fileInput.value = ''
      return
    }

    // Display file info
    fileName.textContent = file.name
    fileSize.textContent = formatFileSize(file.size)
    fileInfo.classList.remove('d-none')
    submitBtn.disabled = false
  }

  /**
   * Format file size
   */
  function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }
})
