import psycopg2
from psycopg2 import sql 
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_db(usr, pwd, db_name):
    con = psycopg2.connect(dbname='postgres', user=usr, password=pwd)
    con.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = con.cursor()
    cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name))) #Shamelessly copied from 'Tom-db' on StackOverflows
    con.commit() 
    cur.close() 
    con.close()


#Default auto execute function to set up our application when deploying
def create_table(usr, pwd, db_name):
    con = psycopg2.connect(dbname=db_name, user=usr, password=pwd)
    #con.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = con.cursor()
    commands = [
        """
        CREATE TABLE verify (
            email varchar(64),
            username varchar(64), 
            password varchar(32),
            user_id varchar(128)
        );
        """,
        """
        CREATE TABLE user (
            user_id varchar(128), 
            program varchar(32), 
            year varchar(16),
            bio varchar(200), 
            num_proj varchar(8),
            num_upvote varchar(8),
        );
        """,
        """
        CREATE TABLE post (
            post_id varchar(128),
            user_id varchar(128),
            date varchar(16),
            title varchar(32),
            reaction_file varchar(32),
            overview varchar(256),
            photo_one varchar(16),
            photo_one_type varchar(8),
            photo_two varchar(16),
            photo_two_type varchar(8),
            photo_three varchar(16),
            photo_three_type varchar(8),
            photo_four varchar(16),
            photo_four_type varchar(8),
            photo_five varchar(16),
            photo_five_type varchar(8),
            photo_six varchar(16),
            photo_six_type varchar(8),
            photo_seven varchar(16),
            photo_seven_type varchar(8),
            photo_eight varchar(16),
            photo_eight_type varchar(8),
            photo_nine varchar(16),
            photo_nine_type varchar(8),
            photo_ten varchar(16),
            photo_ten_type varchar(8),
            description varchar(2048),
            build_file varchar(16)
        );
        """
    ]
    for command in commands:
        cur.execute(command)
    con.commit()
    cur.close()
    con.close()

