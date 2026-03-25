document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('imageInput');
    const form = document.getElementById('uploadForm');
    const uploadLabel = document.querySelector('.upload-label');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = document.getElementById('previewImg');
    const removeImgBtn = document.getElementById('removeImgBtn');
    
    const loadingSection = document.getElementById('loadingSection');
    const resultsSection = document.getElementById('resultsSection');
    const resultsGrid = document.getElementById('resultsGrid');
    const submitBtn = document.getElementById('submitBtn');

    // Handle file selection and preview
    fileInput.addEventListener('change', function(e) {
        if (this.files && this.files[0]) {
            const reader = new FileReader();
            
            reader.onload = function(e) {
                previewImg.src = e.target.result;
                uploadLabel.style.display = 'none';
                imagePreview.style.display = 'block';
            }
            
            reader.readAsDataURL(this.files[0]);
        }
    });

    removeImgBtn.addEventListener('click', () => {
        fileInput.value = '';
        uploadLabel.style.display = 'flex';
        imagePreview.style.display = 'none';
        previewImg.src = '';
    });

    // Handle form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const file = fileInput.files[0];
        if (!file) {
            alert('Please select an image first.');
            return;
        }

        const formData = new FormData();
        formData.append('image', file);
        formData.append('prompt', document.getElementById('promptInput').value || '');

        // UI updates
        form.closest('.upload-section').style.display = 'none';
        loadingSection.style.display = 'block';
        resultsSection.style.display = 'none';

        try {
            const response = await fetch('/api/enhance', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success && data.results) {
                renderResults(data.results);
                resultsSection.style.display = 'block';
            } else {
                alert('Error generating images: ' + (data.error || 'Unknown error. Make sure the backend model loaded correctly.'));
                form.closest('.upload-section').style.display = 'block';
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred during processing. Is the backend running?');
            form.closest('.upload-section').style.display = 'block';
        } finally {
            loadingSection.style.display = 'none';
        }
    });

    function renderResults(imageUrls) {
        resultsGrid.innerHTML = '';
        
        imageUrls.forEach((url, index) => {
            const card = document.createElement('div');
            card.className = 'result-card';
            
            card.innerHTML = `
                <img src="${url}" alt="Enhanced Variation ${index + 1}">
                <div class="actions">
                    <a href="${url}" download="enhanced_jewellery_${index + 1}.png" class="btn secondary fluid" style="display: block; text-decoration: none; margin-bottom: 0;">Download High-Res</a>
                </div>
            `;
            
            resultsGrid.appendChild(card);
        });
        
        // Add a "Start Over" button at the end
        const restartDiv = document.createElement('div');
        restartDiv.style.gridColumn = "1 / -1";
        restartDiv.style.textAlign = "center";
        restartDiv.style.marginTop = "2rem";
        restartDiv.innerHTML = `<button type="button" id="startOverBtn" class="btn primary">Enhance Another Image ✨</button>`;
        resultsGrid.appendChild(restartDiv);

        document.getElementById('startOverBtn').addEventListener('click', () => {
            resultsSection.style.display = 'none';
            form.closest('.upload-section').style.display = 'block';
            removeImgBtn.click();
            document.getElementById('promptInput').value = '';
            
            // Scroll to top smoothly
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
});
