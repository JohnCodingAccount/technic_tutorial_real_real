import os
import click
import psycopg2
import hashlib
from flask import Flask, render_template, request, url_for, redirect, session
from getpass import getpass
from set_up_database import * 
from werkzeug.exceptions import * 


app = Flask(__name__)
thing = {}




def get_initals(name:str):
    try:
        name = list(name[0])
        first = name[0][0]
        last = name[-1][0]
        return first + last
    except AttributeError: 
        return name[0]
    except KeyError:
        return name[0]


def get_db_connection():
    conn = psycopg2.connect(
        host=os.environ['postgres_host'], 
        database=os.environ['postgres_db'],
        user=os.environ['postgres_user'], 
        password=os.environ['postgres_password'])
    return conn

def generate_user_id(thing:str):
    return thing.__hash__()

def get_user_data(id, selected, table):
    con = get_db_connection()
    cur = con.cursor()
    cur.execute(f"SELECT {selected} FROM {table} WHERE user_id='{id}';")
    data = cur.fetchone()
    if data:
        return data 
    return ""



def get_post_data(id, selected):
    con = get_db_connection()
    cur = con.cursor()
    cur.execute(f"SELECT {selected} FROM post WHERE post_id='{id}';")
    data = cur.fetchone()
    if data:
        return data 
    return ""

class Post: 
    def __init__(self, title, overview, user, image):
        self.title = title
        self.overview = overview 
        self.image = image 
        self.user = user 


class Request: 
    def __init__(self, type):
        self.type = type 

class PostGet(Request):
    def __init__(self, post_id):
        super().__init__(3)
        self.id = post_id

    def query(self):
        con = get_db_connection() 
        cur = con.cursor() 
        cur.execute(f"SELECT * FROM post WHERE post_id = '{self.post_id}';")
        data = cur.fetchall()
        if data: 
            self.data = data
            print(data)
            return data
            

class SignIn(Request):
    def __init__(self, email, pw):
        super().__init__(1)
        self.email = email 
        self.pw = pw 

    def query(self):
        global thing
        con = get_db_connection() 
        cur = con.cursor() 
        cur.execute(f"SELECT user_id FROM verify WHERE email = '{self.email}' AND password = '{self.pw}';")
        data = cur.fetchone() 
        if data:
            thing['user_id'] = data[0]
            print(thing)
            return True
        else:
            return False 

def close(con, cur):
    cur.close()
    con.close()

def hashing(string:str):
    return hash(string)


class CreateAccount(Request):
    def __init__(self, email, name, pw, coc):
        super().__init__(2)
        self.email = email 
        self.name = name 
        self.pw = pw 
        self.coc = coc 

    def insert(self):
        con = get_db_connection() 
        cur = con.cursor() 
        userid = hashing(self.email + self.pw + self.name)
        cur.execute(f"INSERT INTO verify VALUES ('{self.email}', '{self.name}', '{self.pw}', '{userid}');")
        con.commit()
        close(con, cur)

class EditProfile(Request):
    def __init__(self, display_name, year, program, bio):
        super().__init__(3)
        self.dn = display_name
        self.year = year 
        self.program = program 
        self.bio = bio 

    
    

def Submit(req: Request):
    if req.__class__ == SignIn:
        succeed = req.query() 
        print(f"Sign in: {req.email} | {req.pw} | {succeed}")
        if succeed:
            return True
        return False 
    if req.__class__ == CreateAccount:
        succeed = req.insert()
        print(f"Create: {req.email} | {req.name} | {req.pw} | {req.coc}")
        if succeed:
            return True 
        return False 

def strip_string(st):
    st = str(st)
    st = st.strip() 
    st.replace("'", "")
    st.replace("{", "")
    st.replace("}", "")
    return st 

@app.route('/')
def index():
    try:
        if thing['user_id'] != None: 
            return render_template("explore.html")
    except KeyError:
            return redirect('/signin/')


@app.route('/signup/', methods=['POST', 'GET'])
def signup():
    if request.method == 'POST':
        email = request.form['email'] 
        email = strip_string(email) 
        name = request.form['name']
        name = strip_string(name)
        pw = request.form['password']
        pw = strip_string(pw)
        coc = request.form['coc']
        coc = strip_string(pw)
        if Submit(CreateAccount(email, name, pw, coc)):
            return redirect('../signin/')
        else:
            return render_template('signup.html', help='Invalid Account Creation')
    return render_template('signup.html')

@app.route('/signin/', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        email = strip_string(email)
        pw = request.form['password']
        pw = strip_string(pw)
        if Submit(SignIn(email, pw)):
            return redirect('../home/')
        else:
            return render_template('signin.html', help='Invalid Sign In')
    return render_template('signin.html')

@app.route('/home/', methods=['POST', 'GET'])
def home(): 
    u_ini = str(list(get_user_data(thing['user_id'], "username", "verify")[0])[0])
    projs = [Post("Robots making robots", "What if a robot makes robots that makes robots that make robots that...", "John S.", "ttl.png"), Post("Crypto Miner", "Make your school computer mine crypto for u!", "Saifi", "ttl.png"), Post("Mou Tracker", "Get the the lastest updates on Mou's location 24/7/365/1000/heat_death_of_the_universe!", "John S.", "ttl.png")]
    if request.method == 'POST':
        search = strip_string(request.form['search'])
        print(f"Home: Search: {search}")
    return render_template('explore.html', user_inital=u_ini, projects=projs)

@app.route('/profile/', methods=['POST', 'GET'])
def profile(): 
    u_name = get_user_data(thing['user_id'], "username", "verify")[0]
    u_ini = str(list(u_name)[0])
    prog = get_user_data(thing['user_id'], "program", "user_info")[0]
    yr = get_user_data(thing['user_id'], "year", "user_info")[0]
    biol = get_user_data(thing['user_id'], "bio", "user_info")[0]
    nump = get_user_data(thing['user_id'], "num_proj", "user_info")[0]
    numu = get_user_data(thing['user_id'], "num_upvote", "user_info")[0]
    return render_template('profile.html', user_inital=u_ini, user_full=u_name, program=prog, year=yr, bio=biol, num_projects=nump, num_upvotes=numu)

@app.route('/settings/', methods=['POST', 'GET'])
def settings(): 
    u_ini = str(list(get_user_data(thing['user_id'], "username", "verify")[0])[0])
    if request.method == 'POST':
        try:
            dn = strip_string(request.form['display-name'])
            prg = strip_string(request.form['program'])
            yr = strip_string(request.form['year'])
            bio = strip_string(request.form['bio'])
            print(f"Update Profile Request: [New Display Name: {dn}] [New Program: {prg}] [New Year: {yr}]")
            print(f"New Bio: {bio}")
        except BadRequestKeyError:
            print("Error exception")
    return render_template('settings.html', user_inital=u_ini)

@app.route('/create/', methods=['POST', 'GET'])
def create(): 
    u_ini = str(list(get_user_data(thing['user_id'], "username", "verify")[0])[0])
    return render_template('create.html', user_inital=u_ini)

@app.route('/project/<string:id>')
def project(id=None):
    if id == None: 
        redirect('/home/')
    u_ini = get_initals(get_user_data(thing['user_id'], "username", "verify"))
    p_name = get_user_data(get_post_data(id, "user_id"), "username", "verify")
    p_ini = get_initals(p_name)
    date = get_post_data(id, "date")
    ov = get_post_data(id, "overview")
    return render_template('project.html', user_inital=u_ini, post_inital=p_ini, post_date=date, post_full=p_name, overview=ov, )
    

@app.route('/home/button_process/<int:id>')
def home_button(id=None):
    print(f"Home: Button ID: {id}") 
    return "nothing"

@app.route('/profile/button_process/<int:id>')
def profile_button(id=None):
    print(f"Profile: Button ID: {id}") 
    return "nothing"

@app.route('/create/button_process/<int:id>')
def create_button(id=None):
    print(f"Create: Button ID: {id}") 
    return "nothing"

@app.route('/settings/button_process/<int:id>')
def settings_button(id=None):
    print(f"Settings: Button ID: {id}") 
    id = int(id)
    if id == 2: 
        thing.pop('user_id')
        return redirect('../signin')
    return "nothing"

@app.route('/project/button_process/<int:id>')
@app.route('/project/button_process/<string:id>')
def project_button(id=None):
    print(f"Project: Button ID: {id}") 
    return "nothing"



#TO DO: 
# 1. change button process to forbidden 


if __name__ == '__main__':
    dbn = input("Do you need to create a new database?")
    dbn = dbn.strip() 
    dbn = dbn.lower() 
    if "y" in dbn:
        db = input("New database name: ")
        create_db(os.environ['postgres_user'], os.environ['postgres_password'], db)
        create_table(os.environ['postgres_user'], os.environ['postgres_password'], db)
        print("Database created successfully (either that or you should be seeing some error messages).")
    app.run(debug=True)
