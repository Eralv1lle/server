from flask import Flask, request, jsonify
from flask_cors import CORS
from peewee import *
import requests
from datetime import datetime

from settings import *

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


app = Flask(__name__)
CORS(app)
db = SqliteDatabase("hotels.db")

class Booking(Model):
    hotel_name = CharField()
    customer_name = CharField()
    customer_email = CharField()
    customer_phone = CharField()
    checkin_date = CharField()
    checkout_date = CharField()
    total_price = IntegerField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db

class Review(Model):
    customer_name = CharField()
    rating = IntegerField()
    comment = TextField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db

class Subscriber(Model):
    email = CharField(unique=True)
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        database = db

def init_db():
    db.connect()
    db.create_tables([Booking, Review, Subscriber], safe=True)
    db.close()


def send_email(to_email, subject, html_content):
    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(html_content, 'html'))

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.send_message(msg)
        server.quit()

        print(f"Email sent to {to_email}")
        return True

    except Exception as e:
        print(f"Email error: {e}")
        return False


def send_booking_email(booking_data):
    subject = "✅ Подтверждение бронирования отеля"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #d4a574, #b88a5e); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .booking-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 Бронирование подтверждено!</h1>
                <p>Спасибо за выбор нашего сервиса</p>
            </div>
            <div class="content">
                <h2>Детали бронирования</h2>
                <div class="booking-details">
                    <p><strong>🏨 Отель:</strong> {booking_data['hotel_name']}</p>
                    <p><strong>👤 Гость:</strong> {booking_data['customer_name']}</p>
                    <p><strong>📧 Email:</strong> {booking_data['customer_email']}</p>
                    <p><strong>📞 Телефон:</strong> {booking_data['customer_phone']}</p>
                    <p><strong>📅 Заезд:</strong> {booking_data['checkin_date']}</p>
                    <p><strong>📅 Выезд:</strong> {booking_data['checkout_date']}</p>
                    <p><strong>💰 Итого:</strong> {booking_data['total_price']} руб.</p>
                </div>
                <p>Мы свяжемся с вами в ближайшее время для подтверждения деталей.</p>
                <p>С уважением,<br>Команда Оттелино</p>
            </div>
            <div class="footer">
                <p>© 2025 Оттелино. Все права защищены.</p>
            </div>
        </div>
    </body>
    </html>
    """

    return send_email(booking_data['customer_email'], subject, html_content)

def send_newsletter_welcome_email(email):
    subject = "🎁 Добро пожаловать в клуб Оттелино!"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #d4a574, #b88a5e); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .benefits {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 Добро пожаловать!</h1>
                <p>Вы подписались на закрытые акции Оттелино</p>
            </div>
            <div class="content">
                <h2>Что вас ждет:</h2>
                <div class="benefits">
                    <p>✅ <strong>Эксклюзивные скидки</strong> до 50%</p>
                    <p>✅ <strong>Ранний доступ</strong> к акциям</p>
                    <p>✅ <strong>Специальные предложения</strong> для подписчиков</p>
                    <p>✅ <strong>Бесплатные апгрейды</strong> номеров</p>
                    <p>✅ <strong>Приветственный бонус</strong> на первую бронь</p>
                </div>
                <p>Уже на этой неделе вы получите первое специальное предложение!</p>
                <p>С уважением,<br>Команда Оттелино</p>
            </div>
            <div class="footer">
                <p>© 2025 Оттелино. Все права защищены.</p>
            </div>
        </div>
    </body>
    </html>
    """

    return send_email(email, subject, html_content)


def send_mes(booking_data):
    message = f"""
🎉 Новое бронирование!

🏨 Отель: {booking_data["hotel_name"]}
👤 Клиент: {booking_data["customer_name"]}
📧 Email: {booking_data["customer_email"]}
📞 Телефон: {booking_data["customer_phone"]}
📅 Заезд: {booking_data["checkin_date"]}
📅 Выезд: {booking_data["checkout_date"]}
💰 Стоимость: {booking_data["total_price"]} руб.

Время брони: {booking_data["created_at"]}
"""
    error = False
    for id_ in CHAT_IDS:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": id_,
            "text": message
        }

        try:
            response = requests.post(url, json=payload)
            error = response.status_code == 200
        except Exception as err:
            print(f"Tg err: {err}")
            error = True

    if not error:
        return True
    else:
        return False

@app.route("/api/bookings", methods=["POST", "OPTIONS"])
def create_booking():
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json()

        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        booking = Booking.create(
            hotel_name=data["hotel_name"],
            customer_name=data["customer_name"],
            customer_email=data["customer_email"],
            customer_phone=data["customer_phone"],
            checkin_date=data["checkin_date"],
            checkout_date=data["checkout_date"],
            total_price=data["total_price"],
        )

        booking_data = {
            "id": booking.id,
            "hotel_name": booking.hotel_name,
            "customer_name": booking.customer_name,
            "customer_email": booking.customer_email,
            "customer_phone": booking.customer_phone,
            "checkin_date": booking.checkin_date,
            "checkout_date": booking.checkout_date,
            "total_price": booking.total_price,
            "created_at": booking.created_at.isoformat()
        }

        email_sent = send_booking_email(booking_data)
        print(f"Booking email sent: {email_sent}")

        telegram_sent = send_mes(booking_data)
        print(f"Telegram notification sent: {telegram_sent}")

        return jsonify({
            "success": True,
            "booking_id": booking.id,
            "message": "Бронирование успешно создано"
        }), 201
    except Exception as err:
        return jsonify({"success": False, "error": str(err)}), 500


@app.route('/api/subscribe', methods=['POST'])
def subscribe_newsletter():
    try:
        data = request.get_json()

        if not data or 'email' not in data:
            return jsonify({'success': False, 'error': 'Email required'}), 400

        email = data['email']

        existing = Subscriber.get_or_none(Subscriber.email == email)
        if existing:
            return jsonify({'success': True, 'message': 'Email уже подписан'})

        subscriber = Subscriber.create(email=email)

        send_newsletter_welcome_email(email)

        return jsonify({
            'success': True,
            'message': 'Успешная подписка на рассылку'
        }), 201

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/reviews', methods=['POST'])
def create_review():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400

        review = Review.create(
            customer_name=data['customer_name'],
            rating=data['rating'],
            comment=data['comment']
        )

        return jsonify({
            'success': True,
            'review_id': review.id,
            'message': 'Отзыв успешно добавлен'
        }), 201

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/reviews', methods=['GET'])
def get_reviews():
    try:
        reviews = Review.select().order_by(Review.created_at.desc())

        result = []
        for review in reviews:
            result.append({
                'id': review.id,
                'customer_name': review.customer_name,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.isoformat()
            })

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
