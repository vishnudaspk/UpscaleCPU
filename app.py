import streamlit as st
import requests
from PIL import Image
import io
import time
from pathlib import Path
import zipfile
from datetime import datetime

# Page config
st.set_page_config(
    page_title="CPU Image Upscaler Pro",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        font-size: 1.1rem;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
    }
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        margin: 0;
    }
    </style>
""", unsafe_allow_html=True)

# API endpoint
API_URL = "http://localhost:8000"

# Initialize session state
if 'processed_images' not in st.session_state:
    st.session_state.processed_images = []
if 'processing_time' not in st.session_state:
    st.session_state.processing_time = 0
if 'total_processed' not in st.session_state:
    st.session_state.total_processed = 0

def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def upscale_image(image_bytes, scale, method, denoise, sharpen, enhance, output_format):
    """Send image to API for upscaling"""
    files = {"file": ("image.png", image_bytes, "image/png")}
    data = {
        "scale": scale,
        "method": method,
        "denoise": denoise,
        "sharpen": sharpen,
        "enhance": enhance,
        "format": output_format
    }
    
    response = requests.post(f"{API_URL}/upscale", files=files, data=data)
    
    if response.status_code == 200:
        return response.content
    else:
        raise Exception(f"API Error: {response.text}")

def main():
    # Header
    st.title("🖼️ CPU Image Upscaler Pro")
    st.markdown("**Powered by i9-13900H** | Multi-threaded CPU processing with advanced algorithms")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Status
        api_status = check_api_health()
        if api_status:
            st.success("✅ API Connected")
        else:
            st.error("❌ API Offline - Start backend first!")
            st.code("uvicorn main:app --reload", language="bash")
            return
        
        st.markdown("---")
        
        # Upscaling settings
        st.subheader("🎯 Upscaling Settings")
        
        scale_factor = st.select_slider(
            "Scale Factor",
            options=[2, 3, 4],
            value=2,
            help="Higher scales require more processing time"
        )
        
        method = st.selectbox(
            "Algorithm",
            ["lanczos", "cubic", "edsr", "fsrcnn"],
            help="""
            - Lanczos: High-quality, fast
            - Cubic: Balanced quality/speed
            - EDSR: AI-based, best quality (requires model)
            - FSRCNN: AI-based, faster (requires model)
            """
        )
        
        st.markdown("---")
        st.subheader("✨ Post-Processing")
        
        denoise_strength = st.slider(
            "Denoise Strength",
            0, 30, 0,
            help="Reduce noise in the upscaled image"
        )
        
        apply_sharpen = st.checkbox(
            "Apply Sharpening",
            value=False,
            help="Enhance edges and details"
        )
        
        apply_enhance = st.checkbox(
            "Detail Enhancement",
            value=False,
            help="Boost fine details using CV algorithms"
        )
        
        st.markdown("---")
        st.subheader("💾 Output Settings")
        
        output_format = st.radio(
            "Output Format",
            ["PNG", "JPG"],
            help="PNG: Lossless | JPG: Smaller file size"
        )
        
        st.markdown("---")
        
        # Statistics
        st.subheader("📊 Session Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Processed", st.session_state.total_processed)
        with col2:
            st.metric("Last Time", f"{st.session_state.processing_time:.2f}s")
    
    # Main content
    tab1, tab2, tab3 = st.tabs(["📤 Single Image", "📁 Batch Processing", "ℹ️ About"])
    
    with tab1:
        st.header("Single Image Upscaling")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📥 Upload Image")
            uploaded_file = st.file_uploader(
                "Choose an image",
                type=["png", "jpg", "jpeg", "bmp", "webp"],
                help="Supported formats: PNG, JPG, JPEG, BMP, WebP"
            )
            
            if uploaded_file:
                image = Image.open(uploaded_file)
                # st.image(image, caption="Original Image", use_container_width=True)
                st.image(image, caption="Original Image", use_column_width=True)

                
                # Display image info
                st.info(f"**Size:** {image.size[0]} x {image.size[1]} px\n\n**Format:** {image.format}")
        
        with col2:
            st.subheader("✨ Upscaled Result")
            
            if uploaded_file:
                if st.button("🚀 Upscale Image", type="primary"):
                    with st.spinner("Processing... This may take a moment"):
                        try:
                            start_time = time.time()
                            
                            # Convert to bytes
                            img_byte_arr = io.BytesIO()
                            image.save(img_byte_arr, format='PNG')
                            img_byte_arr = img_byte_arr.getvalue()
                            
                            # Upscale
                            result_bytes = upscale_image(
                                img_byte_arr,
                                scale_factor,
                                method,
                                denoise_strength,
                                apply_sharpen,
                                apply_enhance,
                                output_format.lower()
                            )
                            
                            end_time = time.time()
                            processing_time = end_time - start_time
                            
                            # Update session state
                            st.session_state.processing_time = processing_time
                            st.session_state.total_processed += 1
                            
                            # Display result
                            result_image = Image.open(io.BytesIO(result_bytes))
                            # st.image(result_image, caption="Upscaled Image", use_container_width=True)
                            st.image(result_image, caption="Upscaled Image", use_column_width=True)

                            
                            # Show stats
                            st.success(f"✅ Processed in {processing_time:.2f} seconds!")
                            st.info(f"**New Size:** {result_image.size[0]} x {result_image.size[1]} px\n\n**Scale:** {scale_factor}x")
                            
                            # Download button
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            filename = f"upscaled_{scale_factor}x_{timestamp}.{output_format.lower()}"
                            
                            st.download_button(
                                label="⬇️ Download Upscaled Image",
                                data=result_bytes,
                                file_name=filename,
                                mime=f"image/{output_format.lower()}",
                                use_container_width=True
                            )
                            
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
    
    with tab2:
        st.header("Batch Image Processing")
        st.info("💡 Upload multiple images for batch processing with the same settings")
        
        uploaded_files = st.file_uploader(
            "Choose images",
            type=["png", "jpg", "jpeg", "bmp", "webp"],
            accept_multiple_files=True,
            help="Select multiple images to process"
        )
        
        if uploaded_files:
            st.write(f"📁 {len(uploaded_files)} images selected")
            
            # Preview grid
            cols = st.columns(4)
            for idx, file in enumerate(uploaded_files[:8]):  # Show first 8
                with cols[idx % 4]:
                    img = Image.open(file)
                    # st.image(img, caption=file.name, use_container_width=True)
                    st.image(img, caption=file.name, use_column_width=True)

            
            if len(uploaded_files) > 8:
                st.info(f"+ {len(uploaded_files) - 8} more images...")
            
            if st.button("🚀 Process All Images", type="primary"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                processed_files = []
                
                for idx, file in enumerate(uploaded_files):
                    status_text.text(f"Processing {idx + 1}/{len(uploaded_files)}: {file.name}")
                    
                    try:
                        image = Image.open(file)
                        img_byte_arr = io.BytesIO()
                        image.save(img_byte_arr, format='PNG')
                        img_byte_arr = img_byte_arr.getvalue()
                        
                        result_bytes = upscale_image(
                            img_byte_arr,
                            scale_factor,
                            method,
                            denoise_strength,
                            apply_sharpen,
                            apply_enhance,
                            output_format.lower()
                        )
                        
                        processed_files.append((file.name, result_bytes))
                        
                    except Exception as e:
                        st.warning(f"Failed to process {file.name}: {str(e)}")
                    
                    progress_bar.progress((idx + 1) / len(uploaded_files))
                
                st.session_state.total_processed += len(processed_files)
                status_text.text("✅ Batch processing complete!")
                
                # Create zip file
                if processed_files:
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                        for filename, content in processed_files:
                            name_without_ext = Path(filename).stem
                            new_name = f"{name_without_ext}_upscaled_{scale_factor}x.{output_format.lower()}"
                            zip_file.writestr(new_name, content)
                    
                    zip_buffer.seek(0)
                    
                    st.download_button(
                        label=f"⬇️ Download All ({len(processed_files)} images)",
                        data=zip_buffer.getvalue(),
                        file_name=f"upscaled_batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
                        mime="application/zip",
                        use_container_width=True
                    )
    
    with tab3:
        st.header("About CPU Image Upscaler Pro")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🚀 Features")
            st.markdown("""
            - **Multiple Algorithms**: Lanczos, Cubic, EDSR, FSRCNN
            - **CPU Optimized**: Multi-threaded processing
            - **Post-Processing**: Denoise, sharpen, enhance
            - **Batch Processing**: Handle multiple images
            - **Format Support**: PNG, JPG, BMP, WebP
            - **Scalable**: 2x, 3x, 4x upscaling
            """)
        
        with col2:
            st.subheader("💻 System Requirements")
            st.markdown("""
            - **CPU**: Multi-core processor (i9-13900H or similar)
            - **RAM**: 8GB+ recommended
            - **Python**: 3.8+
            - **Dependencies**: OpenCV, FastAPI, Streamlit
            """)
        
        st.markdown("---")
        
        st.subheader("📖 Algorithm Comparison")
        
        comparison_data = {
            "Algorithm": ["Lanczos", "Cubic", "EDSR", "FSRCNN"],
            "Quality": ["⭐⭐⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐⭐⭐"],
            "Speed": ["⚡⚡⚡⚡", "⚡⚡⚡⚡⚡", "⚡⚡", "⚡⚡⚡"],
            "Best For": [
                "General purpose, high quality",
                "Fast processing, decent quality",
                "Maximum quality, AI-enhanced",
                "Balanced AI quality and speed"
            ]
        }
        
        st.table(comparison_data)
        
        st.markdown("---")
        
        st.subheader("🛠️ Setup Instructions")
        
        with st.expander("1. Install Dependencies"):
            st.code("""
pip install fastapi uvicorn streamlit opencv-python opencv-contrib-python pillow requests
            """, language="bash")
        
        with st.expander("2. Start Backend"):
            st.code("""
uvicorn main:app --reload --host 0.0.0.0 --port 8000
            """, language="bash")
        
        with st.expander("3. Start Frontend"):
            st.code("""
streamlit run app.py
            """, language="bash")
        
        with st.expander("4. Optional: Download AI Models"):
            st.markdown("""
            For EDSR and FSRCNN algorithms, download pre-trained models:
            
            - [EDSR_x2.pb](https://github.com/Saafke/EDSR_Tensorflow/tree/master/models)
            - [EDSR_x3.pb](https://github.com/Saafke/EDSR_Tensorflow/tree/master/models)
            - [EDSR_x4.pb](https://github.com/Saafke/EDSR_Tensorflow/tree/master/models)
            - [FSRCNN_x2.pb](https://github.com/Saafke/FSRCNN_Tensorflow/tree/master/models)
            - [FSRCNN_x3.pb](https://github.com/Saafke/FSRCNN_Tensorflow/tree/master/models)
            - [FSRCNN_x4.pb](https://github.com/Saafke/FSRCNN_Tensorflow/tree/master/models)
            
            Place them in a `models/` directory in your project root.
            """)

if __name__ == "__main__":
    main()