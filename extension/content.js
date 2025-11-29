// This Women Does Not Exist - Content Script
// Detects faces and generates unfiltered predictions

(function() {
  'use strict';

  const BACKEND_URL = 'http://localhost:8000/unfilter';
  let isProcessing = false;

  // Use browser's native FaceDetector API (Chrome/Edge)
  // Falls back to a simple heuristic if not available
  async function detectFace(imageElement) {
    try {
      // Check if browser supports native FaceDetector API
      if ('FaceDetector' in window) {
        const detector = new FaceDetector({
          fastMode: true,
          maxDetectedFaces: 1
        });
        
        try {
          const faces = await detector.detect(imageElement);
          return faces && faces.length > 0;
        } catch (err) {
          console.log('FaceDetector API error, using fallback:', err);
          // Fall through to fallback method
        }
      }
      
      // Fallback: Simple heuristic - check if image looks like it might contain a face
      // This is a basic check - for MVP, we'll be more permissive
      // In production, you'd want better detection
      const width = imageElement.naturalWidth || imageElement.width;
      const height = imageElement.naturalHeight || imageElement.height;
      
      // Basic checks: reasonable size, roughly portrait/square aspect ratio
      if (width < 100 || height < 100) {
        return false;
      }
      
      const aspectRatio = width / height;
      // Accept images that are roughly portrait or square (common for face photos)
      // This is a simple heuristic - for MVP we'll be permissive
      if (aspectRatio > 0.5 && aspectRatio < 2.0) {
        // For MVP, we'll show the button on most reasonable-sized images
        // The backend will do the actual face detection and gender check
        return true;
      }
      
      return false;
    } catch (error) {
      console.error('Face detection error:', error);
      return false;
    }
  }

  // Convert image to base64
  // Handles CORS by fetching the image through the extension
  async function imageToBase64(img) {
    try {
      // If image is already a data URL, return it
      if (img.src.startsWith('data:')) {
        return img.src;
      }

      // Fetch the image through the extension (bypasses CORS)
      const response = await fetch(img.src);
      if (!response.ok) {
        throw new Error(`Failed to fetch image: ${response.statusText}`);
      }

      const blob = await response.blob();
      
      // Convert blob to base64
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64String = reader.result;
          resolve(base64String);
        };
        reader.onerror = reject;
        reader.readAsDataURL(blob);
      });
    } catch (error) {
      console.error('Error converting image to base64:', error);
      // Fallback: try canvas method (may fail on CORS)
      try {
        const canvas = document.createElement('canvas');
        canvas.width = img.naturalWidth || img.width;
        canvas.height = img.naturalHeight || img.height;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0);
        return canvas.toDataURL('image/png');
      } catch (canvasError) {
        throw new Error(`Cannot convert image to base64: ${error.message}. CORS may be blocking access.`);
      }
    }
  }

  // Send image to backend
  async function sendToBackend(imageBase64) {
    try {
      const response = await fetch(BACKEND_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          image_base64: imageBase64
        })
      });

      if (!response.ok) {
        // Try to get error details from response
        let errorMessage = `Backend error: ${response.statusText}`;
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorData.message || errorMessage;
          console.error('Backend error details:', errorData);
        } catch (e) {
          const errorText = await response.text();
          console.error('Backend error response:', errorText);
          errorMessage = errorText || errorMessage;
        }
        throw new Error(errorMessage);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      console.error('Backend request error:', error);
      console.error('Error stack:', error.stack);
      throw error;
    }
  }

  // Create button
  function createRealityCheckButton(imgElement) {
    const button = document.createElement('button');
    button.className = 'reality-check-btn';
    button.innerHTML = '✨ This Women Does Not Exist';
    button.title = 'Generate unfiltered version';

    return button;
  }

  // Create before/after comparison slider
  function createComparisonSlider(originalImg, unfilteredImgBase64) {
    const container = document.createElement('div');
    container.className = 'reality-check-comparison';

    const wrapper = document.createElement('div');
    wrapper.className = 'comparison-wrapper';
    const imgWidth = originalImg.offsetWidth || originalImg.naturalWidth || originalImg.width || 500;
    const imgHeight = originalImg.offsetHeight || originalImg.naturalHeight || originalImg.height || 500;
    wrapper.style.width = imgWidth + 'px';
    wrapper.style.height = imgHeight + 'px';

    // Original image (background)
    const originalDiv = document.createElement('div');
    originalDiv.className = 'comparison-original';
    originalDiv.style.backgroundImage = `url(${originalImg.src})`;
    originalDiv.style.backgroundSize = 'cover';
    originalDiv.style.backgroundPosition = 'center';

    // Unfiltered image (overlay)
    const unfilteredDiv = document.createElement('div');
    unfilteredDiv.className = 'comparison-unfiltered';
    unfilteredDiv.style.backgroundImage = `url(data:image/png;base64,${unfilteredImgBase64})`;
    unfilteredDiv.style.backgroundSize = 'cover';
    unfilteredDiv.style.backgroundPosition = 'center';
    unfilteredDiv.style.width = '50%';

    // Slider handle
    const sliderHandle = document.createElement('div');
    sliderHandle.className = 'comparison-slider-handle';

    // Slider line
    const sliderLine = document.createElement('div');
    sliderLine.className = 'comparison-slider-line';

    // Make slider draggable
    let isDragging = false;

    const updateSlider = (clientX) => {
      const rect = wrapper.getBoundingClientRect();
      const x = Math.max(0, Math.min(clientX - rect.left, rect.width));
      const percentage = (x / rect.width) * 100;
      unfilteredDiv.style.width = percentage + '%';
      sliderHandle.style.left = percentage + '%';
      sliderLine.style.left = percentage + '%';
    };

    sliderHandle.addEventListener('mousedown', (e) => {
      isDragging = true;
      e.preventDefault();
    });

    document.addEventListener('mousemove', (e) => {
      if (isDragging) {
        updateSlider(e.clientX);
      }
    });

    document.addEventListener('mouseup', () => {
      isDragging = false;
    });

    // Touch support
    sliderHandle.addEventListener('touchstart', (e) => {
      isDragging = true;
      e.preventDefault();
    });

    document.addEventListener('touchmove', (e) => {
      if (isDragging && e.touches.length > 0) {
        updateSlider(e.touches[0].clientX);
      }
    });

    document.addEventListener('touchend', () => {
      isDragging = false;
    });

    // Assemble components
    wrapper.appendChild(originalDiv);
    wrapper.appendChild(unfilteredDiv);
    wrapper.appendChild(sliderLine);
    wrapper.appendChild(sliderHandle);

    container.appendChild(wrapper);

    return container;
  }

  // Process image
  async function processRealityCheck(imgElement, button) {
    if (isProcessing) return;
    isProcessing = true;

    try {
      // Show loading state
      button.innerHTML = '⏳ Scanning...';
      button.disabled = true;

      // Convert image to base64
      const imageBase64 = await imageToBase64(imgElement);

      // Send to backend
      const result = await sendToBackend(imageBase64);

      if (!result.success || !result.image_base64) {
        throw new Error(result.message || 'Failed to generate unfiltered image');
      }

      // Create comparison slider
      const comparisonSlider = createComparisonSlider(imgElement, result.image_base64);

      // Replace image with slider
      imgElement.style.display = 'none';
      imgElement.parentNode.insertBefore(comparisonSlider, imgElement);

      // Remove button
      button.remove();

    } catch (error) {
      console.error('Error:', error);
      console.error('Error message:', error.message);
      console.error('Error stack:', error.stack);
      
      // Show more detailed error message
      const errorMsg = error.message || 'Unknown error occurred';
      button.innerHTML = `❌ ${errorMsg.substring(0, 30)}...`;
      button.disabled = false;
      setTimeout(() => {
        button.innerHTML = '✨ This Women Does Not Exist';
        button.disabled = false;
      }, 5000);
    } finally {
      isProcessing = false;
    }
  }

  // Scan page for images and add buttons
  async function scanPage() {
    const images = document.querySelectorAll('img');
    
    for (const img of images) {
      // Skip if already processed or too small
      if (img.dataset.realityCheckProcessed || 
          img.naturalWidth < 100 || 
          img.naturalHeight < 100 ||
          img.complete === false) {
        continue;
      }

      // Wait for image to load
      if (!img.complete) {
        await new Promise((resolve) => {
          if (img.complete) {
            resolve();
            return;
          }
          img.onload = resolve;
          img.onerror = resolve;
          // Timeout after 5 seconds
          setTimeout(resolve, 5000);
        });
      }

      // Detect face
      const hasFace = await detectFace(img);
      
      if (hasFace) {
        img.dataset.realityCheckProcessed = 'true';
        
        // Create button
        const button = createRealityCheckButton(img);
        
        // Position button on image
        const imgContainer = img.parentElement;
        const position = img.getBoundingClientRect();
        
        imgContainer.style.position = imgContainer.style.position || 'relative';
        button.style.position = 'absolute';
        button.style.top = '10px';
        button.style.right = '10px';
        button.style.zIndex = '10000';

        // Add click handler
        button.addEventListener('click', () => {
          processRealityCheck(img, button);
        });

        imgContainer.appendChild(button);
      }
    }
  }

  // Initialize on page load
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      setTimeout(scanPage, 1000);
    });
  } else {
    setTimeout(scanPage, 1000);
  }

  // Re-scan when new images are added (for dynamic content)
  const observer = new MutationObserver(() => {
    scanPage();
  });

  observer.observe(document.body, {
    childList: true,
    subtree: true
  });

})();

