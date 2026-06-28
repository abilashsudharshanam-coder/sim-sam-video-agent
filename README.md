# Sim & Sam Mobile Video Website

This is a Streamlit website that works on phone and desktop.

## Deploy on Streamlit Cloud

1. Go to https://github.com and create a new repository named `simsam-video-maker`.
2. Upload these files to the repository:
   - app.py
   - render_engine.py
   - requirements.txt
   - packages.txt
3. Go to https://share.streamlit.io or https://streamlit.io/cloud.
4. Click **New app**.
5. Select your GitHub repo.
6. Main file path: `app.py`.
7. Click **Deploy**.
8. Open the generated website link on your phone.

## Use on Phone

- Open the Streamlit link in Safari/Chrome.
- Upload 3–8 videos.
- Upload your transparent logo PNG.
- Tap **Generate WhatsApp Status Video**.
- Download the MP4 and post to WhatsApp Status.

## Notes

- The server must have FFmpeg installed. On Streamlit Cloud, `packages.txt` installs FFmpeg.
- Use short vertical clips for best results.
