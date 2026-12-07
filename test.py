import os
import click
import psycopg2
import hashlib
from flask import Flask, render_template, request, url_for, redirect, session
from getpass import getpass
from set_up_database import * 
from werkzeug.exceptions import * 
from dotenv import load_dotenv
from datetime import datetime, timedelta
import random 

load_dotenv()

def get_db_connection_v2():
    conn = psycopg2.connect(
        host='localhost', 
        database=f'{os.getenv("DB")}',
        user='postgres', 
        password=f'{os.getenv("POST")}')
    cur = conn.cursor()
    return (conn, cur)

def other(code, id):
    conn, cur = get_db_connection_v2()
    cur.execute(f"insert into email_code values('{code}','{id}','{str(datetime.now())}');")
    conn.commit()
    cur.close()
    conn.close()


    


def thing(code):
    conn, cur = get_db_connection_v2()
    cur.execute(f"select * from email_code where code='{code}';")
    data = cur.fetchone() 
    if data: 
        s = datetime.strptime(data[2], "%Y-%m-%d %H:%M:%S.%f")
        thing = datetime.now() - s
        print(thing)
        print("S: ", thing.seconds)
    return False 
thing("123456")