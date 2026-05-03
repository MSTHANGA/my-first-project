import json
import socket
import threading

HOST = "127.0.0.1"
PORT = 65432
DATA_FILE = "users.txt"


def save_user(user_data):
    with open(DATA_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(user_data, ensure_ascii=False) + "\n")


def handle_client(conn, addr):
    with conn:
        print(f"Connected: {addr}")
        data = conn.recv(1024).decode("utf-8").strip()
        if not data:
            return

        try:
            user = json.loads(data)
            if not all(key in user for key in ("first_name", "last_name", "email")):
                conn.sendall(b"ERROR: Missing first name, last name, or email.")
                return

            save_user(user)
            conn.sendall(b"OK: User information saved.")
            print(f"Saved user: {user}")
        except json.JSONDecodeError:
            conn.sendall(b"ERROR: Invalid data format. Send JSON.")
        except Exception as error:
            conn.sendall(f"ERROR: {error}".encode("utf-8"))
        finally:
            print(f"Disconnected: {addr}")


def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"Server listening on {HOST}:{PORT}")

        while True:
            conn, addr = server_socket.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()


if __name__ == "__main__":
    run_server()
