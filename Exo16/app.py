from flask import Flask, render_template, request, redirect
# Step_1 : on importe le connecteur MySQL (slide 98)
from flaskext.mysql import MySQL
import json

#on cree l'application flask (slide 97)
app = Flask(__name__)
# on cree une instance du connecteur (slide 99)
mysql = MySQL()

#configuration de la connexion (slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

#on initialise le connecteur avec notre application (slide 100)
mysql.init_app(app)


#fonction qui enleve le .0 des nombres entiers (18.0 devient 18) pour l'affichage
def nettoyer(valeur):
    if valeur is None:
        return 0
    if valeur == int(valeur):
        return int(valeur)
    return valeur


#fonction qui lit les personnes de la table person et retourne une liste de dictionnaires (chap6)
def lire_personnes():
    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()
    # on execute la requete de selection (slide 110)
    cursor.execute("SELECT * FROM person ORDER BY id")
    # fetchall recupere toutes les lignes, c'est un tuple de tuples (slide 109)
    lignes = cursor.fetchall()
    cursor.close()
    return [{"id": l[0], "nom": l[1], "prenom": l[2], "points": nettoyer(l[3])} for l in lignes]


#fonction qui calcule le nombre de lignes et le total des points (chap6)
def calculer_resume(persons):
    lignes = len(persons)
    points = nettoyer(sum([p["points"] for p in persons]))
    return lignes, points


#fonction qui verifie si une personne existe dans la table avec son id
def existe(id):
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM person WHERE id = %s", (id,))
    nombre = cursor.fetchall()[0][0]
    cursor.close()
    return nombre > 0


@app.route('/')
def index():
    persons = lire_personnes()
    lignes, points = calculer_resume(persons)
    # on retourne index.html en lui passant les variables pour jinja (chap6)
    return render_template('index.html', persons=persons, lignes=lignes, points=points)


@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


#route /addPerson : recoit les donnees envoyees avec POST (slides 107-108)
@app.route('/addPerson', methods=["POST"])
def addPerson():
    # on recupere les champs du formulaire (chap6)
    nom = request.form["valNom"].strip()
    prenom = request.form["valPrenom"].strip()
    points_saisis = request.form["valPoints"].strip()

    if nom == "" or prenom == "" or points_saisis == "":
        return render_template('formAdd.html', erreur="Tous les champs sont obligatoires.")

    # les valeurs d'un formulaire arrivent en texte, donc on convertit les points en nombre
    try:
        points = float(points_saisis)
    except ValueError:
        return render_template('formAdd.html', erreur="Les points doivent etre un nombre.")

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
    # on confirme la requete
    conn.commit()
    cursor.close()

    # on retourne a la page d'accueil
    return redirect('/')

@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


#route /updatePerson : recoit les donnees envoyees avec POST (slides 107-108)
@app.route('/updatePerson', methods=["POST"])
def updatePerson():
    # on recupere les champs du formulaire (chap6)
    id_saisi = request.form["valId"].strip()
    nom = request.form["valNom"].strip()
    prenom = request.form["valPrenom"].strip()
    points_saisis = request.form["valPoints"].strip()

    if id_saisi == "" or nom == "" or prenom == "" or points_saisis == "":
        return render_template('formUpdate.html', erreur="Tous les champs sont obligatoires.")

    # on convertit l'id et les points en nombres
    try:
        id = int(id_saisi)
        points = float(points_saisis)
    except ValueError:
        return render_template('formUpdate.html', erreur="L'id et les points doivent etre des nombres.")

    # on verifie que l'id existe dans la table
    if not existe(id):
        return render_template('formUpdate.html', erreur="Aucune personne avec cet id.")

    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()

    # on execute la requete de mise a jour de la ligne qui a cet id (slide 110)
    cursor.execute("UPDATE person SET nom = %s, prenom = %s, points = %s WHERE id = %s",
                   (nom, prenom, points, id))
    # on confirme la requete
    conn.commit()
    cursor.close()

    # on retourne a la page d'accueil
    return redirect('/')


@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


#route /deletePerson : recoit l'id envoye avec POST (slides 107-108)
@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    id_saisi = request.form["valId"].strip()

    try:
        id = int(id_saisi)
    except ValueError:
        return render_template('formDelete.html', erreur="L'id doit etre un nombre entier.")

    # on verifie que l'id existe dans la table
    if not existe(id):
        return render_template('formDelete.html', erreur="Aucune personne avec cet id.")

    # on se connecte a la base et on cree un curseur (slide 109)
    conn = mysql.connect()
    cursor = conn.cursor()

    # on execute la requete de suppression de la ligne qui a cet id (slide 110)
    cursor.execute("DELETE FROM person WHERE id = %s", (id,))
    # on confirme la requete
    conn.commit()
    cursor.close()
    return redirect('/')


@app.route('/dataJson')
def dataJson():
    persons = lire_personnes()
    lignes, points = calculer_resume(persons)
    # ensure_ascii=False pour garder les accents
    donnees = json.dumps({"data": persons, "lignes": lignes, "points": points}, ensure_ascii=False)
    return render_template('dataJson.html', donnees=donnees)


#on lance le serveur sur le port 5000 (chap6)
if __name__ == "__main__":
    app.run(debug=True)