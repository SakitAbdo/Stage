import socket
import os

HOST = "0.0.0.0"
PORT = int(input("Enter port to listen on: "))
BUFFER = 4096

SCAN_FOLDER = "/sdcard/DCIM/CamScanner"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

print("Phone server running...")

while True:

    conn, addr = server.accept()
    print("Connected:", addr)

    try:

        command = conn.recv(BUFFER).decode()

        # --------------------
        # Send images
        # --------------------

        if command == "GET_IMAGES":

            files = sorted([
                f for f in os.listdir(SCAN_FOLDER)
                if f.lower().endswith((".jpg",".jpeg",".png"))
            ])

            conn.send(str(len(files)).encode())
            conn.recv(BUFFER)

            for file in files:

                path = os.path.join(SCAN_FOLDER, file)
                size = os.path.getsize(path)

                conn.send(f"{file}|{size}".encode())
                conn.recv(BUFFER)

                with open(path,"rb") as f:
                    while True:
                        data = f.read(BUFFER)
                        if not data:
                            break
                        conn.send(data)

                conn.recv(BUFFER)

            # delete images
            for file in files:
                os.remove(os.path.join(SCAN_FOLDER,file))

            print("Images deleted")

        # --------------------
        # Receive PDF copy
        # --------------------

        elif command == "SEND_PDF":

            info = conn.recv(BUFFER).decode()
            filename,size = info.split("|")
            size = int(size)

            conn.send("OK".encode())

            path = os.path.join(SCAN_FOLDER, filename)

            with open(path,"wb") as f:

                received = 0

                while received < size:
                    data = conn.recv(BUFFER)
                    f.write(data)
                    received += len(data)

            conn.send("DONE".encode())

            print("PDF stored on phone:", filename)

    except Exception as e:
        print("Error:",e)

    finally:
        conn.close()