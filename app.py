
from flask import Flask, jsonify

import mysql.connector



app = Flask(__name__)



@app.route('/')

def index():

    return "Welcome to Alnafi"



@app.route('/data')

def data():

    conn = mysql.connector.connect(

        host='db-endpoint',

        user='admin',

        password='db-pass',

        database='db-name'

    )


    cursor = conn.cursor()

    cursor.execute('SELECT * FROM users')

    results = cursor.fetchall()



    cursor.close()

    conn.close()



    return jsonify(results)



if __name__ == '__main__':

    app.run(host='0.0.0.0', port=5000)


