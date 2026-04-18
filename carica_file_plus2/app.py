#vogliamo realizzare un'app web che consente 
#di trasferire file da una macchina all'altra,
#sia in rete locale che in internet
from flask import Flask, request, render_template, jsonify, send_from_directory
import os #ci servirà per creare cartelle e salvare file
import socket #ci servirà per prendere l'IP in modo automatico


app = Flask(__name__) #fissa in ogni app
#cartella in cui salvare i file
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True) #creala a meno che non ci sia già
#conviene aggiornare la configurazione dell'app
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
 
#un espediente per scoprire il nostro IP
#che poi dovremo riportare nel template,
#creiamo un pacchetto e poi estraiamo il mittente

pacchetto = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#inventiamo un destinatario
pacchetto.connect(('8.8.8.8', 80))
#prendiamo dal pacchetto l'IP del mittente (il nostro)
host_ip = pacchetto.getsockname()[0]
pacchetto.close()

#altre parti fisse dell'app
@app.route("/") #rotta principale (la home)
def index():
    #nel template mostriamo subito l'IP
    #al quale deve connettersi l'utente per caricare il file
    return render_template('index.html', host_ip=host_ip)

#rotta per caricare il file
@app.route('/upload', methods=['POST'])
def upload_file():
    #controlli di sicurezza
    if 'file' not in request.files:
        return jsonify({"error": "Nessun file caricato"})
    file = request.files['file'] #file sarà nome di elemento html
    #controlliamo se abbiamo accesso al nome del file
    if file.filename == "":
        return jsonify({"error": "Nessun file selezionato"})
    #a questo punto lo possiamo salvare,
    #dopo aver connesso i 2 file system
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(file_path)

    return render_template('index.html', message="File caricato", host_ip=host_ip)

#altra rotta per vedere i file caricati
@app.route("/files")
def list_files():
    files = os.listdir(app.config["UPLOAD_FOLDER"])
    return render_template("files.html", files=files)

#rotta per scaricare i files
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)

#about
@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(host=host_ip, port=5000, debug=True)
