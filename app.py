from flask import Flask, render_template, request, make_response
import socket
import ssl
import ast

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    # Initialize chat history from cookies
    chat_cookie = request.cookies.get('chat_history')
    if chat_cookie:
        try:
            chat_history = ast.literal_eval(chat_cookie)
        except:
            chat_history = []
    else:
        chat_history = []

    bot_response = ""

    if request.method == "POST":
        user_msg = request.form["message"]

        context = ssl._create_unverified_context()
        with socket.create_connection(("localhost", 9000)) as sock:
            with context.wrap_socket(sock, server_hostname="localhost") as ssock:
                ssock.sendall(user_msg.encode())
                bot_response = ssock.recv(4096).decode()

        chat_history.append(f"You: {user_msg}")
        chat_history.append(f"Bot: {bot_response.strip()}")

        # 🛠️ Wrap with make_response to allow set_cookie
        resp = make_response(render_template("index.html", chat_history=chat_history))

        # 🔁 Clear history if user types "bye"
        if "bye" in user_msg.lower():
            resp.set_cookie('chat_history', '', expires=0)
        else:
            resp.set_cookie('chat_history', str(chat_history), max_age=3600)

        return resp

    return render_template("index.html", chat_history=chat_history)

if __name__ == "__main__":
    app.run(debug=True)
