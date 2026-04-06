"""
🚀 COMPLETE AI VIDEO GENERATION BACKEND - SINGLE FILE
Flask + SQLite + JWT + File Upload + AI Pipeline Stubs
Ready for your Lovable frontend!
"""

from operator import or_
import sys

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
#import hashlib
from datetime import datetime
import time
#import mimetypes
import subprocess
import glob
import shutil
import requests
import threading



# ========================================
# CONFIG
# ========================================
app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "database.db")
app.config.update({
    'SECRET_KEY': 'your-super-secret-key-change-in-prod',
    'JWT_SECRET_KEY': 'jwt-super-secret-key-change-in-prod',
    'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
    'SQLALCHEMY_TRACK_MODIFICATIONS': False,
    'UPLOAD_FOLDER': 'uploads',
    'OUTPUT_FOLDER': 'outputs',
    'MAX_CONTENT_LENGTH': 500 * 1024 * 1024,  # 500MB
    'JWT_ACCESS_TOKEN_EXPIRES': 24 * 60 * 60  # 24 hours
})

app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    "pool_pre_ping": True,
    "pool_recycle": 280
}

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app)

# Create directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# ========================================
# DATABASE MODELS
# ========================================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    videos = db.relationship('VideoGeneration', backref='user', lazy=True)

class VideoGeneration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    input_type = db.Column(db.String(20), nullable=False)  # 'text', 'audio'
    input_file = db.Column(db.String(200))
    model_used = db.Column(db.String(20), nullable=False)
    emotion = db.Column(db.String(20), default='neutral')
    voice = db.Column(db.String(50), default='af_alloy')
    use_animegan = db.Column(db.Boolean, default=False)
    use_gfpgan = db.Column(db.Boolean, default=False)
    use_pix2pix = db.Column(db.Boolean, default=False)
    output_path = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='pending', index=True)  # pending, processing, completed, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    progress = db.Column(db.Integer, default=0)  # 0–100
    error_message = db.Column(db.String(500))
    

# ========================================
# AI MODEL STUBS (Replace with real implementations)
# ========================================
KOKORO_VOICES = [
    # 👩 Female Voices
    {'id': 'af_alloy', 'name': 'Alloy', 'gender': 'female', 'accent': 'US', 'preview': 'Balanced & natural'},
    {'id': 'af_aoede', 'name': 'Aoede', 'gender': 'female', 'accent': 'US', 'preview': 'Soft & melodic'},
    {'id': 'af_bella', 'name': 'Bella', 'gender': 'female', 'accent': 'US', 'preview': 'Warm & gentle'},
    {'id': 'af_heart', 'name': 'Heart', 'gender': 'female', 'accent': 'US', 'preview': 'Friendly & expressive'},
    {'id': 'af_jessica', 'name': 'Jessica', 'gender': 'female', 'accent': 'US', 'preview': 'Clear & professional'},
    {'id': 'af_kore', 'name': 'Kore', 'gender': 'female', 'accent': 'US', 'preview': 'Calm & neutral'},
    {'id': 'af_nicole', 'name': 'Nicole', 'gender': 'female', 'accent': 'US', 'preview': 'Smooth & soft'},
    {'id': 'af_nova', 'name': 'Nova', 'gender': 'female', 'accent': 'US', 'preview': 'Bright & energetic'},
    {'id': 'af_river', 'name': 'River', 'gender': 'female', 'accent': 'US', 'preview': 'Cool & modern'},
    {'id': 'af_sarah', 'name': 'Sarah', 'gender': 'female', 'accent': 'US', 'preview': 'Conversational'},
    {'id': 'af_sky', 'name': 'Sky', 'gender': 'female', 'accent': 'US', 'preview': 'Light & airy'},

    # 👨 Male Voices
    {'id': 'am_adam', 'name': 'Adam', 'gender': 'male', 'accent': 'US', 'preview': 'Natural & clear'},
    {'id': 'am_echo', 'name': 'Echo', 'gender': 'male', 'accent': 'US', 'preview': 'Deep & calm'},
    {'id': 'am_eric', 'name': 'Eric', 'gender': 'male', 'accent': 'US', 'preview': 'Friendly & casual'},
    {'id': 'am_fenrir', 'name': 'Fenrir', 'gender': 'male', 'accent': 'US', 'preview': 'Strong & bold'},
    {'id': 'am_liam', 'name': 'Liam', 'gender': 'male', 'accent': 'US', 'preview': 'Young & energetic'},
    {'id': 'am_michael', 'name': 'Michael', 'gender': 'male', 'accent': 'US', 'preview': 'Deep & confident'},
    {'id': 'am_onyx', 'name': 'Onyx', 'gender': 'male', 'accent': 'US', 'preview': 'Authoritative'},
    {'id': 'am_puck', 'name': 'Puck', 'gender': 'male', 'accent': 'US', 'preview': 'Playful & unique'}
]

def kokoro_generate_tts(text, voice_id, emotion):
    """🎤 REAL Kokoro TTS via API"""

    try:
        response = requests.post(
            "http://localhost:8001/tts",  # 👈 your Kokoro server
            json={
                "text": text,
                "voice": voice_id,
                "emotion": emotion
            },
            timeout=120
        )

        if response.status_code != 200:
            raise Exception(f"Kokoro API error: {response.text}")

        data = response.json()

        if not data.get("success"):
            raise Exception("Kokoro failed")

        filename = data["file"]

        # 👇 IMPORTANT: fetch file from Kokoro server
        file_url = f"http://localhost:8001/files/{filename}"

        output_path = os.path.join(
            app.config['OUTPUT_FOLDER'],
            f"{uuid.uuid4().hex[:8]}_{filename}"
        )

        # Download audio
        audio_response = requests.get(file_url)

        with open(output_path, "wb") as f:
            f.write(audio_response.content)

        print(f"✅ Kokoro TTS saved: {output_path}")

        return output_path

    except Exception as e:
        print("❌ Kokoro TTS failed:", str(e))
        raise

def sadtalker_run(image_path, audio_path):
    print("🎭 [SadTalker] Running real model...")

    # Path to SadTalker folder
    SADTALKER_DIR = r"E:\cloude\sad-talker\SadTalker"

    # Unique output folder for this run
    run_id = uuid.uuid4().hex[:8]
    result_dir = os.path.join(SADTALKER_DIR, "results", f"run_{run_id}")

    os.makedirs(result_dir, exist_ok=True)

    # Build command
    command = [
        sys.executable, "inference.py",
        "--driven_audio", audio_path,
        "--source_image", image_path,
        "--result_dir", result_dir,
        "--cpu"   # remove if GPU available
    ]

    try:
        subprocess.run(command, cwd=SADTALKER_DIR, check=True)

        # Get generated video (SadTalker creates random filename)
        videos = glob.glob(os.path.join(result_dir, "*.mp4"))

        if not videos:
            raise Exception("No video generated by SadTalker")

        generated_video = videos[0]

        # Move output to your backend OUTPUT_FOLDER
        final_output = os.path.join(
            app.config['OUTPUT_FOLDER'],
            f"sadtalker_{run_id}.mp4"
        )

        shutil.copy(generated_video, final_output)

        print(f"✅ SadTalker output: {final_output}")
        return final_output

    except subprocess.CalledProcessError as e:
        print(f"❌ SadTalker failed: {e}")
        raise

def wav2lip_run(video_path, audio_path):
    print("👄 [Wav2Lip] Running real model...")

    WAV2LIP_DIR = r"E:\cloude\avatar2\video-sync"
    CHECKPOINT_PATH = r"E:\cloude\avatar2\Wav2Lip\checkpoints\wav2lip_gan.pth"

    run_id = uuid.uuid4().hex[:8]

    # ✅ Convert to ABSOLUTE paths (CRITICAL FIX)
    video_path = os.path.abspath(video_path)
    audio_path = os.path.abspath(audio_path)
    video_path = fix_webcam_video(video_path)

    print("🎥 Face video:", video_path)
    print("🔊 Audio:", audio_path)

    final_output = os.path.join(
        app.config['OUTPUT_FOLDER'],
        f"wav2lip_{run_id}.mp4"
    )
    # ✅ Step 3.1: Create clean output folder
    output_dir = os.path.join(WAV2LIP_DIR, "outputs")

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    os.makedirs(output_dir, exist_ok=True)

    # ✅ Step 3.2: Define exact output file
    wav2lip_output = os.path.join(output_dir, f"result_{run_id}.mp4")

    command = [
        sys.executable, "inference.py",
        "--checkpoint_path", CHECKPOINT_PATH,
        "--face", video_path,
        "--audio", audio_path,
        "--outfile", wav2lip_output,
        "--nosmooth",
        "--resize_factor", "2"
    ]

    try:
        subprocess.run(command, cwd=WAV2LIP_DIR, check=True)

        # Find latest output
        if not os.path.exists(wav2lip_output):
            raise Exception("Wav2Lip output not found")

        shutil.copy(wav2lip_output, final_output)


        print(f"✅ Wav2Lip output: {final_output}")
        return final_output

    except subprocess.CalledProcessError as e:
        print(f"❌ Wav2Lip failed: {e}")
        raise

def liveportrait_run(image_path, audio_path, emotion, user_driving_video=None):
    print("✨ [LivePortrait] Running real model...")

    LIVEPORTRAIT_DIR = r"E:\cloude\livePortrait-Copy\LivePortrait"
    run_id = uuid.uuid4().hex[:8]

    image_path = os.path.abspath(image_path)
    # -----------------------------
    # 1️⃣ Emotion → Driving Video Map
    # -----------------------------
    EMOTION_DRIVING_MAP = {
        "happy": r"E:\cloude\livePortrait-Copy\LivePortrait\assets\my_inputs\happy_driving_video.mp4",
        "sad": r"E:\cloude\livePortrait-Copy\LivePortrait\assets\my_inputs\sad_driving_video.mp4",
        "angry": r"E:\cloude\livePortrait-Copy\LivePortrait\assets\my_inputs\angry_driving_video.mp4",
        "neutral": r"E:\cloude\livePortrait-Copy\LivePortrait\assets\my_inputs\neutral_driving_video.mp4",
        "worried": r"E:\cloude\livePortrait-Copy\LivePortrait\assets\my_inputs\worried_driving_video.mp4"
    }

    # -----------------------------
    # 2️⃣ Choose driving video
    # -----------------------------
    if user_driving_video:
        # ✅ Already full path (fixed video)
        driving_video_path = user_driving_video
        print("🎬 Using FIXED USER driving video")
    else:
        driving_video_path = EMOTION_DRIVING_MAP.get(
            emotion,
            EMOTION_DRIVING_MAP["neutral"]
        )
        print(f"🎭 Using PREDEFINED driving video for emotion: {emotion}")
    driving_video_path = os.path.abspath(driving_video_path)
    if not os.path.exists(driving_video_path):
        raise Exception(f"Driving video not found: {driving_video_path}")

    # -----------------------------
    # 3️⃣ Output folder
    # -----------------------------
    result_dir = os.path.join(LIVEPORTRAIT_DIR, "results", f"run_{run_id}")
    os.makedirs(result_dir, exist_ok=True)

    # -----------------------------
    # 4️⃣ Run LivePortrait
    # -----------------------------
    command = [
        r"E:\cloude\livePortrait-Copy\.venv\Scripts\python.exe",
          "inference.py",
        "-s", image_path,
        "-d", driving_video_path,
        "--output_dir", result_dir,
        "--flag-force-cpu"
    ]

    try:
        subprocess.run(command, cwd=LIVEPORTRAIT_DIR, check=True)

        # -----------------------------
        # 5️⃣ Get generated video
        # -----------------------------
        videos = glob.glob(os.path.join(result_dir, "*.mp4"))

        print("📂 ALL GENERATED FILES:", videos)

        target_videos = [
            v for v in videos
            if v.endswith(".mp4")
            and "concat" not in os.path.basename(v)
        ]

        if not target_videos:
            print("⚠️ Available files:", videos)
            raise Exception(f"No valid LivePortrait output found in {result_dir}")

        # ✅ Pick latest file
        generated_video = max(target_videos, key=os.path.getctime)

        print("🎯 Selected video:", generated_video)

        print("🎯 Using LivePortrait output:", generated_video)

        # -----------------------------
        # 6️⃣ Copy to backend output
        # -----------------------------
        final_output = os.path.join(
            app.config['OUTPUT_FOLDER'],
            f"liveportrait_{run_id}.mp4"
        )

        shutil.copy(generated_video, final_output)

        print(f"✅ LivePortrait output: {final_output}")
        return final_output

    except subprocess.CalledProcessError as e:
        print(f"❌ LivePortrait failed: {e}")
        raise

def animegan_apply(image_path):
    print("🎎 [AnimeGAN] Running real model...")

    ANIMEGAN_DIR = r"E:\cloude\anime-gan\animegan2-pytorch"
    run_id = uuid.uuid4().hex[:8]

    # -------------------------------
    # 1️⃣ Prepare input folder
    # -------------------------------
    temp_input_dir = os.path.join(ANIMEGAN_DIR, f"input_{run_id}")
    os.makedirs(temp_input_dir, exist_ok=True)

    input_filename = os.path.basename(image_path)
    temp_image_path = os.path.join(temp_input_dir, input_filename)

    shutil.copy(image_path, temp_image_path)

    # -------------------------------
    # 2️⃣ Prepare output folder
    # -------------------------------
    output_dir = os.path.join(ANIMEGAN_DIR, "samples/results")

    # Clean old outputs (IMPORTANT)
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    # -------------------------------
    # 3️⃣ Run AnimeGAN
    # -------------------------------
    command = [
        sys.executable, "test.py",
        "--input_dir", temp_input_dir,
        "--device", "cpu"   # change to "cuda" if GPU
    ]

    try:
        subprocess.run(command, cwd=ANIMEGAN_DIR, check=True)

        # -------------------------------
        # 4️⃣ Wait for file to be written
        # -------------------------------
        time.sleep(2)

        print("📂 Checking AnimeGAN results...")

        # -------------------------------
        # 5️⃣ Find generated image
        # -------------------------------
        generated_images = []

        for root, dirs, files in os.walk(output_dir):
            for file in files:
                if file.endswith(".png"):
                    full_path = os.path.join(root, file)
                    print("FOUND:", full_path)
                    generated_images.append(full_path)

        if not generated_images:
            raise Exception(f"No output from AnimeGAN. Checked: {output_dir}")

        # Get latest file
        latest_image = max(generated_images, key=os.path.getmtime)

        # -------------------------------
        # 6️⃣ Copy to backend output folder
        # -------------------------------
        final_output = os.path.join(
            app.config['OUTPUT_FOLDER'],
            f"anime_{run_id}.png"
        )

        shutil.copy(latest_image, final_output)

        print(f"✅ AnimeGAN output: {final_output}")

        return final_output

    except subprocess.CalledProcessError as e:
        print(f"❌ AnimeGAN failed: {e}")
        raise
# -----------------------------
# GLOBAL WORKERS (FIX FOR WINDOWS)
# -----------------------------
restorer = None
frames_global = None

def init_worker(model_path, frames):
    global restorer, frames_global
    from gfpgan import GFPGANer
    restorer = GFPGANer(
        model_path=model_path,
        upscale=1,
        arch='clean',
        channel_multiplier=2,
        bg_upsampler=None,
        device='cpu'  # change to 'cuda' if GPU available
    )
    frames_global = frames

def process_frame(i_skip):
    global restorer, frames_global
    i, skip = i_skip

    frame = frames_global[i]

    if i % skip != 0:
        return (i, None)

    _, _, restored_img = restorer.enhance(
        frame,
        has_aligned=False,
        only_center_face=False,
        paste_back=True
    )

    return (i, restored_img)

def gfpgan_enhance(video_path):
    print("🖼️ [GFPGAN] Enhancing video...")

    import cv2
    import os
    import uuid
    import subprocess
    from multiprocessing import Pool
    from gfpgan import GFPGANer  # noqa: F401

    run_id = uuid.uuid4().hex[:8]

    input_video = os.path.abspath(video_path)

    temp_video = os.path.join(app.config['OUTPUT_FOLDER'], f"temp_noaudio_{run_id}.mp4")
    final_video = os.path.join(app.config['OUTPUT_FOLDER'], f"gfpgan_{run_id}.mp4")

    # -----------------------------
    # LOAD MODEL (inside worker)
    # -----------------------------
    model_path = r"E:\cloude\sad-talker\SadTalker\gfpgan\weights\GFPGANv1.4.pth"

    

    # -----------------------------
    # READ VIDEO
    # -----------------------------
    cap = cv2.VideoCapture(input_video)
    fps = cap.get(cv2.CAP_PROP_FPS)

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)

    cap.release()

    print(f"📸 Total frames: {len(frames)}")

    # -----------------------------
    # MULTIPROCESSING
    # -----------------------------

    SKIP = 1
    NUM_WORKERS = 1 # adjust based on your CPU cores and video length

    model_path = r"E:\cloude\sad-talker\SadTalker\gfpgan\weights\GFPGANv1.4.pth"

    # Prepare arguments
    args_list = [(i, SKIP) for i in range(len(frames))]

    with Pool(
        NUM_WORKERS,
        initializer=init_worker,
        initargs=(model_path, frames)
    ) as pool:
        results = pool.map(process_frame, args_list)

    # -----------------------------
    # REBUILD VIDEO (reuse frames)
    # -----------------------------
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(temp_video, fourcc, fps, (width, height))

    last_frame = None

    for i, original in enumerate(frames):
        idx, enhanced = results[i]

        if enhanced is not None:
            frame_to_write = enhanced
            last_frame = enhanced
        else:
            frame_to_write = last_frame if last_frame is not None else original

        out.write(frame_to_write)

        if i % 10 == 0:
            print(f"⚡ Writing frame {i}/{len(frames)}")

    out.release()

    # -----------------------------
    # MERGE AUDIO BACK (FFMPEG)
    # -----------------------------
    print("🎧 Restoring audio...")

    command = [
        "ffmpeg",
        "-y",
        "-i", temp_video,
        "-i", input_video,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        final_video
    ]

    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"✅ GFPGAN output: {final_video}")

    return final_video

# ========================================
# UTILITY FUNCTIONS
# ========================================
# ========================================
# UTILITY FUNCTIONS
# ========================================
def apply_expression_change(image_path, emotion):
    print("🎭 [Pix2Pix] Changing facial expression...")

    run_id = uuid.uuid4().hex[:8]

    output_path = os.path.join(
        app.config['OUTPUT_FOLDER'],
        f"expr_{run_id}.jpg"
    )

    # 🎯 Emotion → Prompt mapping
    EMOTION_PROMPTS = {
        "happy": "change facial expression to a natural smile, keep identity",
        "sad": "make the face look slightly sad, keep identity",
        "angry": "add a mild angry expression, keep identity",
        "neutral": "neutral expression, no changes",
        "worried": "slightly worried expression, keep identity"
    }

    prompt = EMOTION_PROMPTS.get(emotion, EMOTION_PROMPTS["neutral"])

    command = [
        r"E:\cloude\exp_change\.exp_change\Scripts\python.exe",
        "code1.py",
        image_path,
        output_path,
        prompt
    ]

    try:
        subprocess.run(
            command,
            cwd=r"E:\cloude\exp_change",
            check=True
        )

        print("✅ Expression changed:", output_path)
        return output_path

    except subprocess.CalledProcessError as e:
        print("❌ Pix2Pix failed:", e)
        raise

def fix_webcam_video(input_path):
    """Convert webcam video to stable format for AI models"""

    output_path = input_path.rsplit('.', 1)[0] + "_fixed.mp4"
    
    command = [
        "ffmpeg",
        "-y",
        "-i", input_path,


        # ✅ KEEP QUALITY
        "-vf", "fps=25,scale=384:384:force_original_aspect_ratio=decrease,pad=512:512:(ow-iw)/2:(oh-ih)/2",

        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",

        "-pix_fmt", "yuv420p",

        # ✅ IMPORTANT FOR WAV2LIP
        "-r", "25",

        # ❌ DO NOT REMOVE AUDIO (Wav2Lip needs sync sometimes)
        # "-an",

        output_path
    ]

    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("✅ Webcam video fixed:", output_path)

    return output_path

def ensure_wav(audio_path):
    if not audio_path.endswith(".wav"):
        wav_path = audio_path.rsplit('.', 1)[0] + ".wav"

        subprocess.run([
            "ffmpeg", "-y", "-i", audio_path, wav_path
        ])

        return wav_path

    return audio_path
def save_uploaded_file(file):
    """Save uploaded file with unique name"""
    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:8]}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(filepath)
    return unique_name

def run_pipeline_async(generation_id, user_id, image_file, audio_file,
                       input_type, model, emotion, voice,
                       use_animegan, use_gfpgan, use_pix2pix, text_input, driving_video_file):

    with app.app_context():
        try:
            generation = VideoGeneration.query.get(generation_id)

            # 🔄 STEP 1: Start
            generation.status = 'processing'
            generation.progress = 5
            db.session.commit()

            # -----------------------------
            # STEP 2: TTS
            # -----------------------------
            generation.progress = 15
            db.session.commit()

            image_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], image_file))
            audio_path = None

            if input_type == 'text':
                audio_path = kokoro_generate_tts(text_input, voice, emotion)
                audio_path = os.path.abspath(audio_path)
            else:
                audio_path = os.path.abspath(os.path.join(app.config['UPLOAD_FOLDER'], audio_file))
            audio_path = ensure_wav(audio_path)

            print("🧪 FINAL AUDIO PATH:", audio_path)
            # -----------------------------
            # STEP 3: AnimeGAN
            # -----------------------------
            processed_input = image_path

            if model == 'liveportrait' and use_animegan:
                generation.progress = 30
                db.session.commit()
                processed_input = animegan_apply(image_path)
            
            # -----------------------------
            # STEP 3.5: Expression Change (Pix2Pix)
            # -----------------------------
            if model in ['sadtalker', 'wav2lip']:
                generation.progress = 40
                db.session.commit()

                processed_input = apply_expression_change(image_path, emotion)
            else:
                processed_input = image_path

            # -----------------------------
            # STEP 4: Main Model
            # -----------------------------
            generation.progress = 50
            db.session.commit()

            if model == 'sadtalker':
                video_path = sadtalker_run(processed_input, audio_path)

            elif model == 'wav2lip':
                video_path = wav2lip_run(processed_input, audio_path)

            elif model == 'liveportrait':
                # -----------------------------
                # FIX WEBCAM VIDEO FIRST
                # -----------------------------
                fixed_driving_video = None

                if driving_video_file:
                    raw_video_path = os.path.abspath(
                        os.path.join(app.config['UPLOAD_FOLDER'], driving_video_file)
                    )

                    print("🎬 RAW webcam video:", raw_video_path)

                    # ✅ FIX VIDEO HERE
                    fixed_driving_video = fix_webcam_video(raw_video_path)

                    print("✅ Using FIXED webcam video:", fixed_driving_video)


                # -----------------------------
                # LIVEPORTRAIT
                # -----------------------------
                motion_video = liveportrait_run(
                    processed_input,
                    audio_path,
                    emotion,
                    user_driving_video=fixed_driving_video  # ✅ USE FIXED VIDEO
                )

                generation.progress = 70
                db.session.commit()

                video_path = wav2lip_run(motion_video, audio_path)

            # -----------------------------
            # STEP 5: GFPGAN
            # -----------------------------
            if use_gfpgan:
                generation.progress = 85
                db.session.commit()
                final_path = gfpgan_enhance(video_path)
            else:
                final_path = video_path

            # -----------------------------
            # DONE
            # -----------------------------
            generation.output_path = os.path.basename(final_path)
            generation.status = 'completed'
            generation.progress = 100

            db.session.commit()      
        except Exception as e:
            print("❌ PIPELINE ERROR:", str(e))

            generation = VideoGeneration.query.get(generation_id)

            if generation:
                generation.status = 'failed'
                generation.error_message = str(e)
                generation.progress = 0
                db.session.commit()
# ========================================
# AUTH ROUTES
# ========================================
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()

    # 1️⃣ Check if data exists
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    # 2️⃣ Validation
    if not username or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    # 3️⃣ Check duplicates
    existing_user = User.query.filter(
        (User.username == username) | (User.email == email)
    ).first()

    if existing_user:
        return jsonify({'error': 'User already exists'}), 400

    # 4️⃣ Hash password
    hashed_password = generate_password_hash(password)

    # 5️⃣ Create user
    new_user = User(
        username=username,
        email=email,
        password=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()

    # 1️⃣ Check input
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    # 2️⃣ Find user
    user = User.query.filter(
        or_(User.username == username, User.email == username)
    ).first()

    # 3️⃣ Validate password
    if not user or not check_password_hash(user.password, password):
        return jsonify({'error': 'Invalid username or password'}), 401

    # 4️⃣ Create JWT token
    token = create_access_token(identity=user.id)

    # 5️⃣ Return response
    return jsonify({
        'token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }
    })

@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()

    user = User.query.get_or_404(user_id)

    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'created_at': user.created_at.isoformat()
    })

# ========================================
# VOICES API (for frontend hover preview)
# ========================================
@app.route('/api/voices', methods=['GET'])
def get_voices():
    return jsonify({
        'all': KOKORO_VOICES,
        'female': [v for v in KOKORO_VOICES if v['gender'] == 'female'],
        'male': [v for v in KOKORO_VOICES if v['gender'] == 'male']
    })


# ========================================
# GENERATE VIDEO API
# ========================================
@app.route('/api/generate/video', methods=['POST'])
@jwt_required()
def generate_video():
    user_id = get_jwt_identity()
    
    # Parse form data
    input_type = request.form.get('input_type', 'text')  # 'text' or 'audio'
    model = request.form.get('model')
    emotion = request.form.get('emotion', 'neutral')
    voice = request.form.get('voice', 'af_alloy')
    VALID_VOICES = [v['id'] for v in KOKORO_VOICES]
    if voice not in VALID_VOICES:
        return jsonify({'error': f'Invalid voice: {voice}'}), 400
    use_animegan = request.form.get('animegan', 'false').lower() == 'true'
    use_gfpgan = request.form.get('gfpgan', 'false').lower() == 'true'
    use_pix2pix = request.form.get('pix2pix', 'false').lower() == 'true'
    
    # Handle file upload (image/video)
    image_file = None
    audio_file = None
    driving_video_file = None
    if 'file' in request.files and request.files['file'].filename:
        image_file = save_uploaded_file(request.files['file'])
    
    if 'audio' in request.files and request.files['audio'].filename:
        audio_file = save_uploaded_file(request.files['audio'])
    
    if 'driving_video' in request.files and request.files['driving_video'].filename:
        driving_video_file = save_uploaded_file(request.files['driving_video'])
    
    # Handle text input
    text_input = request.form.get('text', '')
    
    if not model or model not in ['sadtalker', 'wav2lip', 'liveportrait']:
        return jsonify({'error': 'Invalid model'}), 400
    
    if input_type == 'text' and not text_input:
        return jsonify({'error': 'Text input required for TTS'}), 400
    
    # Create generation record
    generation = VideoGeneration(
        user_id=user_id,
        input_type=input_type,
        input_file=image_file or text_input[:50] + '...',
        model_used=model,
        emotion=emotion,
        voice=voice,
        use_animegan=use_animegan,
        use_gfpgan=use_gfpgan,
        status='processing',
        output_path=None  # Will be updated
    )
    db.session.add(generation)
    db.session.commit()

    if not image_file:
        return jsonify({'error': 'Image file is required'}), 400

    if input_type == 'audio' and not audio_file:
        return jsonify({'error': 'Audio file is required for audio mode'}), 400
    
    try:
        # Run AI Pipeline
        '''output_filename = run_ai_pipeline(
            user_id, image_file, audio_file, input_type, 
            model, emotion, voice, use_animegan, use_gfpgan, text_input=text_input, driving_video_file=driving_video_file
        )
        
        generation.output_path = output_filename
        generation.status = 'completed'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Video generated successfully!',
            'video_url': f'/api/files/{output_filename}',
            'generation_id': generation.id,
            'download_url': f'/api/generate/download/{generation.id}'
        })'''
        # Start background thread
        thread = threading.Thread(
            target=run_pipeline_async,
            args=(
                generation.id, user_id, image_file, audio_file,
                input_type, model, emotion, voice,
                use_animegan, use_gfpgan, use_pix2pix, text_input, driving_video_file
            )
        )
        thread.daemon = True
        if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
            thread.start()

        # Immediate response
        return jsonify({
            'success': True,
            'message': 'Generation started',
            'generation_id': generation.id
        })
                
    except Exception as e:
        generation.status = 'failed'
        db.session.commit()
        return jsonify({'error': f'Generation failed: {str(e)}'}), 500

# ========================================
# FILE DOWNLOAD
# ========================================
@app.route('/')
@jwt_required()
def home():
    return jsonify({
        "message": "Backend is running 🚀",
        "endpoints": [
            "/api/auth/register",
            "/api/auth/login",
            "/api/voices",
            "/api/generate/video",
            "/api/history"
        ]
    })

@app.route('/api/generate/download/<int:generation_id>')
def download_generation(generation_id):
    generation = VideoGeneration.query.get_or_404(generation_id)

    full_path = os.path.join(app.config['OUTPUT_FOLDER'], generation.output_path)

    if not os.path.exists(full_path):
        return jsonify({'error': 'File not found'}), 404

    return send_from_directory(
        app.config['OUTPUT_FOLDER'],
        generation.output_path,
        as_attachment=True,
        download_name=f"ai_video_{generation.id}.mp4"
    )

@app.route('/api/files/<filename>')
def serve_file(filename):
    """Public file serving for video preview"""
    #return send_from_directory(app.config['OUTPUT_FOLDER'], filename)
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)

    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404

    return send_file(
        file_path,
        mimetype='video/mp4',   # ✅ FORCE VIDEO
        as_attachment=False
    )

# ========================================
# HISTORY API
# ========================================
@app.route('/api/history', methods=['GET'])
@jwt_required()
def get_history():
    user_id = get_jwt_identity()

    # 1️⃣ Pagination params
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))

    # 2️⃣ Query
    query = VideoGeneration.query.filter_by(user_id=user_id)

    total = query.count()

    videos = query.order_by(VideoGeneration.created_at.desc()) \
        .paginate(page=page, per_page=limit, error_out=False)

    # 3️⃣ Response
    return jsonify({
        'total': total,
        'page': page,
        'pages': videos.pages,
        'results': [{
            'id': v.id,
            'model': v.model_used,
            'emotion': v.emotion,
            'voice': v.voice,
            'status': v.status,
            'input_type': v.input_type,
            'preview_url': f'/api/files/{v.output_path}' if v.output_path else None,
            'download_url': f'/api/generate/download/{v.id}',
            'created_at': v.created_at.isoformat()
        } for v in videos.items]
    })

@app.route('/api/history/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_history(id):
    user_id = get_jwt_identity()

    video = VideoGeneration.query.filter_by(id=id, user_id=user_id).first()

    if not video:
        return jsonify({'error': 'Not found'}), 404

    # 1️⃣ Delete file from disk
    if video.output_path:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], video.output_path)

        if os.path.exists(file_path):
            os.remove(file_path)

    # 2️⃣ Delete DB record
    db.session.delete(video)
    db.session.commit()

    return jsonify({'message': 'Deleted successfully'})


@app.route('/api/generate/status/<int:id>', methods=['GET'])
@jwt_required()
def get_status(id):
    user_id = get_jwt_identity()

    generation = VideoGeneration.query.filter_by(id=id, user_id=user_id).first()

    if not generation:
        return jsonify({'error': 'Not found'}), 404

    return jsonify({
        'id': generation.id,
        'status': generation.status,
        'progress': generation.progress,
        'video_url': f'/api/files/{generation.output_path}' if generation.output_path else None,
        'error': generation.error_message
    })

@app.route('/api/voices/preview', methods=['POST'])
def preview_voice():
    data = request.json
    voice = data.get('voice', 'af_heart')

    sample_text = "Hello! This is a preview of my voice."

    audio_path = kokoro_generate_tts(sample_text, voice, "neutral")

    return jsonify({
        "preview_url": f"/api/files/{os.path.basename(audio_path)}"
    })
# ========================================
# HEALTH CHECK
# ========================================
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'message': 'AI Video Backend Ready! 🚀'})


# ========================================
# CREATE TABLES ON STARTUP
# ========================================
with app.app_context():
    print("📂 DB PATH:", os.path.abspath("database.db"))
    db.create_all()
    print("✅ Database initialized!")
    print("🚀 Backend ready at http://localhost:5000")
    print("📱 Test endpoints:")
    print("   POST /api/auth/register")
    print("   POST /api/auth/login") 
    print("   GET /api/voices")
    print("   POST /api/generate/video")
    print("   GET /api/history")

if __name__ == '__main__':
    import multiprocessing
    multiprocessing.freeze_support()
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        app.run(debug=False, host='0.0.0.0', port=5000)