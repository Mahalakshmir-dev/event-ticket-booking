
from flask import Flask, render_template, request, redirect
import pymysql

app = Flask(__name__)

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="event_booking"
    )

@app.route('/')
def index():
    return render_template('index.html', page='home')

@app.route('/book')
def book():
    return render_template('index.html', page='book')

@app.route('/save', methods=['POST'])
def save():

    con = get_connection()
    cur = con.cursor()

    sql = """INSERT INTO bookings
    (name, email, phone, event_name, tickets)
    VALUES (%s, %s, %s, %s, %s)"""

    cur.execute(sql, (
        request.form['name'],
        request.form['email'],
        request.form['phone'],
        request.form['event_name'],
        request.form['tickets']
    ))

    con.commit()
    booking_id = cur.lastrowid

    cur.close()
    con.close()

    return redirect('/ticket/' + str(booking_id))


@app.route('/view')
def view():

    con = get_connection()
    cur = con.cursor(pymysql.cursors.DictCursor)

    cur.execute("SELECT * FROM bookings")
    data = cur.fetchall()

    cur.close()
    con.close()

    return render_template('index.html', page='view', bookings=data)


@app.route('/edit/<int:id>')
def edit(id):

    con = get_connection()
    cur = con.cursor(pymysql.cursors.DictCursor)

    cur.execute("SELECT * FROM bookings WHERE id=%s", (id,))
    data = cur.fetchone()

    cur.close()
    con.close()

    if data is None:
        return "Booking not found", 404

    return render_template('index.html', page='edit', booking=data)


@app.route('/update/<int:id>', methods=['POST'])
def update(id):

    con = get_connection()
    cur = con.cursor()

    cur.execute("""
    UPDATE bookings SET name=%s, email=%s,
    phone=%s, event_name=%s, tickets=%s
    WHERE id=%s
    """, (
        request.form['name'],
        request.form['email'],
        request.form['phone'],
        request.form['event_name'],
        request.form['tickets'],
        id
    ))

    con.commit()
    cur.close()
    con.close()

    return redirect('/view')


@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):

    con = get_connection()
    cur = con.cursor()

    cur.execute("DELETE FROM bookings WHERE id=%s", (id,))

    con.commit()
    cur.close()
    con.close()

    return redirect('/view')


@app.route('/ticket/<int:id>')
def ticket(id):

    con = get_connection()
    cur = con.cursor(pymysql.cursors.DictCursor)

    cur.execute("SELECT * FROM bookings WHERE id=%s", (id,))
    data = cur.fetchone()

    cur.close()
    con.close()

    if data is None:
        return "Booking not found", 404

    return render_template('index.html', page='ticket', booking=data)


if __name__ == '__main__':
    app.run(debug=True)
