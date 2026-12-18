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
            user_id varchar(128), 
            email_v varchar(1)
        );
        """,
        """
        CREATE TABLE user_info (
            user_id varchar(128), 
            program varchar(32), 
            year varchar(16),
            bio varchar(200), 
            num_proj varchar(8),
            num_upvote varchar(8),
            is_admin varchar(1)
        );
        """,
        """
        CREATE TABLE email_codes (
            code varchar(6),
            user_id varchar(128),
            date varchar(64)
        );
        """, 
        """
        CREATE TABLE projects (
            title varchar(64),
            user_id varchar(128),
            post_date varchar(64),
            photos string[],
            overview varchar(200),
            upvotes varchar(8),
            inspiring varchar(8),
            wtb varchar(8),
            helpful varchar(8),
            impressive varchar(8),
            description varchar(1024),
            steps string[], 
            comments string[], 
            rt1 varchar(16),
            rt2 varchar(16),
            rt3 varchar(16),
            tags string[], 
            id varchar(256)
        );
        """
    ]
    for command in commands:
        cur.execute(command)
    con.commit()
    cur.close()
    con.close()
