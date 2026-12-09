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
app = Flask(__name__)
thing = {}



def time_less_than(time:timedelta, min):
    return (int(time.seconds) < (min * 60))

def time_greater_than(time:timedelta, min):
    return (int(time.seconds) > (min * 60))    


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
        host='localhost', 
        database=f'{os.getenv("DB")}',
        user='postgres', 
        password=f'{os.getenv("POST")}')
    return conn

def get_db_connection_v2():
    conn = psycopg2.connect(
        host='localhost', 
        database=f'{os.getenv("DB")}',
        user='postgres', 
        password=f'{os.getenv("POST")}')
    cur = conn.cursor()
    return (conn, cur)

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

class Step: 
    def __init__(self, number, header, contents, has_image, image):
        self.number = number 
        self.header = header 
        self.contents = contents
        self.has_image = has_image
        self.image = image 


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
        cur.execute(f"SELECT user_id FROM verify WHERE email = '{self.email}' AND password = '{self.pw}' AND email_v = 'y';")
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
        self.email_v = False 
        self.id = random.choice(list(name)) + str(random.randint(1000000, 10000000))
        self.time = datetime.datetime.now()

    

    def insert(self):
        con = get_db_connection() 
        cur = con.cursor() 
        userid = hashing(self.email + self.pw + self.name)
        cur.execute(f"INSERT INTO verify VALUES ('{self.email}', '{self.name}', '{self.pw}', '{userid}', 'n');")
        con.commit()
        close(con, cur)

class EditProfile(Request):
    def __init__(self, display_name, year, program, bio):
        super().__init__(3)
        self.dn = display_name
        self.year = year 
        self.program = program 
        self.bio = bio 

class EmailVerifyAdd(Request):
    def __init__(self, code, id):
        super().__init__(4)
        self.code = code 
        self.id = id 

    def insert(self):
        conn, cur = get_db_connection_v2() 
        cur.execute(f"INSERT INTO email_code values('{self.code}', '{self.id}', '{datetime.now()}');")
        close(conn, cur)

class EmailVerifyRequest(Request):
    def __init__(self, code, date):
        super(5).__init__
        self.code = code 
        self.date = date 

    def verify(self):
        conn, cur = get_db_connection_v2()
        cur.execute(f"select * from email_code where code='{self.code}';")
        data = cur.fetchone() 
        if data: 
            s = datetime.strptime(data[2], "%Y-%m-%d %H:%M:%S.%f")
            thing = datetime.now() - s
            if time_greater_than(thing, 15):
                pass 
            else:
                cur.execute(f"update verify set email_v='y' where user_id='{data[1]}';")
                cur.execute(f"select email from verify where user_id='{data[1]}';")
                dta = cur.fetchone()
                return True, dta
        return False 
    

def Submit(req: Request):
    if req.type == 1:
        succeed = req.query() 
        print(f"Sign in: {req.email} | {req.pw} | {succeed}")
        if succeed:
            return True
        return False 
    if req.type == 2:
        succeed = req.insert()
        print(f"Create: {req.email} | {req.name} | {req.pw} | {req.coc}")
        if succeed:
            return True 
        return False 
    if req.type == 4:
        s = req.insert() 
        if s: 
            print(f"Email Verification Code: {req.code} | {req.id}")
        else:
            print("Failed Email Verification Attempt")
    if req.type == 5:
        s, email = req.verify()
        if s: 
            print(f"Email Verified: {email}")


def strip_string(st):
    st = str(st)
    st = st.strip() 
    st.replace("'", "")
    st.replace("{", "")
    st.replace("}", "")
    return st 

class Photo:
    def __init__(self, user_id, path):
        self.user_id = user_id
        self.path = path 

class Comment:
    def __init__(self, post_id=None, user_id=None, content=None, date=None):
        self.post_id = post_id 
        self.user_id = user_id 
        self.content = content 
        self.date = datetime.datetime.date()

    def addPostId(self, id=None):
        self.post_id = id 
        return self 

    def addUserId(self, id=None):
        self.user_id = id 
        return self 

    def addContent(self, content=None):
        self.content = content
        return self 

    

class Project:
    def __init__(self, title=None, post_ini=None, post_full=None, post_date=None, build_step_num=None, photos=None, photo_num=None, overview=None, upvotes=None, inspiring=None, impressive=None, wtb=None, helpful=None, description=None, steps=None, comments=None, comment_num=None, user_id=None, num_projects=None, num_upvotes=None, rt1=None, rt2=None, rt3=None, tags=None):
        self.title = title 
        self.post_ini = post_ini 
        self.post_full = post_full
        self.user_id = user_id
        self.post_date = post_date
        self.build_step_num = build_step_num
        self.photos = photos 
        self.photo_num = photo_num
        self.overview = overview
        self.upvotes = upvotes 
        self.inspiring = inspiring
        self.wtb = wtb
        self.helpful = helpful
        self.impressive = impressive 
        self.description = description
        self.steps = steps 
        self.comments = comments 
        self.comment_num = comment_num 
        self.num_projects = num_projects
        self.num_upvotes = num_upvotes
        self.rt1 = rt1 
        self.rt2 = rt2 
        self.rt3 = rt3 
        self.tags = tags



    def addTitle(self, title):
        self.title = title
        return self

    def addAuthor(self, author):
        self.user_id = author 
        # get other author info from db 
        return self 

    def addDate(self, date):
        self.post_date = date 
        return self 

    def addSteps(self, steps):
        self.steps = steps 
        self.build_step_num = len(steps)
        return self 

    def addComments(self, comments):
        self.comments = comments
        self.comment_num = len(comments)
        return self

    def addPhotos(self, photos):
        self.photos = photos
        self.photo_num = len(photos)
        return self

    def addOverview(self, overview):
        self.overview = overview
        return self 

    def addDescription(self, description):
        self.description = description
        return self 

    def addReactions(self, upvote, inspiring, wtb, impressive):
        self.upvotes = upvote
        self.inspiring = inspiring
        self.wtb = wtb 
        self.impressive = impressive
        return self 

    def addRelatedProjects(self, rt1, rt2=None, rt3=None):
        self.rt1 = rt1 
        if rt2 != None: 
            self.rt2 = rt2 
        if rt3 != None: 
            self.rt3 = rt3 
        return self 


def generate_6_digit_code():
    thing = ""
    for i in range(6):
        r = str(random.randint(0, 9))
        thing = thing + r 

    return thing 

def check_duplicates(code):
    conn , cur = get_db_connection_v2()

    cur.execute(f"SELECT code FROM email_code WHERE code='{code}';")
    data = cur.fetchall()
    try: 
        s = data[0]
        print("--- Duplicate Code Found ---")
    except IndexError:
        print("--- No Duplicate Code Found ---")
        return False 

    return True 

def make_email_code(id):
    code = generate_6_digit_code()
    cd = check_duplicates(code)
    while cd == True: 
        code = generate_6_digit_code()
        cd = check_duplicates(code)
    e = EmailVerifyAdd(code, id)
    Submit(EmailVerifyAdd)


    

    

    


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

@app.route('/profile/<string:id>', methods=['POST', 'GET'])
@app.route('/profile/', methods=['POST', 'GET'])
def profile(id=None):
    print("Profile ID: " + str(id))
    if id == None:
        user_id = thing['user_id']
    else: 
        user_id = id  
    u_name = get_user_data(user_id, "username", "verify")[0]
    r_u_ini = str(list(get_user_data(thing['user_id'], "username", "verify")))[0]
    u_ini = str(list(u_name)[0])
    prog = get_user_data(user_id, "program", "user_info")[0]
    yr = get_user_data(user_id, "year", "user_info")[0]
    biol = get_user_data(user_id, "bio", "user_info")[0]
    nump = get_user_data(user_id, "num_proj", "user_info")[0]
    numu = get_user_data(user_id, "num_upvote", "user_info")[0]
    return render_template('profile.html', real_user_inital=r_u_ini, user_full=u_name, program=prog, year=yr, bio=biol, num_projects=nump, num_upvotes=numu)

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
    proj = Project("Light bulb arduino", "AG", "Anand Guntuboyina", "12/08/26", "3", [Photo("129894721","image3.jpg")], "3", "This project teaches you the steps and basics of arduinos by teaching you how to make a light emitting diode light", "12", "1", "3", "45", "12", "Ever wanted to get into arduinos? This project overviews how to get started in 3 simple steps. It goes over where to connect, what to connect, and what should happen. I hope you enjoy", ["First get the arduino and the light emitting diode", "Then, connect the wires to X and Y on the arduino", "Line up the light with the wires and it should light"],[Comment("1983273", "This looks amazing!")], "1", "1", "999", "Arduino", "Lighbulb", "Engineering", ["Arduino", "Lightbulb", "Engineering", "Amazing", "Fun"])
    u_ini = get_initals(get_user_data(thing['user_id'], "username", "verify"))
    return render_template('project.html', user_inital=u_ini, tags=proj.tags, post_title=proj.title, user_id=proj.user_id, post_inital=proj.post_ini, post_full=proj.post_full, post_date=proj.post_date, build_step_num=proj.build_step_num, current_photo="1", photo_num=proj.photo_num, photos=proj.photos, overview=proj.overview, upvotes=proj.upvotes, inspiring=proj.inspiring, impressive=proj.impressive, wtb=proj.wtb, helpful=proj.helpful, description=proj.description, build_step_num=proj.build_step_num, build=proj.steps, comments=proj.comments, num_projects=proj.num_projects, num_upvotes=proj.num_upvotes, program="CIT", year="2029", related_one_id=proj.rt1, related_two_id=proj.rt2, related_three_id=proj.rt3, related_one=proj.rt1, related_two=proj.rt2, related_three=proj.rt3)

@app.route('/email/')
def email_verify():
    if request.method == 'POST':
        code = strip_string(request.form['code'])
        req = EmailVerifyRequest(code, datetime.now())
        Submit(req)
        return redirect('../signin/')
    return render_template('email.html')
        

@app.route('/home/button_process/<int:id>')
def home_button(id=None):
    if id == 9: 
        check_duplicates('123456') 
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

# @app.route('/email_verify/<string: id>')
# def verify_email(id=None):
#     thindsfs = None 
#     if id == thindsfs.id:
#         if timed_out(thindsfs.time, datetime.datetime.now()):
#             s = f"delete from email_verify where id = '{thindsfs.id}'; "  
#         else:
#             thindsfs.create_account() 


#TO DO: 
# 1. change button process to forbidden 


if __name__ == '__main__':
    #create_db(os.getenv('postgres_user'), os.getenv('postgres_password'), "dbname")
    #create_table(os.getenv('postgres_user'), os.getenv('postgres_password'), "dbname")
    app.run(debug=True)
