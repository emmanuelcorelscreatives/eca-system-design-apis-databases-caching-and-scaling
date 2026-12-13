System Design: APIs, Databases, Caching and Scaling — Lesson 39: Design Stateless Application Instances
Resource: app.py
Purpose: Provides signed-cookie and Redis-backed session examples plus a read-only PostgreSQL booking route.

import os
import secrets

import psycopg
from flask import Flask, jsonify, make_response, request, session
from redis import Redis

app = Flask(__name__)
app.secret_key = os.environ['SECRET_KEY']
app.config.update(
    SESSION_COOKIE_NAME='signed_session',
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)
store = Redis(host=os.environ.get('REDIS_HOST', 'redis'), port=6379,
              decode_responses=True)

# Session-start routes simulate an example identity; they do not authenticate.
@app.post('/demo/signed/start')
def signed_start():
    session.clear()
    session['customer_id'] = 'customer-17'
    return jsonify(mode='signed', customer_id='customer-17')


@app.get('/demo/signed/who')
def signed_who():
    customer_id = session.get('customer_id')
    if not customer_id:
        return jsonify(error='no active session'), 401
    return jsonify(mode='signed', customer_id=customer_id)


@app.post('/demo/signed/end')
def signed_end():
    session.clear()
    return jsonify(ended=True)


@app.post('/demo/server/start')
def server_start():
    token = secrets.token_urlsafe(32)
    store.set(f'session:{token}', 'customer-17', ex=900)
    response = make_response(jsonify(mode='server', customer_id='customer-17'))
    response.set_cookie('demo_sid', token, httponly=True, samesite='Lax',
                        path='/')
    return response


@app.get('/demo/server/who')
def server_who():
    token = request.cookies.get('demo_sid')
    customer_id = store.get(f'session:{token}') if token else None
    if not customer_id:
        return jsonify(error='no active session'), 401
    return jsonify(mode='server', customer_id=customer_id)


@app.post('/demo/server/end')
def server_end():
    token = request.cookies.get('demo_sid')
    if token:
        store.delete(f'session:{token}')
    response = make_response(jsonify(ended=True))
    response.delete_cookie('demo_sid', path='/')
    return response


@app.get('/demo/booking/<booking_id>')
def read_booking(booking_id):
    with psycopg.connect(os.environ['DATABASE_URL']) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT booking_id, customer_id, status FROM bookings '
                'WHERE booking_id = %s', (booking_id,)
            )
            row = cursor.fetchone()
    if row is None:
        return jsonify(error='booking not found'), 404
    return jsonify(booking_id=row[0], customer_id=row[1], status=row[2])


Verified course plan date: 2026-10-27