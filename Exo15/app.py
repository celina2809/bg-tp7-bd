#chapitre 6
from flask import Flask, render_template, request, redirect
# import le connecteur MySQL (slide 98 )
from flaskext.mysql import MySQL

#on cree l'application flask (slide 97)
app = Flask(__name__)
#cree une instance du connecteur (slide 99)
mysql = MySQL()

#configuration de la connexion (slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# initialise le connecteur avec notre application (slide 100)
mysql.init_app(app)

@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


#route /addPerson  (slides 107-108)
@app.route('/addPerson', methods=["POST"])
def doAddPerson():
    #(chap6)
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()

    # on recupere le dernier id de la table avec max(id), puis on ajoute 1
    cursor.execute("SELECT COALESCE(MAX(id), 0) FROM person")
    max_ID = cursor.fetchall()[0][0]
    new_ID = max_ID + 1

    # on execute la requete d'insertion (slide 110)
    cursor.execute("INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)",
                   (new_ID, nom, prenom, points))
    conn.commit()
    cursor.close()
    return redirect('/formAdd')
#exo13
#chapitre 6
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


#route /updatePerson :  (slides 107-108)
@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    id = request.form["valId"]
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # on se connecte a la base et on cree un curseur slide 109
    conn = mysql.connect()
    cursor = conn.cursor()

    # on execute la requete de mise a jour de la ligne qui a cet id (slide 110)
    cursor.execute("UPDATE person SET nom = %s, prenom = %s, points = %s WHERE id = %s",
                   (nom, prenom, points, id))
    conn.commit()
    cursor.close()
    return redirect('/formUpdate')

#exo14
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


#route /deletePerson : recoit l'id envoye avec POST (slides 107-108)
@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    id = request.form["valId"]

    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()

    # on execute la requete de suppression de la ligne qui a cet id (slide 110)
    cursor.execute("DELETE FROM person WHERE id = %s", (id,))
    # on confirme la requete
    conn.commit()
    cursor.close()
    return redirect('/formDelete')

@app.route('/')
def index():
    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()

    # on execute la requete de selection de toutes les lignes de la table (slide 110)
    cursor.execute("SELECT * FROM person")

    # fetchall recupere toutes les lignes, c'est un tuple de tuples (slide 109)
    data = cursor.fetchall()
    cursor.close()
    return render_template('index.html', data=data)


#lancer le serveur sur le port 5000 (chap6)
if __name__ == "__main__":
    app.run(debug=True)