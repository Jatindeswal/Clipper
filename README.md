# Clipper

Clipper is a Flask-based web application that downloads a YouTube video using yt_dlp and accurately clips segments from it using fmpeg. It is designed to quickly provide users with customized video snippets locally.

## Features
- **YouTube Download:** Fetch high-quality video formats using yt_dlp
- **Precise Timestamps:** Slice specific segments directly using fmpeg
- **REST API Endpoint:** Send POST requests with URLs and timestamps to easily retrieve clipped video output
- **Clean UI:** Easy-to-use frontend for submitting clip requests

## Setup
1. Install Python 3.8+
2. Install FFmpeg and have it in your PATH
3. Install dependencies: pip install -r requirements.txt
4. Run the app: python app/app.py
"@

Set-Content "e:\Do not open\Projects\Github\Signal\README.md" @"
# Signal

Signal is an Android application featuring a custom NotificationClassifier.kt component to classify and manage incoming notifications asynchronously. Powered by Kotlin and modern Android architecture.

## Features
- **Notification Classification:** Intelligently manages notifications based on background rules
- **Offline Storage:** Backed by Room Database for fast access to cached notifications and configurations
- **Kotlin First:** Modern configuration with Gradle KTS

## Getting Started
1. Open the project in Android Studio.
2. Build and run on an emulator or physical Android device.
