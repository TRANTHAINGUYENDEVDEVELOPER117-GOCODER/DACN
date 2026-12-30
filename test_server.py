from flask import Flask
import sys
import codecs

# Cấu hình encoding
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)

app = Flask(__name__)

@app.route('/')
def index():
    return '''
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Test Server</title>
    </head>
    <body>
        <h1>Server đang chạy!</h1>
        <p>Server Flask đã khởi động thành công.</p>
    </body>
    </html>
    '''

if __name__ == '__main__':
    print("Khởi động test server...")
    print("Server đang chạy tại http://localhost:8000")
    app.run(host='localhost', port=8000, debug=True)


