# UpscaleCPU 🚀

**UpscaleCPU** is a high-performance image and video upscaler optimized to run efficiently on modern CPUs, designed to enhance low-resolution media using AI-based super-resolution techniques.

---

## 📌 Overview

With the increasing need for high-quality media, CPU-based upscaling offers a cost-effective and accessible solution without requiring dedicated GPUs. This project leverages advanced AI models to upscale images and videos, making it suitable for workstations powered by high-performance CPUs like the **Intel i9-13900H**, which provides exceptional multi-core processing power for CPU-intensive tasks.

---

## ⚙️ Tech Stack

* **Language & Frameworks:**

  * Python 3.10+
  * [FastAPI](https://fastapi.tiangolo.com/) – Backend API for upscaling service
  * [Streamlit](https://streamlit.io/) – Interactive frontend for real-time image/video upscaling

* **AI & Algorithms:**

  * Super-Resolution Models (CPU-optimized)
  * OpenCV – Image/video preprocessing
  * NumPy – Efficient numerical operations

* **Additional Packages:**

  * python-multipart – For form data handling
  * Uvicorn – ASGI server
  * Pillow – Image processing

---

## 💻 Why CPU Upscaling?

* Eliminates the need for expensive GPU hardware
* Leverages modern multi-core CPUs like **i9-13900H** for fast inference
* Ideal for personal workstations and lightweight deployment
* Supports both images and videos with high fidelity

---

## 📺 Demo / Testing Media

| Description           | Preview                                |
| --------------------- | -------------------------------------- |
| Test Image            | ![Test Image](images/test_image.jpeg)  |
| Screen Recording      | [testing.mp4](images/testing.mp4)      |
| Frontend Screenshot 1 | ![Screenshot1](images/Screenshot1.png) |
| Frontend Screenshot 2 | ![Screenshot2](images/Screenshot2.png) |

---

## 🚀 Getting Started

1. **Clone the repo:**

```bash
git clone https://github.com/vishnudaspk/UpscaleCPU.git
cd UpscaleCPU
```

2. **Set up virtual environment:**

```bash
python -m venv cpuup
.\cpuup\Scripts\activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Run the backend (FastAPI):**

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. **Run the frontend (Streamlit):**

```bash
streamlit run app.py
```

6. **Open your browser at** `http://localhost:8501`

---

## 🔧 Future Improvements

* Add GPU acceleration support
* Batch processing for large video files
* Additional pre-trained models for specialized upscaling

---

## 📄 License

This project is licensed under the MIT License.
