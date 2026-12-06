from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

current_number = 0

@app.route("/controller")
def controller():
    return render_template("controller.html", number=current_number)

@app.route("/display")
def display():
    return render_template("display.html", number=current_number)

@app.route("/set/<int:value>", methods=["POST"])
def set_number(value):
    global current_number
    current_number = value
    # Broadcast update to all connected clients
    socketio.emit("number_update", {"number": current_number})
    return f"Number updated to {current_number}"

if __name__ == "__main__":
    # IMPORTANT: run with socketio.run, not flask run
    socketio.run(app, host="0.0.0.0", port=5000)
