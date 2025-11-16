from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from PIL import Image
import io
from typing import Optional
import threading
from concurrent.futures import ThreadPoolExecutor
import os

app = FastAPI(title="CPU Image Upscaler API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Thread pool for parallel processing
executor = ThreadPoolExecutor(max_workers=os.cpu_count())

class ImageUpscaler:
    def __init__(self):
        # Load ESRGAN model
        self.esrgan_model = None
        try:
            self.esrgan_model = cv2.dnn_superres.DnnSuperResImpl_create()
            # You'll need to download ESRGAN_x4.pb model
            # self.esrgan_model.readModel("models/ESRGAN_x4.pb")
            # self.esrgan_model.setModel("esrgan", 4)
        except:
            pass
    
    def upscale_lanczos(self, image: np.ndarray, scale: int) -> np.ndarray:
        """High-quality Lanczos resampling"""
        h, w = image.shape[:2]
        return cv2.resize(image, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4)
    
    def upscale_cubic(self, image: np.ndarray, scale: int) -> np.ndarray:
        """Bicubic interpolation"""
        h, w = image.shape[:2]
        return cv2.resize(image, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)
    
    def upscale_edsr(self, image: np.ndarray, scale: int) -> np.ndarray:
        """EDSR (Enhanced Deep Super-Resolution)"""
        try:
            sr = cv2.dnn_superres.DnnSuperResImpl_create()
            model_path = f"models/EDSR_x{scale}.pb"
            if os.path.exists(model_path):
                sr.readModel(model_path)
                sr.setModel("edsr", scale)
                return sr.upsample(image)
            else:
                return self.upscale_lanczos(image, scale)
        except:
            return self.upscale_lanczos(image, scale)
    
    def upscale_fsrcnn(self, image: np.ndarray, scale: int) -> np.ndarray:
        """FSRCNN (Fast Super-Resolution CNN)"""
        try:
            sr = cv2.dnn_superres.DnnSuperResImpl_create()
            model_path = f"models/FSRCNN_x{scale}.pb"
            if os.path.exists(model_path):
                sr.readModel(model_path)
                sr.setModel("fsrcnn", scale)
                return sr.upsample(image)
            else:
                return self.upscale_cubic(image, scale)
        except:
            return self.upscale_cubic(image, scale)
    
    def unsharp_mask(self, image: np.ndarray, amount: float = 1.5) -> np.ndarray:
        """Apply unsharp masking for enhanced sharpness"""
        blurred = cv2.GaussianBlur(image, (0, 0), 3)
        sharpened = cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)
        return sharpened
    
    def denoise(self, image: np.ndarray, strength: int = 10) -> np.ndarray:
        """Non-local means denoising"""
        return cv2.fastNlMeansDenoisingColored(image, None, strength, strength, 7, 21)
    
    def enhance_details(self, image: np.ndarray) -> np.ndarray:
        """Enhance fine details using detail enhancement filter"""
        return cv2.detailEnhance(image, sigma_s=10, sigma_r=0.15)
    
    def process_parallel(self, image: np.ndarray, scale: int, method: str, 
                        denoise_strength: int, sharpen: bool, enhance: bool) -> np.ndarray:
        """Process image with parallel operations where possible"""
        
        # Upscale
        if method == "lanczos":
            result = self.upscale_lanczos(image, scale)
        elif method == "cubic":
            result = self.upscale_cubic(image, scale)
        elif method == "edsr":
            result = self.upscale_edsr(image, scale)
        elif method == "fsrcnn":
            result = self.upscale_fsrcnn(image, scale)
        else:
            result = self.upscale_lanczos(image, scale)
        
        # Post-processing pipeline
        if denoise_strength > 0:
            result = self.denoise(result, denoise_strength)
        
        if enhance:
            result = self.enhance_details(result)
        
        if sharpen:
            result = self.unsharp_mask(result)
        
        return result

upscaler = ImageUpscaler()

@app.get("/")
async def root():
    return {
        "message": "CPU Image Upscaler API",
        "methods": ["lanczos", "cubic", "edsr", "fsrcnn"],
        "scales": [2, 3, 4]
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/upscale")
async def upscale_image(
    file: UploadFile = File(...),
    scale: int = Form(2),
    method: str = Form("lanczos"),
    denoise: int = Form(0),
    sharpen: bool = Form(False),
    enhance: bool = Form(False),
    format: str = Form("png")
):
    """
    Upscale an image
    - scale: 2, 3, or 4
    - method: lanczos, cubic, edsr, fsrcnn
    - denoise: 0-30 (noise reduction strength)
    - sharpen: apply unsharp mask
    - enhance: enhance fine details
    - format: png or jpg
    """
    
    if scale not in [2, 3, 4]:
        raise HTTPException(status_code=400, detail="Scale must be 2, 3, or 4")
    
    if method not in ["lanczos", "cubic", "edsr", "fsrcnn"]:
        raise HTTPException(status_code=400, detail="Invalid method")
    
    try:
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Process image
        result = upscaler.process_parallel(
            image, scale, method, denoise, sharpen, enhance
        )
        
        # Convert back to bytes
        if format.lower() == "jpg" or format.lower() == "jpeg":
            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 95]
            _, buffer = cv2.imencode('.jpg', result, encode_param)
            media_type = "image/jpeg"
        else:
            encode_param = [int(cv2.IMWRITE_PNG_COMPRESSION), 6]
            _, buffer = cv2.imencode('.png', result, encode_param)
            media_type = "image/png"
        
        return StreamingResponse(
            io.BytesIO(buffer.tobytes()),
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename=upscaled.{format}"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch-upscale")
async def batch_upscale(
    files: list[UploadFile] = File(...),
    scale: int = Form(2),
    method: str = Form("lanczos"),
    denoise: int = Form(0),
    sharpen: bool = Form(False),
    enhance: bool = Form(False)
):
    """Batch upscale multiple images"""
    results = []
    
    for file in files:
        try:
            contents = await file.read()
            nparr = np.frombuffer(contents, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is not None:
                result = upscaler.process_parallel(
                    image, scale, method, denoise, sharpen, enhance
                )
                results.append({
                    "filename": file.filename,
                    "status": "success",
                    "original_size": image.shape[:2],
                    "new_size": result.shape[:2]
                })
            else:
                results.append({
                    "filename": file.filename,
                    "status": "failed",
                    "error": "Invalid image"
                })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "status": "failed",
                "error": str(e)
            })
    
    return {"results": results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)