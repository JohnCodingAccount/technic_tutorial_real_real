import os
import click
import psycopg2
import hashlib
from flask import Flask, render_template, request, url_for, redirect, session
from getpass import getpass
from set_up_database import * 
from werkzeug.exceptions import * 
from dotenv import load_dotenv

app = Flask(__name__)

@app.route('/')
def ting():
    return render_template('test.html')

if __name__ == '__main__':
    #create_db(os.getenv('postgres_user'), os.getenv('postgres_password'), "dbname")
    #create_table(os.getenv('postgres_user'), os.getenv('postgres_password'), "dbname")
    app.run(debug=True)