import streamlit as st
import tempfile
from pathlib import Path
from render_engine import render

st.set_page_config(page_title="Sim & Sam Video Maker", page_icon="🎬", layout="centered")

st.markdown("""
<style>
.block-container{max-width:760px;padding-top:1.2rem;padding-bottom:2rem;}
.stButton>button{width:100%;border-radius:18px;height:54px;font-size:18px;font-weight:800;}
.stDownloadButton>button{width:100%;border-radius:18px;height:54px;font-size:18px;font-weight:800;background:#ffcc00;color:#111;}
.hero{background:linear-gradient(135deg,#ffcc00,#ff4b4b,#12a8ff);padding:22px;border-radius:26px;color:white;text-align:center;box-shadow:0 8px 26px rgba(0,0,0,.18)}
.hero h1{font-size:32px;margin:0 0 6px 0;line-height:1.05;text-shadow:0 3px 8px rgba(0,0,0,.25)}
.hero p{font-size:16px;margin:0;font-weight:700}.card{background:#fff;border-radius:20px;padding:16px 18px;margin:14px 0;border:1px solid #eee;box-shadow:0 4px 16px rgba(0,0,0,.06)}
.small{font-size:13px;color:#555;text-align:center}
</style>
<div class="hero"><h1>🎬 Sim & Sam<br/>WhatsApp Status Maker</h1><p>Upload clips → Generate 15-sec promo video</p></div>
""", unsafe_allow_html=True)

st.markdown('<div class="card"><b>Step 1:</b> Upload 3–8 play-area videos. <br/><b>Step 2:</b> Upload your transparent logo PNG. <br/><b>Step 3:</b> Tap Generate and download MP4.</div>', unsafe_allow_html=True)

videos = st.file_uploader("Upload play-area videos", type=["mp4","mov","m4v"], accept_multiple_files=True)
logo = st.file_uploader("Upload logo PNG/JPG", type=["png","jpg","jpeg"])
music = st.file_uploader("Optional: upload background music", type=["mp3","wav","m4a"])

with st.expander("Business details", expanded=True):
    phone = st.text_input("Phone", "9281101616")
    address = st.text_area("Address", "3rd Floor, Vantage Mall, Kalimandir, Bandlaguda Jagir, Hyderabad, Telangana 500091, India")
    st.caption("Current render uses Sim & Sam default promo text: Gadget Free Zone, Birthday Packages, Group Visits, School Picnic Discounts, Weekday Deals.")

st.markdown('<p class="small">Best for WhatsApp Status: vertical videos, bright play-area clips, logo with transparent background.</p>', unsafe_allow_html=True)

if st.button("🚀 Generate WhatsApp Status Video", type="primary"):
    if not videos:
        st.error("Please upload at least one video.")
    else:
        with st.spinner("Creating video... please wait 1–3 minutes."):
            work = Path(tempfile.mkdtemp(prefix="simsam_web_"))
            video_paths = []
            for idx, f in enumerate(videos):
                suffix = Path(f.name).suffix or ".mp4"
                p = work / f"clip_{idx}{suffix}"
                p.write_bytes(f.read())
                video_paths.append(str(p))
            logo_path = None
            if logo:
                suffix = Path(logo.name).suffix or ".png"
                logo_path = str(work / f"logo{suffix}")
                Path(logo_path).write_bytes(logo.read())
            music_path = None
            if music:
                suffix = Path(music.name).suffix or ".mp3"
                music_path = str(work / f"music{suffix}")
                Path(music_path).write_bytes(music.read())
            out = str(work / "sim_sams_whatsapp_status.mp4")
            render(video_paths, logo_path, out, music_path=music_path)
        st.success("Your video is ready!")
        st.video(out)
        st.download_button("⬇️ Download MP4", data=open(out, "rb").read(), file_name="sim_sams_whatsapp_status.mp4", mime="video/mp4")
