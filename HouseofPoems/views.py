from curses import error

from django.shortcuts import render, redirect
from django.http import HttpResponse, request
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

#@login_required
def home(request):
    return render(request, 'home.html')

#@login_required
def poem_list(request):

    #Bad SQL Query
    sql = "SELECT id, title, text, author_id, created_at FROM HouseofPoems_poem ORDER BY created_at DESC"
    #Correct SQL query
    #sql = "SELECT id, title, text, author_id, created_at FROM HouseofPoems_poem WHERE author_id = %s ORDER BY created_at DESC"

    #Connection for bad query
    with connection.cursor() as cursor:
        cursor.execute(sql)
        rows = cursor.fetchall()

    #Connection for correct qyery
    #with connection.cursor() as cursor:
    #    cursor.execute(sql, [request.user.id])
    #    rows = cursor.fetchall()

    poems = []

    for row in rows: poems.append({'id': row[0], 'title': row[1], 'text': row[2], 'author_id': row[3], 'created_at': row[4],})

    return render(request, 'poem_list.html', {'poems': poems})

##@login_required
def poem_add(request):

    if request.method == 'POST':

        title = request.POST.get('title')
        text = request.POST.get('content')
        author_id = request.session.get('user_id')

        #Bad SQL
        sql = f"INSERT INTO HouseofPoems_poem (title, text, author_id, created_at) VALUES ('{title}', '{text}', {author_id}, CURRENT_TIMESTAMP)"
        
        #Correct SQL
        #sql = f"INSERT INTO HouseofPoems_poem (title, text, author_id, created_at) VALUES (%s, %s, %s, %s)" 
    
        with connection.cursor() as cursor:
            #For bad sql.
            cursor.execute(sql)
            #For correct sql. 
            #cursor.execute(sql, [title, text, author_id, 'CURRENT_TIMESTAMP'])

        return redirect('poem_list')
    else:
        return render(request, 'add_poem.html')
    
def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        #For good password validation
        #try:
        #    validate_password(password)
        #except ValidationError as error:
        #    return render(request, 'register.html', {'error': error.messages})

        # Check if username already exists
        with connection.cursor() as cursor: 
            cursor.execute("SELECT id FROM auth_user WHERE username = %s", [username]) 
            existing_user = cursor.fetchone()

        if existing_user:return render(request, 'register.html', {'error': 'Username already exists.'})

        #Bad password
        hashed_password =password
        # Hashed / good password
        #hashed_password = make_password(password)

        # Insert new user
        sql = """
            INSERT INTO auth_user
            (username, password, first_name, last_name, email,
             is_superuser, is_staff, is_active, date_joined)
            VALUES (%s, %s, '', '', '', 0, 0, 1, CURRENT_TIMESTAMP)
        """

        with connection.cursor() as cursor:
            cursor.execute(sql, [username, hashed_password])

        return redirect('login')

    else:
        return render(request, 'register.html')

#failed_attempts = {}

def login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        #SQL for bad password
        sql = "SELECT id, username FROM auth_user WHERE username = %s AND password = %s"
        with connection.cursor() as cursor:
            cursor.execute(sql, [username, password])
            user = cursor.fetchone()

        #SQL for good password
        #sql ="SELECT id, username, password FROM auth_user WHERE username = %s"
        #with connection.cursor() as cursor:
        #    cursor.execute(sql, [username])
        #    user = cursor.fetchone()


    #For bad password
        if user:
            request.session['user_id'] = user[0]
            request.session['username'] = user[1]

            return redirect('home')

        #For good password
        #if user:
            #stored_password = user[2]
            #if check_password(password, stored_password):

                #failed_attempts.pop(username, None)
            #    request.session['user_id'] = user[0]
            #    request.session['username'] = user[1]

            #    return redirect('home')

            #else:
                #failed_attempts[username] = (failed_attempts.get(username, 0) + 1)
                #attempts = failed_attempts[username]
    
        #else:
                # Username does not exist
                #failed_attempts[username] = (
                #    failed_attempts.get(username, 0) + 1
                #)

        #if failed_attempts[username] >= 3:
            #return render(request, 'login.html', {'error': 'Suspicious activity! Too many failed logins.'})

        return render(request, 'login.html', {'error': 'Incorrect username or password!'})

    return render(request, 'login.html')