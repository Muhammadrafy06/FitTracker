import os
from flask import Flask, render_template
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, template_folder='templates', static_folder='static')

@app.get('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    port = int(os.getenv('WEB_PORT', '5000'))
    app.run(host='0.0.0.0', port=port, debug=True)
