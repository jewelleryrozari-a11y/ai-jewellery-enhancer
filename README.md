# Premium Jewellery AI Enhancer

This is a complete AI system designed to automatically enhance uploaded jewellery images into high-quality, professional product shots. It preserves the original design while providing optional custom textual prompts for modifications.

## Features
- **Upload Image**: Drag-and-drop or click to upload a jewellery image.
- **Background Removal**: Uses `rembg` to strip away the original, potentially cluttered background.
- **AI Enhancement**: Employs Stable Diffusion img2img (`diffusers` library) to enhance the image to a professional studio photography level.
- **4 Variations**: Automatically processes the image as a batch to generate 4 variations.
- **Optional Prompt**: Provide custom styles (e.g., "marble background, golden reflection") which are passed to the AI alongside standard high-quality prompts.
- **Preserves Design**: The inference strength is carefully calibrated (`0.35`) to ensure the original geometry and design of the jewellery remain unaltered.
- **High-Quality UI**: Futuristic dark theme with glassmorphism and gold accents, designed as a sleek, premium experience.

## System Architecture
- **Backend**: FastAPI (Python) serving a single endpoint (`/api/enhance`).
- **AI Module**: PyTorch, Hugging Face Diffusers (`StableDiffusionImg2ImgPipeline`), OpenCV, `rembg`, Pillow.
- **Frontend**: Vanilla HTML/CSS/JS (Lightweight, No external dependencies).

## Installation

1. Make sure you have **Python 3.10+** installed.
2. (Optional but recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   > **Note**: For best results, install the appropriate version of `torch` with CUDA support to enable GPU acceleration, which drastically reduces inference times. See [PyTorch Installation](https://pytorch.org/get-started/locally/).

## Running the Application

1. Start the FastAPI backend server:
   ```bash
   python main.py
   ```
2. Open your web browser and go to:
   ```
   http://localhost:8000
   ```
3. The interface will load. Upload a photo, optionally provide a prompt, and click "Enhance Image".
4. The backend will output the final processed images into `static/outputs/` and display them seamlessly on the frontend.

## Note on Inference Speed
On the first run, the system will download the Stable Diffusion and rembg models (~4-5 GB total). Future runs will load models from the local cache. If no GPU is available, inference will run on the CPU (which may take several minutes per image). You can deploy this on cloud services like AWS EC2, Paperspace or Google Colab equipped with GPUs for real-time speeds.
