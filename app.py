import random
from flask import Flask, render_template_string, jsonify

app = Flask(__name__)

# Giao diện HTML/CSS/JS (Gộp chung vào 1 file để bạn dễ quản lý và deploy)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ỨNG DỤNG CẢM BIẾN ĐA NĂNG</title>
    <style>
        body {
            background-color: #1E1B24;
            color: #FFFFFF;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        h1 {
            color: #FFFFFF;
            font-size: 24px;
            margin-bottom: 20px;
            text-align: center;
        }
        .card {
            background-color: #2A2634;
            border-radius: 15px;
            padding: 20px;
            margin-bottom: 15px;
            width: 100%;
            max-width: 400px;
            box-sizing: border-box;
        }
        .card-title {
            color: #888888;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .value {
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 15px;
        }
        #temp-val { color: #00FFFF; }
        #vib-val { color: #50FA7B; font-size: 20px; }
        #noise-val { color: #FFB86C; }
        
        button {
            background-color: #6C63FF;
            color: white;
            border: none;
            padding: 12px;
            font-size: 15px;
            font-weight: bold;
            border-radius: 8px;
            width: 100%;
            cursor: pointer;
            transition: background 0.3s;
        }
        button:hover { background-color: #574BFF; }
        .btn-danger { background-color: #FF5555; }
        .btn-danger:hover { background-color: #FF3333; }
        
        .grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }
        video, canvas {
            width: 100%;
            border-radius: 8px;
            margin-top: 10px;
            display: none;
        }
    </style>
</head>
<body>

    <h1>BẢNG ĐIỀU KHIỂN CẢM BIẾN (WEB)</h1>

    <div class="card">
        <div class="card-title">🌡️ NHIỆT ĐỘ THIẾT BỊ (MÔ PHỎNG)</div>
        <div id="temp-val" class="value">-- °C</div>
        <button onclick="getTemperature()">Cập Nhật Nhiệt Độ</button>
    </div>

    <div class="card">
        <div class="card-title">🫨 ĐO RUNG ĐỘNG (ACCELEROMETER)</div>
        <div id="vib-val" class="value">X: 0.0 | Y: 0.0 | Z: 0.0</div>
        <div class="grid">
            <button onclick="startVibration()">Bật Đo Rung</button>
            <button class="btn-danger" onclick="stopVibration()">Tắt Đo Rung</button>
        </div>
    </div>

    <div class="card">
        <div class="card-title">🔊 CƯỜNG ĐỘ ÂM THANH (MIC)</div>
        <div id="noise-val" class="value">-- dB</div>
        <div class="grid">
            <button onclick="startNoise()">Bắt Đầu Đo</button>
            <button class="btn-danger" onclick="stopNoise()">Dừng Đo</button>
        </div>
    </div>

    <div class="card">
        <div class="card-title">📷 CHỤP HÌNH ẢNH THẬT</div>
        <button id="btn-cam" onclick="openCamera()">Mở Camera Chụp</button>
        <video id="video" autoplay playsinline></video>
        <canvas id="canvas"></canvas>
    </div>

    <script>
        // --- 1. XỬ LÝ NHIỆT ĐỘ ---
        function getTemperature() {
            fetch('/api/temperature')
                .then(res => res.json())
                .then(data => {
                    document.getElementById('temp-val').innerText = data.temperature + " °C";
                });
        }

        // --- 2. XỬ LÝ ĐO RUNG (Dùng API cảm biến của trình duyệt điện thoại) ---
        let vibInterval;
        function startVibration() {
            if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
                // Xin quyền trên iOS
                DeviceMotionEvent.requestPermission()
                    .then(permissionState => {
                        if (permissionState === 'granted') {
                            window.addEventListener('devicemotion', handleMotion);
                        }
                    });
            } else {
                // Chạy trên Android hoặc PC
                window.addEventListener('devicemotion', handleMotion);
                // Giả lập nếu PC không có cảm biến
                vibInterval = setInterval(() => {
                    let x = (Math.random() * 2 - 1).toFixed(2);
                    let y = (Math.random() * 2 - 1).toFixed(2);
                    let z = (9.8 + Math.random()).toFixed(2);
                    document.getElementById('vib-val').innerText = `X: ${x} | Y: ${y} | Z: ${z}`;
                }, 200);
            }
        }
        function handleMotion(event) {
            clearInterval(vibInterval);
            let acc = event.accelerationIncludingGravity;
            document.getElementById('vib-val').innerText = `X: ${acc.x.toFixed(2)} | Y: ${acc.y.toFixed(2)} | Z: ${acc.z.toFixed(2)}`;
        }
        function stopVibration() {
            window.removeEventListener('devicemotion', handleMotion);
            clearInterval(vibInterval);
            document.getElementById('vib-val').innerText = "X: 0.0 | Y: 0.0 | Z: 0.0 (Đã dừng)";
        }

        // --- 3. XỬ LÝ ĐO ĐỘ ỒN (MÔ PHỎNG) ---
        let noiseInterval;
        function startNoise() {
            document.getElementById('noise-val').innerText = "Đang phân tích...";
            noiseInterval = setInterval(() => {
                let db = Math.floor(Math.random() * (85 - 40 + 1)) + 40;
                document.getElementById('noise-val').innerText = db + " dB";
            }, 500);
        }
        function stopNoise() {
            clearInterval(noiseInterval);
            document.getElementById('noise-val').innerText = "-- dB (Đã dừng)";
        }

        // --- 4. XỬ LÝ CAMERA ---
        async function openCamera() {
            const video = document.getElementById('video');
            const canvas = document.getElementById('canvas');
            const btn = document.getElementById('btn-cam');

            if (btn.innerText === "Mở Camera Chụp") {
                const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
                video.srcObject = stream;
                video.style.display = "block";
                canvas.style.display = "none";
                btn.innerText = "Bấm Để Chụp";
            } else {
                const ctx = canvas.getContext('2d');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                
                // Tắt camera sau khi chụp
                let stream = video.srcObject;
                let tracks = stream.getTracks();
                tracks.forEach(track => track.stop());
                
                video.style.display = "none";
                canvas.style.style.display = "block";
                btn.innerText = "Mở Camera Chụp";
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/temperature')
def main_temp():
    simulated_temp = round(35.2 + random.random() * 4.1, 1)
    return jsonify({"temperature": simulated_temp})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)