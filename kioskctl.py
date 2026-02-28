from flask import Flask, request, render_template, jsonify
import os

app = Flask(__name__)

username = "alyssa"

get_max_cmd = "brightnessctl m"
get_current_cmd = "brightnessctl g"
send_new_brightness = "brightnessctl set {}\%"

kiosks = {
    "alyssa's room": "192.168.0.41",
    "fire room": "192.168.0.42",
    "kitchen": "192.168.0.24"
}

def send_ssh_cmd(username, kiosk_ip, command):
    return os.popen(f'ssh {username}@{kiosk_ip} "sudo {command}"').read().strip()

def get_percentage(current, max_value):
    return round((int(current) / int(max_value)) * 100, 0)

@app.route("/")
def index():
    return render_template("index.html", kiosks=list(kiosks.keys()))

@app.route("/brightness-get", methods=["GET"])
def get_brightness():
    kiosk_name = request.args.get("kiosk")
    kiosk_ip = kiosks.get(kiosk_name)

    if not kiosk_ip:
        return jsonify({"error": "Unknown kiosk"}), 400

    current = send_ssh_cmd(username, kiosk_ip, get_current_cmd)
    max_value = send_ssh_cmd(username, kiosk_ip, get_max_cmd)

    return jsonify({
        "brightness": get_percentage(current, max_value)
    })

@app.route("/brightness-set", methods=["POST"])
def set_brightness():
    kiosk_name = request.args.get("kiosk")
    kiosk_ip = kiosks.get(kiosk_name)

    if not kiosk_ip:
        return jsonify({"error": "Unknown kiosk"}), 400

    brightness = request.args.get("brightness")

    try:
        brightness = int(brightness)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid brightness"}), 400

    if not 0 <= brightness <= 100:
        return jsonify({"error": "Brightness must be between 0 and 100"}), 400

    command = send_new_brightness.format(brightness)
    send_ssh_cmd(username, kiosk_ip, command)

    return jsonify({"brightness": brightness}), 200

@app.route("/reboot", methods=["POST"])
def reboot():
    kiosk_name = request.args.get("kiosk")
    kiosk_ip = kiosks.get(kiosk_name)

    if not kiosk_ip:
        return jsonify({"error": "Unknown kiosk"}), 400
    
    send_ssh_cmd(username, kiosk_ip, "reboot now")

    return jsonify({"success": "rebooting"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)