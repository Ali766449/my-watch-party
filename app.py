import os
import re
from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'arch_linux_love'
# استخدام eventlet لضمان استقرار البث والرسائل
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

def natural_sort(l):
    convert = lambda text: int(text) if text.isdigit() else text.lower()
    alphanum_key = lambda key: [convert(c) for c in re.split('([0-9]+)', key)]
    return sorted(l, key=alphanum_key)

@app.route('/')
def index():
    static_path = os.path.join(app.root_path, 'static')
    video_files = [f for f in os.listdir(static_path) if f.lower().endswith('.mp4')]
    video_files = natural_sort(video_files)
    return render_template('index.html', episodes=video_files)

@app.route('/video/<filename>')
def server_video(filename):
    return send_from_directory('static', filename, mimetype='video/mp4')

@socketio.on('video_control')
def handle_video(data):
    emit('video_control', data, broadcast=True, include_self=False)

@socketio.on('chat_message')
def handle_chat(data):
    emit('new_chat_message', data, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)

